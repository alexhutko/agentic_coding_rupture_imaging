#!/usr/bin/env python3
"""How completely was each imaged array's station window downloaded?

For every imaged array, count the candidate stations inside its window (from
the earthquake's federated station list, 30-90 degrees) by download outcome:

  received                  a usable P record is on disk
  no_data                   no usable record: the data center sent nothing, or sent a record with gaps
                            around the P wave, a short one, or one without an instrument response
  provider_error            requested, but the data center failed or was closed
  never_requested           the download time ran out before a request was sent
                            (includes requests cancelled at the time limit)

Array windows: names ending in _azNNN use NNN +/- 25 degrees of source azimuth
(bp_params.AZ_HALFWIDTH). GLOBAL_LF uses the II, IU and IC stations at all
azimuths. Alaska uses stations within 1,500 km of 63N, 150W.

An array whose never-requested share exceeds --flag (default 5%) is flagged.
Writes validation/download-completeness/array_completeness.tsv and README.md,
and lists flagged arrays in Current_sticking_points.md.
"""

import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
CACHE = REPO.parent / "data/backprojection"
HALFWIDTH = 25.0
CLASSES = ("received", "no_data", "provider_error", "never_requested")
MARK = "<!-- download completeness -->"


def read(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def dist_az(lat1, lon1, lat2, lon2):
    """Great-circle distance (deg) and azimuth (deg) from point 1 to points 2."""
    p1, l1 = np.radians(lat1), np.radians(lon1)
    p2, l2 = np.radians(np.asarray(lat2, float)), np.radians(np.asarray(lon2, float))
    d = np.degrees(np.arccos(np.clip(
        np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(l2 - l1), -1, 1)))
    az = np.degrees(np.arctan2(np.sin(l2 - l1) * np.cos(p2),
                               np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(l2 - l1)))
    return d, az % 360


def classify(outcome):
    return {
        "received": "received",
        "in_cache": "received",
        "no_data": "no_data",
        "provider_error": "provider_error",
        "not_requested_center_closed": "provider_error",
        "cut_off_at_time_limit": "never_requested",
        "not_requested_time_budget": "never_requested",
    }[outcome]


def station_outcomes(folder, origin):
    """Per-station outcome. Uses station_outcomes.tsv when the search wrote one;
    otherwise reconstructs it from the older request log and index."""
    folder = Path(folder)
    table = folder / "station_outcomes.tsv"
    if table.is_file():
        return {
            (r["net"], r["sta"]): (float(r["lat"]), float(r["lon"]), classify(r["outcome"]))
            for r in read(table)
        }
    stations = {}
    for r in read(folder / "federated_channels.tsv"):
        stations.setdefault((r["net"], r["sta"]), (float(r["lat"]), float(r["lon"])))
    results = defaultdict(list)
    index = folder / "waveforms/index.txt"
    if index.is_file():
        for line in index.read_text().splitlines():
            parts = line.split()
            if len(parts) >= 5:
                net, sta = parts[0].split(".")[:2]
                results[net, sta].append(parts[3])
    receipt = {}
    if (folder / "acquisition.tsv").is_file():
        receipt = {r["field"]: r["value"] for r in read(folder / "acquisition.tsv")}
    # Before December 9, 2026 a station skipped because its data center had
    # stopped after three errors also has no request line. Count untried
    # stations as never requested only when the search ended on a time limit.
    timed = receipt.get("download_stop", "").startswith(
        ("event acquisition budget reached", "no data from any center"))
    reasons = defaultdict(list)
    log = folder / "request_log.txt"
    if log.is_file():
        for line in log.read_text(errors="replace").splitlines():
            parts = line.split(maxsplit=8)
            if len(parts) == 9:
                reasons[parts[2], parts[3]].append(parts[8])
    out = {}
    for key, (lat, lon) in stations.items():
        tried = results.get(key, [])
        if "ok" in tried:
            kind = "received"
        elif tried and all(t == "nodata" for t in tried):
            kind = "no_data"
        elif any("budget" in r or "time limit" in r for r in reasons.get(key, [])):
            kind = "never_requested"
        elif not tried:
            kind = "never_requested" if timed else "provider_error"
        else:
            kind = "provider_error"
        out[key] = (lat, lon, kind)
    return out


def window(name, origin, lats, lons, nets):
    d, az = dist_az(origin[0], origin[1], lats, lons)
    inside = (d >= 30) & (d <= 90)
    if name == "GLOBAL_LF":
        return inside & np.isin(nets, ["II", "IU", "IC"])
    if name == "Alaska":
        far, _ = dist_az(63.0, -150.0, lats, lons)
        return inside & (np.radians(far) * 6371.0 <= 1500.0)
    match = re.search(r"_az(\d+(?:\.\d+)?)$", name)
    if not match:
        return None
    center = float(match.group(1))
    return inside & (np.abs((az - center + 180) % 360 - 180) <= HALFWIDTH)


def amount(arrays, events, bold=False):
    """Begin a sentence with the number of arrays, or with "No array has"."""
    if not arrays:
        return "**No array** has" if bold else "No imaged array has"
    text = f"{len(arrays):,} arrays in {len(events):,} earthquakes"
    return (f"**{text}**" if bold else text) + " have"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--flag", type=float, default=0.05, help="never-requested share that flags an array")
    p.add_argument("--out", type=Path, default=REPO / "validation/download-completeness")
    p.add_argument("--no-sticking-points", action="store_true")
    args = p.parse_args()
    with (REPO / "catalog/events.csv").open() as stream:
        catalog = {r["event_name"]: r for r in csv.DictReader(stream)}
    rows = []
    for full in sorted(REPO.glob("catalog_comparisons/[0-9][0-9][0-9][0-9]/*/full")):
        event = full.parent.name
        folder = CACHE / event
        if event not in catalog or not (folder / "federated_channels.tsv").is_file():
            continue
        origin = (float(catalog[event]["lat"]), float(catalog[event]["lon"]))
        outcomes = station_outcomes(folder, origin)
        keys = list(outcomes)
        lats = np.array([outcomes[k][0] for k in keys])
        lons = np.array([outcomes[k][1] for k in keys])
        nets = np.array([k[0] for k in keys])
        receipt = {}
        if (folder / "acquisition.tsv").is_file():
            receipt = {r["field"]: r["value"] for r in read(folder / "acquisition.tsv")}
        for array_dir in sorted(d for d in full.iterdir() if d.is_dir()):
            if array_dir.name == "aftershock_checks":
                continue
            inside = window(array_dir.name, origin, lats, lons, nets)
            if inside is None:
                continue
            counts = Counter(outcomes[keys[i]][2] for i in np.flatnonzero(inside))
            total = sum(counts.values())
            share = counts["never_requested"] / total if total else 0.0
            rows.append((event, array_dir.name, total, *(counts[c] for c in CLASSES),
                         f"{share:.3f}", int(share > args.flag),
                         receipt.get("search_version", ""), receipt.get("download_stop", "")))
    args.out.mkdir(parents=True, exist_ok=True)
    header = ("event", "array", "candidate_stations", *CLASSES, "never_requested_share",
              "flagged", "search_version", "download_stop")
    with (args.out / "array_completeness.tsv").open("w") as stream:
        w = csv.writer(stream, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows([v if v != "" else "-" for v in r] for r in rows)
    flagged = [r for r in rows if r[-3]]
    events = sorted({r[0] for r in flagged})
    failed = [r for r in rows if r[2] and r[5] / r[2] > args.flag]
    failed_events = {r[0] for r in failed}
    total = Counter()
    for r in rows:
        for c, n in zip(CLASSES, r[3:7]):
            total[c] += n
    lines = [
        "# How completely was each array downloaded?",
        "",
        "A good worldwide total can hide a whole region that is missing. So for every imaged array this page lists the stations that could have been part of it, and what happened to each one in the download.",
        "",
        f"**Which stations could be part of an array?** Those within ±{HALFWIDTH:g}° of its azimuth from the "
        "earthquake, at 30°–90° distance. For the global low-frequency array they are the II, IU and IC stations. "
        "For the special Alaska array they are the stations within 1,500 km of central Alaska.",
        "",
        "Each station has one of four outcomes:",
        "",
        "- **received**: a usable P-wave seismogram arrived",
        "- **no usable record** (`no_data` in the table): the data centers sent nothing for this station, or sent a record that cannot be used, because it has gaps around the P wave, is too short, or has no instrument response",
        "- **data center failed**: the data center did not answer properly, or had already failed three times (`provider_error` in the table)",
        "- **never requested**: the download ended before this station was requested",
        "",
        f"{len(rows):,} arrays from {len({r[0] for r in rows}):,} earthquakes were checked. "
        f"Counting a station once for each array that includes it, {total['received']:,} candidates were received, "
        f"{total['no_data']:,} had no usable record, {total['provider_error']:,} were lost because a data center failed, and "
        f"{total['never_requested']:,} were never requested. "
        f"{amount(flagged, events, bold=True)} more than {100 * args.flag:g}% of "
        f"{'their' if flagged else 'its'} candidates never requested, and **{len(failed):,} arrays in {len(failed_events):,} earthquakes** "
        f"lost more than {100 * args.flag:g}% to data-center failures. "
        "[Open problems](../../Current_sticking_points.md) · [Download guide](../../guides/data-acquisition.md)",
        "",
        "Before the downloads were repeated on December 9 and 10, 2026, 708 arrays in 173 earthquakes "
        "had more than 5% of their candidates never requested. The images now in the catalog were made on December 11, "
        "with the stations gained. The counts on this page are for the arrays of the older images, of December 6.",
        "",
        "The [table of every array](array_completeness.tsv) has one row per earthquake and array, with the number of stations in each group above.",
        "",
    ]
    if flagged:
        lines += ["| Earthquake | Array | Candidates | Never requested |", "|---|---|---:|---:|"]
        for r in sorted(flagged, key=lambda r: -float(r[7]))[:40]:
            lines.append(f"| {r[0]} | {r[1]} | {r[2]:,} | {r[6]:,} ({100 * float(r[7]):.0f}%) |")
        if len(flagged) > 40:
            lines.append(f"| … {len(flagged) - 40} more in the table | | | |")
        lines.append("")
    (args.out / "README.md").write_text("\n".join(lines))
    for path in (args.out / "README.md", args.out / "array_completeness.tsv"):
        path.chmod(0o644)
    if not args.no_sticking_points:
        page = REPO / "Current_sticking_points.md"
        text = page.read_text()
        start = text.find(MARK)
        if start >= 0:
            end = text.find(MARK, start + len(MARK))
            text = text[:start].rstrip() + "\n\n" + text[end + len(MARK):].lstrip() if end >= 0 else text[:start]
        block = (
            f"{MARK}\n## Arrays with stations never requested\n\n"
            f"{amount(flagged, events)} more than "
            f"{100 * args.flag:g}% of {'their' if flagged else 'its'} possible stations never requested, and "
            f"{len(failed):,} arrays in {len(failed_events):,} earthquakes lost more than {100 * args.flag:g}% "
            "to data-center failures. "
            "[Arrays and counts](validation/download-completeness/README.md)\n"
            f"{MARK}\n"
        )
        page.write_text(text.rstrip() + "\n\n" + block)
    print(len(rows), "arrays;", len(flagged), "flagged in", len(events), "earthquakes")


if __name__ == "__main__":
    main()
