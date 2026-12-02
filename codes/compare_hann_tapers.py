"""Measure Wenchuan peak shifts, common-track speeds, visible sidelobes and runtime.

Read the one-second maps produced by check_hann_tapers.py. Compare each trial
with the untrimmed 0.26 s beam for exactly the same stations. Tabulate visible
area both on the movie scale and with the control's normalization held fixed.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import bp_stack as bp
import numpy as np
from check_beam_interval import REGIONS
from check_hann_tapers import STATION_ROSTERS, STATION_SETS, STEP, cases, truncate
from check_station_spacing import local_scan, refined_peak
from compare_beam_intervals import common_velocity, compare_peaks, save, separation
from scipy.ndimage import label

LEVELS = (8, 12, 20)  # percent of event power on the movie scale
CONNECTED = np.ones((3, 3), dtype=bool)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def secondary_area(frame, mask):
    """Visible cells in patches disconnected from the strongest point in the frame."""
    groups, count = label(mask, CONNECTED)
    if not count:
        return 0, 0
    sizes = np.bincount(groups.ravel())
    sizes[0] = 0
    sizes[groups.flat[frame.argmax()]] = 0
    return sizes.sum(), sizes.max()


def backgrounds(args):
    inputs, work, name = args
    dest = work / name
    with np.load(inputs / name / "traces.npz") as d:
        shape = (len(d["lat"]), len(d["lon"]))
    valid = np.load(dest / "direct_p.npy").reshape(shape)
    area = 100.0 / valid.sum()
    base = np.load(dest / "full_maps.npy", mmap_mode="r")
    with np.load(dest / "full_history.npz") as f:
        times, centers = f["time"], f["root_idx"]
        full_peak = f["root_pow"].max()
    base = (base / full_peak).reshape(-1, *shape)
    # At 12% the catalogue palette is light brown. Translate the connected
    # control point-source footprint to each control maximum. The same cells
    # are excluded from every trial, including trials with a displaced maximum.
    arf = np.load(dest / "full_arf_map.npy")
    center = np.unravel_index(arf.argmax(), shape)
    groups, _ = label(arf >= 0.12 * arf.max(), CONNECTED)
    dy, dx = np.nonzero(groups == groups[center])
    dy, dx = dy - center[0], dx - center[1]
    outside = np.broadcast_to(valid, base.shape).copy()
    for i, pos in enumerate(centers):
        y, x = np.unravel_index(pos, shape)
        y, x = y + dy, x + dx
        inside = (y >= 0) & (y < shape[0]) & (x >= 0) & (x < shape[1])
        outside[i, y[inside], x[inside]] = False

    rows = []
    for case, cut1, cut2 in cases():
        with np.load(dest / (case + "_history.npz")) as h:
            peak = h["root_pow"].max()
        maps = np.load(dest / (case + "_maps.npy"), mmap_mode="r")
        for i, t in enumerate(times):
            raw = maps[i].reshape(shape)
            field = raw / peak
            row = {
                "station_set": name,
                "case": case,
                "time_s": t,
                "event_max_over_control": peak / full_peak,
            }
            for lev in LEVELS:
                level = lev / 100.0
                above = (field >= level) & outside[i]
                ref = (base[i] >= level) & outside[i]
                row[f"off_source_{lev}_pct"] = area * above.sum()
                row[f"new_area_{lev}_pct"] = area * (above & ~ref).sum()
                row[f"lost_area_{lev}_pct"] = area * (ref & ~above).sum()
                if lev == 12:
                    same_scale = (raw >= level * full_peak) & outside[i]
                    row["new_area_12_fixed_scale_pct"] = (
                        area * (same_scale & ~ref).sum()
                    )
            secondary, largest = secondary_area(field, (field >= 0.12) & valid)
            row["separate_patches_12_pct"] = area * secondary
            row["largest_separate_patch_12_pct"] = area * largest
            rows.append(row)
    save(dest / "frame_background.tsv", rows)
    print(name, "movie background complete", flush=True)


def speeds(runs, scope, names, ev, stack):
    """Fit each threshold on the very same seconds, using the published resolution test."""
    region_ids = [(n[:2], int(n[2:])) for n in names]
    refs = [runs["full", n] for n in names]
    trials = [
        runs[label, n] for label, _, _ in cases() if label != "full" for n in names
    ]
    info = common_velocity(refs, trials, stack, *ev, {}, region_ids)[0]
    times = np.array(
        [int(t) for t in info["included_seconds"].split(",") if t != "NA"], dtype=int
    )
    rows = []
    for name in names:
        control_speed = np.nan
        for case, a, b in cases():
            r = runs[case, name]
            east, north = bp.local_km(*ev, r[stack + "_lat"], r[stack + "_lon"])
            distance = ((east + north) / np.sqrt(2))[np.isin(r["time"], times)]
            speed = (
                distance @ times / (times @ times)
                if info["result"] == "resolved"
                else np.nan
            )
            if case == "full":
                control_speed = speed
            rows.append(
                {
                    "scope": scope,
                    "station_set": name,
                    "stack": stack,
                    "case": case,
                    "common_seconds": len(times),
                    "included_seconds": info["included_seconds"],
                    "min_distance_km": distance.min() if len(times) else np.nan,
                    "max_distance_km": distance.max() if len(times) else np.nan,
                    "control_km_s": control_speed,
                    "speed_km_s": speed,
                    "change_km_s": speed - control_speed,
                    "result": info["result"],
                }
            )
    return rows


def refine_pulses(args):
    """Recompute the strongest signed-root lobes at half-kilometer spacing."""
    inputs, work, dest, name = args
    source = inputs / name
    par = json.loads((source / "settings.json").read_text())
    par["dt_beam"] = STEP
    region = par["region"]
    roster = np.genfromtxt(
        STATION_ROSTERS / f"Wenchuan_{region}_stations.tsv",
        names=True,
        delimiter="\t",
        dtype=None,
        encoding="utf-8",
    )
    raw = next(
        (inputs / "inputs").glob("*/spacing_input_" + REGIONS[region][0] + ".npz")
    )
    with np.load(raw) as f:
        assert np.array_equal(f["station"], roster["station"])
        keep = roster[f"used_at_target_{par['count']}"].astype(bool)
        sy, sx = f["lat"][keep], f["lon"][keep]
    with np.load(source / "traces.npz") as f:
        tr, sh, w, lat, lon = [f[k] for k in ("tr", "shift", "weights", "lat", "lon")]
        t0, dt = float(f["t0"]), float(f["dt"])
    cache = (
        Path(__file__).resolve().parents[2] / "data/backprojection" / raw.parent.name
    )
    table = bp.tt_table(19.0, "iasp91", cache)

    def scan(y, x, t):
        d = bp.time_shifts(y, x, sy, sx, par["latitude"], par["longitude"], *table)[0]
        return local_scan(tr, t0, dt, d, sh, w, t, par, par["t_win"])[0]

    peaks = [
        r
        for r in read(dest / "Wenchuan_peak_shifts.tsv")
        if r["station_set"] == name and r["stack"] == "root"
    ]
    reference, rows = {}, []
    for case, a, b in cases():
        if case != "full" and not case.startswith("both-"):
            continue
        maps = np.load(work / name / (case + "_maps.npy"), mmap_mode="r")
        kernels = {
            sec: truncate(bp.hann_weights(sec, STEP), pct)
            for sec, pct in ((5, a), (10, b))
        }
        with patch.object(
            bp, "hann_weights", lambda seconds, dt, windows=kernels: windows[seconds]
        ):
            for item in (
                r for r in peaks if r["case"] == case and r["match"] == "matched"
            ):
                t, original = int(item["trial_time_s"]), int(item["control_time_s"])
                i = int(t - par["t_start"])
                y, x = refined_peak(maps[i], lat, lon, t, scan, (), 4)
                if case == "full":
                    reference[t] = (y, x)
                ref_y, ref_x = reference[original]
                rows.append(
                    {
                        "case": case,
                        "station_set": name,
                        "control_s": original,
                        "trial_s": t,
                        "native_shift_km": float(item["shift_km"]),
                        "refined_shift_km": separation(ref_y, ref_x, y, x),
                        "control_latitude": ref_y,
                        "control_longitude": ref_x,
                        "trial_latitude": y,
                        "trial_longitude": x,
                    }
                )
    return rows


def analyze(inputs, work, dest, production, workers):
    dest.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as pool:
        list(pool.map(backgrounds, [(inputs, work, n) for n in STATION_SETS]))
    runs = {}
    for case, _, _ in cases():
        for name in STATION_SETS:
            with np.load(work / name / (case + "_history.npz")) as f:
                runs[case, name] = dict(f)
    ev = json.loads((inputs / STATION_SETS[0] / "settings.json").read_text())
    velocities = []
    for scope, names in (
        ("both arrays", STATION_SETS),
        ("Europe", STATION_SETS[:2]),
        ("Alaska", STATION_SETS[2:]),
    ):
        for k in ("root", "lin"):
            velocities.extend(
                speeds(runs, scope, names, (ev["latitude"], ev["longitude"]), k)
            )
    save(dest / "Wenchuan_speeds.tsv", velocities)

    pulses, summary, frames = [], [], []
    for name in STATION_SETS:
        frame_rows = read(work / name / "frame_background.tsv")
        frames.extend(frame_rows)
        for case, a, b in cases():
            for stack in ("root", "lin"):
                r, s = compare_peaks(
                    runs["full", name],
                    runs[case, name],
                    stack,
                    {"station_set": name, "case": case, "stack": stack},
                )
                pulses.extend(r)
                s["over_4km"] = sum(x["shift_km"] > 4 for x in r)
                s["over_2s"] = sum(abs(x["dt_s"]) > 2 for x in r)
                s["over_both"] = sum(
                    x["shift_km"] > 4 and abs(x["dt_s"]) > 2 for x in r
                )
                s["within_4km_2s"] = sum(
                    x["match"] == "matched"
                    and x["shift_km"] <= 4
                    and abs(x["dt_s"]) <= 2
                    for x in r
                )
                s.pop("within_3km_1s")
                s.pop("isolated_still_within_3km_1s")
                summary.append(s)
    save(dest / "Wenchuan_peak_shifts.tsv", pulses)
    with ProcessPoolExecutor(workers) as pool:
        refined = pool.map(
            refine_pulses, [(inputs, work, dest, n) for n in STATION_SETS]
        )
        save(
            dest / "Wenchuan_refined_peaks.tsv",
            [r for station_rows in refined for r in station_rows],
        )
    save(dest / "Wenchuan_summary.tsv", summary)
    save(dest / "Wenchuan_frame_background.tsv", frames)

    windows = []
    for _, a, b in cases():
        for seconds, pct in ((5, a), (10, b)):
            if any(
                row["window_s"] == seconds and row["cutoff_pct"] == pct
                for row in windows
            ):
                continue
            h = bp.hann_weights(seconds, STEP)
            trimmed = truncate(h, pct)
            i = (len(h) - len(trimmed)) // 2
            windows.append(
                {
                    "window_s": seconds,
                    "cutoff_pct": pct,
                    "original_samples": len(h),
                    "kept_samples": len(trimmed),
                    "original_mass_kept_pct": 100 * h[i : i + len(trimmed)].sum(),
                    "support_first_to_last_s": (len(trimmed) - 1) * STEP,
                }
            )
    save(
        dest / "Wenchuan_taper_weights.tsv",
        sorted(windows, key=lambda r: (r["window_s"], r["cutoff_pct"])),
    )
    timing = [r for n in STATION_SETS for r in read(work / n / "paired_timing.tsv")]
    save(dest / "Wenchuan_paired_scan_times.tsv", timing)
    state = json.loads((production / "render-state.json").read_text())
    receipt = {
        r["field"]: r["value"]
        for r in read(production.parent / "progress" / (production.name + ".tsv"))
    }
    if int(receipt["cpus"]) != 1 or float(receipt["regional_beam_interval_s"]) != STEP:
        raise ValueError(
            "The whole-event timing requires the one-CPU 0.26 s catalog run"
        )
    elapsed = float(receipt["elapsed_s"])
    regional = [
        a for a in state["arrays"] if a["kind"] == "regional" and not a.get("dropped")
    ]
    stages = [
        sum(a["timing"][k] for a in regional)
        for k in ("observed_beams", "point_source_beams")
    ]
    projections = []
    for case, _, _ in cases():
        if case == "full":
            continue
        for rep in sorted({int(r["repeat"]) for r in timing}):
            selected = [
                r for r in timing if r["case"] == case and int(r["repeat"]) == rep
            ]
            if len(selected) != len(STATION_SETS):
                raise ValueError("Missing paired timings")
            # Use the median fractional stage saving across the four station
            # sets. Apply these factors only to the measured six regional
            # stages. All other elapsed time (including GSN) is held fixed.
            ratios = [
                np.median(
                    [
                        1
                        - float(r["trial_" + k + "_s"])
                        / float(r["control_" + k + "_s"])
                        for r in selected
                    ]
                )
                for k in ("observed", "arf")
            ]
            saved = sum(t * r for t, r in zip(stages, ratios))
            projections.append(
                {
                    "case": case,
                    "repeat": rep,
                    "whole_control_s": elapsed,
                    "regional_observed_s": stages[0],
                    "regional_arf_s": stages[1],
                    "observed_saved_fraction": ratios[0],
                    "arf_saved_fraction": ratios[1],
                    "whole_estimate_s": elapsed - saved,
                    "saved_s": saved,
                    "saved_pct": 100 * saved / elapsed,
                }
            )
    save(dest / "Wenchuan_whole_event_time.tsv", projections)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("inputs", "work", "dest", "production"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    analyze(args.inputs, args.work, args.dest, args.production, args.workers)
