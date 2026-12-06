"""Publish yesterday's broadband waveform map, verified station list and print guides."""

from datetime import datetime, timedelta, timezone
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import PROJECT, REPO, STATE, lock, write
from resource_monitoring.publish_catalog import git_release


def update():
    day = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    figures = REPO / "guides/figures"
    files = [figures / "available_stations.png", figures / "available_stations.pdf",
             figures / "available_stations_search.tsv", figures / "available_stations.tsv"]
    printed = ["guides/README.md", "guides/station-availability.md"]
    receipt = STATE / "daily-station-map-published"
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="1")
    # atd supplies a minimal environment. Use the existing systemd user bus on this host.
    runtime = Path("/run/user") / str(os.getuid())
    if (runtime / "bus").is_socket():
        env.setdefault("XDG_RUNTIME_DIR", str(runtime))
        env.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=" + str(runtime / "bus"))
    guard = ["nice", "-n", "10", sys.executable, str(REPO / "resource_monitoring/resources.py"),
             "--wait", "--cpus", "1", "--ram-gb", "2", "--"]
    with lock(STATE / "station-map-update.lock"):
        published = receipt.is_file() and receipt.read_text().split()[:1] == [day]
        current = False
        if all(p.is_file() for p in files):
            with files[2].open() as stream:
                coverage = next(csv.DictReader(stream, delimiter="\t"))
            current = coverage["date_UTC"] == day and coverage.get("minute_UTC") == "00:00"
        # When several archives stall during the first pass, allow one later
        # search for missing stations. Both passes use the same UTC minute.
        survey = day + "T00:00"
        followup = STATE / "daily-station-map-followup"
        if current and published:
            if (coverage["search"] != "partial"
                    or 4 * int(coverage["waveform_confirmed_stations"]) >= int(coverage["offered_stations"])
                    or (followup.exists() and followup.read_text().strip() == survey)):
                return
        if not current or published:
            attempt = STATE / "daily-station-map-attempt"
            if attempt.exists() and attempt.read_text().strip() == survey and time.time() - attempt.stat().st_mtime < (3600 if current else 600):
                return
            write(attempt, survey + "\n")
            options = []
            if current:
                write(followup, survey + "\n")
                options = ["--continue-from", str(figures)]
            inherited = STATE / "station-map-earlier-stops.tsv"
            if inherited.exists():
                with inherited.open() as stream:
                    for row in csv.DictReader(stream, delimiter="\t"):
                        if row["date_UTC"] == day:
                            options.extend(["--skip-archive", row["archive"]])
            with tempfile.TemporaryDirectory(dir=STATE) as tmp:
                subprocess.run([*guard, str(STATE / "science-env/bin/python"),
                                str(REPO / "codes/plot_available_stations.py"), "--cache",
                                str(PROJECT / "data/restart/fdsn"), "--out", tmp, *options], cwd=REPO, env=env, check=True)
                # Install the dated roster last. An interrupted download leaves the previous map in place.
                for dest in files:
                    staged = dest.with_suffix(".new")
                    shutil.copyfile(Path(tmp) / dest.name, staged)
                    staged.chmod(0o644)
                    staged.replace(dest)
            # A failed print or push can be retried from the new roster without
            # repeating physical requests, including after the follow-up pass.
            if receipt.exists():
                receipt.unlink()
        # A failed print or push can be retried directly from today's verified roster.
        subprocess.run([*guard, sys.executable, str(REPO / "resource_monitoring/print_docs.py"), *printed],
                       cwd=REPO, env=env, check=True)
        paths = [str(p.relative_to(REPO)) for p in files]
        paths.extend(str(Path("pdfs") / Path(page).with_suffix(".pdf")) for page in printed)
        tip = git_release(paths, f"Publish broadband stations verified on {day} and refresh both print guides")
        write(receipt, day + " " + tip + "\n")


if __name__ == "__main__":
    update()
