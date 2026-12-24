#!/usr/bin/env python3
"""Make the images of one array: third-root BP (N=3), MUSIC and, on request, BP smearing removed.

Use the accepted station list and polarity corrections from a catalog BP event.
Every estimator sees the same samples, delays, station amplitudes and weights
for a particular trial. Source coordinates and times are shared by all maps.
"""

import argparse
from copy import copy
import csv
import json
import os
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from scipy.ndimage import binary_erosion

import bp_metrics
import bp_params
import bp_stack
import imaging_options
import radiation_lobes
import sebp
from music import source_maps, spectral_windows
from p_wave_sections import catalog_records

# West, east, south and north extents in km. These cover the published ruptures
# and are identical for every array, station treatment and estimator of an event.
REFERENCES = {
    "Maule": ("2010_02_27_M8.8_Maule_official20100227063411530_30", (-265, 265, -330, 330), 170),
    "Illapel": ("2015_09_16_M8.3_Illapel_us20003k7a", (-216, 216, -216, 216), 156),
    "Gorkha": ("2015_04_25_M7.8_Bharatpur_Nepal_us20002926", (-280, 280, -280, 280), 70),
    "Wenchuan": ("2008_05_12_M7.9_Wenchuan_usp000g650", (-110, 340, -110, 340), 120),
    "Tohoku": ("2011_03_11_M9.1_Tohoku_official20110311054624120_30", (-240, 240, -340, 300), 200),
    "Wharton": (
        "2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20",
        (-300, 300, -260, 260),
        180,
    ),
}
METHODS = ("third_root_BP", "MUSIC")
LABELS = ("Third-root BP (N = 3)", "MUSIC")
ROOT = Path(__file__).resolve().parents[1]


def write_table(path, header, rows):
    with path.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def observations(project, directory, array, state, cache, event_dir=None, data_dir=None):
    """Use archived channel identities, signed polarities and fractional station shifts."""
    path = event_dir or project / "results/backprojection" / directory
    if cache:
        path_in = cache / directory / array["name"]
        with (path_in / "stations.tsv").open() as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        sid = np.array([r["station"] for r in rows])
        slat, slon, shift = np.array(
            [[float(r[k]) for k in ("latitude", "longitude", "shift_s")] for r in rows]
        ).T
        tr = np.load(path_in / "band.npy", mmap_mode="r")
        t0, dt = map(float, (path_in / "time.tsv").read_text().split())
    else:
        d = catalog_records(path, array, state["ev"], state["par"], full_record=True, data_dir=data_dir)
        sid, slat, slon, shift = [d[k] for k in ("used_id", "used_lat", "used_lon", "used_shift")]
        tr, t0, dt = d["tr_bp"], d["tr_t0"], d["tr_dt"]
    review = ROOT / "validation/mccc-review/stations" / (directory + ".tsv")
    ccc = {}
    if review.is_file():
        with review.open() as f:
            ccc = {
                r["station"]: (float(r["production_CCC"]), float(r["production_shift_s"]))
                for r in csv.DictReader(f, delimiter="\t")
                if r["array"] == array["name"]
            }
    with (path / ("stations_" + array["name"] + ".txt")).open() as f:
        h = f.readline().lstrip("#").split()
        pol = {}
        for line in f:
            r = dict(zip(h, line.split()))
            if r.get("USED") == "1":
                code = ".".join((r["NET"], r["STA"], r["LOC"].replace("--", ""), r["CHA"]))
                pol[code] = int(r["POL"])
    if set(sid) != set(pol) or len(sid) != len(set(sid)) or len(tr) != len(sid):
        raise ValueError("Prepared records and the frozen station roster differ")
    if set(ccc) == set(sid) and np.allclose(shift, [ccc[s][1] for s in sid], atol=0.00001, rtol=0):
        cc = np.array([ccc[s][0] for s in sid])
    else:
        # A fresh acquisition can have a different roster. Recompute the same
        # broadband, leave-one-out first-P correlations on its accepted traces.
        from p_wave_sections import display_bands, stack_cc

        if cache:
            raise ValueError("Cached seismograms require their matching first-P review")
        broad, _, display_dt = display_bands(d["tr_bb"], d["tr_bp"], dt)
        cc = stack_cc(broad, t0, display_dt, shift, array["first_P_s"], array["kind"] == "global")
    return tr, t0, dt, sid, slat, slon, shift, cc, [pol[s] for s in sid]


def spectral_fields(tr, t0, dt, shifts, weight, delay, times, band, width, ref_step, mean, valid, music_only=False):
    """Scan fixed P windows, then interpolate each grid point to its physical source time.

    At each grid point, a window centered at aligned-P time u has source
    time u - mean(dT). Use the unweighted mean over the original roster for
    every trial, so changing weights or culling stations cannot reset the clock.
    """
    lo = np.floor((times[0] + mean[valid].min()) / ref_step) * ref_step
    hi = np.ceil((times[-1] + mean[valid].max()) / ref_step) * ref_step + ref_step
    clock = np.arange(lo, hi + ref_step / 2, ref_step)
    rate = 1 / dt
    samples = round(width * rate)
    offsets = (np.arange(samples) - (samples - 1) / 2) * dt
    tmin, tmax = clock[0] + offsets[0], clock[-1] + offsets[-1]
    if tmin + min(shifts) < t0 or tmax + max(shifts) > t0 + (tr.shape[1] - 1) * dt:
        raise ValueError("Seismograms do not span all requested windows across the source grid")
    # Interpolate the MCCC shifts once. All later windows are slices of the same records.
    aligned_t = tmin + dt * np.arange(round((tmax - tmin) / dt) + 1)
    original = t0 + np.arange(tr.shape[1]) * dt
    aligned = np.array(
        [np.interp(aligned_t + s, original, row) for row, s in zip(tr, shifts, strict=True)]
    )
    spectra = []
    for u in clock:
        a = round((u - clock[0]) / dt)
        freq, x = spectral_windows(aligned[:, a : a + samples], rate, band)
        spectra.append(x)
    result = [np.zeros((len(times), len(delay)), np.float32) for _ in range(1 if music_only else 2)]
    # Stream blocks so that high-cadence spectra need no permanent grid files.
    for i in range(0, len(delay), 4096):
        which = np.flatnonzero(valid[i : i + 4096]) + i
        if not len(which):
            continue
        music, beam = source_maps(spectra, freq, delay[which], station_weights=weight, include_conventional=not music_only)
        pos = (times[:, None] + mean[which] - clock[0]) / ref_step
        left = np.floor(pos).astype(int)
        frac = pos - left
        g = np.arange(len(which))
        for out, maps in zip(result, (music,) if music_only else (beam, music), strict=True):
            out[:, which] = (1 - frac) * maps[left, g] + frac * maps[left + 1, g]
    return result, freq


def trim_for_drawing(geometry, bounds, fields, peaks, valid, footprint):
    """Cut the calculated map to the part that is drawn.

    The calculation covers at least 560 km, so that smearing is judged on the same area for
    small and large earthquakes. Figures below M7.5 keep the smaller map (investigator
    decision, December 11, 2026). A peak outside the drawn part is not drawn.
    """
    glat, glon, lat, lon = geometry
    west, east, south, north = bounds
    rows = np.flatnonzero((lat >= south) & (lat <= north))
    columns = np.flatnonzero((lon >= west) & (lon <= east))
    if len(rows) == len(lat) and len(columns) == len(lon):
        return geometry, fields, peaks, valid, footprint
    keep = (rows[:, None] * len(lon) + columns[None, :]).ravel()
    place = np.full(len(glat), -1)
    place[keep] = np.arange(len(keep))
    drawn = {}
    for name, (index, height, isolated, edge, *rest) in peaks.items():
        new = place[index]
        drawn[name] = (np.maximum(new, 0), height, isolated & (new >= 0), edge, *rest)
    return ((glat[keep], glon[keep], lat[rows], lon[columns]), [f[:, keep] for f in fields], drawn,
            valid[keep], footprint[keep])


def measure(fields, geometry, times, footprint, valid, floors, names=METHODS):
    """Measure peaks before display, then apply the identical compact-lobe test to all methods."""
    glat, glon, lat, lon = geometry
    rows = []
    summaries = []
    peaks = {}
    for name, raw, floor in zip(names, fields, floors, strict=True):
        values = np.maximum(raw - floor, 0)
        values[:, ~valid] = 0
        high = values.max(axis=1)
        rel = high / max(float(high.max()), 1.e-30)
        raw_peak = raw[:, valid].max(axis=1)
        raw_rel = raw_peak / max(float(raw_peak.max()), 1.e-30)
        clean, details = bp_metrics.isolated_power_peaks(
            values.T, footprint[:, None], (len(lat), len(lon)), 0.0, valid
        )
        ii = np.argmax(values, axis=1)
        ys, xs = np.unravel_index(ii, (len(lat), len(lon)))
        interior = binary_erosion(
            valid.reshape(len(lat), len(lon)), structure=np.ones((3, 3), bool)
        )
        edge = ~interior[ys, xs]
        for j, t in enumerate(times):
            rows.append(
                (
                    name,
                    t,
                    glat[ii[j]] if high[j] > 0 else np.nan,
                    glon[ii[j]] if high[j] > 0 else np.nan,
                    raw_peak[j],
                    high[j],
                    rel[j],
                    raw_rel[j],
                    int(edge[j]),
                    int(clean[j]),
                    *details[j],
                )
            )
        for threshold in (0.05, 0.10, 0.20):
            summaries.append(
                (
                    name,
                    threshold,
                    int((raw_rel >= threshold).sum()),
                    int((rel >= threshold).sum()),
                    int(((rel >= threshold) & clean).sum()),
                    len(times),
                )
            )
        peaks[name] = (ii, rel, clean, edge)
    return rows, summaries, peaks


def compare_pair(f1, f2, p1, p2, geometry, times, valid):
    """Peak offsets on the source grid and spatial ranks on every third grid point."""
    glat, glon, lat, lon = geometry
    stencil = np.arange(len(glat)).reshape(len(lat), len(lon))[::3, ::3].ravel()
    stencil = stencil[valid[stencil]]
    dist, _ = bp_stack.dist_az(glat[p1[0]], glon[p1[0]], glat[p2[0]], glon[p2[0]])
    rows = []
    for j, t in enumerate(times):
        if p1[1][j] <= 0 or p2[1][j] <= 0:
            # A zero-power field has neither a source location nor a footprint.
            rows.append((t, np.nan, np.nan, np.nan, p1[1][j], p2[1][j], 0, 0))
            continue
        a = rankdata(f1[j, stencil])
        b = rankdata(f2[j, stencil])
        a -= a.mean()
        b -= b.mean()
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        q1 = a >= np.quantile(a, 0.9)
        q2 = b >= np.quantile(b, 0.9)
        rows.append(
            (
                t,
                dist[j] * bp_stack.KM_PER_DEG,
                float(a @ b / denom) if denom > 0 else np.nan,
                (q1 & q2).sum() / max(1, (q1 | q2).sum()),
                p1[1][j],
                p2[1][j],
                int(not (p1[3][j] or p2[3][j])),
                int(p1[2][j] and p2[2][j]),
            )
        )
    return rows


def run(args):
    # A named reference retains its published map bounds, source duration and
    # catalog identifier when its saved P alignment is read from another directory.
    directory, bounds, end = REFERENCES.get(args.event, (args.event, None, None))
    project = args.project.resolve()
    event = args.event_dir or project / "results/backprojection" / directory
    alignment = event / "alignment.json"
    state = json.loads((alignment if alignment.is_file() else event / "render-state.json").read_text())
    cache_dir = args.data_dir or project / "data/backprojection" / directory
    ev = state["ev"]
    ev["place"] = bp_params.event_place(ev["time"], ev.get("place", directory))
    ev["id"] = directory
    local_wphase = project / "results/wphase" / directory / "magnitudes.tsv"
    if getattr(args, "wphase_table", None):
        ev["wphase_table"] = str(args.wphase_table)
    elif local_wphase.is_file():
        ev["wphase_table"] = str(local_wphase)
    par = state["par"]
    names = ("MUSIC",) if args.spectral_only else METHODS
    include_cs = getattr(args, "include_cs", False)
    if include_cs:
        names += ("CS",)
    cs_diagnostics = []
    if args.array == "all":
        from comparison_figures import event_figures

        completed = []
        for selected in state["arrays"]:
            if selected.get("dropped") or selected["kind"] == "combined":
                continue
            one = copy(args)
            one.array = selected["name"]
            one.out = args.out / one.array
            run(one)
            completed.append((one.array, one.out))
        if not completed:
            raise ValueError("No array passed first-P selection")
        if getattr(args,"bp_root_comparison",False):
            lines=["# BP stacking roots", "", f"{str(ev['time'])[:10]} · {ev['place']}", ""]
            for array_name,folder in completed:
                figure=next(folder.glob("*_BP_roots.png"))
                lines.append(f"- [{array_name}]({figure.relative_to(args.out)})")
            (args.out/"README.md").write_text("\n".join(lines)+"\n")
        elif not args.no_media:
            event_figures(args.out, ev, completed, names)
        return
    if args.array == "auto" and state["arrays"]:
        args.array = max(state["arrays"], key=lambda a: a["n_used"])["name"]
    array = next((a for a in state["arrays"] if a["name"] == args.array), None)
    if not array:
        raise ValueError("Choose a published array from the event station map")
    if getattr(args, "frequency_band", None):
        low, high = args.frequency_band
        if not 0 < low < high:
            raise ValueError("The P passband requires two increasing, positive frequencies")
        # Refilter the original records. A cached narrow-band trace cannot
        # recover energy below its original high-pass corner.
        args.input_cache = None
        array = dict(array, fmin=low, fmax=high,
                     dt_beam=bp_params.beam_interval(high, par.get("sample_rate", 50.)))
    band = (array["fmin"], array["fmax"])
    if args.window is None:
        args.window = 10.0 / band[1]  # ten shortest periods, also for the low-frequency GSN

    end = args.end if args.end is not None else (end or par["t_end"])
    if (
        not np.isfinite(args.spacing_km) or args.spacing_km <= 0 or end <= 0
        or args.step <= 0
        or args.ref_step <= 0
        or args.window <= 0
        or not 0 <= args.min_ccc <= 1
    ):
        raise ValueError("Invalid time sampling, duration, window or station cutoff")
    # Each movie frame represents one second of source time. Numerical-only
    # experiments may request a different sampling interval.
    if not args.no_media and not args.no_movie:
        args.step = 1.
        args.ref_step = min(args.ref_step, 1.)
    times = np.arange(getattr(args, "start", -10.), end + 1e-6, args.step)
    fixed_bounds = args.bounds or bounds or par.get("grid_bounds_km")
    step_deg = args.spacing_km / bp_stack.KM_PER_DEG
    drawn_lat, drawn_lon = bp_stack.make_grid(ev["lat"], ev["lon"], par["grid_hw"], step_deg, fixed_bounds)[2:]
    # Half a step keeps the outermost drawn points in spite of rounding.
    drawn_bounds = (drawn_lon[0] - step_deg / 2, drawn_lon[-1] + step_deg / 2,
                    drawn_lat[0] - step_deg / 2, drawn_lat[-1] + step_deg / 2)
    glat, glon, lat, lon = geometry = bp_stack.make_grid(
        ev["lat"], ev["lon"], max(par["grid_hw"], bp_params.CALCULATED_HALF_WIDTH_KM / bp_stack.KM_PER_DEG),
        step_deg, fixed_bounds,
    )
    tr, t0, dt, ids, slat, slon, shift, cc, pol = observations(
        project, directory, array, state, args.input_cache, event, cache_dir
    )
    from bp_align import correlation_with_p_stack, p_correlation_window

    original_cc = cc.copy()
    regional = array["kind"] != "global"
    cc_window = p_correlation_window(array["first_P_s"], not regional)
    threshold = 0.55 if regional else 0.45
    keep_p = np.isfinite(original_cc) & (original_cc >= 0)
    if getattr(args, "frequency_band", None):
        from compare_first_p import select_first_p

        shift, cc, snr, keep_p, cc_window = select_first_p(
            tr, t0, dt, shift, band, array["first_P_s"], threshold, keep_p
        )
    while not getattr(args, "frequency_band", None) and keep_p.sum() >= 3:
        cc = correlation_with_p_stack(
            tr, t0, dt, shift, np.ones(len(ids)), keep_p, array["first_P_s"], not regional
        )
        revised = keep_p & np.isfinite(cc) & (cc >= threshold)
        if np.array_equal(keep_p, revised):
            break
        keep_p = revised
    from bp_data import spaced_stations
    # Cached rosters may predate thinning. Apply the same spacing to all three estimators.
    snr_for_ties = snr if getattr(args, "frequency_band", None) else np.ones(len(ids))
    keep_p = spaced_stations(slat, slon, ids, keep_p, cc, snr_for_ties, args.station_spacing_km)
    frozen = None
    selection_window = cc_window
    section_cc = None
    if (getattr(args, "bp_root_comparison", False) or getattr(args, "published_shifts", False)) and args.station_list:
        from compare_bp_roots import frozen_p_selection, published_correlation_window
        frozen = frozen_p_selection(args.station_list, ids, shift, pol, cc)
        if frozen is not None:
            keep_p, shift, cc = frozen
            selection_window = published_correlation_window(args.station_list)
            if not args.no_media and not getattr(args, "bp_root_comparison", False) and (selection_window is None or
                    not np.allclose(selection_window, cc_window, rtol=0, atol=1e-5)):
                # Keep the published CCCs for the station-selection trials.
                # Measure the values printed on the record section in its shaded
                # interval, using the fixed shifts and only the accepted stations.
                section_cc = correlation_with_p_stack(
                    tr, t0, dt, shift, np.ones(len(ids)), keep_p,
                    array["first_P_s"], not regional
                )
        elif getattr(args, "published_shifts", False):
            raise ValueError("The published alignment needs the station, P shift, sign and CCC for the common trial")
    if keep_p.sum() < 4:
        raise ValueError("Fewer than four stations pass the signed first-P correlation in the imaging band")
    table = bp_stack.tt_table(
        ev["depth"],
        par.get("ttmodel", "iasp91"),
        cache_dir=cache_dir,
    )
    opt = imaging_options.settings(args)
    if getattr(args, "option_media", False) and (not (args.matrix or getattr(args,"slowness_only",False)) or args.spectral_only
            or opt["normalization"] != "peak" or opt["station_weights"] != "density"):
        raise ValueError("Use --option-media with --matrix --trace-policy bp and both methods")
    calibration_note = "Explicit station calibration" if opt["sebp_table"] else "Ordinary 1-D P times"
    if opt["auto_sebp_dir"]:
        opt["sebp_table"], calibration_note = sebp.tested_table(
            directory, args.array, ids[keep_p], band, opt["auto_sebp_dir"], par.get("ttmodel", "iasp91"),
            allow_transfer=not opt["measured_calibration_only"]
        )
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    prefix = f"{args.event}_{args.array}"
    prekeep = keep_p.copy()
    if args.station_list and frozen is None:
        with args.station_list.open() as f:
            station_rows = list(csv.DictReader(f, delimiter="\t"))
        requested = {r["station"] for r in station_rows}
        if not requested.issubset(ids):
            raise ValueError("Station list contains unaccepted or unknown channels")
        prekeep &= np.isin(ids, list(requested))
    if args.min_ccc > 0:
        prekeep &= cc >= args.min_ccc
    standard = (
        "common",
        opt["normalization"],
        opt["station_weights"],
        prekeep,
        opt["sebp_table"],
    )
    trials = [standard]
    if getattr(args,"slowness_only",False):
        if not opt["sebp_table"]:
            raise ValueError("This station set has no validated slowness correction")
        trials.append(("ordinary", standard[1], standard[2], prekeep, None))
    elif args.matrix:
        for label, norm, wt, mask in [
            ("std_equal", "std", "equal", prekeep),
            ("std_density", "std", "density", prekeep),
            ("peak_equal", "peak", "equal", prekeep),
            ("peak_density", "peak", "density", prekeep),
            ("high_CCC", "std", "equal", prekeep & (cc >= 0.85)),
        ]:
            if (
                label == "high_CCC"
                or (norm, wt) != standard[1:3]
                or not np.array_equal(mask, prekeep)
            ):
                trials.append((label, norm, wt, mask, opt["sebp_table"]))
        if opt["sebp_table"]:
            # The reported default keeps its tested correction. Recompute the
            # uncorrected arm explicitly, changing only the station travel times.
            trials.append(("ordinary", standard[1], standard[2], prekeep, None))
    elif opt["sebp_table"] and opt["auto_sebp_dir"] and not (args.no_media or args.spectral_only):
        # The catalog calibration figure compares identical mainshock records with
        # and without the tested station travel-time correction.
        trials.append(("ordinary", standard[1], standard[2], prekeep, None))
    clutter, shares, deconvolved = None, {}, []
    lobes, outlines, point_response = [], [], []
    peaks_rows = []
    counts = []
    differences = []
    stations = []
    base_fields = None
    all_delays = bp_stack.time_shifts(glat, glon, slat, slon, ev["lat"], ev["lon"], *table)[0]
    valid = np.isfinite(all_delays).all(axis=1)
    if not valid.any():
        raise ValueError("No source grid point has direct P at every station")
    mean_delay = np.mean(all_delays, axis=1, dtype=float)
    # A source east or west of the hypocenter arrives in a different fixed
    # reference window. Use only windows supported by the measured records,
    # including the MCCC shifts and the two reference times used to interpolate.
    first_reference = np.ceil((t0 - shift.min() + args.window / 2) / args.ref_step) * args.ref_step
    last_sample = t0 + (tr.shape[1] - 1) * dt
    last_reference = np.floor((last_sample - shift.max() - args.window / 2) / args.ref_step) * args.ref_step
    valid &= mean_delay + times[0] >= first_reference
    if not np.any(valid):
        raise ValueError("First reference windows fall outside the recorded P waves")
    times = times[times + mean_delay[valid].max() <= last_reference - args.ref_step]
    if len(times) < 2:
        raise ValueError("Recorded P waves support fewer than two source times")
    skipped = []
    footprints = {}
    option_trials = {}
    for trial, norm, wt, keep, correction in trials:
        if keep.sum() < 4:
            if trial == "common":
                raise ValueError(f"{trial} retains fewer than four stations")
            skipped.append(f"{trial}: only {keep.sum()} retained stations")
            continue
        trace = tr[keep]
        sh = shift[keep]
        sid = ids[keep]
        weight = imaging_options.weights_for(
            sid, slat[keep], slon[keep], wt, opt["weight_radius_km"], opt["weight_file"]
        )
        a, b = (-5.0, array["norm_win_end"]) if norm == "peak" else (0.0, 30.0)
        fractions = bp_stack.weight_fractions(weight)
        divisor = imaging_options.scales(trace, t0, dt, sh, a, b, norm)
        trace = np.asarray(trace / divisor[:, None], dtype=np.float32)
        stations.extend(
            (
                trial,
                sid[j],
                slat[k],
                slon[k],
                sh[j],
                pol[k],
                cc[k],
                norm,
                a,
                b,
                divisor[j],
                wt,
                weight[j],
                fractions[j],
                *((section_cc[k],) if section_cc is not None else ()),
            )
            for j, k in enumerate(np.flatnonzero(keep))
        )
        delay = np.ascontiguousarray(all_delays[:, keep])
        injection = sebp.apply_table(delay, glat, glon, ev, args.array, sid, correction)
        if getattr(args, "bp_root_comparison", False):
            from compare_bp_roots import root_experiment

            root_experiment(out, ev, args.array, geometry, valid, trace, t0, dt, delay, sh, weight,
                            times, array["dt_beam"], args.step, args.window, band, par["tri_width"], injection,
                            make_movie=not (args.no_movie or args.no_media))
            write_table(out / (prefix + "_BP_root_stations.tsv"),
                        ["station", "P_shift_s", "weight", "first_P_CCC"],
                        zip(sid, sh, weight, cc[keep]))
            return
        # Use the same time window at every candidate source. BP averages squared
        # beams with a Hann taper. MUSIC and CS retain their own spectral estimators.
        if not args.spectral_only:
            cube = bp_stack.stack(
                trace,
                t0,
                dt,
                delay,
                sh,
                weight,
                times[0],
                times[-1],
                array["dt_beam"],
                args.step,
                bp_params.NROOT,
                args.window,
                0,
                sampling="nearest", root_only=True,
            )
        fixed, freq = spectral_fields(
            trace,
            t0,
            dt,
            sh,
            weight,
            delay,
            times,
            band,
            args.window,
            args.ref_step,
            mean_delay,
            valid, music_only=True,
        )
        fields = fixed if args.spectral_only else [cube["root"].T, *fixed]
        floors = (len(freq),) if args.spectral_only else (0, len(freq))
        if include_cs:
            from cs_inversion import source_power
            cs, bins, gap = source_power(trace, t0, dt, sh, weight, delay, mean_delay,
                                         valid, times, band, args.window, args.ref_step, getattr(args, "cs_penalty", .6))
            fields.append(cs)
            floors += (0.,)
            cs_diagnostics.append((trial, " ".join(f"{f:.5f}" for f in bins), gap))
        # A noiseless MUSIC point source has a singular peak. Use a finite
        # signed third-root point-source beam for both methods' resolution test.
        footprint_key = (keep.tobytes(), weight.tobytes(), correction)
        if footprint_key not in footprints:
            footprints[footprint_key] = bp_stack.point_source_footprint(
                delay, injection, valid, weight, dt, array["dt_beam"], band, par["tri_width"], bp_params.NROOT
            )
        arf = footprints[footprint_key]
        peakrows, dots, peaks = measure(fields, geometry, times, arf, valid, floors, names)
        lobe_rows, paths, response = radiation_lobes.measure_lobes(
            fields, names, floors, times, geometry, ev, valid, arf, trial
        )
        lobes.extend(lobe_rows)
        outlines.extend(paths)
        point_response.extend(response)
        if getattr(args, "option_media", False) and trial != "high_CCC":
            from comparison_figures import option_pair
            az = array.get("az_center", np.nan) if array["kind"] != "global" else np.nan
            treatments = {}
            for i, method in enumerate(names):
                rows = [dict(zip(radiation_lobes.HEADER,r,strict=True)) for r in lobe_rows
                        if r[1] == method and r[3] == .5]
                t,x,y,h = np.array([[float(r[k]) for r in rows] for k in
                                    ("source_time_s","east_km","north_km","relative_height")])
                ok = (h >= .05) & np.array([not int(r["touches_boundary"]) and r["rival_fraction"] < .8 for r in rows])
                excess = np.where(valid, np.maximum(fields[i]-floors[i],0),0)
                treatments[method] = (excess,peaks[method],(t,x,y,h,ok),az)
            contrasts = {
                "std_equal": [("BP_trace_policy","third_root_BP","common","BP trace policy","MUSIC trace policy"),
                              ("MUSIC_trace_policy","MUSIC","common","BP trace policy","MUSIC trace policy")],
                "std_density": [("MUSIC_station_weights","MUSIC","std_equal","Equal weights","Density weighted")],
                "peak_equal": [("BP_station_weights","third_root_BP","common","Density weighted","Equal weights")],
                "ordinary": [("BP_slowness","third_root_BP","common","Aftershock calibration","Ordinary P times"),
                             ("MUSIC_slowness","MUSIC","common","Aftershock calibration","Ordinary P times")],
            }
            for key,method,other,first,second in contrasts.get(trial, []):
                panels = [(first, *option_trials[other][method]), (second, *treatments[method])]
                if trial == "ordinary":
                    panels.reverse()  # Put ordinary times on the left and the tested correction on the right.
                option_pair(out, f"{prefix}_{key}", ev, args.array, method, geometry, valid, band, times,
                            panels, len(sid), not args.no_movie)
            if trial in {"common","std_equal"}:
                option_trials[trial] = treatments
        peaks_rows.extend((trial, *r) for r in peakrows)
        counts.extend((trial, *r) for r in dots)
        if not args.spectral_only:
            from itertools import combinations
            for ia, ib in combinations(range(len(names)), 2):
                pairs = compare_pair(fields[ia], fields[ib], peaks[names[ia]], peaks[names[ib]],
                                     geometry, times, valid)
                differences.extend((trial, names[ia], trial, names[ib], *r) for r in pairs)
        if trial == "common":
            base_fields, base_peaks, base_valid = fields, peaks, valid
            if not args.spectral_only:
                total = np.where(valid, fields[0], 0).sum(axis=0)
                clutter = float((total[valid] > bp_params.CLUTTER_LEVEL * total.max()).mean())
                # The same on the part of the map that is drawn, and the share near the maximum.
                inside = (valid & (glat >= drawn_bounds[2]) & (glat <= drawn_bounds[3])
                          & (glon >= drawn_bounds[0]) & (glon <= drawn_bounds[1]))
                small = total[inside]
                shares = {
                    "clutter_drawn_map_percent": (small > bp_params.CLUTTER_LEVEL * small.max()).mean(),
                    "above_80_percent_level_percent": (total[valid] > 0.8 * total.max()).mean(),
                    "above_80_percent_level_drawn_map_percent": (small > 0.8 * small.max()).mean(),
                }
                if os.environ.get("RUPTURE_KEEP_MAPS"):
                    # Private copies for reviews of the map size and for the deconvolution, not part of the results.
                    store = Path(os.environ["RUPTURE_KEEP_MAPS"])
                    store.mkdir(parents=True, exist_ok=True)
                    np.savez_compressed(
                        store / (prefix + ".npz"), lat=lat, lon=lon, drawn=drawn_bounds,
                        bp=(total / total.max()).reshape(len(lat), len(lon)).astype("f2"),
                        arf=(arf / arf.max()).reshape(len(lat), len(lon)).astype("f2"))
                    part = np.arange(0, trace.shape[1], max(1, int(round(0.1 / dt))))
                    (store / "waves").mkdir(exist_ok=True)
                    np.savez_compressed(
                        store / "waves" / (prefix + ".npz"), drawn=drawn_bounds, traces=trace[:, part].astype("f4"),
                        t=t0 + dt * part, shift=sh, station_lat=slat[keep], station_lon=slon[keep],
                        stations=sid, weight=weight)
            if getattr(args, "deconvolve", False) and not args.spectral_only and args.array != "GLOBAL_LF":
                # The sources that remain when the smearing of the array is taken out of the BP image.
                import deconvolution

                part = np.arange(0, trace.shape[1], max(1, int(round(deconvolution.DT / dt))))
                found = deconvolution.sources(
                    {k: float(ev[k]) for k in ("lat", "lon", "depth", "mag")}, trace[:, part], t0 + dt * part,
                    np.asarray(sh), weight, slat[keep], slon[keep], drawn_bounds, table, band)
                rows = found["dots"]
                write_table(
                    out / (prefix + "_deconvolved.tsv"),
                    ("source_time_s", "latitude", "longitude", "east_km", "north_km", "relative_strength",
                     "station_agreement", "kept"),
                    [(f"{q[2]:g}", f"{ev['lat'] + q[1] / deconvolution.KM:.3f}",
                      f"{ev['lon'] + q[0] / deconvolution.KM / np.cos(np.radians(ev['lat'])):.3f}",
                      f"{q[0]:.0f}", f"{q[1]:.0f}", f"{q[3]:.3f}", f"{q[4]:.2f}", int(k))
                     for q, k in zip(rows, found["keep"], strict=True)])
                deconvolved = [("deconvolution_smearing_radius_km", f"{found['radius']:.1f}"),
                               ("deconvolution_spacing_km", f"{found['spacing']:g}"),
                               ("deconvolution_stations", found["stations"])]
            if getattr(args, "save_fields", False):
                # The maps summed over the rupture and the P waves, for publication figures.
                shown = [np.where(valid, np.maximum(f - floor, 0), 0).sum(axis=0).reshape(len(lat), len(lon)).astype("f4")
                         for f, floor in zip(fields, floors, strict=True)]
                part = np.arange(0, trace.shape[1], max(1, int(round(0.1 / dt))))
                np.savez_compressed(
                    out / (prefix + "_fields.npz"), lat=lat, lon=lon, valid=valid.reshape(len(lat), len(lon)),
                    drawn=drawn_bounds, names=list(names), point_source=arf.reshape(len(lat), len(lon)).astype("f4"),
                    **dict(zip(names, shown, strict=True)), traces=trace[:, part].astype("f4"), t=t0 + dt * part,
                    shift=sh, station_lat=slat[keep], station_lon=slon[keep], stations=sid, weight=weight,
                )
            if not args.no_media:
                from plot_paired_imaging import products

                full = geometry, fields, peaks, valid, arf
                geometry, fields, peaks, valid, arf = trim_for_drawing(
                    geometry, drawn_bounds, fields, peaks, valid, arf
                )
                products(
                    out,
                    prefix,
                    ev,
                    args.array,
                    geometry,
                    times,
                    fields,
                    peaks,
                    valid,
                    len(freq),
                    sid,
                    slat[keep],
                    slon[keep],
                    trace,
                    t0,
                    dt,
                    sh,
                    (section_cc if section_cc is not None else cc)[keep],
                    band,
                    correction,
                    cc_window=cc_window, names=names, make_movie=not args.no_movie, footprint=arf, region=array.get("region"), zoom_padding=getattr(args, "movie_zoom_padding", .5),
                )
                geometry, fields, peaks, valid, arf = full
        else:
            for i, name in enumerate(names):
                pairs = compare_pair(
                    base_fields[i],
                    fields[i],
                    base_peaks[name],
                    peaks[name],
                    geometry,
                    times,
                    valid & base_valid,
                )
                differences.extend(("common", name, trial, name, *r) for r in pairs)
        print(
            args.event,
            args.array,
            trial,
            len(sid),
            "stations",
            len(times),
            "source times",
            flush=True,
        )
    if cs_diagnostics:
        write_table(out / (prefix + "_CS_solver.tsv"), ("trial", "frequencies_Hz", "maximum_relative_dual_gap"), cs_diagnostics)
    write_table(out / (prefix + "_lobes.tsv"), radiation_lobes.HEADER, lobes)
    write_table(out / (prefix + "_outlines.tsv"), radiation_lobes.OUTLINE, outlines)
    write_table(out / (prefix + "_point_response.tsv"),
                ("trial", "east_km", "north_km", "touches_boundary"), point_response)
    write_table(
        out / (prefix + "_stations.tsv"),
        (
            "trial",
            "station",
            "latitude",
            "longitude",
            "aligned_P_shift_s",
            "polarity",
            "first_P_CCC",
            "normalization",
            "start_s",
            "end_s",
            "amplitude_divisor",
            "weighting",
            "weight",
            "fraction_of_array_weight",
            *(("record_section_CCC",) if section_cc is not None else ()),
        ),
        stations,
    )
    write_table(
        out / (prefix + "_peaks.tsv"),
        (
            "trial",
            "method",
            "source_time_s",
            "latitude",
            "longitude",
            "raw_max",
            "height",
            "relative_height",
            "relative_raw_max",
            "edge",
            "isolated",
            "half_height_lobes",
            "main_lobe_cells",
            "arf_overlap",
            "assessment",
        ),
        peaks_rows,
    )
    write_table(
        out / (prefix + "_thresholds.tsv"),
        ("trial", "method", "threshold", "raw_above", "above", "isolated_above", "source_times"),
        counts,
    )
    write_table(
        out / (prefix + "_comparisons.tsv"),
        (
            "first_trial",
            "first_method",
            "second_trial",
            "second_method",
            "source_time_s",
            "separation_km",
            "spatial_spearman",
            "top_decile_jaccard",
            "first_relative_height",
            "second_relative_height",
            "both_interior",
            "both_isolated",
        ),
        differences,
    )
    write_table(
        out / (prefix + "_settings.tsv"),
        ("quantity", "value"),
        [
            ("event", directory),
            ("methods", ", ".join(names)),
            ("bp_stacking_root", bp_params.NROOT),
            ("cs_penalty_per_station", getattr(args,"cs_penalty",.6) if include_cs else "unused"),
            ("band_Hz", str(band)),
            ("fourier_bins_Hz", ",".join(f"{v:g}" for v in freq)),
            ("observed_first_P_from_aligned_prediction_s", array["first_P_s"]),
            ("clock", "catalog origin and full-array mean differential P time"),
            ("depth_km", ev["depth"]),
            ("spacing_km", args.spacing_km),
            ("minimum_station_spacing_km", args.station_spacing_km),
            ("first_P_CCC_window_s", " ".join(f"{value:g}" for value in selection_window)
             if selection_window is not None else "not recorded"),
            *([("record_section_CCC_window_s", " ".join(f"{value:g}" for value in cc_window))]
              if section_cc is not None else []),
            ("travel_time_model", par.get("ttmodel", "iasp91")),
            ("bounds_lon_lat", f"{drawn_lon[0]} {drawn_lon[-1]} {drawn_lat[0]} {drawn_lat[-1]}"),
            ("calculated_bounds_lon_lat", f"{lon[0]} {lon[-1]} {lat[0]} {lat[-1]}"),
            ("clutter_percent", "unused" if clutter is None else f"{100 * clutter:.1f}"),
            *((key, f"{100 * float(value):.1f}") for key, value in shares.items()),
            ("point_source_response", "time-integrated signed third-root BP (N = 3), observed station weights"),
            ("point_source_triangle_width_s", par["tri_width"]),
            ("waveform_dt_s", dt),
            ("absolute_beam_dt_s", "unused" if args.spectral_only else array["dt_beam"]),
            ("window_s", args.window),
            ("source_step_s", args.step),
            ("comparison_movie_layouts", "four" if not (args.no_movie or args.no_media or args.spectral_only) else "none"),
            ("movie_zoom_padding", getattr(args,"movie_zoom_padding",.5)),
            ("source_start_s", times[0]),
            ("accepted_stations", int(prekeep.sum())),
            ("minimum_first_P_CCC", threshold),
            ("reference_window_step_s", args.ref_step),
            ("source_end_s", times[-1]),
            ("requested_source_end_s", end),
            ("neighbor_radius_km", opt["weight_radius_km"]),
            ("skipped_trials", " | ".join(skipped) or "none"),
            ("sebp_input", Path(opt["sebp_table"]).name if opt["sebp_table"] else "none"),
            ("primary_travel_times", "Aftershock-calibrated" if opt["sebp_table"] else "Ordinary 1-D P times"),
            ("calibration_assessment", calibration_note),
            *deconvolved,
        ],
    )

    if (opt["sebp_table"] and opt["auto_sebp_dir"] and not (args.no_media or args.spectral_only)
            and any(v[0] == "ordinary" for v in trials)):
        from bp_plots import array_name
        from plot_event_calibration import draw, withheld_file
        checks = withheld_file(opt["sebp_table"], opt["auto_sebp_dir"], ev["id"], args.array)
        peaks = out / (prefix + "_peaks.tsv")
        title = f"{str(ev['time'])[:10]} M{ev['mag']:.1f} " + bp_params.event_place(ev["time"], ev.get("place") or ev["id"])
        draw(out / (prefix + "_mainshock_and_calibration"), ev, args.array, title,
             array.get("region") or array_name(args.array), int(prekeep.sum()), peaks, peaks, checks)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "event", help="Gorkha, Tohoku, Wenchuan, Wharton or a catalog event directory name"
    )
    p.add_argument("array", help="Array code printed on the event page")
    p.add_argument(
        "--project", type=Path, default=ROOT.parent, help="Directory containing data/ and results/"
    )
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--event-dir", type=Path, help="Directory containing a new earthquake's alignment.json")
    p.add_argument("--data-dir", type=Path, help="Directory containing this earthquake's waveforms and responses")
    p.add_argument("--station-spacing-km", type=float, default=bp_params.MIN_STATION_SPACING_KM, help="Minimum separation between accepted stations, in km")
    p.add_argument("--spacing-km", type=float, default=2., help="Horizontal sampling of the source grid in km")
    p.add_argument("--frequency-band", type=float, nargs=2, metavar=("LOW_HZ", "HIGH_HZ"),
                   help="Refilter original records and refine the first-P shifts in this passband")
    p.add_argument("--cs-penalty", type=float, default=.6, help="CS penalty as a fraction of summed station weights")
    p.add_argument("--wphase-table",type=Path,help="Locally calculated W-phase moment magnitudes for the movie titles")
    p.add_argument("--published-shifts", action="store_true", help="Use the selected stations and their signed P shifts from a published common-trial roster")
    p.add_argument("--bp-root-comparison", action="store_true", help="Compare signed BP roots 1, 2 and 3 on the same records and grid")
    p.add_argument("--movie-zoom-padding", type=float, default=.5, help="Fraction of the radius around all three rupture tracks added on each side of the zoomed maps")
    p.add_argument("--include-cs", action="store_true", help="also solve for sparse P sources on the common station set and source grid")
    p.add_argument("--spectral-only", action="store_true", help="Compute MUSIC only")
    p.add_argument("--no-movie", action="store_true", help="Write the figures and omit the movie")
    p.add_argument("--input-cache", type=Path, help=argparse.SUPPRESS)
    p.add_argument(
        "--station-list",
        type=Path,
        help="Tab-separated accept list with a station column (full channel ID)",
    )
    p.add_argument(
        "--min-ccc",
        type=float,
        default=0.0,
        help="Optional minimum signed broadband first-P CCC after original selection",
    )
    p.add_argument(
        "--matrix",
        action="store_true",
        help="Compare all four weighting/normalization combinations, CCC >= 0.85 and supplied calibration",
    )
    p.add_argument(
        "--step", type=float, default=1.0, help="Spacing of reported source times in seconds"
    )
    p.add_argument(
        "--ref-step",
        type=float,
        default=1.0,
        help="Spacing of spectral windows before conversion to source time",
    )
    p.add_argument(
        "--window", type=float, default=None, help="Length of the analysis window in seconds"
    )
    p.add_argument(
        "--bounds",
        nargs=4,
        type=float,
        metavar=("WEST", "EAST", "SOUTH", "NORTH"),
        help="Signed extents from hypocenter in km",
    )
    p.add_argument("--start", type=float, default=-10., help="First source time relative to origin (s)")
    p.add_argument("--end", type=float, help="Last source time in seconds")
    p.add_argument("--no-media", action="store_true", help="Write numerical results only")
    p.add_argument("--save-fields", action="store_true",
                   help="Also save the maps summed over the rupture and the aligned P waves as NumPy arrays")
    p.add_argument("--deconvolve", action="store_true",
                   help="Also take the smearing of the array out of the BP image and write the sources that remain")
    p.add_argument("--slowness-only", action="store_true", help="Compare ordinary and tested calibrated P times with fixed station weights")
    p.add_argument("--option-media", action="store_true",
                   help="draw paired figures and movies for each station treatment and the supplied correction")
    imaging_options.add_options(p, "bp")
    run(p.parse_args())
