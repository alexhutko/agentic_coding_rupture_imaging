"""Prepare the print page and check the movie headings of published paired events."""

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, STATE, lock, nice_catalog_work, store
from resource_monitoring.paired_catalog import RUN, events
from resource_monitoring.publish_catalog import git_release


def stream_info(path):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,nb_frames",
        "-of",
        "json",
        str(path),
    ]
    video = json.loads(subprocess.check_output(cmd))["streams"][0]
    return int(video["width"]), int(video["height"]), int(video["nb_frames"])


def clipped(path, width):
    from PIL import Image

    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        str(path),
        "-vf",
        "crop=iw:38:0:0",
        "-frames:v",
        "1",
        "-threads",
        "1",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    image = Image.frombytes("L", (width, 38), subprocess.check_output(cmd))
    return (
        min(
            image.crop((0, 0, 6, 38)).getextrema()[0],
            image.crop((width - 6, 0, width, 38)).getextrema()[0],
        )
        < 130
    )


def movie_heading(path, title, subtitle, temp):
    """Replace a clipped static heading. All source frames, panel labels and times are retained."""
    from matplotlib.font_manager import FontProperties, findfont
    from PIL import Image, ImageDraw, ImageFont

    width, height, frames = stream_info(path)
    if frames < 3:
        raise ValueError(f"Too few movie frames: {path.name}")
    if not clipped(path, width):
        return False
    header = Image.new("RGB", (width, 38), "white")
    draw = ImageDraw.Draw(header)
    fontfile = findfont(FontProperties(family="DejaVu Sans"))
    for line, y in [(title, 10), (subtitle, 28)]:
        font = ImageFont.truetype(fontfile, 15)
        font = ImageFont.truetype(
            fontfile, min(15, int((width - 24) * 15 / max(draw.textlength(line, font=font), 1)))
        )
        draw.text((width / 2, y), line, font=font, fill="black", anchor="mm")
    img = temp / "heading.png"
    output = temp / "heading.mp4"
    header.save(img)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-i",
            str(path),
            "-i",
            str(img),
            "-filter_complex_threads",
            "1",
            "-filter_complex",
            "[0:v][1:v]overlay=0:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-y",
            str(output),
        ],
        check=True,
    )
    if stream_info(output) != (width, height, frames) or clipped(output, width):
        raise ValueError(f"Revised heading failed its frame check: {path.name}")
    os.chmod(output, 0o644)
    with lock(STATE / "lock"):
        os.replace(output, path)
    return True


def batch(folders):
    import bp_params
    import bp_plots

    from resource_monitoring.print_docs import print_docs

    catalog = events()
    changes = []
    for folder in folders:
        folder = Path(folder)
        event = folder.parent.name
        row = catalog[event]
        landing = folder / "README.md"
        label = bp_params.event_place(
            row["utc"], landing.read_text().splitlines()[0].split(" · ")[0].lstrip("# ")
        )
        title = f"M{float(row['mag']):.1f} {label}"
        with tempfile.TemporaryDirectory(dir=RUN) as tmp:
            for array in (
                p for p in folder.iterdir() if p.is_dir() and p.name != "aftershock_checks"
            ):
                with next(array.glob("*_stations.tsv")).open() as stream:
                    count = sum(
                        r["trial"] == "common" for r in csv.DictReader(stream, delimiter="\t")
                    )
                region = bp_plots.array_name(array.name)
                if event.startswith("2011_03_11_") and array.name == "AK_az000":
                    region = "Greenland and Arctic Canada"
                subtitle = f"{region}  ·  N stations = {count}"
                for movie in array.glob("*.mp4"):
                    if movie_heading(movie, title, subtitle, Path(tmp)):
                        changes.append(str(movie))
        pdf = Path("pdfs") / landing.with_suffix(".pdf")
        if not pdf.is_file() or "[Print event page]" not in landing.read_text():
            page = landing.read_text().rstrip()
            if "[Print event page]" not in page:
                landing.write_text(
                    page + f"\n\n[Print event page]({os.path.relpath(pdf, landing.parent)})\n"
                )
            print_docs([str(landing)])
        changes.extend((str(landing), str(pdf)))
    git_release(changes, "Publish catalog event print pages and verified movie headings")


def monitor():
    known_file = RUN / "printed-and-checked.json"
    with lock(RUN / "print-review.lock"):
        while True:
            known = set(json.loads(known_file.read_text())) if known_file.is_file() else set()
            done_file = RUN / "published.json"
            published = set(json.loads(done_file.read_text())) if done_file.is_file() else set()
            pending = sorted(published - known)
            if not pending:
                if len(known) >= 2 * len(events()):
                    return
                time.sleep(45)
                continue
            chosen = pending[:5]
            cmd = [
                sys.executable,
                str(REPO / "resource_monitoring/resources.py"),
                "--wait",
                "--cpus",
                "1",
                "--ram-gb",
                "2",
                "--",
                sys.executable,
                str(Path(__file__).resolve()),
                "batch",
                *chosen,
            ]
            subprocess.run(cmd, check=True, cwd=REPO)
            known.update(chosen)
            store(known_file, sorted(known))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("monitor", "batch"))
    parser.add_argument("directories", nargs="*")
    a = parser.parse_args()
    nice_catalog_work()
    if a.action == "monitor":
        monitor()
    else:
        batch(a.directories)
