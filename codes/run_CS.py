"""Image a rupture with compressive sensing, third-root BP and MUSIC on common P records."""

import argparse
import csv
from pathlib import Path

import bp_stack
import bp_params
import numpy as np
from compare_imaging import write_table
from cs_inversion import sparse_sources
from cs_records import CASES, catalog_origin, prepare
from scipy.signal.windows import tukey


BANDS = ("HF", "LF", "wide", "published-HF", "published-LF", "music-HF")


def comparison_band(name, array, label, reference=False):
    """Choose the regional P band or reproduce the band used in a published CS study."""
    if label == "music-HF":
        return (0.5, 1.), 10.
    published = reference or label.startswith("published-")
    if label.endswith("LF"):
        if name == "Tohoku":
            return ((0.05, 0.2), 20.) if published else ((0.1, 0.2), 30.)
        return (0.08, 0.5), 14.
    if published:
        return (0.5, 1.), 8.
    if label != "wide" and (name, array) in {("Wharton", "AU_az120"), ("Wenchuan", "AK_az020")}:
        return (0.2, 0.6), 12.
    return (0.3, 1.), 10.


def read_case(
    project, cache, name, array, band_name, reference=False, fast=False, end_s=None, trace_policy="bp", station_weights=None,
    corrections="auto", calibration_dir=None
):
    """Read the frozen observations, align P once and build iasp91 differential times."""
    event, bounds, end, _ = CASES[name]
    ev = catalog_origin(project, name)
    if end_s is not None:
        if not 0 < end_s <= end:
            raise ValueError(f"Choose an end time between 0 and {end} s for {name}")
        end = end_s
    folder = prepare(project, name, array, cache, reference=reference)
    with (folder / "input.tsv").open() as f:
        info = next(csv.DictReader(f, delimiter="\t"))
    with (folder / "stations.tsv").open() as f:
        stations = list(csv.DictReader(f, delimiter="\t"))
    slat, slon, shift = np.array(
        [[float(r[k]) for r in stations] for k in ("latitude", "longitude", "shift_s")]
    )
    dt, t0 = float(info["dt_s"]), float(info["start_s"])
    raw = np.load(folder / "records.npy", mmap_mode="r")
    band, width = comparison_band(name, array, band_name, reference)
    step_x = step_y = 4.0 if fast else 2.0
    if reference and name == "Tohoku":
        ev = dict(ev, lat=38.30, lon=142.50, depth=19.7)
        bounds = (-216, 216, -160, 160)
        step_x, step_y = 6.0, 4.0
    elif reference and name == "Illapel":
        step_x = step_y = 6.0
    # The Tohoku reference calculation uses the published 0.5–4 Hz prefilter.
    # For the common-method suite all three methods use the named passband.
    limits = (
        (0.5, 4.0) if reference and name == "Tohoku" and band_name == "HF" else band
    )
    trace = bp_stack.bandpass(raw, dt, *limits, poles=2)
    axis = t0 + np.arange(trace.shape[1]) * dt
    rejected = []
    selection_window = None
    if not reference:
        from compare_first_p import select_first_p

        # The P time in Yin's aligned record is already on the corrected archive clock.
        onset = float(info["first_P_s"]) if "first_P_s" in info else None
        state_path = project / "results/backprojection" / event / "render-state.json"
        bp_norm_end = None
        if state_path.is_file() and not (name == "Tohoku" and array == "NA_az040"):
            import json

            for entry in json.loads(state_path.read_text())["arrays"]:
                if entry["name"] == array:
                    onset = float(entry["first_P_s"])
                    bp_norm_end = entry.get("norm_win_end")
                    break
        if name == "Tohoku" and array == "NA_az040":
            onset = 0.0
        elif onset is None:
            # Older prepared input tables omitted the array's first-P time.
            from run_rupture_imaging import distributed_file

            roster = distributed_file(
                "validation/compressive-sensing",
                "rupture_imaging_csbp",
                "reference_record_files.tsv",
            )
            with roster.open() as f:
                onset = next(
                    float(r["first_P_s"])
                    for r in csv.DictReader(f, delimiter="\t")
                    if r["event"] == name and r["array"] == array
                )
        final, cc, snr, keep, selection_window = select_first_p(
            trace, t0, dt, shift, band, onset
        )
        from bp_data import spaced_stations
        import bp_params
        station_ids = np.array([r["station"] for r in stations])
        quality = keep.copy()
        keep = spaced_stations(slat, slon, station_ids, keep, cc, snr, bp_params.MIN_STATION_SPACING_KM)
        for i, row in enumerate(stations):
            row.update(
                input_shift_s=float(shift[i]),
                shift_s=float(final[i]),
                first_P_CCC=float(cc[i]),
                peak_SNR=float(snr[i]),
            )
            if not keep[i]:
                rejected.append(
                    (
                        row["station"],
                        cc[i],
                        snr[i],
                        "within 10 km of a better correlated station" if quality[i] else
                        "SNR < 2" if snr[i] < 2 else "first-P CCC < 0.55",
                    )
                )
        if keep.sum() < 4:
            raise ValueError(
                f"Only {keep.sum()} stations pass SNR and first-P correlation in {band}"
            )
        stations = [row for i,row in enumerate(stations) if keep[i]]
        trace, shift, slat, slon = trace[keep], final[keep], slat[keep], slon[keep]
    trace = np.array(
        [np.interp(axis + s, axis, row) for s, row in zip(shift, trace, strict=True)],
        dtype="f4",
    )
    # Retain the original CS amplitude convention only for published-code controls.
    # Catalog BP normalizes to early P. Use the same divisor for all three methods.
    norm_end = end if reference else (float(bp_norm_end or info.get("norm_win_end") or max(10., onset + 8.)))
    start_norm = 0. if not reference and trace_policy == "music" else -5.
    if start_norm == 0:
        norm_end = 30.
    window = (axis >= start_norm) & (axis <= norm_end)
    divisor = np.std(trace[:,window],axis=1) if start_norm == 0 else np.max(np.abs(trace[:,window]),axis=1)
    if np.any(divisor <= 0):
        raise ValueError("Accepted P record has zero amplitude in its normalization window")
    trace /= divisor[:,None]
    west, east, south, north = bounds
    east_km = step_x * np.arange(np.ceil(west / step_x), np.floor(east / step_x) + 1)
    north_km = step_y * np.arange(np.ceil(south / step_y), np.floor(north / step_y) + 1)
    lat = ev["lat"] + north_km / 111.195
    lon = ev["lon"] + east_km / (111.195 * np.cos(np.deg2rad(ev["lat"])))
    xx, yy = np.meshgrid(lon, lat)
    glat, glon = yy.ravel(), xx.ravel()
    table = bp_stack.tt_table(
        ev["depth"], cache_dir=project / "data/backprojection" / event
    )
    delay = bp_stack.time_shifts(glat, glon, slat, slon, ev["lat"], ev["lon"], *table)[
        0
    ]
    import sebp
    import bp_params
    ids = [r["station"] for r in stations]
    scheme = "equal" if reference else station_weights or ("density" if trace_policy=="bp" else "equal")
    weights = np.ones(len(ids)) if scheme=="equal" else bp_stack.station_weights(slat, slon, bp_params.WEIGHT_DIST_KM)
    correction, calibration = (None, "Published method control")
    if not reference and not fast and corrections != "none":
        correction, calibration = sebp.tested_table(event,array,ids,band,calibration_dir or project / "data/calibrations")
    elif not reference:
        calibration = "Ordinary iasp91 P times"
    # Keep the origin clock of the unperturbed model in both treatments.
    valid = np.isfinite(delay).all(axis=1)
    mean = np.zeros(len(glat))
    mean[valid] = delay[valid].mean(axis=1)
    sebp.apply_table(delay,glat,glon,ev,array,ids,correction)
    azimuths = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)[1]
    az = float(np.degrees(np.angle(np.exp(1j * np.radians(azimuths)).mean())) % 360)
    # Windows whose samples would extend past either record end are unavailable.
    time_step = 2. if reference else 1.
    first = 0. if reference else -10.
    low = max(
        time_step * np.floor((first + mean[valid].min()) / time_step) - time_step,
        time_step * np.ceil((axis[0] - min(shift) + width / 2) / time_step),
    )
    high = min(
        time_step * np.ceil((end + mean[valid].max()) / time_step) + time_step,
        time_step * np.floor((axis[-1] - max(shift) - width / 2) / time_step),
    )
    clock = np.arange(low, high + 0.1, time_step)
    times = np.arange(first, end + 0.1, time_step)
    if len(times) < 2:
        raise ValueError("The requested span must contain at least two source times")
    return {
        "ev": ev,
        "stations": stations,
        "weights": weights, "reference": reference, "calibration": calibration, "calibration_file": Path(correction).name if correction else "none",
        "norm_end": norm_end, "norm_start": start_norm, "weight_scheme":scheme,
        "trace": trace,
        "dt": dt,
        "t0": t0,
        "clock": clock,
        "times": times,
        "band": band,
        "width": width,
        "lat_vec": lat,
        "lon_vec": lon,
        "glat": glat,
        "glon": glon,
        "valid": valid,
        "mean": mean,
        "delay": delay,
        "az": az,
        "azimuths": azimuths,
        "spacing": (step_x, step_y),
        "origin": info["source"],
        "band_name": band_name,
        "rejected": rejected,
        "selection_window": selection_window,
    }


def spectra(p):
    """Yin's 20% Tukey taper, inclusive endpoints, zero padding and median spectral amplitude."""
    n = round(p["width"] / p["dt"]) + 1
    size = 1 << (n - 1).bit_length()
    f = np.fft.rfftfreq(size, p["dt"])
    use = (f > p["band"][0] + 1e-7) & (f < p["band"][1] - 1e-7)
    taper = tukey(n, 0.2)
    phases = []
    amplitudes = []
    spectra_raw = []
    for center in p["clock"]:
        start = round((center - p["width"] / 2 - p["t0"]) / p["dt"])
        waves = p["trace"][:, start : start + n] * taper
        peak = np.max(abs(waves), axis=1)
        v = np.fft.rfft(waves, size)[:, use]
        amplitude = abs(v)
        gain = np.divide(peak.max(), peak, out=np.zeros(len(peak)), where=peak > 0)
        phases.append(
            np.divide(v, amplitude, out=np.zeros_like(v), where=amplitude > 0)
        )
        amplitudes.append(np.median(amplitude * gain[:, None], axis=0))
        spectra_raw.append(v.T[:, :, None])
    return (
        f[use],
        np.asarray(phases, dtype="c8").transpose(2, 1, 0),
        np.asarray(amplitudes).T,
        spectra_raw,
    )


def solve(p, out, fraction, only_centers=None):
    """Fit each frequency separately. Store only nonzero sources and scalar diagnostics."""
    freq, obs, scale, _ = spectra(p)
    good = np.flatnonzero(p["valid"])
    delay = p["delay"][good]
    n = len(p["stations"])
    weight = p["weights"] / np.mean(p["weights"])
    sources = []
    checks = []
    holdouts = []
    order = np.argsort(p["azimuths"], kind="stable")
    test = np.zeros(n, bool)
    test[order[::5]] = True
    indices = (
        np.arange(len(p["clock"]))
        if only_centers is None
        else np.flatnonzero(np.isin(p["clock"], only_centers))
    )
    for fi, f in enumerate(freq):
        h = np.ascontiguousarray(np.exp((2j * np.pi * f) * delay) * weight, dtype="c8")
        d = np.ascontiguousarray(obs[fi][:, indices])
        corr = h @ d
        fit_h = np.ascontiguousarray(h[:, ~test])
        hold_h = h[:, test]
        for iw, j in enumerate(indices):
            u = p["clock"][j]
            data = weight * d[:, iw]
            ix, x, gap = sparse_sources(h, data, corr[:, iw], fraction)
            grid = good[ix]
            q = x * scale[fi, j]
            checks.append(
                (u, f, len(ix), float(abs(corr[:, iw]).max() / n), gap, scale[fi, j])
            )
            sources.extend(
                (u, u - p["mean"][k], f, k, p["glat"][k], p["glon"][k], v.real, v.imag)
                for k, v in zip(grid, q, strict=True)
            )
            if u in (10, 30, 60, 90):
                dd = data[~test]
                # The L1 residual is weighted; its zero-source subgradient uses unit phase.
                ci, xx, _ = sparse_sources(fit_h, dd, fit_h @ d[~test, iw], fraction * weight[~test].mean())
                prediction = hold_h[ci].conj().T @ xx
                error = np.abs(data[test] - prediction).sum() / np.abs(data[test]).sum()
                holdouts.append((u, f, len(dd), test.sum(), len(ci), error))
        print(f"{out.name} {f:.3f} Hz complete", flush=True)
    write_table(
        out / "sources.tsv",
        (
            "aligned_P_s",
            "source_s",
            "frequency_Hz",
            "grid_index",
            "latitude",
            "longitude",
            "real",
            "imag",
        ),
        sources,
    )
    write_table(
        out / "solver.tsv",
        (
            "aligned_P_s",
            "frequency_Hz",
            "nonzero_cells",
            "max_phase_coherence",
            "relative_dual_gap",
            "spectral_scale",
        ),
        checks,
    )
    write_table(
        out / "withheld.tsv",
        (
            "aligned_P_s",
            "frequency_Hz",
            "n_fit",
            "n_withheld",
            "nonzero_cells",
            "relative_L1_error",
        ),
        holdouts,
    )
    write_table(
        out / "stations.tsv",
        tuple(p["stations"][0]),
        [r.values() for r in p["stations"]],
    )
    write_table(out / "rejected_stations.tsv", ("station", "first_P_CCC", "peak_SNR", "reason"), p["rejected"])
    write_table(
        out / "settings.tsv",
        ("parameter", "value"),
        [
            ("event", p["ev"]["id"]),
            ("source", p["origin"]),
            ("latitude", p["ev"]["lat"]),
            ("longitude", p["ev"]["lon"]),
            ("depth_km", p["ev"]["depth"]),
            ("n_stations", n),
            ("bp_stacking_root", bp_params.NROOT),
            ("station_weights","equal" if p["weight_scheme"]=="equal" else "density weighted, 250 km"),
            ("minimum_station_spacing_km","published station list" if p["reference"] else 10),
            ("normalization_window_s",f"{p['norm_start']:g} {p['norm_end']:g}"),
            ("travel_time_correction",p["calibration"]),
            ("sebp_input", p["calibration_file"]),
            ("sample_Hz", round(1 / p["dt"])),
            ("band_Hz", " ".join(map(str, p["band"]))),
            ("frequencies_Hz", " ".join(f"{x:.6f}" for x in freq)),
            ("window_s", p["width"]),
            ("step_s", float(p["clock"][1]-p["clock"][0])),
            ("first_source_s", p["times"][0]),
            ("first_P_CCC_window_s", " ".join(map(str, p["selection_window"] or []))),
            ("reported_source_step_s", float(p["times"][1] - p["times"][0])),
            ("grid_km_east_north", " ".join(map(str, p["spacing"]))),
            ("lambda_per_station", fraction),
            ("n_aligned_windows", len(indices)),
        ],
    )


def suite_command(args, parser):
    """Run the published three-method comparison from the project's master command."""
    from cs_figures import compare, input_figure
    from run_rupture_imaging import catalog_event

    if any(
        v is not None
        for v in (
            args.origin,
            args.latitude,
            args.longitude,
            args.depth,
            args.magnitude,
            args.name,
        )
    ):
        parser.error(
            "The CS comparison currently takes --example or a suite earthquake with --event"
        )
    if (
        args.matrix
        or args.option_media
        or args.sebp_table
        or args.corrections not in (None, "none", "auto")
    ):
        parser.error(
            "Use --method compare for a treatment matrix or explicit station slowness table"
        )
    if not args.example and not args.event:
        parser.error("Choose --example or --event for CS")
    if args.example:
        name = "Tohoku"
    else:
        name = next((n for n in CASES if n.casefold() == args.event.casefold()), None)
        if not name:
            try:
                event = catalog_event(args.event)["event_name"]
            except ValueError as e:
                parser.error(str(e))
            name = next((n for n in CASES if CASES[n][0] == event), None)
        if not name:
            parser.error("CS reference earthquakes: " + ", ".join(CASES))
    arrays = ["NA_az040"] if args.example else CASES[name][3]
    if args.array:
        arrays = [
            a
            for a in arrays
            if a.split("_")[0] == {"Alaska": "AK"}.get(args.array, args.array)
        ]
    if args.azimuth is not None:
        if not 0 <= args.azimuth <= 360 or not 0 < args.azimuth_width <= 180:
            parser.error(
                "Choose an azimuth in 0–360 degrees and a positive half-width up to 180 degrees"
            )
        arrays = [
            a
            for a in arrays
            if abs((int(a.split("az")[1]) - args.azimuth + 180) % 360 - 180)
            <= args.azimuth_width
        ]
    if not arrays:
        parser.error(
            "No suite array matches. Available arrays: " + ", ".join(CASES[name][3])
        )
    band = args.cs_band or "HF"
    fraction = 0.6 if args.cs_penalty is None else args.cs_penalty
    if not 0 < fraction < 1:
        parser.error("CS penalty fraction must be between zero and one")
    # Keep the default and reduced-damping inversions side by side on the same stations.
    result_label = band if fraction == 0.6 else band + "-lambda" + str(fraction).replace(".", "")
    if band.endswith("LF") and name not in ("Tohoku", "Illapel"):
        parser.error("The published low-frequency comparison covers Tohoku and Illapel")
    project = args.work.resolve()
    cache = project / "cs-input"
    base = (
        args.out.resolve()
        if args.out
        else project / "results" / "compressive-sensing" / name / args.preset
    )
    examples = []
    from reference_records import restore_p

    for array in arrays:
        local = project / "results/backprojection" / CASES[name][0]
        have_catalog_records = (
            (local / "render-state.json").is_file()
            and (local / f"stations_{array}.txt").is_file()
            and (project / "data/backprojection" / CASES[name][0]).is_dir()
            and (name, array) != ("Tohoku", "NA_az040")
        )
        if (
            not (cache / name / array / "input.tsv").is_file()
            and not have_catalog_records
        ):
            restore_p(project, name, array, cache, args.offline)
        p = read_case(
            project,
            cache,
            name,
            array,
            band,
            fast=args.preset == "fast",
            end_s=args.end, trace_policy=args.trace_policy or "bp", station_weights=args.station_weights,
            corrections=args.corrections or "auto", calibration_dir=args.calibration_dir,
        )
        p["band_name"] = result_label
        out = base / array / result_label
        out.mkdir(parents=True, exist_ok=True)
        solve(p, out, fraction)
        compare(p, out, name, array, args.movie)
        examples.append({k:p[k] for k in ("ev","stations","dt","t0","trace","band","selection_window")})
    # Keep the station overview for both primary arrays when adding a single-band test.
    if len(arrays) == len(CASES[name][3]) or not (base / (name + "_station_arrays_and_P.png")).is_file():
        input_figure(name, arrays, project, cache, base, band, examples)
    print(f"Figures, movies and tables: {base}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["solve", "compare"])
    parser.add_argument("event", choices=CASES)
    parser.add_argument("array")
    parser.add_argument("--band", choices=BANDS, default="HF")
    parser.add_argument("--lambda-fraction", type=float, default=0.6)
    parser.add_argument(
        "--reference",
        action="store_true",
        help="Use the published reference grid for Tohoku or Illapel",
    )
    parser.add_argument(
        "--centers",
        type=float,
        nargs="+",
        help="Restrict a solver check to these aligned P windows",
    )
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = read_case(a.project.resolve(), a.cache, a.event, a.array, a.band, a.reference)
    if a.action == "solve":
        solve(p, a.out, a.lambda_fraction, a.centers)
    else:
        from cs_figures import compare

        # The native reference reproduces the published two-second numerical test.
        # All science movies use the one-second comparison grid.
        compare(p, a.out, a.event, a.array, write_movie=not a.reference)


if __name__ == "__main__":
    main()
