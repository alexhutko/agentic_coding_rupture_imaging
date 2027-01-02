"""One step for one earthquake. Started by operations/trigger.py, or by hand:

    env/bin/python operations/run_stage.py us6000uee5 images

Steps: images, wphase_30, wphase_45, multi-cmt, final_images (see operations/trigger.py).
Figures, movies and tables go to results/<id>/images, /wphase and /multi-cmt.
"""
import csv
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import events
import images
import settings

CODES = settings.REPO / "codes"


def prepare(e):
    """The working folder, with the Green's functions shared by all earthquakes, and the place for the titles."""
    work = events.origin_folder(e)
    shared = work / "data/multicmt/greens"
    shared.parent.mkdir(parents=True, exist_ok=True)
    if not shared.is_symlink():
        shared.symlink_to(settings.DATA_DIR / "greens")
    table = settings.DATA_DIR / "places.tsv"
    row = f"{e['utc'][:16]}\t{events.place_name(e)}\n"
    with table.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        text = f.read()
        if not text:
            f.write("UTC_minute\tname\n")
        if row not in text:
            f.write(row)
    return work


def publish(new, place):
    """Put finished results in place. The first images stay, in images_first_origin, when new ones replace them."""
    if place.exists():
        kept = place.with_name(place.name + "_first_origin")
        if place.name == "images" and not kept.exists():
            place.rename(kept)
        else:
            shutil.rmtree(place)
    new.rename(place)


def source(e):
    return ["--time", e["utc"], f"--lat={e['lat']}", f"--lon={e['lon']}", "--depth", str(e["depth_km"]),
            "--mag", str(e["mag"]), "--name", events.name(e)]


def w_phase(e, work, out, minutes):
    """Mw and one moment tensor from the first 30, or 30 and 45, minutes."""
    sys.path.insert(0, str(CODES))
    from wphase_magnitude import run_event

    event = dict(id=e["id"], event_name=events.name(e), utc=e["utc"], lat=e["lat"], lon=e["lon"],
                 depth_km=e["depth_km"], mag=e["mag"], mag_type=e["mag_type"])
    made = run_event(event, work, minutes, settings.OFFLINE)
    with (made / "magnitudes.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if not any(r.get("Mw") for r in rows):                     # no result: let the next attempt ask for the records again
        (work / "data/wphase-gsn" / events.name(e) / "requested_through_s.txt").unlink(missing_ok=True)
        problem = made / "download-result.txt"
        raise RuntimeError(problem.read_text().strip() if problem.is_file() else rows[-1].get("reason") or "no magnitude")
    shutil.copytree(made, out, dirs_exist_ok=True)


def multi_cmt(e, work, out):
    """When and where moment was released, from 90 minutes of long-period waves."""
    subprocess.run([sys.executable, str(CODES / "run_rupture_imaging.py"), "--method", "multi-cmt", "--preset", "full",
                    *source(e), "--work", str(work), "--out", str(out), "--cpus", str(settings.LONG_PERIOD_CPUS),
                    *([] if settings.MOVIES else ["--no-movie"]), *(["--offline"] if settings.OFFLINE else [])], check=True)


def run(e, step):
    work, results = prepare(e), settings.RESULTS_DIR / e["id"]
    place = results / {"images": "images", "final_images": "images", "multi-cmt": "multi-cmt"}.get(step, "wphase")
    out = results / (step + ".unfinished")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    if step == "wphase_30":
        w_phase(e, work, out, (30,))
    elif step == "wphase_45":
        w_phase(e, work, out, (30, 45))
    elif step == "multi-cmt":
        multi_cmt(e, work, out)
    else:
        if step == "final_images" and not list((work / "results/wphase").glob("*/magnitudes.tsv")):
            second = results / "wphase.unfinished"             # the W phase with the new origin, shown in the images
            shutil.rmtree(second, ignore_errors=True)
            w_phase(e, work, second, (30, 45))
            publish(second, results / "wphase")
        images.run(e, work, out)
    publish(out, place)


def main():
    event_id, step = sys.argv[1:3]
    record = events.folder(event_id)
    e = events.read(record / "event.json")
    if e is None:                                              # by hand, for an earthquake not seen by the trigger
        e = events.past(event_id)
        events.write(record / "event.json", e)
    with (record / (step + ".lock")).open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"{step} of {event_id} is already running")
            return 0
        attempts = events.read(record / (step + ".json"), {}).get("attempts", 0) + 1
        state = dict(result="stopped", attempts=attempts, started=time.time(), event=e)
        events.write(record / (step + ".json"), state)         # stays so if the computer goes down during the step
        print(f"\n==== {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC {step}: {e['title']}, attempt {attempts}", flush=True)
        os.environ.setdefault("MPLCONFIGDIR", str(settings.DATA_DIR / "matplotlib"))
        for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[variable] = "1"
        try:
            run(e, step)
            state["result"] = "ok"
            if step in ("images", "final_images"):
                state["stations"] = images.download_summary(e, events.origin_folder(e))
                if state["stations"]:
                    print("Stations: {wanted} wanted, {received} received, {no_data} without data, {unanswered} not answered"
                          .format(**state["stations"]), flush=True)
        except (Exception, SystemExit) as error:  # noqa: BLE001 - the trigger tries again later
            state.update(result="failed", why=f"{type(error).__name__}: {error}"[:300])
            print(f"failed: {state['why']}", flush=True)
        state["ended"] = time.time()
        events.write(record / (step + ".json"), state)
        print(f"{step}: {state['result']} after {(state['ended'] - state['started']) / 60:.1f} min", flush=True)
        import page
        page.write()
    return 0 if state["result"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
