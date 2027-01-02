"""The cron job: look for new large earthquakes, and start each step as soon as its waves are in.

    env/bin/python operations/trigger.py                      (cron runs this every minute, see cron/run_trigger.sh)
    env/bin/python operations/trigger.py --dry-run            only show what it would do
    env/bin/python operations/trigger.py --event us6000uee5   also process this past earthquake

    Step          Starts after the origin time          What it makes
    images        14 min + rupture duration + 5 min     BP, MUSIC, CS and BP smearing removed
    wphase_30     35 min                                first W-phase magnitude
    wphase_45     50 min                                W-phase magnitude
    multi-cmt     95 min, M7.5 and larger               several moment tensors
    final_images  see below                             the images again

final_images runs 3 h after the earthquake if USGS has changed the origin by then, and 30 min after the first
images if many downloads had failed.

Each step runs by itself (operations/run_stage.py), so that a long one does not hold up the next. This
program only starts them and ends after a few seconds. A step that fails is tried again 10, 20, 40, 80 and
160 minutes later. Nothing is written to ComCat.
"""
import argparse
from datetime import datetime, timezone
import fcntl
import shutil
import subprocess
import sys
import time

import events
import settings

STEPS = ("images", "wphase_30", "wphase_45", "multi-cmt", "final_images")


def now_text():
    return f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC"


def rupture_duration_s(mag):
    """Length of the images after the origin time, as in codes/bp_params.py."""
    for least, seconds in ((9.0, 600), (8.5, 250), (8.0, 180), (7.5, 150), (7.0, 100)):
        if mag >= least:
            return seconds
    return 60


def start_minutes(e):
    """{step: minutes after the origin time}. P reaches 90 degrees after 13 min; 1 min more is used for the images."""
    delay = settings.DATA_DELAY_MINUTES
    plan = {"images": 14 + rupture_duration_s(e["mag"]) / 60 + delay, "wphase_30": 30 + delay, "wphase_45": 45 + delay}
    if e["mag"] >= settings.MULTI_CMT_MIN_MAGNITUDE:
        plan["multi-cmt"] = 90 + delay
    plan["final_images"] = plan["images"]                   # when exactly: images_again()
    if abs(e["lat"]) > 80:                                   # the map grid of the images does not reach the poles
        plan.pop("images"), plan.pop("final_images")
    return plan


def busy(event_id, step):
    """True while the step is running: it holds its lock file."""
    path = events.folder(event_id) / (step + ".lock")
    if not path.exists():
        return False
    with path.open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except BlockingIOError:
            return True


def images_again(e, age, record):
    """Make the images again? Yes, if USGS changed the origin (looked at once, after FINAL_IMAGES_HOURS), or if more than
    REPEAT_IF_UNANSWERED of the stations got no answer from their data center the first time."""
    first, final = record["images"], record["final_images"]
    if first.get("result") != "ok":
        return False
    latest = final if final.get("result") == "ok" else first
    if age >= 60 * settings.FINAL_IMAGES_HOURS and events.changed(e, latest["event"]):
        return True
    stations = first.get("stations")
    return (latest is first and stations and time.time() - first["ended"] > 1800
            and stations["unanswered"] > settings.REPEAT_IF_UNANSWERED * stations["wanted"])


def due(e):
    """Steps to start now for this earthquake."""
    age, record = events.minutes_since(e["utc"]), {}
    for step in STEPS:
        record[step] = events.read(events.folder(e["id"]) / (step + ".json"), {})
    out = []
    for step, start in start_minutes(e).items():
        r = record[step]
        again = step == "final_images" and images_again(e, age, record)
        if age < start or busy(e["id"], step) or (r.get("result") == "ok" and not again):
            continue
        if r.get("attempts", 0) >= settings.MAX_ATTEMPTS:
            continue
        if r and time.time() - r.get("ended", r["started"]) < 60 * settings.RETRY_MINUTES * 2 ** (r.get("attempts", 1) - 1):
            continue
        if step == "wphase_30" and age >= 45 + settings.DATA_DELAY_MINUTES:      # the longer record is already there
            continue
        if step == "final_images" and not again:
            continue
        out.append(step)
    return out


def start(e, step):
    """Start one step as its own program. It goes on after this one ends."""
    logs = settings.REPO / "logs"
    logs.mkdir(exist_ok=True)
    command = ["nice", "-n", "10", "timeout", "-k", "60", str(int(3600 * settings.STEP_TIME_LIMIT_HOURS)),
               sys.executable, "-W", "ignore", str(settings.REPO / "operations/run_stage.py"), e["id"], step]
    with (logs / f"{e['id']}_{step}.log").open("a") as log:
        subprocess.Popen(command, cwd=settings.REPO, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                         start_new_session=True)


def delete_old_data():
    """Records of earthquakes not worked on for KEEP_DATA_DAYS. Results and Green's functions stay. A folder is deleted
    only as a whole, so that a step that is running never loses one of its folders."""
    limit = time.time() - 86400 * settings.KEEP_DATA_DAYS
    for folder in (settings.DATA_DIR / "events").glob("*"):
        if not any(f.lstat().st_mtime > limit for f in [folder, *folder.rglob("*")]):
            shutil.rmtree(folder)
    for f in (settings.DATA_DIR / "restart").rglob("*"):
        if f.is_file() and f.stat().st_mtime < limit:
            f.unlink()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dry-run", action="store_true", help="only show what would start")
    p.add_argument("--event", action="append", default=[], help="USGS ID of a past earthquake to process as well")
    a = p.parse_args(argv)
    settings.STATUS_DIR.mkdir(exist_ok=True)
    lock = open(settings.STATUS_DIR / "trigger.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)                           # one at a time; each needs only seconds
    try:
        found = events.recent() + [events.past(i) for i in a.event]
    except Exception as error:  # noqa: BLE001 - USGS did not answer; the next minute tries again
        print(f"{now_text()} could not read the USGS earthquake list: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    if a.dry_run:
        print(f"{now_text()} {len(found)} earthquakes of M{settings.MIN_MAGNITUDE:g} and larger in the last "
              f"{settings.LOOKBACK_HOURS:g} h{' and on request' if a.event else ''}")
    import resources
    for e in map(events.known_as, found):
        for step in due(e):
            images = step in ("images", "final_images")
            cpus = settings.IMAGE_CPUS if images else settings.LONG_PERIOD_CPUS
            memory = settings.IMAGE_MEMORY_GB if images else settings.LONG_PERIOD_MEMORY_GB
            ok, why = resources.room(cpus, memory)
            if a.dry_run:
                print(f"  would start {step}: {e['title']}, {e['utc'][:19]} UTC" + ("" if ok else f" (later: {why})"))
            elif ok:
                print(f"{now_text()} starting {step}: {e['title']}, {e['utc'][:19]} UTC, {e['id']}")
                events.write(events.folder(e["id"]) / "event.json", e)
                start(e, step)
                time.sleep(2)                                  # so that it counts in the next check for room
            else:
                print(f"{now_text()} {step} of {e['id']} waits: {why}")
        if a.dry_run:
            age, plan = events.minutes_since(e["utc"]), start_minutes(e)
            later = [f"{s} in {m - age:.0f} min" for s, m in plan.items() if m > age and s != "final_images"]
            print(f"  {e['title']}: " + ("waiting for " + ", ".join(later) if later else "no step is waiting for waves"))
    if not a.dry_run:
        delete_old_data()
    return 0


if __name__ == "__main__":
    sys.exit(main())
