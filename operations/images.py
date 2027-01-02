"""BP, MUSIC, CS and "BP smearing removed" for every array of one earthquake, in the order used for the catalog of
401 earthquakes:

  1. codes/run_BP.py -align-only       finds and downloads the P waves at 30-90 degrees, groups the stations into
                                       arrays, and aligns the first P of each array
  2. codes/compare_imaging.py          one program per array, IMAGE_CPUS of them at a time: the images, figures and
                                       movies of the four methods from the same aligned P waves
  3. comparison_figures.event_figures  grades each array from A to D, leaves out grade D, and draws the figures with
                                       all arrays together
"""
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import events
import settings

CODES = settings.REPO / "codes"
TOO_FEW = "Fewer than four stations pass the signed first-P"     # words of codes/compare_imaging.py


def rejected_stations(align, array):
    """Stations of one array whose records arrived but were not used, and why. Stations left out only because a better
    one stands within 10 km are not listed. (From resource_monitoring/paired_catalog.py of the development version.)"""
    path, names, rows = align / f"stations_{array}.txt", None, []
    for line in path.read_text().splitlines() if path.is_file() else []:
        if line.startswith("#"):
            names = line.lstrip("#").split()
            continue
        r = dict(zip(names, line.split(maxsplit=len(names) - 1)))
        reason = r.get("REASON", "").strip()
        if r["USED"] == "0" and not reason.startswith("within"):
            place = "" if r["LOC"] in ("--", "-") else r["LOC"]
            rows.append(dict(array=array, station=".".join((r["NET"], r["STA"], place, r["CHA"])),
                             latitude=r["LAT"], longitude=r["LON"], reason=reason or "not recorded"))
    return rows


def download_summary(e, work):
    """How many stations were wanted, sent records, have no data, and were never answered (a data center failed, or the
    time for downloads ran out). None before the first download."""
    table = work / "data/backprojection" / events.name(e) / "station_outcomes.tsv"
    if not table.is_file():
        return None
    with table.open() as f:
        outcomes = [r["outcome"] for r in csv.DictReader(f, delimiter="\t")]
    received = sum(o in ("received", "in_cache") for o in outcomes)
    no_data = outcomes.count("no_data")
    return dict(wanted=len(outcomes), received=received, no_data=no_data, unanswered=len(outcomes) - received - no_data)


def align_arrays(e, work, environment):
    """Step 1. Returns the folder with alignment.json."""
    name = events.name(e)
    command = [sys.executable, str(CODES / "run_BP.py"), "-align-only", "-narrays", "72", "-ncpu", str(settings.IMAGE_CPUS),
               "-id", name, "-time", e["utc"], "-lat", str(e["lat"]), "-lon", str(e["lon"]), "-mag", str(e["mag"]),
               "-depth", str(e["depth_km"]), "-cachedir", str(work / "data/backprojection"), "-outdir", str(work / "align")]
    if settings.OFFLINE:
        command.append("-prepared")
    subprocess.run(command, env=environment, check=True)
    return work / "align" / name


def calibrate(align, work, environment):
    """Only with CORRECTIONS=auto: measure travel-time corrections on nearby earthquakes. Returns their folder."""
    folder = work / "calibrations"
    command = [sys.executable, str(CODES / "calibrate_aftershocks.py"), str(align), "--out", str(folder), "--data-cache",
               str(settings.DATA_DIR / "restart/fdsn"), "--calibrators", "both", "--maximum-events", "12", "--maximum-stations", "100"]
    subprocess.run(command + (["--offline"] if settings.OFFLINE else []), env=environment, check=True)
    return folder


def one_array(name, array, align, work, out, extra, environment):
    """Step 2 for one array. Returns True if it gave images."""
    command = [sys.executable, str(CODES / "compare_imaging.py"), name, array, "--event-dir", str(align),
               "--data-dir", str(work / "data/backprojection" / name), "--out", str(out / array), "--trace-policy", "bp",
               "--spacing-km", "2", "--ref-step", "1", "--step", "1", "--include-cs", "--deconvolve", *extra]
    log = out / f"{array}.log"
    with log.open("w") as stream:
        code = subprocess.run(command, env=environment, stdout=stream, stderr=subprocess.STDOUT).returncode
    text = log.read_text(errors="replace")
    if code and TOO_FEW in text:
        shutil.rmtree(out / array, ignore_errors=True)
        print(f"{array}: too few stations with a clear first P; left out", flush=True)
        return False
    if code:
        raise RuntimeError(f"{array}: {text.strip().splitlines()[-1] if text.strip() else 'no message'}")
    log.unlink()
    print(f"{array}: figures finished", flush=True)
    return True


def run(e, work, out):
    environment = dict(os.environ, NUMBA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
    name = events.name(e)
    align = align_arrays(e, work, environment)
    state = json.loads((align / "alignment.json").read_text())
    arrays = {a["name"]: a for a in state["arrays"] if not a.get("dropped") and a["kind"] != "combined"}
    if not arrays:
        raise RuntimeError("no array has enough stations with a clear first P")
    print("Arrays: " + ", ".join(arrays), flush=True)
    extra = [] if settings.MOVIES else ["--no-movie"]
    if settings.CORRECTIONS == "auto":
        extra += ["--auto-sebp-dir", str(calibrate(align, work, environment))]
    magnitudes = work / "results/wphase" / name / "magnitudes.tsv"
    if magnitudes.is_file():
        extra += ["--wphase-table", str(magnitudes)]
    with ThreadPoolExecutor(settings.IMAGE_CPUS) as pool:          # each thread waits for the program of one array
        good = list(pool.map(lambda a: one_array(name, a, align, work, out, extra, environment), arrays))
    made = [a for a, ok in zip(arrays, good) if ok]
    if not made:
        raise RuntimeError("fewer than four stations with a clear first P in every array")

    sys.path.insert(0, str(CODES))
    from compare_imaging import METHODS
    from comparison_figures import event_figures

    event = dict(state["ev"], id=name)
    event_figures(out, event, [(a, out / a) for a in made], METHODS + ("CS",), {a: arrays[a] for a in made},
                  [r for a in made for r in rejected_stations(align, a)])
    print("Figures with all arrays finished", flush=True)
    with (out / "array_grades.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["published"] == "no":                             # grade D: too poor to show
                shutil.rmtree(out / r["array"])
                print(f"{r['array']}: grade D, left out", flush=True)
