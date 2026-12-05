"""Publish yesterday's broadband waveform map, verified station list and print guides."""

from datetime import datetime, timedelta, timezone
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
    guard = ["nice", "-n", "10", sys.executable, str(REPO / "resource_monitoring/resources.py"),
             "--wait", "--cpus", "1", "--ram-gb", "2", "--"]
    with lock(STATE / "station-map-update.lock"):
        if receipt.is_file() and receipt.read_text().split()[:1] == [day]:
            return
        current = False
        if all(p.is_file() for p in files):
            with files[-1].open() as stream:
                next(stream, None)
                current = next(stream, "").startswith(day + "\t")
        if not current:
            attempt = STATE / "daily-station-map-attempt"
            if attempt.exists() and time.time() - attempt.stat().st_mtime < 3600:
                return
            attempt.touch(mode=0o600)
            with tempfile.TemporaryDirectory(dir=STATE) as tmp:
                subprocess.run([*guard, str(STATE / "science-env/bin/python"),
                                str(REPO / "codes/plot_available_stations.py"), "--cache",
                                str(PROJECT / "data/restart/fdsn"), "--out", tmp], cwd=REPO, env=env, check=True)
                # Install the dated roster last. An interrupted download leaves the previous map in place.
                for dest in files:
                    staged = dest.with_suffix(".new")
                    shutil.copyfile(Path(tmp) / dest.name, staged)
                    staged.chmod(0o644)
                    staged.replace(dest)
        # A failed print or push can be retried directly from today's verified roster.
        subprocess.run([*guard, sys.executable, str(REPO / "resource_monitoring/print_docs.py"), *printed],
                       cwd=REPO, env=env, check=True)
        paths = [str(p.relative_to(REPO)) for p in files]
        paths.extend(str(Path("pdfs") / Path(page).with_suffix(".pdf")) for page in printed)
        tip = git_release(paths, f"Publish broadband stations verified on {day} and refresh both print guides")
        write(receipt, day + " " + tip + "\n")


if __name__ == "__main__":
    update()
