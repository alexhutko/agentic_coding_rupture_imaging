"""Compare two P-wave source images from velocity and from filtered digital counts.

Use the full catalog grid and its original beam clock in short windows around
two published pulses. Measure the map at a common second and the time of the
strongest local maximum in each window. The first comparison fixes the
stations, corrections, signs and normalization window. The second admits the
stations and corrections obtained independently with each calibration.
"""

import argparse
import csv
from pathlib import Path

import bp_metrics
import bp_params
import bp_stack as bp
import numpy as np
from check_station_spacing import local_scan, refined_peak
from prepare_response_comparison import EVENTS, event_inputs, table
from scipy.signal import find_peaks


def select_windows(folder, event, array, reduced_curve=None):
    """Nominate pulses from the archived corrected second-root curve before testing counts."""
    times, _, _, power, _, arf = np.loadtxt(
        folder / f"{event}_{array}_PeakAmps.txt", skiprows=1, unpack=True
    )
    with (folder / f"peak-shape_{array}_root.tsv").open() as f:
        shape = [r["assessment"] for r in csv.DictReader(f, delimiter="\t")]
    peaks = [k for k in find_peaks(power)[0] if times[k] >= 0]
    # With only 70 European stations, the archived 634-station pulse heights
    # can rank differently. Select from the calibrated subset alone.
    scores = power.copy()
    if reduced_curve is not None:
        scores[peaks] = reduced_curve(times[peaks])
    main = max(peaks, key=lambda k: scores[k])
    peaks = [k for k in peaks if abs(times[k] - times[main]) >= 6]
    fraction = scores / scores[main]
    pool = [k for k in peaks if 0.20 <= fraction[k] <= 0.50]
    if not pool:
        pool = peaks
    # Favor a single lobe, then an interior maximum over one whose half-power
    # contour reaches the map boundary. Aim for 40% within each shape class.
    second = min(
        pool,
        key=lambda k: (
            shape[k] != "isolated",
            "boundary" in shape[k],
            abs(fraction[k] - 0.4),
        ),
    )
    troughs = find_peaks(-power)[0]
    windows = {}
    for name, k in (("strong", main), ("secondary", second)):
        left = max(k - 6, max(troughs[troughs < k], default=0))
        right = min(k + 6, min(troughs[troughs > k], default=len(times) - 1))
        windows[name] = dict(
            seconds=times[left : right + 1],
            catalog_s=times[k],
            catalog_fraction=power[k] / power.max(),
            catalog_shape=shape[k],
        )
    return windows, times[arf.argmax()]


def pulse_time(seconds, power):
    """Return an interior local maximum. A monotonic or incomplete pulse has no pick."""
    peaks = find_peaks(power)[0]
    return int(peaks[np.argmax(power[peaks])]) if len(peaks) else None


def distance(a, b):
    return float(bp.KM_PER_DEG * bp.dist_az(*a, *b)[0])


def scan_event(event, work, results):
    folder, ev, par, array, cache = event_inputs(event)
    par["dt_beam"] = array["dt_beam"]
    win = array["t_win"]
    with np.load(work / f"{event}_traces.npz") as saved:
        data = dict(saved)
    t0, dt = float(data["t0"]), float(data["dt"])
    yy, xx, lat, lon = bp.make_grid(
        ev["lat"],
        ev["lon"],
        par["grid_hw"],
        par["grid_step"],
        par.get("grid_bounds_km"),
    )
    shape = (len(lat), len(lon))
    geom = bp.tt_table(ev["depth"], par["ttmodel"], cache)
    # Each aperture is compared on the same 2 km map. Slice the cached delays
    # by station for the branch-specific quality decisions.
    delays = bp.time_shifts(
        yy, xx, data["lat"], data["lon"], ev["lat"], ev["lon"], *geom
    )[0]

    def rank_subset(seconds):
        # Sample every fifth grid point in both directions (10 km). Only the
        # corrected data enter this survey of published local-maximum times.
        ids = data["fixed"]
        shifts = data["fixed_shift"][ids]
        traces = bp.normalize_traces(
            data["velocity_band"][ids] * data["fixed_pol"][ids, None],
            t0,
            dt,
            shifts,
            -5,
            array["norm_win_end"],
        )
        weights = bp.station_weights(
            data["lat"][ids], data["lon"][ids], bp_params.WEIGHT_DIST_KM
        )
        grid = delays.reshape(*shape, -1)[::5, ::5].reshape(-1, len(ids))[:, ids]
        return [
            local_scan(traces, t0, dt, grid, shifts, weights, np.array([s]), par, win)[
                0
            ].max()
            for s in seconds
        ]

    windows, arf_time = select_windows(
        folder, event, array["name"], rank_subset if event == "Wenchuan" else None
    )
    fields, resolutions, records, curves = {}, {}, [], []
    plot = dict(lat_vec=lat, lon_vec=lon)
    modes = (
        ("fixed", "realigned", "common") if event == "Maule" else ("fixed", "realigned")
    )
    norm_ends = {}
    for mode in modes:
        for branch in ("velocity", "counts"):
            fixed = mode == "fixed"
            selected = data["fixed" if fixed else branch + "_used"]
            if mode == "common":
                selected = data["velocity_used"] & data["counts_used"]
            shift = data["fixed_shift" if fixed else branch + "_shift"][selected]
            signs = data["fixed_pol" if fixed else branch + "_pol"][selected]
            y, x = data["lat"][selected], data["lon"][selected]
            weight = bp.station_weights(y, x, bp_params.WEIGHT_DIST_KM)
            tr = data[branch + "_band"][selected] * signs[:, None]
            norm_end = (
                array["norm_win_end"]
                if fixed
                else bp.normalization_window(
                    tr, t0, dt, shift, -5, par["norm_win_end"], win
                )[0]
            )
            if mode == "realigned":
                norm_ends[branch] = norm_end
            if mode == "common":
                norm_end = norm_ends[branch]
            tr = bp.normalize_traces(tr, t0, dt, shift, -5, norm_end)
            d = np.ascontiguousarray(delays[:, selected])
            for stack in ("root", "linear"):
                linear = stack == "linear"
                arf_key = (tuple(np.flatnonzero(selected)), stack)
                if arf_key not in resolutions:
                    pulse = bp.arf_traces(
                        1,
                        tr.shape[1],
                        t0,
                        dt,
                        par["tri_width"],
                        array["fmin"],
                        array["fmax"],
                    )
                    arf, _ = local_scan(
                        pulse,
                        t0,
                        dt,
                        d,
                        np.zeros(len(y)),
                        weight,
                        np.array([arf_time]),
                        par,
                        win,
                        True,
                        linear=linear,
                    )
                    width = bp_metrics.half_max_size(
                        arf.reshape(shape), lat, lon, ev["lat"], ev["lon"]
                    )
                    resolutions[arf_key] = arf, width
                arf, width = resolutions[arf_key]

                def fine_scan(grid_y, grid_x, seconds):
                    delta = bp.time_shifts(
                        grid_y, grid_x, y, x, ev["lat"], ev["lon"], *geom
                    )[0]
                    return local_scan(
                        tr,
                        t0,
                        dt,
                        delta,
                        shift,
                        weight,
                        seconds,
                        par,
                        win,
                        linear=linear,
                    )[0]

                for pulse_name, window in windows.items():
                    seconds = window["seconds"]
                    maps, valid = local_scan(
                        tr, t0, dt, d, shift, weight, seconds, par, win, linear=linear
                    )
                    peaks = maps.max(axis=0)
                    k = pulse_time(seconds, peaks)
                    if mode == "fixed" and branch == "velocity" and stack == "root":
                        if k is None:
                            raise ValueError(
                                f"No corrected local maximum in {event} {pulse_name} window"
                            )
                        window["snapshot_s"] = seconds[k]
                    j = int(np.flatnonzero(seconds == window["snapshot_s"])[0])
                    # Use the same source second for both calibrations and both
                    # stacks, even when the time of greatest power changes.
                    image = maps[:, j]
                    coarse = (yy[image.argmax()], xx[image.argmax()])

                    def refine(i):
                        return refined_peak(
                            maps[:, i], lat, lon, seconds[i], fine_scan, (), 4
                        )

                    pos = refine(j)
                    local_pos = (
                        (np.nan, np.nan) if k is None else pos if j == k else refine(k)
                    )
                    _, assessment = bp_metrics.isolated_power_peaks(
                        image[:, None], arf, shape, valid_grid=valid
                    )
                    key = (mode, stack, pulse_name, branch)
                    fields[key] = dict(
                        image=image.copy(),
                        valid=valid,
                        coarse=coarse,
                        pos=pos,
                        pick=np.nan if k is None else seconds[k],
                        local_pos=local_pos,
                        strength=image.max(),
                        n=int(selected.sum()),
                        norm_end=norm_end,
                        quality=assessment[0][3],
                        lobes=assessment[0][0],
                        arf_major=width["major_km"],
                        arf_minor=width["minor_km"],
                    )
                    if stack == "root":
                        prefix = "_".join((mode, pulse_name, branch))
                        plot[prefix] = image.reshape(shape).copy()
                        plot[prefix + "_position"] = pos
                        plot[prefix + "_n"] = int(selected.sum())
                        plot[pulse_name + "_s"] = seconds[j]
                    for sec, p in zip(seconds, peaks):
                        curves.append(
                            dict(
                                event=event,
                                comparison=mode,
                                stack=stack,
                                pulse=pulse_name,
                                branch=branch,
                                time_s=int(sec),
                                grid_peak_power=float(p),
                            )
                        )
                    # Compare the short stack against the unmodified event solver
                    # at dispersed grid points, including the snapshot maximum.
                    if fixed and branch == "velocity":
                        pts = np.unique(
                            np.r_[
                                image.argmax(),
                                np.linspace(0, len(d) - 1, 13, dtype=int) // 2
                                + np.arange(13) * 203,
                            ]
                        )
                        check = bp.stack(
                            tr,
                            t0,
                            dt,
                            d[pts],
                            shift,
                            weight,
                            par["t_start"],
                            par["t_end"],
                            par["dt_beam"],
                            1.0,
                            par["nroot"],
                            win,
                            par["t_avg"],
                            sampling="nearest",
                        )
                        ref = check["lin" if linear else "root"][
                            :, np.isin(check["tau"], seconds)
                        ]
                        if abs(ref - maps[pts]).max() > 5e-5 * peaks.max():
                            raise ValueError(
                                "A short-window map disagrees with the full-clock solver"
                            )
                    if event == "Maule" and fixed and branch == "velocity":
                        suffix = "_linear" if linear else ""
                        hist = np.loadtxt(
                            folder / f"{event}_{array['name']}{suffix}_PeakAmps.txt",
                            skiprows=1,
                        )
                        ref = hist[np.isin(hist[:, 0], seconds)]
                        if (
                            np.max(abs(ref[:, 3] - peaks)) > 5e-5 * peaks.max()
                            or max(abs(ref[j, 1:3] - coarse)) > 1.0e-5
                        ):
                            raise ValueError(
                                "Corrected Maule peaks disagree with the archived GSN scan"
                            )
            print(
                event,
                mode,
                branch,
                len(y),
                "stations; normalization ends at",
                norm_end,
                flush=True,
            )

    for mode in modes:
        for stack in ("root", "linear"):
            for pulse_name, window in windows.items():
                v, c = (
                    fields[mode, stack, pulse_name, b] for b in ("velocity", "counts")
                )
                valid = v["valid"] & c["valid"]
                i, j = v["image"][valid], c["image"][valid]
                h1, h2 = i >= 0.5 * v["strength"], j >= 0.5 * c["strength"]
                rec = dict(
                    event=event,
                    comparison=mode,
                    stack=stack,
                    pulse=pulse_name,
                    snapshot_s=int(window["snapshot_s"]),
                    catalog_pulse_s=int(window["catalog_s"]),
                    catalog_root_fraction=window["catalog_fraction"],
                    catalog_shape=window["catalog_shape"],
                    window_start_s=window["seconds"][0],
                    window_end_s=window["seconds"][-1],
                    coarse_shift_km=distance(v["coarse"], c["coarse"]),
                    refined_shift_km=distance(v["pos"], c["pos"]),
                    time_shift_s=c["pick"] - v["pick"],
                    shift_at_each_peak_time_km=distance(v["local_pos"], c["local_pos"]),
                    peak_power_ratio=c["strength"] / v["strength"],
                    map_CC=np.corrcoef(i, j)[0, 1],
                    half_power_overlap=np.count_nonzero(h1 & h2)
                    / np.count_nonzero(h1 | h2),
                )
                for b, f in (("velocity", v), ("counts", c)):
                    rec.update(
                        {
                            b + "_" + key: value
                            for key, value in (
                                ("n", f["n"]),
                                ("peak_s", f["pick"]),
                                ("lat", f["pos"][0]),
                                ("lon", f["pos"][1]),
                                ("power", f["strength"]),
                                (
                                    "fraction_of_strong_snapshot",
                                    f["strength"]
                                    / fields[mode, stack, "strong", b]["strength"],
                                ),
                                ("lobes", f["lobes"]),
                                ("shape", f["quality"]),
                                ("norm_end_s", f["norm_end"]),
                                ("arf_major_km", f["arf_major"]),
                                ("arf_minor_km", f["arf_minor"]),
                            )
                        }
                    )
                records.append(
                    {
                        k: round(float(z), 7)
                        if isinstance(z, (float, np.floating))
                        else z
                        for k, z in rec.items()
                    }
                )
    table(results / f"{event}_snapshots.tsv", [row for row in records if row["stack"] == "root"])
    table(results / f"{event}_pulse_windows.tsv", [row for row in curves if row["stack"] == "root"])
    np.savez(work / f"{event}_maps.npz", **plot)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--events", nargs="+", choices=EVENTS, default=list(EVENTS))
    args = parser.parse_args()
    for event in args.events:
        scan_event(event, args.work, args.results)
