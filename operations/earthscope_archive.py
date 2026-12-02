"""Find reviewed earthquake backprojections in the public EarthScope archive.

An archive subdirectory contains the event metadata, maps and peak-power
tables. Event numbers generally increase with time. Find the event by its
origin date and minute, then read the filenames offered by the archive.
"""

from collections import defaultdict
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import csv
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from operations.federated import Cache, FED, atomic

BASE = (
    "https://data.earthscope.org/archive/seismology/products/back_projections/events/"
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            url = dict(attrs).get("href")
            if url:
                self.urls.append(url)


def directory(url, cache):
    links = Links()
    links.feed(cache.fetch(url, kind="archive", optional=True).decode())
    return sorted(
        {
            urljoin(url, link).split("?")[0]
            for link in links.urls
            if urljoin(url, link).startswith(url)
            and urljoin(url, link).split("?")[0] != url
        }
    )


def station_requests(text):
    """Read the final trace list written by EarthScope R2, grouped by data center."""
    groups = defaultdict(list)
    service = None
    for line in text.splitlines():
        if line.startswith("DATACENTER="):
            service = None
        elif line.startswith("DATASELECTSERVICE="):
            service = line.split("=", 1)[1].strip().replace("http://", "https://")
        elif service:
            parts = line.split()
            if len(parts) == 6 and parts[4][:4].isdigit():
                groups[service].append(tuple(parts))
    return groups


def station_coordinates(roster, cache):
    """Resolve exactly the archived NET.STA codes at their recorded channel epochs.

    The R2 roster gives the federated data center, channel and time window, but
    omits coordinates. Send the listed windows to that provider in batches of
    at most 200. For missing records, consult the EarthScope federated catalog.
    Keep a missing coordinate explicit, retaining the station in the total.
    """
    routes = station_requests(roster.read_text())
    positions = {}
    requests = [row for rows in routes.values() for row in rows]
    if not requests:
        return
    def positions_from(text, requested):
        for line in text.splitlines():
            c = line.split("|")
            if len(c) < 6 or (c[0], c[1], c[2] or "--", c[3]) not in requested:
                continue
            try:
                positions[(c[0], c[1])] = (float(c[4]), float(c[5]))
            except ValueError:
                continue

    for endpoint, rows in routes.items():
        for first in range(0, len(rows), 200):
            batch = rows[first : first + 200]
            url = endpoint.split("/fdsnws/")[0] + "/fdsnws/station/1/query"
            body = "format=text\nlevel=channel\n" + "".join(" ".join(r) + "\n" for r in batch)
            try:
                data = cache.fetch(url, body=body, kind="station-text", optional=True)
                positions_from(data.decode(), {r[:4] for r in batch})
            except (OSError, ValueError) as exc:
                print("Station coordinates", url, type(exc).__name__, flush=True)
    missing = defaultdict(list)
    for row in requests:
        if row[:2] not in positions:
            missing[row[0], row[4], row[5]].append(row)
    for (network, start, end), rows in missing.items():
        for first in range(0, len(rows), 200):
            batch = rows[first : first + 200]
            params = dict(network=network, station=",".join(sorted({r[1] for r in batch})),
                          channel=",".join(sorted({r[3] for r in batch})), level="channel",
                          starttime=start, endtime=end, format="text")
            try:
                data = cache.fetch(FED, params=params, kind="routes", optional=True)
                positions_from(data.decode(), {r[:4] for r in batch})
            except (OSError, ValueError) as exc:
                print("Federated station coordinates", network, type(exc).__name__, flush=True)
    lines = ["network\tstation\tlatitude\tlongitude"]
    for net, sta in sorted({r[:2] for r in requests}):
        lat, lon = positions.get((net, sta), (float("nan"), float("nan")))
        lines.append(f"{net}\t{sta}\t{lat:.5f}\t{lon:.5f}")
    atomic(roster.with_suffix(".coordinates.tsv"), ("\n".join(lines) + "\n").encode())


def acquire(row):
    dest = ROOT.parent / "data/earthscope" / row["event_name"]
    dest.mkdir(parents=True, exist_ok=True)
    cache = Cache(ROOT.parent / "data/earthscope/http")
    when = datetime.fromisoformat(row["utc"]).replace(tzinfo=None)
    base = BASE + str(when.year) + "/"
    year = directory(base, cache)
    folders = [u for u in year if u.endswith("/") and "/es-dp-bp_" in u]

    def number(u):
        match = re.search(r"(\d+)/$", u)
        return int(match.group(1)) if match else 0

    folders.sort(key=number)
    seen = set()
    candidate = None

    def inspect(i):
        nonlocal candidate
        seen.add(i)
        entries = directory(folders[i], cache)
        for u in entries:
            m = re.search(r"(?:/|_)(\d{4})[.\-](\d\d)[.\-](\d\d)[.T\-](\d\d)[.:\-](\d\d)", u)
            if m:
                stamp = datetime(*map(int, m.groups()))
                if abs((stamp - when).total_seconds()) <= 180:
                    candidate = folders[i], entries
                return stamp
        return None

    # Modern releases use the USGS event ID. The older ISC directories
    # have numeric names and must be checked against the origin time.
    for i, url in enumerate(folders):
        if url.rstrip("/").endswith("eseid-" + row["id"]):
            inspect(i)
            break
    lo, hi = 0, len(folders) - 1
    while lo <= hi and candidate is None:
        mid = (lo + hi) // 2
        stamp = inspect(mid)
        if not stamp:
            break
        if stamp < when:
            lo = mid + 1
        else:
            hi = mid - 1
    if candidate is None:
        for i in range(len(folders)):
            if i not in seen:
                inspect(i)
            if candidate:
                break
    if candidate is None:
        raise LookupError(
            f"No archive item within 3 min of {when} in {len(folders)} published directories"
        )
    location, entries = candidate
    atomic(dest / "archive-url.txt", (location + "\n").encode())
    for u in entries:
        name = unquote(urlsplit(u).path.split("/")[-1])
        if (
            name == "meta_data.json"
            or name.endswith(".txt")
            or ("summary" in name.lower() and name.endswith(".png"))
        ):
            if not (dest / name).exists():
                data = cache.fetch(u, kind="archive", optional=True)
                if data:
                    atomic(dest / name, data)
    for roster in dest.glob("*_stations.txt"):
        station_coordinates(roster, cache)
    print(row["event_name"], location, len(list(dest.iterdir())), flush=True)


if __name__ == "__main__":
    with (ROOT / "catalog/events.csv").open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["reference"] or row["utc"].startswith(
            ("2016-11-13T11:02", "2002-11-03T22:12")
        ):
            try:
                acquire(row)
            except Exception as e:
                print(row["event_name"], str(e), flush=True)
