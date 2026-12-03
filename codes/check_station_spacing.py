"""Measure how removing neighboring stations changes two observed P-wave sources.

Use a single-array unthinned run made with -minspacing 0 -save-spacing-input.
Compare the global maximum and a separated local maximum at 20–50% of its
power. Select the weaker pulse before thinning, preferring a single half-power
lobe. Recalculate the full 2 km map at each pulse and the adjacent seconds,
including both Hann averaging windows. Refine the source position to 0.5 km.
"""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import bp_data
import bp_metrics
import bp_params
import bp_stack as bp
import numpy as np
from scipy.signal import find_peaks


def reference_pulses(times, field, shape):
    """Choose the strongest source and a distinct local maximum on the unthinned array."""
    peak = field.max(axis=0)
    main = int(peak.argmax())
    maxima = find_peaks(peak)[0]
    usable = [
        j
        for j in maxima
        if times[j] >= 0
        and abs(times[j] - times[main]) >= 5
        and 0.20 <= peak[j] / peak[main] <= 0.50
    ]
    if not usable:
        raise ValueError("No distinct 20–50% secondary maximum on this array")
    secondary = max(usable, key=lambda j: (shape[times[j]] == "isolated", peak[j]))
    return (main, secondary)


def local_scan(
    traces, t0, dt, delay, shift, weight, times, par, win, point_source=False, *, linear=False
):
    """Keep the original beam time origin and both smoothing windows at every output second."""
    full = bp.beam_axis(par["t_start"], par["t_end"], par["dt_beam"], win, par["t_avg"])
    pad = (
        len(bp.hann_weights(win, par["dt_beam"])) // 2
        + len(bp.hann_weights(par["t_avg"], par["dt_beam"])) // 2
        + 2
    )
    first = max(0, int(np.searchsorted(full, times[0])) - pad)
    last = min(len(full), int(np.searchsorted(full, times[-1])) + pad + 1)
    tau = full[first:last]
    data, root, w, stride = bp.prepare_stack_traces(
        traces, dt, weight, full, par["nroot"], "nearest"
    )
    valid = np.isfinite(delay).all(axis=1)
    out = np.zeros((len(delay), len(times)), np.float32)
    nonzero = np.flatnonzero(traces[0]) if point_source else None
    for start in range(0, len(delay), 256):
        block = slice(start, start + 256)
        d = np.where(valid[block, None], delay[block], 0.0).astype(np.float64)
        # Round relative to the same first beam sample as the full event.
        # Integer offsets then select exactly the same samples even at half-sample ties.
        offset = np.floor((d + shift + full[0] - t0) / dt + 0.5) + first * stride
        if point_source:
            summed, signed = bp.point_source_beams(
                data[0],
                root[0],
                offset,
                w,
                stride,
                len(tau),
                int(nonzero[0]),
                int(nonzero[-1]),
            )
        else:
            summed, signed = bp.nearest_beams(data, root, offset, w, stride, len(tau))
        beam = summed if linear else np.sign(signed) * abs(signed) ** par["nroot"]
        beam[~valid[block]] = 0.0
        out[block] = bp.beam_power(
            beam,
            tau,
            times[0],
            times[-1],
            1.0,
            win,
            par["t_avg"],
            beam_interval=full[1] - full[0],
        )[1]
    return out, valid


def refined_peak(field, lat, lon, time, scan, inputs, divisions):
    """Re-scan all coarse cells within two percent of the maximum with a three-cell margin."""
    image = field.reshape(len(lat), len(lon))
    yy, xx = np.where(image >= 0.98 * image.max())
    pad = 3
    while True:
        a, b = max(0, yy.min() - pad), min(len(lat) - 1, yy.max() + pad)
        c, d = max(0, xx.min() - pad), min(len(lon) - 1, xx.max() + pad)
        y = np.linspace(lat[a], lat[b], (b - a) * divisions + 1)
        x = np.linspace(lon[c], lon[d], (d - c) * divisions + 1)
        fine = scan(np.repeat(y, len(x)), np.tile(x, len(y)), np.array([time]), *inputs)
        fine = fine.reshape(len(y), len(x))
        if (
            abs(fine[::divisions, ::divisions] - image[a : b + 1, c : d + 1]).max()
            > 5e-5 * image.max()
        ):
            raise ValueError("Refined replay differs on a shared 2 km grid point")
        i, j = np.unravel_index(fine.argmax(), fine.shape)
        if (
            (i == 0 and a > 0)
            or (i == len(y) - 1 and b < len(lat) - 1)
            or (j == 0 and c > 0)
            or (j == len(x) - 1 and d < len(lon) - 1)
        ):
            pad *= 2
            continue
        return y[i], x[j]


def compare(directory, label, destination, spacings, divisions):
    state = json.loads((directory / "render-state.json").read_text())
    ev, par = state["ev"], state["par"]
    (info,) = [a for a in state["arrays"] if not a.get("dropped")]
    par["dt_beam"] = info.get("dt_beam", par["dt_beam"])
    array, win = info["name"], info["t_win"]
    if info["density_radius_km"] != 0 or par["sampling"] != "nearest":
        raise ValueError("Use a nearest-sample control with spacing disabled")
    inputs = directory / f"spacing_input_{array}.npz"
    if not inputs.exists():
        inputs = directory / "spacing_input.npz"
    with np.load(inputs) as data:
        dat = dict(data)
    tr, t0, dt = dat["traces"], float(dat["t0"]), float(dat["dt"])
    st_lat, st_lon = dat["lat"], dat["lon"]
    with bp.array_products(directory, array, power="root") as cube:
        lat, lon, times, control, arf = [
            cube[k] for k in ("lat_vec", "lon_vec", "tau", "root", "arf_root")
        ]
    with (directory / f"peak-shape_{array}_root.tsv").open() as f:
        shape = {
            float(r["time_s"]): r["assessment"]
            for r in csv.DictReader(f, delimiter="\t")
        }
    selected = reference_pulses(times, control, shape)
    if any(shape[times[j]] != "isolated" for j in selected):
        raise ValueError(
            "A reference pulse lacks an isolated half-power lobe: "
            + str([(times[j], shape[times[j]]) for j in selected])
        )
    print(
        label,
        info["n_used"],
        "stations; control peaks",
        [(times[j], round(control[:, j].max() / control.max(), 3)) for j in selected],
        flush=True,
    )
    reference_fraction = control.max(axis=0) / control.max()
    minimum = find_peaks(-reference_fraction)[0]
    response_t = times[np.argmax(arf.max(axis=0))]
    cache = Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"]
    table = bp.tt_table(ev["depth"], par["ttmodel"], cache)
    glat, glon = np.repeat(lat, len(lon)), np.tile(lon, len(lat))
    delays = bp.time_shifts(glat, glon, st_lat, st_lon, ev["lat"], ev["lon"], *table)[0]
    reference = {}
    station, cc, snr = [dat[k] for k in ("station", "stack_cc", "snr")]
    masks = {
        r: bp_data.spaced_stations(
            st_lat, st_lon, station, np.ones(len(cc), bool), cc, snr, r
        )
        for r in spacings
    }
    dist, az = dat["distance"], dat["azimuth"]
    # Unwrap azimuth at the opposite side of the globe from this array.
    az = info["az_center"] + (az - info["az_center"] + 180.0) % 360.0 - 180.0
    with (destination / f"{label}-stations.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "station",
                "latitude",
                "longitude",
                "distance_deg",
                "azimuth_deg",
                "stack_cc",
                "snr",
            ]
            + [f"used_{r:g}km" for r in spacings]
        )
        for i, sid in enumerate(station):
            w.writerow(
                [
                    sid,
                    *[round(z[i], 5) for z in (st_lat, st_lon, dist, az, cc, snr)],
                    *[int(m[i]) for m in masks.values()],
                ]
            )
    header = [
        "array",
        "spacing_km",
        "stations",
        "dmin_deg",
        "dmax_deg",
        "azmin_deg",
        "azmax_deg",
        "pulse",
        "control_time_s",
        "control_fraction",
        "time_s",
        "dt_s",
        "fixed_shift_km",
        "shifted_peak_km",
        "latitude",
        "longitude",
        "fixed_latitude",
        "fixed_longitude",
        "power_vs_control_global",
        "assessment",
        "arf_major_km",
        "arf_minor_km",
        "observed_window_s",
        "arf_window_s",
    ]
    global_power = control.max()
    point = bp.arf_traces(
        1, tr.shape[1], t0, dt, par["tri_width"], info["fmin"], info["fmax"]
    )

    def fine(ys, xs, seconds, x, ids, shifts, weights):
        local = bp.time_shifts(
            ys, xs, st_lat[ids], st_lon[ids], ev["lat"], ev["lon"], *table
        )[0]
        return local_scan(x, t0, dt, local, shifts, weights, seconds, par, win)[0]

    with (destination / f"{label}-peaks.tsv").open("w") as output:
        write = csv.writer(output, delimiter="\t", lineterminator="\n")
        write.writerow(header)
        for r in spacings:
            mask = masks[r]
            ids = np.flatnonzero(mask)
            # Preserve the original station order for the linear and signed-root sums.
            dT = delays if len(ids) == len(cc) else np.ascontiguousarray(delays[:, ids])
            shifts = dat["shifts"][ids]
            x = tr[ids]
            norm_end = bp.normalization_window(
                x, t0, dt, shifts, -5.0, par["norm_win_end"], win
            )[0]
            x = bp.normalize_traces(x, t0, dt, shifts, -5.0, norm_end)
            weights = bp.station_weights(
                st_lat[ids], st_lon[ids], bp_params.WEIGHT_DIST_KM
            )

            inputs = (x, ids, shifts, weights)

            start = perf_counter()
            response, valid = local_scan(
                point,
                t0,
                dt,
                dT,
                np.zeros(len(ids)),
                weights,
                np.array([response_t]),
                par,
                win,
                True,
            )
            arf_s = perf_counter() - start
            size = bp_metrics.half_max_size(
                response.reshape(len(lat), len(lon)), lat, lon, ev["lat"], ev["lon"]
            )
            for name, j in zip(("strongest", "secondary"), selected):
                # Compare the same source pulse; separate nearby pulses at their
                # intervening minimum. Never count a window endpoint as a timed maximum.
                lower, upper = max(0, j - 5), min(len(times) - 1, j + 5)
                left, right = minimum[minimum < j], minimum[minimum > j]
                if len(left):
                    lower = max(lower, left[-1])
                if len(right):
                    upper = min(upper, right[0])
                window = times[lower : upper + 1]
                start = perf_counter()
                power, valid = local_scan(
                    x, t0, dt, dT, shifts, weights, window, par, win
                )
                observed_s = perf_counter() - start
                if r == 0:
                    err = (
                        abs(power - control[:, lower : upper + 1]).max()
                        / control[:, j].max()
                    )
                    if err > 5e-5:
                        raise ValueError(f"Control replay failed, relative error {err}")
                curve = power.max(axis=0)
                k0 = j - lower
                peaks = find_peaks(curve)[0]
                k = max(peaks, key=lambda k: curve[k]) if len(peaks) else None
                y0, x0 = refined_peak(
                    power[:, k0], lat, lon, times[j], fine, inputs, divisions
                )
                y, xloc = (
                    (np.nan, np.nan)
                    if k is None
                    else (y0, x0)
                    if k == k0
                    else refined_peak(
                        power[:, k], lat, lon, window[k], fine, inputs, divisions
                    )
                )
                if r == 0:
                    if k != k0:
                        raise ValueError(
                            "Short control picks a different local maximum"
                        )
                    reference[name] = (y0, x0)

                assessment = (
                    "no local maximum in control pulse window"
                    if k is None
                    else bp_metrics.isolated_power_peaks(
                        power[:, k : k + 1], response, (len(lat), len(lon)), 0.05, valid
                    )[1][0][3]
                )
                vals = [
                    array,
                    r,
                    len(ids),
                    dist[ids].min(),
                    dist[ids].max(),
                    az[ids].min(),
                    az[ids].max(),
                    name,
                    times[j],
                    control[:, j].max() / global_power,
                    np.nan if k is None else window[k],
                    np.nan if k is None else window[k] - times[j],
                    bp.KM_PER_DEG * bp.dist_az(*reference[name], y0, x0)[0],
                    bp.KM_PER_DEG * bp.dist_az(*reference[name], y, xloc)[0],
                    y,
                    xloc,
                    y0,
                    x0,
                    np.nan if k is None else curve[k] / global_power,
                    assessment,
                    size["major_km"],
                    size["minor_km"],
                    observed_s,
                    arf_s,
                ]
                write.writerow(
                    [
                        round(float(v), 5) if isinstance(v, (float, np.floating)) else v
                        for v in vals
                    ]
                )
                output.flush()
            print(label, r, "km", len(ids), "stations", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("label")
    p.add_argument("destination", type=Path)
    p.add_argument(
        "--spacing", type=float, nargs="+", default=[200, 100, 50, 30, 20, 10, 5, 2, 1]
    )
    p.add_argument(
        "--subdivisions",
        type=int,
        default=4,
        help="subintervals in each 2 km grid cell",
    )
    a = p.parse_args()
    if a.subdivisions < 1 or any(v < 0 or not np.isfinite(v) for v in a.spacing):
        p.error("Use positive subdivisions and finite, nonnegative station spacings")
    a.destination.mkdir(parents=True, exist_ok=True)
    compare(
        a.directory,
        a.label,
        a.destination,
        [0.0, *sorted(set(a.spacing) - {0.0}, reverse=True)],
        a.subdivisions,
    )


if __name__ == "__main__":
    main()
