"""Replace older paired movies using P seismograms and one source map per second.

Build each event beside the public archive. Check its tables and movie lengths
before publishing. Completed event directories survive an interruption.
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from resource_monitoring.common import STATE, nice_catalog_work, store
from resource_monitoring.paired_catalog import events, destination, settings
from resource_monitoring.publish_catalog import git_release

WORK = STATE / "one-second-catalog"


def sample_steps(directory):
    for file in directory.glob("*/*_settings.tsv"):
        yield float(settings(file)["source_step_s"])


def process(task):
    preset, name, magnitude = task
    folder = destination(name, preset)
    marker = WORK / preset / (name + ".json")
    if marker.exists():
        return None
    script = REPO / "resource_monitoring"
    cmd = [
        sys.executable,
        str(script / "resources.py"),
        "--wait",
        "--cpus",
        "1",
        "--ram-gb",
        str(18 if magnitude >= 8.5 else 7 if magnitude >= 7.7 else 3),
        "--",
        sys.executable,
        str(script / "paired_catalog.py"),
        "event",
        preset,
        name,
        "--rebuild",
    ]
    with marker.with_suffix(".log").open("a") as log:
        if subprocess.run(cmd, cwd=REPO, stdout=log, stderr=log).returncode:
            return (preset, name, False)
    for f in folder.glob("*/*_settings.tsv"):
        data = settings(f)
        if float(data["source_step_s"]) != 1:
            raise ValueError(f"Unexpected source sampling in {f}")
        expected = (
            round(float(data["source_end_s"]) - float(data["source_start_s"])) + 3
        )
        for movie in f.parent.glob("*.mp4"):
            actual = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=nb_frames",
                    "-of",
                    "csv=p=0",
                    str(movie),
                ],
                text=True,
            )
            if int(actual.strip()) != expected:
                raise ValueError(f"Wrong number of source times in {movie}")
    store(marker, {"folder": str(folder.relative_to(REPO)), "published": False})
    return (preset, name, True)


def publish():
    pending = [(p, json.loads(p.read_text())) for p in WORK.glob("*/*.json")]
    pending = [(p, r) for p, r in pending if not r["published"]]
    for i in range(0, len(pending), 3):
        subset = pending[i : i + 3]
        pages = [r["folder"] + "/README.md" for _, r in subset]
        subprocess.run(
            [
                sys.executable,
                str(REPO / "resource_monitoring/resources.py"),
                "--wait",
                "--cpus",
                "1",
                "--ram-gb",
                "3",
                "--",
                "python3",
                str(REPO / "resource_monitoring/print_docs.py"),
                *pages,
            ],
            check=True,
        )
        git_release(
            [r["folder"] for _, r in subset]
            + ["pdfs/" + s[:-2] + "pdf" for s in pages],
            "Publish one-second BP and MUSIC movies and revised station counts",
        )
        for p, r in subset:
            store(p, {**r, "published": True})


def main():
    nice_catalog_work()
    catalog = events()
    for preset in ("fast", "full"):
        (WORK / preset).mkdir(parents=True, exist_ok=True)
    while True:
        jobs = []
        for n, r in catalog.items():
            for preset in ("fast", "full"):
                if (WORK / preset / (n + ".json")).is_file():
                    continue
                folder = destination(n, preset)
                if (folder / "README.md").is_file() and any(
                    v != 1 for v in sample_steps(folder)
                ):
                    jobs.append((preset, n, float(r["mag"])))
        publish()
        if not jobs:
            break
        ok = 0
        with ThreadPoolExecutor(max_workers=30) as pool:
            futures = [pool.submit(process, v) for v in jobs]
            for f in as_completed(futures):
                result = f.result()
                if result and result[2]:
                    ok += 1
                    if ok % 5 == 0:
                        publish()
        publish()
        if not ok:
            raise RuntimeError("Remaining events need review; see the individual logs")


if __name__ == "__main__":
    main()
