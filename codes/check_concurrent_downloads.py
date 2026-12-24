#!/usr/bin/env python3
"""Download the same catalog earthquakes at the same time under two versions of the code.

This reproduces catalog conditions: several earthquakes start downloading
together and share each data center's three slots. Each version runs from its
own copy of the code with an empty waveform cache, so every station is
requested from the data centers. Both versions use the host's shared request
queue, so the 0.1 s spacing and three-slot limits apply as in the catalog.

  check_concurrent_downloads.py prepare --root DIR --label old --commit <git rev>
  check_concurrent_downloads.py run --root DIR --label old --events A B C ...
  check_concurrent_downloads.py report --root DIR --labels old new --out OUTDIR

``run`` starts every listed earthquake at once (one process each, as the
catalog does) and records the wall time. ``report`` compares stations in hand,
outcomes and per-array completeness, including the Chignik North American array.
"""

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOST = REPO.parent
PATHS = ["codes", "resource_monitoring", "catalog", "pyproject.toml", "validation/download-timeouts"]


def prepare(root, label, commit):
    """Unpack the code at a commit into ROOT/LABEL/agentic_coding_rupture_imaging."""
    target = root / label / "agentic_coding_rupture_imaging"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", commit, *PATHS], cwd=REPO,
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=BytesIO(archive)) as files:
        files.extractall(target, filter="data")
    (root / label / "commit").write_text(
        subprocess.run(["git", "rev-parse", commit], cwd=REPO, capture_output=True,
                       text=True, check=True).stdout)


def run(root, label, events):
    checkout = root / label / "agentic_coding_rupture_imaging"
    data = root / label / "data" / "backprojection"
    for name in events:
        folder = data / name
        folder.mkdir(parents=True, exist_ok=True)
        # Reuse the P travel-time tables, which are local work, not downloads.
        for table in (HOST / "data/backprojection" / name).glob("tt_direct_P_*.txt"):
            shutil.copy2(table, folder / table.name)
    env = dict(os.environ, RUPTURE_DOWNLOAD_ROOT=str(HOST),
               RUPTURE_DOWNLOAD_RUN=f"concurrent-test-{label}-{int(time.time())}",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    logs = root / label / "logs"
    logs.mkdir(exist_ok=True)

    def one(name):
        start = time.time()
        with (logs / (name + ".log")).open("w") as log:
            code = subprocess.run(
                [sys.executable, str(checkout / "codes/run_catalog.py"), "--stage", "prepare",
                 "--set", "all", "--event", name],
                cwd=checkout / "codes", env=env, stdout=log, stderr=subprocess.STDOUT,
            ).returncode
        return name, start, time.time(), code

    began = time.time()
    with ThreadPoolExecutor(len(events)) as pool:
        results = list(pool.map(one, events))
    record = dict(label=label, started_utc=datetime.fromtimestamp(began, timezone.utc).isoformat(),
                  wall_s=round(time.time() - began, 1),
                  events={n: dict(wall_s=round(b - a, 1), exit=c) for n, a, b, c in results})
    (root / label / "run.json").write_text(json.dumps(record, indent=2))
    print(json.dumps(record, indent=2))


def receipt(folder):
    path = folder / "acquisition.tsv"
    if not path.is_file():
        return {}
    with path.open() as stream:
        return {r["field"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}


def report(root, labels, out):
    sys.path.insert(0, str(REPO / "codes"))
    from array_completeness import station_outcomes, window
    import numpy as np

    out.mkdir(parents=True, exist_ok=True)
    with (REPO / "catalog/events.csv").open() as stream:
        catalog = {r["event_name"]: r for r in csv.DictReader(stream)}
    rows, arrays = [], []
    for label in labels:
        meta = json.loads((root / label / "run.json").read_text())
        for name, timing in meta["events"].items():
            folder = root / label / "data/backprojection" / name
            r = receipt(folder)
            origin = (float(catalog[name]["lat"]), float(catalog[name]["lon"]))
            if (folder / "federated_channels.tsv").is_file():
                outcomes = station_outcomes(folder, origin)
            else:
                # The search failed before it had a station list. Count every
                # candidate found by another run as never requested.
                other = next(root / l / "data/backprojection" / name for l in labels
                             if (root / l / "data/backprojection" / name / "federated_channels.tsv").is_file())
                outcomes = {k: (lat, lon, "never_requested")
                            for k, (lat, lon, _) in station_outcomes(other, origin).items()}
            counts = {k: sum(v[2] == k for v in outcomes.values())
                      for k in ("received", "no_data", "provider_error", "never_requested")}
            rows.append((label, name, len(outcomes), *counts.values(),
                         r.get("passes", "1"), r.get("download_elapsed_s", ""),
                         timing["wall_s"], r.get("http_request_starts", ""),
                         r.get("download_stop", ""), r.get("configuration_errors", "")))
            keys = list(outcomes)
            lats = np.array([outcomes[k][0] for k in keys])
            lons = np.array([outcomes[k][1] for k in keys])
            nets = np.array([k[0] for k in keys])
            published = REPO / "catalog_comparisons" / name[:4] / name / "full"
            for array_dir in sorted(p for p in published.glob("*") if p.is_dir()):
                inside = window(array_dir.name, origin, lats, lons, nets)
                if inside is None:
                    continue
                c = [outcomes[keys[i]][2] for i in np.flatnonzero(inside)]
                arrays.append((label, name, array_dir.name, len(c), c.count("received"),
                               c.count("no_data"), c.count("provider_error"),
                               c.count("never_requested")))
            texas = [k for k in keys if k[0] in ("TX", "2T")]
            rows_tx = [outcomes[k][2] for k in texas]
            if "Chignik" in name:
                (out / f"chignik_texas_{label}.tsv").write_text(
                    "network\tstation\toutcome\n"
                    + "".join(f"{k[0]}\t{k[1]}\t{outcomes[k][2]}\n" for k in sorted(texas)))
                print(label, "Chignik Texas stations:", {v: rows_tx.count(v) for v in set(rows_tx)})
    with (out / "events.tsv").open("w") as stream:
        w = csv.writer(stream, delimiter="\t", lineterminator="\n")
        w.writerow(("code", "event", "candidate_stations", "received", "no_data", "provider_error",
                    "never_requested", "passes", "network_time_s", "wall_time_s",
                    "http_requests", "last_stop", "configuration_errors"))
        w.writerows([v if v != "" else "-" for v in r] for r in rows)
    with (out / "arrays.tsv").open("w") as stream:
        w = csv.writer(stream, delimiter="\t", lineterminator="\n")
        w.writerow(("code", "event", "array", "candidate_stations", "received", "no_data",
                    "provider_error", "never_requested"))
        w.writerows(arrays)
    for label in labels:
        meta = json.loads((root / label / "run.json").read_text())
        if (root / label / "commit").is_file():
            meta["commit"] = (root / label / "commit").read_text().strip()
        (out / f"run_{label}.json").write_text(json.dumps(meta, indent=2))
    print((out / "events.tsv").read_text())
    readme(out, labels)


TRIAL_NOTES = {
    "new-v1": "EarthScope sometimes needs more than a minute to prepare 200 seismograms, but the program gave up after 60 s without new data. It now waits 150 s.",
    "new-v2": "When a request for 200 stations took too long, all its stations were counted as lost. The program now asks again for half as many at a time. One earthquake also spent its last round on centers that were failing, so "
              "stations not yet asked for now go first.",
    "new-v3": "Requests to INGV in Italy were stopped while their data were still arriving, and EarthScope was often just too slow for the limit. A request that is receiving data is no longer stopped, and the longest "
              "silence allowed is twice as long: 0.5 s per station.",
    "new-v4": "With the longer limit, EarthScope itself gave up on large requests after 60 s. After three such replies the program stopped asking EarthScope. It now asks again for half as many stations, and does not count this as a failure.",
    "new": "The rules of December 9, 2026. Smaller requests for instrument responses were added on December 10.",
}


def readme(out, labels):
    """Write the public page comparing the old and new rules."""
    events = [r for r in csv.DictReader((out / "events.tsv").open(), delimiter="\t")]
    arrays = [r for r in csv.DictReader((out / "arrays.tsv").open(), delimiter="\t")]
    # The first label is the old code, the last the current code, and any
    # labels between them earlier trials of the new rules.
    old, new, earlier = labels[0], labels[-1], labels[1:-1]
    runs = {label: json.loads((out / f"run_{label}.json").read_text()) for label in labels}
    by = {(r["code"], r["event"]): r for r in events}
    names = [r["event"] for r in events if r["code"] == old]

    def total(label, key):
        return sum(int(by[label, n][key]) for n in names)

    def short(name):
        parts = name.split("_")
        return " ".join(parts[3:-1]).replace("region", "").strip() + f", {parts[0]} {parts[3]}"

    lines = [
        "# Several earthquakes downloading at once: old and new rules",
        "",
        "**In short:** under the rules used before December 9, 2026, earthquakes that downloaded at the same time "
        "used up each other's time, and half of the stations were never asked for. Under the new rules every "
        "station is asked for.",
        "",
        f"The same {len(names)} earthquakes were started together, once with the old rules and once with the new ones. "
        "Both tests began with no seismograms on disk. These earthquakes had all run out of time in the catalog.",
        "",
        "| | Old rules | New rules |",
        "|---|---:|---:|",
        f"| Candidate stations, all {len(names)} earthquakes | {total(old, 'candidate_stations'):,} | {total(new, 'candidate_stations'):,} |",
        f"| Stations received | **{total(old, 'received'):,}** | **{total(new, 'received'):,}** |",
        f"| No usable record at the data center | {total(old, 'no_data'):,} | {total(new, 'no_data'):,} |",
        f"| Lost because a data center failed | {total(old, 'provider_error'):,} | {total(new, 'provider_error'):,} |",
        f"| Never requested, because time ran out | **{total(old, 'never_requested'):,}** | **{total(new, 'never_requested'):,}** |",
        f"| Requests sent | {total(old, 'http_requests'):,} | {total(new, 'http_requests'):,} |",
        f"| Time until the last earthquake finished | {runs[old]['wall_s'] / 60:.1f} min | {runs[new]['wall_s'] / 60:.1f} min |",
        "",
        "**Old rules.** All the earthquakes downloaded at once. Each had 280 s, and its stopwatch kept running while "
        "it waited for a data center that was busy with another earthquake.",
        "",
        "**New rules.** Two earthquakes download at a time. The stopwatch of an earthquake runs only while a data "
        "center is working on its requests. If its time runs out, the earthquake goes to the back of the line and "
        "later asks for the stations that are left. [How earthquakes are downloaded](../../guides/data-acquisition.md)",
        "",
        "The new rules take longer because they continue until every station has been asked for.",
        "",
        *(["A station still never requested under the new rules belongs to an earthquake whose last round gained "
           "fewer than 1% of its candidates, so it stopped there.", ""] if total(new, "never_requested") else []),
        "## Each earthquake",
        "",
        "| Earthquake | Candidates | Received, old → new | Never requested, old → new | Rounds (new) | Downloading time (new) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for n in names:
        o, w = by[old, n], by[new, n]
        lines.append(f"| {n} | {int(w['candidate_stations']):,} | {int(o['received']):,} → {int(w['received']):,} | "
                     f"{int(o['never_requested']):,} → {int(w['never_requested']):,} | {w['passes']} | "
                     f"{float(w['network_time_s'] or 0):.0f} s |")
    lines += ["", "## Imaged arrays", "",
              "The stations that could have been part of each array: those within ±25° of its azimuth at 30°–90°, or "
              "the II, IU and IC stations for the global low-frequency array.", "",
              "| Earthquake | Array | Candidates | Received, old → new | Never requested, old → new |",
              "|---|---|---:|---:|---:|"]
    arr = {(r["code"], r["event"], r["array"]): r for r in arrays}
    for (code, n, a), r in sorted(arr.items()):
        if code != old or (new, n, a) not in arr:
            continue
        w = arr[new, n, a]
        lines.append(f"| {n} | {a} | {int(w['candidate_stations']):,} | {int(r['received']):,} → {int(w['received']):,} | "
                     f"{int(r['never_requested']):,} → {int(w['never_requested']):,} |")
    texas = {}
    for label in labels:
        path = out / f"chignik_texas_{label}.tsv"
        if path.is_file():
            rows = list(csv.DictReader(path.open(), delimiter="\t"))
            texas[label] = rows
    if old in texas and new in texas:
        def count(label, net, kind):
            return sum(r["network"] == net and r["outcome"] == kind for r in texas[label])
        lines += ["", "## Texas stations for Chignik", "",
                  "| Network | Stations | Received, old → new | Never requested, old → new | No data, old → new |",
                  "|---|---:|---:|---:|---:|"]
        for net in ("TX", "2T"):
            n_all = sum(r["network"] == net for r in texas[new])
            lines.append(f"| {net} | {n_all} | {count(old, net, 'received')} → {count(new, net, 'received')} | "
                         f"{count(old, net, 'never_requested')} → {count(new, net, 'never_requested')} | "
                         f"{count(old, net, 'no_data')} → {count(new, net, 'no_data')} |")
        lines += ["", "Two tables list the Texas stations and what happened to each: under the [old rules](chignik_texas_old.tsv) and the [new rules](chignik_texas_new.tsv)."]
    if earlier:
        lines += ["", "## Earlier trials of the new rules", "",
                  "It took five trials to reach the present rules. Each one showed a problem, which was fixed before the next.", "",
                  "| Trial | Program version | Received | Data center failed | Never requested | What it showed |",
                  "|---|---|---:|---:|---:|---|"]
        for label in [*earlier, new]:
            lines.append(f"| {label} | `{runs[label].get('commit', '')[:10]}` | {total(label, 'received'):,} | "
                         f"{total(label, 'provider_error'):,} | {total(label, 'never_requested'):,} | "
                         f"{TRIAL_NOTES.get(label, '')} |")
    lines += ["", f"Old run started {runs[old]['started_utc'][:16].replace('T', ' ')} UTC "
              f"(code `{runs[old].get('commit', '')[:10]}`) and new run "
              f"{runs[new]['started_utc'][:16].replace('T', ' ')} UTC (code `{runs[new].get('commit', '')[:10]}`). "
              "The data centers may have been more or less busy in one test than in the other.",
              "", "The station counts are also in two tables, one row [per earthquake](events.tsv) or [per array](arrays.tsv) and set of rules. "
              "[Test program](../../codes/check_concurrent_downloads.py)", ""]
    (out / "README.md").write_text("\n".join(lines))
    for f in out.iterdir():
        f.chmod(0o644)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["prepare", "run", "report"])
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--label")
    p.add_argument("--labels", nargs="+")
    p.add_argument("--commit", default="HEAD")
    p.add_argument("--events", nargs="+")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    a.root = a.root.resolve()
    if a.action == "prepare":
        prepare(a.root, a.label, a.commit)
    elif a.action == "run":
        run(a.root, a.label, a.events)
    else:
        report(a.root, a.labels, a.out)
