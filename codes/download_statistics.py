"""Add a table of download statistics to each earthquake's station page.

The numbers come from the private download receipts beside the seismograms:
acquisition.tsv, selected_channels.tsv, waveforms/index.txt and
download_requests.tsv. Only counts, times and data center names are published.
publish_catalog_media.py writes the same section when it rebuilds a page. Run
this file to refresh the section alone, without touching figures or movies.
"""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from download_queue import center_name

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / "data/backprojection"
START, END = "<!-- download statistics -->", "<!-- end download statistics -->"
SHOWN = 8
UNRECORDED = "not recorded"
CENTERS = {
    "earthscope": "EarthScope",
    "geofon": "GEOFON",
    "eida-france": "EPOS-France",
    "koeri": "KOERI",
    "www.orfeus-eu.org": "ORFEUS",
    "webservices.ingv.it": "INGV",
    "service.scedc.caltech.edu": "SCEDC",
    "service.ncedc.org": "NCEDC",
    "eida.bgr.de": "BGR",
    "eida.ethz.ch": "ETH Zurich",
    "eida.gein.noa.gr": "NOA",
    "eida.geo.uib.no": "University of Bergen",
    "eida-sc3.infp.ro": "NIEP",
    "erde.geophysik.uni-muenchen.de": "LMU Munich",
    "fdsnws.sismologia.ign.es": "IGN Spain",
    "seisrequest.iag.usp.br": "University of São Paulo",
    "ws.icgc.cat": "ICGC",
    "ws.ipgp.fr": "IPGP",
    "eida.bgs.ac.uk": "BGS",
    "auspass.edu.au": "AusPass",
}


def table(path):
    if not path.is_file():
        return []
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def fields(path):
    return {row["field"]: row["value"] for row in table(path)}


def label(center):
    return CENTERS.get(center, center)


def suppliers(folder):
    """Data center that delivered the usable record of each selected station."""
    source = {}
    index = folder / "waveforms/index.txt"
    if index.is_file():
        for line in index.read_text().splitlines():
            part = line.split()
            if len(part) >= 5 and part[3] == "ok":
                source[part[0]] = part[4]
    result = {}
    for row in table(folder / "selected_channels.tsv"):
        location = "" if row["loc"] == "--" else row["loc"]
        host = source.get(".".join((row["net"], row["sta"], location, row["cha"])))
        result[row["net"], row["sta"]] = center_name(host) if host else UNRECORDED
    return result


def covered(intervals):
    """Seconds during which at least one of the requests was in progress."""
    total = end = 0.0
    for start, finish in sorted(intervals):
        total += max(0.0, finish - max(start, end))
        end = max(end, finish)
    return total


def transfers(folder):
    """Requests, bytes and times at each center. The brief known-minute checks are left out."""
    centers = defaultdict(lambda: dict(requests=0, bytes=0, spans=[]))
    everything, longest = [], None
    for row in table(folder / "download_requests.tsv"):
        span = tuple(datetime.fromisoformat(row[k]).timestamp() for k in ("started_utc", "finished_utc"))
        everything.append(span)
        if row["service"] not in ("waveform", "station"):
            continue
        entry = centers[row["center"]]
        entry["requests"] += 1
        entry["bytes"] += int(row["bytes"])
        entry["spans"].append(span)
        if longest is None or span[1] - span[0] > longest[0]:
            longest = (span[1] - span[0], row["center"], row["service"], int(row["channels"]))
    for entry in centers.values():
        entry["seconds"] = covered(entry.pop("spans"))
    return dict(centers), covered(everything), longest


def duration(seconds):
    whole = round(seconds)
    if whole < 60:
        return f"{whole} s" if whole else "under 1 s"
    if whole < 3600:
        return f"{whole // 60} min {whole % 60} s"
    return f"{whole // 3600} h {whole % 3600 // 60} min"


def volume(size):
    if size >= 1e9:
        return f"{size / 1e9:.2f} GB"
    return f"{size / 1e6:.0f} MB" if size >= 1e6 else f"{size / 1e3:.0f} kB"


def share(count, total):
    return f"{count:,} ({100 * count / total:.1f}%)" if total else f"{count:,}"


def day(stamp):
    moment = datetime.fromisoformat(stamp)
    return f"{moment:%B} {moment.day}, {moment.year}"


def section(name, used=None, imaged=None, cache=None):
    """Markdown for one earthquake. `used` counts stations in its images, made at `imaged` (UTC)."""
    folder = (cache or CACHE) / name
    receipt = fields(folder / "acquisition.tsv")
    found = suppliers(folder)
    if not receipt or not found:
        return ""
    detailed = int(receipt["search_version"]) >= 5
    # Some searches on December 3 ended early. The records on disk came from an earlier search.
    earlier = len(found) != int(receipt.get("usable_stations", -1))
    centers, busy, longest = ({}, 0.0, None) if earlier else transfers(folder)
    counts = Counter(found.values())
    known = len(found) - counts[UNRECORDED]
    wanted = int(receipt.get("wanted", 0))

    rows = []
    if earlier:
        rows.append(("Records on disk", "From an earlier search (see below)"))
    else:
        passes = int(receipt.get("passes", 1))
        rows.append(("Search finished", day(receipt["utc"]) + (f", after {passes} rounds" if passes > 1 else "")))
    if wanted:
        rows.append(("Candidate stations", f"{wanted:,}"))
    rows.append(("Stations with a usable record", share(len(found), wanted)))
    if detailed:
        rows += [
            ("– downloaded in this search", f"{int(receipt['received']):,}"),
            ("– already on disk", f"{int(receipt['in_cache']):,}"),
            ("No data at any data center", share(int(receipt["no_data"]), wanted)),
            ("The data center failed", share(int(receipt["provider_error"]), wanted)),
            ("Never requested, or cut off", share(sum(int(receipt[k]) for k in (
                "not_requested_center_closed", "not_requested_time_budget", "cut_off_at_time_limit")), wanted)),
        ]
    elif wanted:
        rows.append(("Stations without a usable record", share(wanted - len(found), wanted)))
    if used is not None:
        rows.append(("Stations used in the images", f"{used:,}"))
    others = known - counts["earthscope"]
    n_other = len(set(counts) - {"earthscope", UNRECORDED})
    rows += [("From EarthScope", share(counts["earthscope"], known)),
             ("From other data centers", share(others, known)
              + (f", {n_other} center{'s' * (n_other != 1)}" if n_other else ""))]
    if counts[UNRECORDED]:
        rows.append(("Data center not recorded", f"{counts[UNRECORDED]:,}"))
    if centers:
        slow = max(centers, key=lambda c: centers[c]["seconds"])
        text = duration(busy) + " while data centers were working on requests"
        if detailed:
            text += f"; {duration(float(receipt['event_elapsed_s']))} including time spent waiting for other earthquakes"
        what = "seismograms" if longest[2] == "waveform" else "instrument responses"
        n = longest[3]
        rows += [
            ("Download time", text),
            ("Data center that took longest", f"{label(slow)}, {duration(centers[slow]['seconds'])}"),
            ("Single request that took longest", f"{label(longest[1])}, {duration(longest[0])} for {what} "
                                       f"from {n:,} station{'s' * (n != 1)}"),
            ("Data received", volume(sum(c["bytes"] for c in centers.values()))),
        ]
    else:
        rows.append(("Download time", "Not recorded for this search"))

    lines = [START, "## Download statistics", "", "| Measure | Value |", "|---|---|"]
    lines += [f"| {a} | {b} |" for a, b in rows]

    ranked = sorted((c for c in counts if c != UNRECORDED), key=lambda c: (-counts[c], label(c)))
    shown = ranked[:SHOWN]
    if centers:
        # Keep the slowest center visible even when it supplied few stations.
        if slow not in shown:
            shown.append(slow)
        lines += ["", "| Data center | Stations | Share | Requests | Time | Received |", "|---|---:|---:|---:|---:|---:|"]
    else:
        lines += ["", "| Data center | Stations | Share |", "|---|---:|---:|"]

    def row(title, members):
        stations = sum(counts[c] for c in members)
        cells = [title, f"{stations:,}", f"{100 * stations / known:.1f}%" if known else "—"]
        if centers:
            asked = [centers[c] for c in members if c in centers]
            time = duration(asked[0]["seconds"]) if len(members) == 1 and asked else "—"
            cells += [f"{sum(c['requests'] for c in asked):,}", time,
                      volume(sum(c["bytes"] for c in asked)) if asked else "—"]
        return "| " + " | ".join(cells) + " |"

    lines += [row(label(c), [c]) for c in shown]
    rest = sorted((set(ranked) | set(centers)) - set(shown))
    if rest:
        lines.append(row(f"{len(rest)} other{'s' * (len(rest) != 1)}", rest))

    notes = ["Stations are counted by the data center that delivered the usable record."]
    if centers:
        notes.append("Time is how long each center was working on at least one of our requests. "
                     "Several centers work at the same time, so their times add up to more than the total.")
        if detailed and int(receipt["in_cache"]):
            notes.append("Requests, times and data received are for this download only. They leave out seismograms that were already on disk.")
    lines += ["", " ".join(notes) + " [How earthquakes are downloaded](../../../guides/data-acquisition.md)"]
    if earlier:
        why = ("EarthScope did not answer the check made before each download" if receipt.get("coverage") == "acquisition failed"
               else "too many requests to the data centers failed")
        lines += ["", f"**The latest search, on {day(receipt['utc'])}, did not replace these records** because {why}."]
    if used is not None and imaged and datetime.fromisoformat(receipt["utc"]) > datetime.fromisoformat(imaged):
        lines += ["", f"**The images on this page were made on {day(imaged)}, before this download finished.** "
                      "They use the stations that were available then."]
    return "\n".join(lines + [END])


def insert(page, text):
    """Replace the section, or place it below the station map and its caption."""
    if START in page:
        before, rest = page.split(START, 1)
        return before + text + rest.split(END, 1)[1]
    parts = page.rstrip("\n").split("\n\n")
    at = next((i + 2 for i, p in enumerate(parts) if p.startswith("![Stations retained by each array]")), 2)
    return "\n\n".join(parts[:at] + [text] + parts[at:]) + "\n"


def for_page(name, info, folder):
    """Section for a published page, from its roster and its imaging receipt."""
    used = None
    if info.get("state") == "imaged":
        used = len({(r["network"], r["station"]) for r in table(folder / "stations.tsv")})
    return section(name, used, info.get("utc"))


def refresh(name):
    from publish_catalog_media import event_path, receipt
    from resource_monitoring.common import write
    from resource_monitoring.print_docs import print_docs

    path = event_path(name) / "README.md"
    text = for_page(name, receipt(name), path.parent)
    if not text or not path.is_file():
        return name, "no receipt"
    old = path.read_text()
    new = insert(old, text)
    if new == old:
        return name, "unchanged"
    write(path, new, 0o644)
    print_docs([str(path.relative_to(ROOT))])
    return name, "updated"


def main():
    from concurrent.futures import ProcessPoolExecutor

    sys.path.insert(0, str(ROOT))
    from run_catalog import needs_acquisition

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", help="exact catalog event name")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with (ROOT / "catalog/events.csv").open() as stream:
        names = [r["event_name"] for r in csv.DictReader(stream)]
    names = [n for n in names if not args.event or n == args.event]
    # A download that is still running replaces its receipts when it ends.
    ready = [n for n in names if not needs_acquisition(CACHE / n)]
    with ProcessPoolExecutor(args.jobs) as pool:
        results = list(pool.map(refresh, ready))
    print(dict(Counter(outcome for _, outcome in results)), f"{len(names) - len(ready)} still downloading")
    for name, outcome in results:
        if outcome == "no receipt":
            print(outcome, name)


if __name__ == "__main__":
    main()
