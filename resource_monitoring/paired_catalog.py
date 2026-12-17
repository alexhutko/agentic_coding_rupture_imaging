"""Run BP, MUSIC and optionally CS across the frozen catalog. The production catalog uses the full preset.

Use run for the historical two-method catalog or run-with-cs for all three P methods.
Restarting resumes completed arrays. Each event has a low-priority resource reservation.
Only finished event directories enter the public archive.
"""

import argparse
import csv
import fcntl
import io
import json
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import contextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "codes"))
from resource_monitoring.common import (
    PROJECT,
    STATE,
    caps,
    lock,
    nice_catalog_work,
    store,
    write,
)

# The historical paired catalog remains independently reproducible. The three-method
# catalog has separate measurements, station lists, receipts and restart state.
INCLUDE_CS = os.environ.get("RUPTURE_CATALOG_INCLUDE_CS") == "1"
RUN = STATE / ("full-comparison-catalog" if INCLUDE_CS else "paired-catalog")
EDITION = "full-2026-12-11"
PUBLIC = REPO / ("catalog_comparisons" if INCLUDE_CS else "paired_results")
DATA = PROJECT / "data/backprojection"
PAST = PROJECT / "results/backprojection"
PYTHON = str(Path(sys.executable).absolute())
ENV = dict(
    os.environ,
    NUMBA_NUM_THREADS="1",
    OPENBLAS_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    RUPTURE_DOWNLOAD_RUN=RUN.name,
)
AFTERSHOCK_SEQUENCES = 3
NO_ARRAY = (
    "STOP: too few stations found.",
    "No array has sufficient archived waveforms",
    "No array passed first-P selection",
)


def events():
    with (REPO / "catalog/events.csv").open() as stream:
        return {r["event_name"]: r for r in csv.DictReader(stream)}


def destination(name, preset):
    return PUBLIC / name[:4] / name / preset


@contextmanager
def aftershock_acquisition():
    """Start a new aftershock sequence only when it can use the shared FDSN queue.

    Yield the CPU reservation for an event that must wait. Other earthquakes
    whose seismograms are ready can then be imaged while these records arrive.
    """
    for number in range(AFTERSHOCK_SEQUENCES):
        handle = (RUN / f"aftershock-acquisition-{number}.lock").open("a")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            continue
        try:
            yield
        finally:
            handle.close()
        return
    raise SystemExit(os.EX_TEMPFAIL)


def inventory(row):
    """Restore the accepted arrays. Reopen a saturated search and retry missing observations."""
    name = row["event_name"]
    old = PAST / name
    matched = RUN / "align" / name
    archive = old / "render-state.json"
    regional = [p for p in old.glob("stations_*.txt") if "GLOBAL" not in p.name]
    if INCLUDE_CS and not any((DATA / name / "waveforms").glob("*.mseed")):
        return {}, "The event cache contains no waveforms for the direct-P station search"
    refresh = INCLUDE_CS or not archive.is_file() or len(regional) >= 8
    if refresh and not (matched / "alignment.json").is_file():
        cmd = [
            PYTHON,
            str(REPO / "codes/run_BP.py"),
            "-align-only",
            "-narrays",
            "72",
            "-ncpu",
            "1",
            "-id",
            name,
            "-time",
            row["utc"],
            "-lat",
            row["lat"],
            "-lon",
            row["lon"],
            "-mag",
            row["mag"],
            "-depth",
            row["depth_km"],
            "-cachedir",
            str(DATA),
            "-outdir",
            str(matched.parent),
        ]
        if archive.is_file() or INCLUDE_CS:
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
    # Production always reruns the P alignment on the archived waveforms.
    # A station group rejected in this pass must not re-enter from an old catalog.
    paths = [matched / "alignment.json"] if INCLUDE_CS else [archive, matched / "alignment.json"]
    for path in paths:
        if path.is_file():
            state = json.loads(path.read_text())
            for a in state["arrays"]:
                if not a.get("dropped") and a["kind"] != "combined":
                    choices[a["name"]] = (path.parent, a, state["ev"])
    return choices, "No array passed first-P selection"


def rejected_stations(source, array):
    """Stations of one array whose records were processed and rejected. Those left out only because a
    better station stands within 10 km are not listed."""
    path, names, rows = Path(source) / f"stations_{array}.txt", None, []
    if not path.is_file():
        return rows
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            names = line.lstrip("#").split()
            continue
        r = dict(zip(names, line.split(maxsplit=len(names) - 1), strict=False))
        reason = r.get("REASON", "").strip()
        if r["USED"] == "0" and not reason.startswith("within"):
            place = "" if r["LOC"] in ("--", "-") else r["LOC"]
            rows.append(dict(array=array, station=".".join((r["NET"], r["STA"], place, r["CHA"])),
                             latitude=r["LAT"], longitude=r["LON"], reason=reason or "not recorded"))
    return rows


def settings(path):
    with path.open() as stream:
        return {r["quantity"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}


def matched_network_credits(folder, name, arrays, registry):
    """Credit networks on the stations used by the matched methods, counted once across arrays."""
    from network_credits import DATASET_FIELDS, network_datasets

    networks = defaultdict(set)
    for array in arrays:
        roster = folder / array / f"{name}_{array}_stations.tsv"
        with roster.open() as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["trial"] == "common":
                    network, station, _, _ = row["station"].split(".")
                    networks[network].add(station)
    links = ["[Methods and citations](../../../../guides/README.md)"]
    if networks:
        table = io.StringIO()
        writer = csv.writer(table, delimiter="\t", lineterminator="\n")
        writer.writerow(DATASET_FIELDS)
        writer.writerows(network_datasets(networks, name[:10].replace("_", "-"), registry))
        write(folder / "networks.tsv", table.getvalue(), 0o644)
        links.append("[Recording networks and dataset DOIs](networks.tsv)")
    native = f"catalog_results/{name[:4]}/{name}/README.md"
    if (REPO / native).is_file():
        links.append(f"[Event-wide BP station selection](../../../../{native})")
    return " · ".join(links)


def verify_array(folder, prefix, preset):
    receipt = folder / (prefix + "_settings.tsv")
    if not receipt.is_file():
        return False
    info = settings(receipt)
    if info.get("bp_stacking_root") != "3":
        return False
    if float(info.get("minimum_station_spacing_km", -1)) != 10 or float(info.get("source_step_s", 0)) != 1:
        return False
    if float(info["spacing_km"]) != (4 if preset == "fast" else 2):
        return False
    if preset == "fast" and info["sebp_input"] != "none":
        raise ValueError("Aftershock correction in a fast result")
    expected = (
        "stations_and_P.pdf",
        "source_maps.pdf",
        "BP_fig2_summary.pdf",
        "MUSIC_fig2_summary.pdf",
        "BP_fig4_resolution.pdf",
        "MUSIC_fig4_resolution.pdf",
        "BP.mp4",
        "MUSIC.mp4",
        "comparison.mp4",
        "stations.tsv",
        "lobes.tsv",
        "peaks.tsv",
    )
    if INCLUDE_CS:
        if info.get("methods") != "third_root_BP, MUSIC, CS":
            return False
        expected += ("CS_fig2_summary.pdf", "CS_fig4_resolution.pdf", "CS.mp4", "CS_solver.tsv")
    if info.get("comparison_movie_layouts")=="four":
        expected+=("comparison_velocity.mp4","comparison_zoom.mp4","comparison_zoom_velocity.mp4")
    for suffix in expected:
        path = folder / (prefix + "_" + suffix)
        if not path.is_file() or path.stat().st_size == 0:
            return False
        if suffix.endswith(".mp4"):
            # A preempted encoder can leave a nonempty file. Read the movie
            # index before reusing it. The first and last images are integrated.
            frames = 3 + round((float(info["source_end_s"]) - float(info["source_start_s"])) / float(info["source_step_s"]))
            result = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                     "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(path)],
                                    capture_output=True, text=True)
            if result.returncode or result.stdout.strip() != str(frames):
                return False
    return True


def publish_calibration_checks(event_calibration, checks, arrays):
    """Publish the earthquakes and first-P measurements considered for these arrays."""
    origins = event_calibration / "origins_used_offline.tsv"
    documents = {
        Path("assessment.tsv"): event_calibration / "assessment.tsv",
        Path("candidate_origins.tsv"): origins if origins.exists() else event_calibration / "candidate_origins.tsv",
        Path("origin_search_coverage.tsv"): event_calibration / "origin_search_coverage.tsv",
    }
    for array in arrays:
        for path in (event_calibration / array).glob("*.tsv"):
            documents[path.relative_to(event_calibration)] = path
    keep = set()
    for relative, source in documents.items():
        if source.is_file():
            keep.add(relative)
            output = checks / relative
            data = source.read_bytes()
            if not output.is_file() or output.read_bytes() != data:
                write(output, data, 0o644)
    for old in checks.rglob("*.tsv"):
        if old.relative_to(checks) not in keep:
            old.unlink()


def render_event(row, preset, rebuild=False):
    import bp_plots
    from compare_imaging import METHODS
    from comparison_figures import event_figures

    name = row["event_name"]
    dest = destination(name, preset)
    scratch = RUN / ("one-second" if rebuild else "work") / preset / name
    scratch.mkdir(parents=True, exist_ok=True)
    if complete(name, preset) and not rebuild:
        return
    choices, reason = inventory(row)
    calibration_dir = PROJECT / "data/calibrations"
    if choices and preset == "full":
        from calibrate_aftershocks import ORIGIN_SELECTION, run as calibrate

        calibration_sources = list(dict.fromkeys(data[0] for data in choices.values()))
        receipt = RUN / "calibration-complete" / (name + ".json")
        previous = json.loads(receipt.read_text()) if receipt.is_file() else {}
        if (previous.get("origin_selection") != ORIGIN_SELECTION
                or previous.get("arrays") != sorted(choices)):
            # Reuse only calibration records and fitted coefficients already on disk.
            # Each array independently checks band, channel coverage and withheld errors.
            outcome = calibrate(calibration_sources, calibration_dir, PROJECT / "data/restart/fdsn", offline=True)
            receipt.parent.mkdir(exist_ok=True)
            store(receipt, {"event": name, "arrays": sorted(choices), "origin_selection": ORIGIN_SELECTION, "assessment": outcome})
        event_calibration = calibration_dir / name
        # Publish the origin IDs, differential P picks, fitted tables and withheld tests.
        # MiniSEED, StationXML and request receipts stay in the local input cache.
        publish_calibration_checks(event_calibration, scratch / "aftershock_checks", choices)
    labels = {}
    usable_arrays = []
    calibrated_arrays = []
    for array, (source, a, ev) in choices.items():
        folder = scratch / array
        prefix = name + "_" + array
        if not verify_array(folder, prefix, preset):
            cmd = [
                PYTHON,
                str(REPO / "codes/compare_imaging.py"),
                name,
                array,
                "--event-dir",
                str(source),
                "--data-dir",
                str(DATA / name),
                "--out",
                str(folder),
                "--trace-policy",
                "bp",
                "--spacing-km",
                "4" if preset == "fast" else "2",
                "--ref-step",
                "1",
                "--step",
                "1",
            ]
            if INCLUDE_CS:
                cmd.append("--include-cs")
            if preset == "full":
                cmd += ["--auto-sebp-dir", str(calibration_dir), "--deconvolve"]
            cache = STATE / "matched-methods/observations"
            if (cache / name / array / "band.npy").is_file() and source == PAST / name:
                cmd += ["--input-cache", str(cache)]
            run = subprocess.run(cmd, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            print(run.stdout, flush=True)
            if run.returncode and "Fewer than four stations pass the signed first-P" in run.stdout:
                shutil.rmtree(folder, ignore_errors=True)
                continue
            run.check_returncode()
            if not verify_array(folder, prefix, preset):
                raise RuntimeError(f"Incomplete figures for {name} {array}")
        usable_arrays.append(array)
        info = settings(folder / (prefix + "_settings.tsv"))
        label = a.get("region") or bp_plots.array_name(array)
        if name.startswith("2011_03_11_") and array == "AK_az000":
            label = "Greenland and Arctic Canada"
        note = "Ordinary iasp91"
        if preset == "full":
            if info["sebp_input"] != "none":
                note = "Aftershock-calibrated"
                calibrated_arrays.append(array)
            note += ". " + info["calibration_assessment"]
        base = f"{array}/{prefix}"
        summary_cs = f" · [CS]({base}_CS_fig2_summary.pdf)" if INCLUDE_CS else ""
        resolution_cs = f" · [CS]({base}_CS_fig4_resolution.pdf)" if INCLUDE_CS else ""
        movie_cs = f" · [CS]({base}_CS.mp4)" if INCLUDE_CS else ""
        variants = " · ".join(f"[{caption}]({base}_comparison_{code}.mp4)" for code,caption in
                              (("velocity","maps & velocity"),("zoom","zoom"),("zoom_velocity","zoom & velocity"))
                              if (scratch/(base+"_comparison_"+code+".mp4")).is_file())
        if variants:variants=" · "+variants
        labels[array] = (
            f"| {label} (N={info['accepted_stations']}) | GRADES | {info['accepted_stations']} | {a['fmin']:g}–{a['fmax']:g} | {note} | "
            f"[P records]({base}_stations_and_P.pdf) · [roster]({base}_stations.tsv) | "
            f"[BP]({base}_BP_fig2_summary.pdf) · [MUSIC]({base}_MUSIC_fig2_summary.pdf){summary_cs} | "
            f"[BP]({base}_BP_fig4_resolution.pdf) · [MUSIC]({base}_MUSIC_fig4_resolution.pdf){resolution_cs} | "
            f"[BP]({base}_BP.mp4) · [MUSIC]({base}_MUSIC.mp4){movie_cs} · [full maps]({base}_comparison.mp4){variants} |"
        )
    if choices and not usable_arrays:
        reason = "Fewer than four stations in any array passed the signed first-P correlation."
    choices = {key: choices[key] for key in usable_arrays}
    import bp_params

    title = bp_params.event_place(
        row["utc"],
        next(iter(choices.values()))[2]["place"] if choices else row["title"].split(" - ")[-1],
    )
    names = "BP (N = 3), MUSIC and compressive sensing" if INCLUDE_CS else "Third-root BP and MUSIC"
    from network_credits import registry_index

    lines = [
        f"# {row['utc'][:10]} · M{float(row['mag']):.1f} {title}",
        "",
        f"{row['utc'][:10]}. {names} use identical aligned P seismograms.",
        "",
        matched_network_credits(scratch, name, choices, registry_index()),
        "",
    ]
    if choices:
        ev = next(iter(choices.values()))[2].copy()
        ev["id"] = name
        event_figures(scratch, ev, [(a, scratch / a) for a in choices], METHODS + (("CS",) if INCLUDE_CS else ()),
                      {array: record for array, (_, record, _) in choices.items()},
                      [r for array, (source, _, _) in choices.items() for r in rejected_stations(source, array)])
        graded = []
        if INCLUDE_CS:
            with (scratch / "array_grades.tsv").open() as stream:
                graded = list(csv.DictReader(stream, delimiter="\t"))
            for r in graded:
                if r["published"] == "no":  # grade D: kept on this computer, not published
                    aside = RUN / "left-out" / name / r["array"]
                    shutil.rmtree(aside, ignore_errors=True)
                    aside.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(scratch / r["array"], aside)
                    choices.pop(r["array"])
            order = [r["array"] for r in graded if r["published"] == "yes"]
            rows = [labels[r["array"]].replace("GRADES", f"{r['BP']} / {r['MUSIC']} / {r['CS']}")
                    for r in graded if r["published"] == "yes"]
        else:
            order, rows = list(choices), [line.replace(" GRADES |", " – |") for line in labels.values()]
        out_of_use = [r for r in graded if r["published"] == "no"]
        if graded and all(r["BP"] == "D" for r in graded):
            lines += ["**No array has a good BP image of this earthquake.** The best one is shown. "
                      "All its images have grade D.", ""]
        lines += [
            f"![Time-integrated rupture images and isolated peaks for {title}]({name}_time_integrated.png)",
            "",
            f"![Distance from the epicenter through time for each array and method]({name}_rupture_velocity.png)",
            "",
            f"![Station arrays for {title}]({name}_station_arrays.png)",
            "",
            *(["Gray: stations with records that were processed and rejected. [List with the reasons](rejected_stations.tsv)", ""]
              if (scratch / "rejected_stations.tsv").is_file() else []),
            *([f"![BP smearing removed, beside BP]({name}_deconvolved.png)", "",
               f"In development: [BP smearing removed](../../../../guides/deconvolution.md) · [Compared with BP, MUSIC and CS](../../../../validation/bp-smearing-removed/README.md) · [PDF]({name}_deconvolved.pdf)", ""]
              if (scratch / f"{name}_deconvolved.png").is_file() else []),
            f"Rupture migration by array · [BP]({name}_BP_fig5_arrays.pdf) · [MUSIC]({name}_MUSIC_fig5_arrays.pdf)" + (f" · [CS]({name}_CS_fig5_arrays.pdf)" if INCLUDE_CS else ""),
            "",
            "| Array | Grades: BP / MUSIC / CS | Stations | Hz | Travel times | Data | Summary | Array response and snapshots | Movies |",
            "|---|---|---:|---|---|---|---|---|---|",
            *rows,
        ]
        if out_of_use:
            lines += ["", f"**Left out, grade D ({len(out_of_use)}):** " + "; ".join(
                f"{bp_plots.array_name(r['array'])} ({r['BP_reasons']})" for r in out_of_use)
                + ". [All grades](array_grades.tsv) · [How an image gets its grade](../../../../guides/grades.md)"]
        elif graded:
            lines += ["", "[All grades](array_grades.tsv) · [How an image gets its grade](../../../../guides/grades.md)"]
        if preset == "full":
            lines += [
                "",
                "[Aftershock calibration assessment for each array](aftershock_checks/assessment.tsv)",
            ]
            for array in order:
                figure = Path(array) / f"{name}_{array}_mainshock_and_calibration.png"
                if (scratch / figure).is_file():
                    lines.extend(["", f"![Mainshock and independent calibration earthquakes · {array}]({figure})"])
            if (scratch / "aftershock_checks/origin_search_coverage.tsv").is_file():
                lines.append("[Earlier earthquakes and aftershocks available on disk](aftershock_checks/origin_search_coverage.tsv)")
    else:
        lines += [reason.rstrip(".") + "."]
    # Long-period records are independent of the common vertical P seismograms.
    from catalog_multi_cmt import event_line

    if line := event_line(name):
        lines += ["", line]
    for settings_file in (REPO / "validation/multi-cmt/events").glob("*/settings.tsv"):
        with settings_file.open() as stream:
            inversion = {r["field"]:r["value"] for r in csv.DictReader(stream, delimiter="\t")}
        page = REPO / "paper/comparisons" / settings_file.parent.name / "README.md"
        if inversion.get("catalog_id") == row["id"] and page.exists():
            lines += ["", f"[BP, MUSIC, CS and multi-CMT together](../../../../paper/comparisons/{page.parent.name}/README.md)"]
            break
    if len(choices)>=2:
        from resource_monitoring.refresh_event_overview import combination_links
        lines += ["", "## Combined arrays", "", combination_links(scratch)]
    wphase_page=REPO / "guides/wphase/events" / name / "README.md"
    if wphase_page.is_file():
        lines += ["",f"[W-phase magnitude and station fits]({os.path.relpath(wphase_page,dest)})"]
    (scratch / "outcome.tsv").write_text(
        "quantity\tvalue\n"
        + f"edition\t{EDITION}\npreset\t{preset}\narrays\t{len(choices)}\ncalibrated_arrays\t{len(calibrated_arrays)}\nassessment\t"
        + ("Imaged" if choices else reason)
        + "\n"
    )
    page = (dest / "README.md").relative_to(REPO)
    lines.extend(["", f"[Print this event page]({os.path.relpath(REPO / 'pdfs' / page.with_suffix('.pdf'), dest)})"])
    text = "\n".join(lines) + "\n"
    if choices:
        from resource_monitoring.refresh_event_overview import lead_with_rupture_images
        text = lead_with_rupture_images(text, name)
    (scratch / "README.md").write_text(text)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        # Exchange complete event directories on the same Linux filesystem.
        # Readers always see a complete set of maps, movies, tables and links.
        import ctypes
        libc = ctypes.CDLL(None, use_errno=True)
        with lock(STATE / "lock"):
            if libc.renameat2(-100, os.fsencode(scratch), -100, os.fsencode(dest), 2):
                errno = ctypes.get_errno()
                raise OSError(errno, os.strerror(errno))
        shutil.rmtree(scratch)
    else:
        scratch.rename(dest)
    from resource_monitoring.print_docs import print_docs
    print_docs([str(page)])


def memory_for_event(row):
    """Memory (GB) that is set aside. An earthquake that ran out of it gets twice as much the next time."""
    raised = RUN / "memory" / row["event_name"]
    if raised.is_file():
        return int(raised.read_text())
    magnitude = float(row["mag"])
    return 24 if magnitude >= 8.5 else 10 if magnitude >= 7.7 else 5


def raise_memory(row):
    raised = RUN / "memory" / row["event_name"]
    raised.parent.mkdir(parents=True, exist_ok=True)
    raised.write_text(str(min(64, 2 * memory_for_event(row))))


def guard(row, preset):
    """One reserved core per earthquake leaves other independent events free to run."""
    name = row["event_name"]
    ram = memory_for_event(row)
    log = RUN / "logs" / f"{name}-{preset}.log"
    with log.open("a") as stream:
        return subprocess.run(
            [
                PYTHON,
                str(REPO / "resource_monitoring/resources.py"),
                "--cpus",
                "1",
                "--ram-gb",
                str(ram),
                "--",
                PYTHON,
                str(Path(__file__).resolve()),
                "event",
                preset,
                name,
            ],
            cwd=REPO,
            env=ENV,
            stdout=stream,
            stderr=subprocess.STDOUT,
        ).returncode


def event_in_progress(name, preset):
    """A surviving guarded event or a manual rerun may already own this event."""
    path = RUN / "events" / f"{name}-{preset}.lock"
    if not path.is_file():
        return False
    with path.open("r") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def complete(name, preset="full"):
    path = destination(name, preset)
    return ((path / "README.md").is_file() and (path / "outcome.tsv").is_file()
            and settings(path / "outcome.tsv").get("edition") == EDITION)


def index(catalog):
    receipts = {name: settings(destination(name, "full") / "outcome.tsv") for name in catalog
                if (destination(name, "full") / "outcome.tsv").is_file()}
    finished = [name for name, record in receipts.items() if record.get("edition") == EDITION]
    arrays = {name: int(record["arrays"]) for name, record in receipts.items()}
    imaged = sum(n > 0 for n in arrays.values())
    lines = ["# Catalog of earthquake rupture images", "",
             "Third-root BP, MUSIC and compressive sensing use the same accepted stations. "
             "The full preset uses a 2 km grid, 1 s time slices, early-P peak normalization, "
             "10 km minimum station separation, and weights based on neighbors within 250 km. "
             "Slowness corrections are applied where calibration earthquakes support them. "
             "Arrays whose BP image has grade D are left out. [Grades](../guides/grades.md). "
             "[Multi-CMT solutions](../guides/multi-cmt/events/README.md) of 130 earthquakes of M7.5 and larger. "
             "[Four methods on six common earthquakes](../paper/comparisons/README.md).", "",
             f"The edition of December 11, 2026 covers {len(finished)} of {len(catalog)} earthquakes. "
             + ("The other pages still show the images of December 6. " if len(finished)<len(receipts) else "") +
             f"{imaged} produced images on {sum(arrays.values()):,} arrays. "
             f"{len(receipts)-imaged} earthquakes had too few accepted stations.", "",
             "[Methods and settings](../guides/README.md)", "",
             "Select a column to sort the catalog. Each heading switches between ascending and descending order.", ""]
    if receipts and all("calibrated_arrays" in row for row in receipts.values()):
        corrected = sum(int(row["calibrated_arrays"]) for row in receipts.values())
        lines.insert(lines.index("[Methods and settings](../guides/README.md)"),
                     f"Nearby-earthquake tests supported slowness corrections on {corrected} of {sum(arrays.values()):,} arrays. "
                     "[Location tests and Gorkha example](../validation/sebp/README.md)\n")
    from bp_params import event_place
    from catalog_tables import sortable_catalog
    rows = []
    for name in receipts:
        event = catalog[name]
        title = event["title"].partition(" - ")[2] or event["title"]
        values = (event["utc"][:10], event_place(event["utc"], title), float(event["mag"]), arrays[name])
        target = (destination(name, "full") / "README.md").relative_to(PUBLIC)
        rows.append((values, str(target)))
    columns = (("date", "Date"), ("earthquake", "Earthquake"), ("magnitude", "Mag"), ("arrays", "Arrays"))
    sortable_catalog(PUBLIC, lines, columns, rows)
    paths = [str(destination(n, "full").relative_to(REPO)) for n in finished]
    if INCLUDE_CS:
        store(RUN/"progress.json", {"edition": EDITION, "full":len(finished), "total":len(catalog)})
    return paths


def publish(catalog):
    from resource_monitoring.publish_catalog import git_release

    paths = index(catalog)
    # Each closed event tree is immutable. Keep pushes small enough for GitHub.
    published = RUN / (EDITION + "-published.json")
    known = set(json.loads(published.read_text())) if published.exists() else set()
    pending = [p for p in paths if p not in known]
    for i in range(0, len(pending), 5):
        batch = pending[i : i + 5]
        from resource_monitoring.print_docs import print_docs
        prints = [str(Path("pdfs") / directory / "README.pdf") for directory in batch]
        missing = [str(Path(src) / "README.md") for src, pdf in zip(batch, prints) if not (REPO / pdf).is_file()]
        if missing:
            print_docs(missing)
        git_release(batch + prints, "Publish catalog event figures, movies and station measurements")
        known.update(batch)
        store(published, sorted(known))
    from resource_monitoring.print_docs import print_docs
    page = (PUBLIC / "README.md").relative_to(REPO)
    print_docs([str(page)])
    git_release([str(page), "catalog_comparisons/sort", str(Path("pdfs") / page.with_suffix(".pdf"))], "Update sortable rupture imaging catalog")


def publish_with_guard():
    """Charge packing the event movies to the same CPU and RAM limits as imaging."""
    command = [PYTHON, str(REPO / "resource_monitoring/resources.py"), "--wait",
               "--cpus", "1", "--ram-gb", "3", "--", PYTHON, str(Path(__file__).resolve()), "publish"]
    while True:
        result = subprocess.run(command, cwd=REPO, env=ENV)
        if result.returncode != os.EX_TEMPFAIL:
            result.check_returncode()
            return
        time.sleep(15)


def run():
    from resource_monitoring.resources import active_reservations, expected_cpus, headroom, reading
    catalog = events()
    (RUN / "logs").mkdir(parents=True, exist_ok=True)
    # RUPTURE_CATALOG_JOBS leaves room for other work while the catalog runs.
    limit = max(1, min(int(os.environ.get("RUPTURE_CATALOG_JOBS", 50)), int(caps().get("CPUS", 50))))
    with (lock(RUN / "controller.lock"), ThreadPoolExecutor(max_workers=limit) as pool,
          ThreadPoolExecutor(max_workers=1) as publisher):
        for preset in ("full",):
            if (STATE/"revision-production-hold").exists():
                raise SystemExit("Catalog paused for reference comparisons")
            active = {}
            retry = {}
            last_publish = 0
            release = None
            while True:
                now = time.monotonic()
                if release is not None and release.done():
                    try:
                        release.result()
                    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
                        print("Publication retry:", exc, flush=True)
                    release = None
                if release is None and now - last_publish >= 180:
                    # Upload closed event directories while new earthquakes enter the CPU queue.
                    release = publisher.submit(publish_with_guard)
                    last_publish = now
                # The largest earthquakes take longest, so they start first.
                waiting = sorted((n for n in catalog if not complete(n, preset)),
                                 key=lambda n: -float(catalog[n]["mag"]))
                if not waiting and not active:
                    break
                sample = reading()
                time.sleep(.25)
                capacity, free_ram = headroom(sample, reading(), caps())
                booked = active_reservations()
                with lock(STATE / "reference-admission.lock"):
                    available = int(capacity - expected_cpus(booked))
                free_ram -= sum(j["reserved_memory"] for j in booked)
                for name in waiting:
                    if len(active) >= limit or available < 1:
                        break
                    if name in active.values() or retry.get(name, 0) > now or event_in_progress(name, preset):
                        continue
                    ram = memory_for_event(catalog[name])*1e9
                    if free_ram < ram:
                        continue
                    active[pool.submit(guard, catalog[name], preset)] = name
                    available -= 1
                    free_ram -= ram
                if not active:
                    time.sleep(12)
                    continue
                done, _ = wait(active, timeout=15, return_when=FIRST_COMPLETED)
                for job in done:
                    name = active.pop(job)
                    code = job.result()
                    if code:
                        retry[name] = time.monotonic() + (30 if code == os.EX_TEMPFAIL else 480)
                        if code in (241, 247):  # stopped by the system because its memory was used up
                            raise_memory(catalog[name])
                            retry[name] = time.monotonic() + 30
                        if code != os.EX_TEMPFAIL:
                            print(preset, name, "retry after worker exit", code, "with",
                                  memory_for_event(catalog[name]), "GB", flush=True)
            if release is not None:
                release.result()
            publish_with_guard()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("run")
    sub.add_parser("run-with-cs", help="include CS; keep the original paired archive and use all supported station regions")
    sub.add_parser("publish", help="publish finished event pages and verify the GitHub tip")
    event = sub.add_parser("event")
    event.add_argument("preset", choices=("fast", "full"))
    event.add_argument("name")
    event.add_argument("--rebuild", action="store_true")
    args = p.parse_args()
    nice_catalog_work()
    if args.action == "run-with-cs" and not INCLUDE_CS:
        os.environ["RUPTURE_CATALOG_INCLUDE_CS"] = "1"
        os.execv(PYTHON, [PYTHON, str(Path(__file__).resolve()), "run-with-cs"])
    if args.action in ("run", "run-with-cs"):
        run()
    elif args.action == "publish":
        publish(events())
    else:
        locks = RUN / "events"
        locks.mkdir(exist_ok=True)
        with lock(locks / (args.name+"-"+args.preset+".lock")):
            render_event(events()[args.name], args.preset, args.rebuild)
