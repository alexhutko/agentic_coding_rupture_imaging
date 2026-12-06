"""Publish the three-day broadband waveform survey for the previous week."""

import csv
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import PROJECT, REPO, STATE, lock, write
from resource_monitoring.publish_catalog import git_release


def update():
    today = datetime.now(timezone.utc).date()
    last = (today - timedelta(days=7 + (today.weekday() + 1) % 7)).isoformat()
    # The broad map can ask for some of the same station minutes. Finish the
    # weekly timeout comparison first, so the map cannot warm one setting's cache.
    control = STATE / "timeout-control"
    if ((STATE / "daily-timeout-control").is_file()
            and not (control / ("published-scaled-week-" + last)).exists()
            and not (control / today.isoformat() / "download-failed").exists()):
        return
    figures = REPO / "guides/figures"
    names = (
        "available_stations.png",
        "available_stations.pdf",
        "available_stations_search.tsv",
        "available_stations.tsv",
        "available_stations_timeouts.tsv",
        "available_stations_observations.tsv",
        "timeout_yield.tsv",
    )
    receipt = STATE / "weekly-station-map-published"
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="1"
    )
    runtime = Path("/run/user") / str(os.getuid())
    if (runtime / "bus").is_socket():
        env.setdefault("XDG_RUNTIME_DIR", str(runtime))
        env.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=" + str(runtime / "bus"))
    guard = [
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
    ]

    def run(program, *args):
        subprocess.run(
            [
                *guard,
                str(STATE / "science-env/bin/python"),
                str(REPO / "codes" / program),
                *map(str, args),
            ],
            cwd=REPO,
            env=env,
            check=True,
        )

    with lock(STATE / "station-map-update.lock"):
        if (
            receipt.is_file()
            and receipt.read_text().split()[:1] == [last]
            and all((figures / s).is_file() for s in names)
        ):
            return
        active = STATE / "weekly-survey-being-validated"
        if active.is_file() and active.read_text().strip() == last:
            return
        new = False
        if all((figures / s).is_file() for s in names):
            with (figures / names[2]).open() as stream:
                new = next(csv.DictReader(stream, delimiter="\t"))["date_UTC"] == last
        if not new:
            work = STATE / "weekly-broadband"
            run(
                "survey_broadband.py",
                "--work",
                work,
                "--cache",
                PROJECT / "data/restart/fdsn",
                "--end",
                last,
            )
            run(
                "check_north_america_minutes.py",
                work / last,
                PROJECT / "data/restart/fdsn",
            )
            with tempfile.TemporaryDirectory(dir=STATE) as tmp:
                run("report_broadband_survey.py", work / last, tmp)
                for name in names:
                    write(figures / name, (Path(tmp) / name).read_bytes(), 0o644)
        docs = ["guides/README.md", "guides/station-availability.md"]
        subprocess.run(
            [
                *guard,
                sys.executable,
                str(REPO / "resource_monitoring/print_docs.py"),
                *docs,
            ],
            cwd=REPO,
            env=env,
            check=True,
        )
        paths = [str((figures / name).relative_to(REPO)) for name in names] + [
            str(Path("pdfs") / Path(p).with_suffix(".pdf")) for p in docs
        ]
        tip = git_release(
            paths,
            f"Verify broadband stations at 00 and 12 UTC for the week ending {last}",
        )
        write(receipt, last + " " + tip + "\n")


if __name__ == "__main__":
    update()
