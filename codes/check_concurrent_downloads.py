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
            outcomes = station_outcomes(folder, origin)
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
        w.writerows(rows)
    with (out / "arrays.tsv").open("w") as stream:
        w = csv.writer(stream, delimiter="\t", lineterminator="\n")
        w.writerow(("code", "event", "array", "candidate_stations", "received", "no_data",
                    "provider_error", "never_requested"))
        w.writerows(arrays)
    for label in labels:
        meta = json.loads((root / label / "run.json").read_text())
        (out / f"run_{label}.json").write_text(json.dumps(meta, indent=2))
    print((out / "events.tsv").read_text())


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
    if a.action == "prepare":
        prepare(a.root, a.label, a.commit)
    elif a.action == "run":
        run(a.root, a.label, a.events)
    else:
        report(a.root, a.labels, a.out)
