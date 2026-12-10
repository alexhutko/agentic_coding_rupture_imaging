"""Publish reviewed catalog file types in small Git pushes and verify the remote tip.

Run "sync" on the local host. "enable" links publication to the existing ten-minute
reporting schedule. The reporting job releases the Git lock first. Building the
pages and transferring Git objects both run inside the project resource guard.
"""

import argparse
import csv
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, STATE, lock, nice_catalog_work, store, write
from resource_monitoring.status import git, push

BRANCH = "refs/heads/main"
RECORD = STATE / "catalog-media-published.json"
PROGRESS = REPO.parent / "results/backprojection/progress"
PENDING = STATE / "restart-pending-tip"


def progress_stamp():
    digest = hashlib.sha256()
    for p in sorted(PROGRESS.glob("*.tsv")):
        digest.update(p.name.encode())
        digest.update(p.read_bytes())
    return digest.hexdigest()


def git_release(paths, message):
    """Serialize against the status publisher. Retry only this program's own pending tip."""
    with lock(STATE / "lock"):
        head = git("rev-parse", "HEAD")
        remote = git("ls-remote", "origin", BRANCH).split()[0]
        if git("branch", "--show-current") != "main" or git(
            "diff", "--cached", "--name-only"
        ):
            raise RuntimeError("Publication needs main with an empty staging area")
        if head != remote:
            if PENDING.is_file() and PENDING.read_text() == head:
                push(head)
            else:
                raise RuntimeError(
                    "Local and remote history diverged; inspect before publishing"
                )
        if git("status", "--porcelain", "--", *paths):
            try:
                git("add", "-A", "--", *paths)
                git("-c", "diff.renames=false", "diff", "--cached", "--check", "--diff-filter=AM")
                git("commit", "--quiet", "-m", message)
            except subprocess.CalledProcessError as exc:
                # This publisher entered with an empty index and still holds
                # the shared lock. Leave its working files ready for retry.
                if git("rev-parse", "HEAD") == head:
                    git("reset", "-q", "HEAD", "--", *paths)
                problem = (exc.stderr or exc.output or str(exc)).strip()
                raise RuntimeError(f"Git publication failed: {problem}") from exc
            head = git("rev-parse", "HEAD")
            write(PENDING, head)
            push(head)
        return head


def published_counts(tip):
    names = git(
        "ls-tree", "-r", "--name-only", tip, "--", "catalog_results"
    ).splitlines()
    return {
        "events": sum(n.endswith("_station_arrays.pdf") for n in names),
        "figures": sum(n.endswith(".pdf") for n in names),
        "movies": sum(n.endswith(".mp4") for n in names),
        "tip": tip,
    }


def release():
    """Use one year per push. Each event has a fixed allowlist from its manifest."""
    root = REPO / "catalog_results"
    with (REPO / "catalog/events.csv").open() as f:
        catalog = {r["event_name"] for r in csv.DictReader(f)}
    for year in sorted(p for p in root.iterdir() if p.is_dir()):
        if year.name == "sort" and not year.is_symlink():
            continue
        if not re.fullmatch(r"[0-9]{4}", year.name):
            raise ValueError("Unexpected catalog directory")
        folder = "catalog_results/" + year.name
        paths = [folder, "pdfs/" + folder]
        if not git("status", "--porcelain", "--", *paths):
            continue
        print_root = REPO / "pdfs" / folder
        allowed_print = set()
        for event in year.iterdir():
            if (
                event.name not in catalog
                or not event.name.startswith(year.name + "_")
                or event.is_symlink()
            ):
                raise ValueError("Unexpected event in catalog output")
            with (event / "media.tsv").open() as f:
                files = list(csv.DictReader(f, delimiter="\t"))
            media = {r["filename"] for r in files}
            allowed = media | {"README.md", "stations.tsv", "networks.tsv", "media.tsv"}
            allowed.update(
                n[:-4] + ".png" for n in media if n.endswith("_station_arrays.pdf")
            )
            if any(not re.fullmatch(r"[A-Za-z0-9_]+(?:_az[0-9]{1,3}\.[0-9]+)?\.(?:mp4|pdf)", n) for n in media):
                raise ValueError("Unexpected figure name")
            entries = list(event.iterdir())
            if {p.name for p in entries} != allowed or any(
                p.is_symlink() or not p.is_file() for p in entries
            ):
                raise ValueError(f"Unexpected or missing files for {event.name}")
            allowed_print.add(print_root / event.name / "README.pdf")
        if {p for p in print_root.rglob("*") if p.is_file()} != allowed_print:
            raise ValueError("Incomplete print pages")
        tip = git_release(
            paths, f"Publish catalog backprojection figures and movies for {year.name}"
        )
        # This count describes GitHub after a verified push, even during an
        # interrupted multi-year release.
        counts = published_counts(tip)
        store(RECORD, counts)
        print(year.name, counts, flush=True)
    tip = git_release(
        [
            "catalog_results/README.md",
            "catalog_results/sort",
            "catalog_results/.gitattributes",
            "pdfs/catalog_results/README.pdf",
        ],
        "Update the complete earthquake media index",
    )
    return published_counts(tip)


def sync(jobs, force, if_idle=False):
    # The stamp is captured before building. Results arriving during a release
    # remain pending for the next pass, including receipts produced near a tick.
    with (STATE / "catalog-media-release.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | (fcntl.LOCK_NB if if_idle else 0))
        except BlockingIOError:
            return
        stamp = progress_stamp()
        prior = json.loads(RECORD.read_text()) if RECORD.exists() else {}
        if not force and prior.get("progress_stamp") == stamp:
            return
        science = STATE / "science-env/bin/python"
        guard = [sys.executable, str(REPO / "resource_monitoring/resources.py"), "--wait"]
        build = [
            *guard,
            "--cpus",
            str(jobs),
            "--ram-gb",
            str(max(3, jobs)),
            "--",
            str(science),
            str(REPO / "codes/publish_catalog_media.py"),
            "--jobs",
            str(jobs),
        ]
        env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
        # atd runs independently of an SSH login and supplies a small environment.
        # Guarded jobs use the owner's local systemd user bus when present.
        runtime = Path("/run/user") / str(os.getuid())
        if (runtime / "bus").is_socket():
            env.setdefault("XDG_RUNTIME_DIR", str(runtime))
            env.setdefault(
                "DBUS_SESSION_BUS_ADDRESS", "unix:path=" + str(runtime / "bus")
            )
        subprocess.run(build, cwd=REPO, env=env, check=True)
        command = [
            *guard,
            "--cpus",
            "1",
            "--ram-gb",
            "3",
            "--",
            sys.executable,
            str(Path(__file__).resolve()),
            "release",
        ]
        subprocess.run(command, cwd=REPO, env=env, check=True)
        result = json.loads(RECORD.read_text())
        result["progress_stamp"] = stamp
        store(RECORD, result)


if __name__ == "__main__":
    nice_catalog_work()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["sync", "release", "enable"])
    p.add_argument("--jobs", type=int, default=1, help="parallel page workers, one during catalog execution")
    p.add_argument(
        "--force", action="store_true", help="Also check for a figure-only redraw"
    )
    p.add_argument(
        "--if-idle", action="store_true", help="Leave an active publication to finish"
    )
    args = p.parse_args()
    if args.action == "enable":
        write(
            STATE / "catalog-media-publish",
            "Enabled on ten-minute operating report ticks.\n",
        )
    elif args.action == "release":
        store(RECORD, release())
    else:
        sync(args.jobs, args.force, args.if_idle)
