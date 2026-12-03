"""Run paired BP and MUSIC on the frozen catalog. All fast outcomes precede full imaging.

Start with the project science Python: python resource_monitoring/paired_catalog.py run.
Restarting resumes completed arrays. Each event has a low-priority resource reservation.
Only finished event directories enter the public archive.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "codes"))
from resource_monitoring.common import PROJECT, STATE, caps, lock, nice_catalog_work, store, write

RUN = STATE / "paired-catalog"
PUBLIC = REPO / "paired_results"
DATA = PROJECT / "data/backprojection"
PAST = PROJECT / "results/backprojection"
PYTHON = str(Path(sys.executable).absolute())
ENV = dict(os.environ, NUMBA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
           OMP_NUM_THREADS="1", RUPTURE_DOWNLOAD_RUN="paired-catalog")
NO_ARRAY = ("STOP: too few stations found.", "No array has sufficient archived waveforms",
            "No array passed first-P selection")


def events():
    with (REPO / "catalog/events.csv").open() as stream:
        return {r["event_name"]: r for r in csv.DictReader(stream)}


def destination(name, preset):
    return PUBLIC / name[:4] / name / preset


def inventory(row):
    """Restore the accepted arrays. Reopen a saturated search and retry missing observations."""
    name = row["event_name"]
    old = PAST / name
    matched = RUN / "align" / name
    archive = old / "render-state.json"
    regional = [p for p in old.glob("stations_*.txt") if "GLOBAL" not in p.name]
    refresh = not archive.is_file() or len(regional) >= 8
    if refresh and not (matched / "alignment.json").is_file():
        cmd = [PYTHON, str(REPO / "codes/run_BP.py"), "-align-only", "-narrays", "72",
               "-ncpu", "1", "-id", name, "-time", row["utc"], "-lat", row["lat"],
               "-lon", row["lon"], "-mag", row["mag"], "-depth", row["depth_km"],
               "-cachedir", str(DATA), "-outdir", str(matched.parent)]
        if archive.is_file():
            cmd += ["-prepared"]
        # Distinct online events share the FDSN queue, control minute and data-center embargoes.
        logfile = RUN / "logs" / (name + "-selection.log")
        with logfile.open("w") as log:
            result = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=ENV)
        if result.returncode:
            detail = logfile.read_text(errors="replace")
            reason = next((s for s in NO_ARRAY if s in detail), None)
            if not reason:
                raise RuntimeError(f"Station selection failed. See {logfile}")
            if not archive.is_file():
                return {}, reason.rstrip(".")
    choices = {}
    paths = [archive, matched / "alignment.json"]
    alaska = STATE / "tohoku-alaska/standard" / name / "render-state.json"
    if alaska.is_file():
        paths.append(alaska)
    for path in paths:
        if path.is_file():
            state = json.loads(path.read_text())
            for a in state["arrays"]:
                if not a.get("dropped") and a["kind"] != "combined":
                    choices[a["name"]] = (path.parent, a, state["ev"])
    return choices, "No array passed first-P selection"


def settings(path):
    with path.open() as stream:
        return {r["quantity"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}


def verify_array(folder, prefix, preset):
    receipt = folder / (prefix + "_settings.tsv")
    if not receipt.is_file():
        return False
    info = settings(receipt)
    if float(info["spacing_km"]) != (4 if preset == "fast" else 2):
        return False
    if preset == "fast" and info["sebp_input"] != "none":
        raise ValueError("Aftershock correction in a fast result")
    for suffix in ("stations_and_P.pdf", "source_maps.pdf", "BP_fig2_summary.pdf",
                   "MUSIC_fig2_summary.pdf", "BP_fig4_resolution.pdf", "MUSIC_fig4_resolution.pdf",
                   "BP.mp4", "MUSIC.mp4", "comparison.mp4", "stations.tsv", "lobes.tsv", "peaks.tsv"):
        path = folder / (prefix + "_" + suffix)
        if not path.is_file() or path.stat().st_size == 0:
            return False
    return True


def render_event(row, preset):
    from comparison_figures import event_figures
    from compare_imaging import METHODS
    import bp_plots

    name = row["event_name"]
    dest = destination(name, preset)
    scratch = RUN / "work" / preset / name
    scratch.mkdir(parents=True, exist_ok=True)
    if (dest / "README.md").is_file():
        return
    if preset == "full" and not all((destination(n, "fast") / "README.md").is_file() for n in events()):
        raise ValueError("Complete the fast catalog before full catalog imaging")
    if preset == "full" and (destination(name, "fast") / "outcome.tsv").is_file():
        fast = settings(destination(name, "fast") / "outcome.tsv")
    else:
        fast = {}
    if fast.get("arrays") == "0":
        choices, reason = {}, fast["assessment"]
    else:
        choices, reason = inventory(row)
    labels = []
    for array, (source, a, ev) in choices.items():
        folder = scratch / array
        prefix = name + "_" + array
        if not verify_array(folder, prefix, preset):
            cmd = [PYTHON, str(REPO / "codes/compare_imaging.py"), name, array,
                   "--event-dir", str(source), "--data-dir", str(DATA / name),
                   "--out", str(folder), "--trace-policy", "bp",
                   "--spacing-km", "4" if preset == "fast" else "2",
                   "--ref-step", "2" if preset == "fast" else "1",
                   "--step", "10" if preset == "fast" else "5"]
            if preset == "full":
                cmd += ["--auto-sebp-dir", str(PROJECT / "data/calibrations")]
            cache = STATE / "matched-methods/observations"
            if (cache / name / array / "band.npy").is_file() and source == PAST / name:
                cmd += ["--input-cache", str(cache)]
            subprocess.run(cmd, env=ENV, check=True)
            if not verify_array(folder, prefix, preset):
                raise RuntimeError(f"Incomplete figures for {name} {array}")
        info = settings(folder / (prefix + "_settings.tsv"))
        label = a.get("region") or bp_plots.array_name(array)
        if name.startswith("2011_03_11_") and array == "AK_az000":
            label = "Greenland and Arctic Canada"
        note = info.get("calibration_assessment", "Ordinary 1-D P times")
        base = f"{array}/{prefix}"
        labels.append(f"| {label} | {a['n_used']} | {a['fmin']:g}–{a['fmax']:g} | {note} | "
                      f"[P records]({base}_stations_and_P.pdf) · [roster]({base}_stations.tsv) | "
                      f"[BP]({base}_BP_fig2_summary.pdf) · [MUSIC]({base}_MUSIC_fig2_summary.pdf) | "
                      f"[BP]({base}_BP_fig4_resolution.pdf) · [MUSIC]({base}_MUSIC_fig4_resolution.pdf) | "
                      f"[BP]({base}_BP.mp4) · [MUSIC]({base}_MUSIC.mp4) · [paired]({base}_comparison.mp4) |")
    title = next(iter(choices.values()))[2]["place"] if choices else row["title"].split(" - ")[-1]
    lines = [f"# {title} · M{float(row['mag']):.1f} · {preset}", "",
             f"{row['utc'][:10]}. Signed second-root BP (N = 2) and MUSIC use identical aligned P seismograms.",
             "", "[Methods and citations](../../../../guides/README.md) · "
             f"[Original BP station selection and network credits](../../../../catalog_results/{name[:4]}/{name}/README.md)", ""]
    if choices:
        ev = next(iter(choices.values()))[2].copy()
        ev["id"] = name
        event_figures(scratch, ev, [(a, scratch / a) for a in choices], METHODS)
        lines += [f"![Station arrays for {title}]({name}_station_arrays.png)", "",
                  f"Rupture migration by array · [BP]({name}_BP_fig5_arrays.pdf) · [MUSIC]({name}_MUSIC_fig5_arrays.pdf)", "",
                  "| Array | Stations | Hz | Travel times | Data | Summary | Point source and snapshots | Movies |",
                  "|---|---:|---|---|---|---|---|---|", *labels]
    else:
        lines += [reason + "."]
        # The historical archive has no scientific event page for some empty acquisitions.
        if not (REPO / "catalog_results" / name[:4] / name / "README.md").is_file():
            lines[4] = "[Methods and citations](../../../../guides/README.md)"
    (scratch / "outcome.tsv").write_text("quantity\tvalue\n" + f"preset\t{preset}\narrays\t{len(choices)}\nassessment\t"
                                        + ("Imaged" if choices else reason) + "\n")
    (scratch / "README.md").write_text("\n".join(lines) + "\n")
    dest.parent.mkdir(parents=True, exist_ok=True)
    scratch.rename(dest)


def guard(row, preset):
    """One reserved core per earthquake leaves other independent events free to run."""
    name = row["event_name"]
    ram = 24 if float(row["mag"]) >= 8.5 else 10 if float(row["mag"]) >= 7.7 else 5
    log = RUN / "logs" / f"{name}-{preset}.log"
    with log.open("a") as stream:
        return subprocess.run([PYTHON, str(REPO / "resource_monitoring/resources.py"),
                               "--cpus", "1", "--ram-gb", str(ram), "--", PYTHON,
                               str(Path(__file__).resolve()), "event", preset, name],
                              cwd=REPO, env=ENV, stdout=stream, stderr=subprocess.STDOUT).returncode


def index(catalog):
    lines = ["# Paired BP and MUSIC catalog", "",
             "Each event page compares coherent P radiation on the same stations and source grid. "
             "Fast runs use ordinary iasp91 P travel times. The full pass follows the fast catalog and "
             "uses checked aftershock corrections where available. Each array links both movies, the "
             "synchronized comparison, P records, point-source response and rupture history.", "",
             "[Run the methods](../guides/README.md) · [Aftershock calibration](../validation/sebp/README.md)", "",
             "| Earthquake | Fast | Full |", "|---|---|---|"]
    pending = []
    counts = {}
    for preset in ("fast", "full"):
        counts[preset] = sum((destination(n, preset) / "README.md").is_file() for n in catalog)
    lines.insert(4, f"Completed outcomes · Fast {counts['fast']}/{len(catalog)} · Full {counts['full']}/{len(catalog)}\n")
    for name, row in catalog.items():
        links = []
        for p in ("fast", "full"):
            path = destination(name, p)
            page = path / "README.md"
            if page.is_file():
                n = settings(path / "outcome.tsv")["arrays"]
                links.append(f"[{n} arrays]({page.relative_to(PUBLIC)})")
                pending.append(str(path.relative_to(REPO)))
            else:
                links.append("Pending")
        if links != ["Pending", "Pending"]:
            lines.append(f"| {row['utc'][:10]} · {row['title']} | " + " | ".join(links) + " |")
    PUBLIC.mkdir(exist_ok=True)
    write(PUBLIC / "README.md", "\n".join(lines)+"\n", 0o644)
    store(RUN / "progress.json", counts)
    return pending


def publish(catalog):
    from resource_monitoring.publish_catalog import git_release
    paths = index(catalog)
    # Each closed event tree is immutable. Keep pushes small enough for GitHub.
    published = RUN / "published.json"
    known = set(json.loads(published.read_text())) if published.exists() else set()
    pending = [p for p in paths if p not in known]
    for i in range(0, len(pending), 5):
        batch = pending[i:i+5]
        git_release(batch, "Publish paired BP and MUSIC event figures and movies")
        known.update(batch)
        store(published, sorted(known))
    git_release(["paired_results/README.md"], "Update paired catalog index")


def run():
    catalog = events()
    (RUN / "logs").mkdir(parents=True, exist_ok=True)
    limit = max(1, min(50, int(caps().get("CPUS", 50))))
    with lock(RUN / "controller.lock"), ThreadPoolExecutor(max_workers=limit) as pool:
        for preset in ("fast", "full"):
            active = {}
            retry = {}
            last_publish = 0
            while True:
                now = time.monotonic()
                if now - last_publish >= 180:
                    try:
                        publish(catalog)
                    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
                        print("Publication retry:", exc, flush=True)
                    last_publish = now
                waiting = [n for n in catalog if not (destination(n, preset)/"README.md").is_file()]
                if not waiting and not active:
                    break
                live = sum(not (PAST / n / "render-state.json").is_file() for n in active.values())
                for name in waiting:
                    if len(active) >= limit:
                        break
                    if name in active.values() or retry.get(name, 0) > now:
                        continue
                    online = not (PAST / name / "render-state.json").is_file()
                    if online and live >= 2:
                        continue
                    live += online
                    active[pool.submit(guard, catalog[name], preset)] = name
                if not active:
                    time.sleep(12)
                    continue
                done, _ = wait(active, timeout=15, return_when=FIRST_COMPLETED)
                for job in done:
                    name = active.pop(job)
                    code = job.result()
                    if code:
                        retry[name] = time.monotonic() + (30 if code == os.EX_TEMPFAIL else 480)
                        if code != os.EX_TEMPFAIL:
                            print(preset, name, "retry after worker exit", code, flush=True)
            publish(catalog)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("run")
    event = sub.add_parser("event")
    event.add_argument("preset", choices=("fast", "full"))
    event.add_argument("name")
    args = p.parse_args()
    nice_catalog_work()
    if args.action == "run":
        run()
    else:
        render_event(events()[args.name], args.preset)
