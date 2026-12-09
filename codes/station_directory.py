"""Which data center returned each station, and how quickly each center answers.

The daily control asks for four recent one-minute records at every known
broadband station. This module turns those requests into two tables:

* station_directory.tsv: one row per network, station, location and channel
  that returned samples, with the data center (archive) that returned it.
* center_speed.tsv: for each data center, how many waveform requests it
  answered and the median time per 100 requested stations.

Earthquake downloads use them to choose the order of routes for a station:
EarthScope first, then a center that has recently returned that station, then
the other centers from fastest to slowest. A station missing from the
directory (for example one that closed years ago) keeps the routes the FDSN
federators give for the earthquake date.
"""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

from download_queue import center_name

PUBLIC = Path(__file__).resolve().parents[1] / "validation/download-timeouts"


def _rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def _write(path, header, rows):
    path = Path(path)
    with path.open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    path.chmod(0o644)


def build(minute_dirs, out):
    """Summarize the control minutes into station_directory.tsv and center_speed.tsv."""
    out = Path(out)
    stations = {}
    seen = defaultdict(set)
    requests = defaultdict(list)
    failures = defaultdict(int)
    for folder in map(Path, minute_dirs):
        sites = folder / "sites.tsv"
        if sites.is_file():
            stamp = folder.name.split("UTC")[0]
            for r in _rows(sites):
                if r.get("confirmed") != "1" or not r.get("returned_by"):
                    continue
                key = (r["network"], r["station"], r["location"], r["channel"],
                       r["returned_by"])
                stations[key] = (r["latitude"], r["longitude"])
                seen[key].add(stamp)
        calls = folder / "download_requests.tsv"
        if calls.is_file():
            for r in _rows(calls):
                if r.get("service") != "waveform":
                    continue
                center = r["center"]
                try:
                    channels = int(r["channels"])
                    seconds = float(r["elapsed_s"])
                except (TypeError, ValueError):
                    channels, seconds = 0, None
                if r.get("outcome") == "received" and channels and seconds is not None:
                    requests[center].append(100.0 * seconds / channels)
                else:
                    failures[center] += 1
    _write(
        out / "station_directory.tsv",
        ("network", "station", "location", "channel", "latitude", "longitude",
         "archive", "center", "minutes_returned", "UTC_minutes"),
        [(*key[:4], *stations[key], key[4], center_name(key[4]), len(seen[key]),
          ",".join(sorted(seen[key]))) for key in sorted(stations)],
    )
    rows = []
    for center in sorted(set(requests) | set(failures)):
        answered = requests.get(center, [])
        total = len(answered) + failures[center]
        rows.append((center, len(answered), failures[center],
                     f"{failures[center] / total:.3f}" if total else "",
                     f"{median(answered):.2f}" if answered else ""))
    _write(
        out / "center_speed.tsv",
        ("center", "waveform_requests_answered", "waveform_requests_failed",
         "failure_fraction", "median_s_per_100_stations"),
        rows,
    )
    return out / "station_directory.tsv", out / "center_speed.tsv"


class Directory:
    """Route ranking for earthquake downloads. Empty if no directory is published."""

    def __init__(self, folder=PUBLIC):
        folder = Path(folder)
        self.returned = defaultdict(set)
        self.speed = {}
        path = folder / "station_directory.tsv"
        if path.is_file():
            for r in _rows(path):
                self.returned[r["network"], r["station"]].add(r["center"])
        path = folder / "center_speed.tsv"
        if path.is_file():
            for r in _rows(path):
                try:
                    seconds = float(r["median_s_per_100_stations"])
                except ValueError:
                    continue
                failed = float(r["failure_fraction"] or 0)
                # A center that fails half its requests ranks as if twice as slow.
                self.speed[r["center"]] = seconds / max(0.05, 1.0 - failed)
        ordered = sorted(self.speed, key=self.speed.get)
        self.order = {center: i for i, center in enumerate(ordered)}

    def route_rank(self, network, station, url):
        """Smaller is earlier. EarthScope, then a center known to return this
        station, then the remaining centers from fastest to slowest."""
        center = center_name(url)
        if center == "earthscope":
            return (0, 0, 0)
        known = self.returned.get((network, station), set())
        return (1, 0 if center in known else 1, self.order.get(center, len(self.order)))
