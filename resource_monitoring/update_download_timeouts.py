"""Publish one daily historical waveform control and one matched timeout test per week."""

import fcntl
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, PROJECT, STATE, write
from resource_monitoring.print_docs import print_docs
from resource_monitoring.publish_catalog import git_release


def update():
    today = datetime.now(timezone.utc).date()
    root = STATE / "timeout-control"
    root.mkdir(exist_ok=True)
    work = root / today.isoformat()
    if (work / "published").exists() or (work / "download-failed").exists():
        return
    with (root / "daily.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if (work / "published").exists() or (work / "download-failed").exists():
            return
        week = today - timedelta(days=7 + (today.weekday() + 1) % 7)
        weekly = root / ("published-scaled-week-" + str(week))
        target = REPO / "validation/download-timeouts"
        args = [
            "--day",
            str(today),
            "--work",
            str(work),
            "--cache",
            str(PROJECT / "data/restart/fdsn"),
        ]
        if not weekly.exists():
            args += ["--test-end", str(week)]
        py = str(STATE / "science-env/bin/python")
        result = subprocess.run(
            [
                "nice",
                "-n",
                "12",
                py,
                str(REPO / "resource_monitoring/resources.py"),
                "--wait",
                "--cpus",
                "2",
                "--ram-gb",
                "3",
                "--",
                py,
                str(REPO / "codes/check_download_timeouts.py"),
                *args,
            ],
            cwd=REPO,
            check=False,
            env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"),
        )
        if result.returncode:
            write(
                work / "download-failed",
                f"UTC day {today}; waveform check exited {result.returncode}\n",
            )
            raise RuntimeError(
                f"Waveform survey stopped on {today}. See the download receipts."
            )
        roster = (work / "expected_stations.tsv").read_bytes()
        write(target / "daily_expected_stations.tsv", roster, 0o644)
        write(
            target / "daily_control_minutes.tsv",
            (work / "control_minutes.tsv").read_bytes(),
            0o644,
        )
        files = [
            target / "daily_expected_stations.tsv",
            target / "daily_control_minutes.tsv",
        ]
        if not weekly.exists():
            for file in (
                "control_minutes.tsv",
                "expected_stations.tsv",
                "test_minutes.tsv",
                "station_returns.tsv",
                "README.md",
            ):
                write(target / file, (work / file).read_bytes(), 0o644)
                files.append(target / file)
            doc = "validation/download-timeouts/README.md"
            print_docs([doc])
            files.append(REPO / "pdfs/validation/download-timeouts/README.pdf")
        tip = git_release(
            [str(p.relative_to(REPO)) for p in files],
            f"Publish the {today} waveform control and measured station returns",
        )
        write(work / "published", tip + "\n")
        if not weekly.exists():
            write(weekly, str(today) + " " + tip + "\n")


if __name__ == "__main__":
    update()
