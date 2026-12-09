"""Publish one daily historical waveform control and one matched timeout test per week."""

import csv
import fcntl
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, PROJECT, STATE, lock as file_lock, write
from resource_monitoring.print_docs import print_docs
from resource_monitoring.publish_catalog import git_release


def update_working_decisions(page, station_returns, week, completed, *, record_id=None):
    """Record a completed weekly comparison once, ahead of the older decisions."""
    marker = f"<!-- matched-timeouts {record_id or week} -->"
    original = page.read_text()
    if marker in original:
        return
    with station_returns.open() as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        fields = reader.fieldnames or []
        minutes = sorted(name[:-3] for name in fields if name.endswith("_1x"))
        columns = [[f"{minute}_{factor}x" for minute in minutes] for factor in (1, 2, 3)]
        if len(minutes) != 6 or any(name not in fields for row in columns for name in row):
            raise ValueError("Working decisions needs six completed minutes at each setting")
        totals = [0, 0, 0]
        per_minute = [[0] * len(minutes) for _ in columns]
        expected = 0
        different_longer_returns = 0
        for row in reader:
            expected += 1
            recovered = []
            for i, names in enumerate(columns):
                returns = [row[name] == "1" for name in names]
                recovered.append(any(returns))
                totals[i] += recovered[-1]
                for j, returned in enumerate(returns):
                    per_minute[i][j] += returned
            different_longer_returns += recovered[1] != recovered[2]
    if not expected:
        raise ValueError("No stations in the completed timeout comparison")
    paired = [(a, b) for a, b in zip(per_minute[0], per_minute[1], strict=True) if a]
    differences = [(b / a - 1) * 100 for a, b in paired]
    single_minute = ""
    if paired:
        gained = sum(100 * b > 101 * a for a, b in paired)
        single_minute = (f"For individual minutes, doubling returned over 1% more stations in {gained} of "
                         f"{len(paired)}. Changes ranged from {min(differences):.1f}% to {max(differences):.1f}%. ")
    same_sites = ("The two longer settings returned exactly the same station list. "
                  if not different_longer_returns else "")
    line = (f"## {completed:%Y-%m-%d %H:%M} UTC · Waveform download limits\n\n"
            f"{marker}\n"
            f"For the test week ending {week}, **{totals[0]:,}, {totals[1]:,} and {totals[2]:,}** of "
            f"{expected:,} expected stations returned waveforms at the standard, double and triple limits. "
            f"The searches had 280, 560 and 840 seconds, respectively. {single_minute}{same_sites}"
            "[Six minutes and station counts](validation/download-timeouts/README.md)\n\n")
    title, separator, body = original.partition("\n\n")
    if not separator:
        raise ValueError("Working Decisions page has no heading")
    write(page, title + separator + line + body, 0o644)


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
        # The reporting job runs from atd with a small environment. The resource
        # guard needs the owner's systemd user bus to limit the job.
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        runtime = Path("/run/user") / str(os.getuid())
        if (runtime / "bus").is_socket():
            env.setdefault("XDG_RUNTIME_DIR", str(runtime))
            env.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=" + str(runtime / "bus"))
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
            env=env,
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
        for name in ("station_directory.tsv", "center_speed.tsv"):
            write(target / name, (work / name).read_bytes(), 0o644)
        files = [
            target / "daily_expected_stations.tsv",
            target / "daily_control_minutes.tsv",
            target / "station_directory.tsv",
            target / "center_speed.tsv",
        ]
        weekly_report = not weekly.exists()
        with file_lock(STATE / "working-decisions.lock"):
            if weekly_report:
                for file in (
                    "control_minutes.tsv",
                    "expected_stations.tsv",
                    "test_minutes.tsv",
                    "station_returns.tsv",
                    "archive_stops.tsv",
                    "README.md",
                ):
                    write(target / file, (work / file).read_bytes(), 0o644)
                    files.append(target / file)
                guide = "validation/download-timeouts/README.md"
                decisions = REPO / "Working_Decisions.md"
                update_working_decisions(
                    decisions, target / "station_returns.tsv", week, datetime.now(timezone.utc)
                )
                print_docs([guide, decisions.name])
                files.extend([
                    REPO / "pdfs/validation/download-timeouts/README.pdf",
                    decisions,
                    REPO / "pdfs/Working_Decisions.pdf",
                ])
            tip = git_release(
                [str(p.relative_to(REPO)) for p in files],
                f"Publish the {today} waveform control and measured station returns",
            )
        write(work / "published", tip + "\n")
        if weekly_report:
            write(weekly, str(today) + " " + tip + "\n")


if __name__ == "__main__":
    update()
