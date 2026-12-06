"""Run elapsed-time W-phase fits under the host caps, reusing completed earthquakes."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from resource_monitoring.common import REPO, PROJECT
from resource_monitoring.resources import caps


def run(project, jobs, offline=False):
    with (REPO / "catalog/events.csv").open() as stream:
        events = list(csv.DictReader(stream))
    sys.path.insert(0, str(REPO / "codes"))
    from wphase_magnitude import SOURCE_MODEL

    dest = project / "results/wphase"
    dest.mkdir(parents=True, exist_ok=True)

    def one(row):
        name = row["event_name"]
        receipt = dest / name / "magnitudes.tsv"
        if receipt.is_file():
            with receipt.open() as stream:
                recorded = list(csv.DictReader(stream, delimiter="\t"))
            if {
                r["minutes"] for r in recorded if r.get("source_model") == SOURCE_MODEL
            } == {"20", "30", "45"}:
                return
        args = [
            "nice",
            "-n",
            "10",
            sys.executable,
            str(REPO / "resource_monitoring/resources.py"),
            "--wait",
            "--cpus",
            "1",
            "--ram-gb",
            "5",
            "--",
            sys.executable,
            str(REPO / "codes/run_rupture_imaging.py"),
            "--method",
            "wphase",
            "--event",
            name,
            "--work",
            str(project),
            "--minutes",
            "20",
            "30",
            "45",
        ]
        if offline:
            args.append("--offline")
        (dest / name).mkdir(exist_ok=True)
        with (dest / name / "processing.log").open("a") as log:
            result = subprocess.run(
                args,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=dict(
                    os.environ,
                    OPENBLAS_NUM_THREADS="1",
                    OMP_NUM_THREADS="1",
                    NUMBA_NUM_THREADS="1",
                ),
            )
        return name if result.returncode else None

    with ThreadPoolExecutor(
        max_workers=max(1, min(jobs, int(caps().get("CPUS", 1))))
    ) as pool:
        failed = [name for name in pool.map(one, events) if name]
    if failed:
        raise SystemExit("Events requiring another attempt: " + ", ".join(failed))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, default=PROJECT)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--offline", action="store_true")
    args = p.parse_args()
    if args.jobs < 1:
        p.error("Choose at least one event worker")
    run(args.project.resolve(), args.jobs, args.offline)
