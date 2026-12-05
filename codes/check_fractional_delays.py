"""Compare nearest-sample and fractional-delay beams on the same earthquake snapshots.

Run with a completed event directory, array name and output table filename.
Choose the adjacent pair closest to half the maximum of the signed-root beam.
Use the complete original grid first, then refine all near-maximum regions.
The station list, MCCC corrections, weights, time windows and filters are fixed.
"""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import bp_params
import bp_stack as bp
import numpy as np
from bp_stack import nearest_beams, trace_phases


def lookup_traces(samples, factor, stride):
    """Tabulate fractional trace amplitudes once per station at equally spaced times.

    Interpolate each signed-root seismogram separately to preserve the order of
    the operations in the reference beam. The scan can then round to the nearest
    tabulated time, including when the original waveform sampling is unchanged.
    """
    if factor == 1:
        return trace_phases(samples, stride)
    dense = np.zeros((len(samples), samples.shape[1] * factor), np.float32)
    dense[:, ::factor] = samples
    for phase in range(1, factor):
        fraction = phase / factor
        dense[:, phase : -factor + phase : factor] = (1 - fraction) * samples[
            :, :-1
        ] + fraction * samples[:, 1:]
    return trace_phases(dense, stride * factor)


def select_pair(times, peak, eligible=None):
    fraction = peak / peak.max()
    valid = (times >= 0) & (fraction >= 0.4) & (fraction <= 0.6)
    if eligible is not None:
        valid &= eligible
    pairs = np.flatnonzero(valid[:-1] & valid[1:])
    if not len(pairs):
        raise ValueError(
            "No adjacent post-origin times both reach 40–60% of the event peak"
        )
    errors = np.maximum(abs(fraction[pairs] - 0.5), abs(fraction[pairs + 1] - 0.5))
    return pairs[np.argmin(errors)]


def compare(
    directory,
    array,
    destination,
    lookup_hz=None,
    reference_mode="interpolated",
    reference_times=None,
    subdivisions=8,
    isolated=False,
    map_file=None,
):
    state = json.loads((directory / "render-state.json").read_text())
    ev, par = state["ev"], state["par"]
    info = next(r for r in state["arrays"] if r["name"] == array)
    with (directory / f"peak-shape_{array}_root.tsv").open() as f:
        shape_rows = {
            float(r["time_s"]): r for r in csv.DictReader(f, delimiter="	")
        }
    if subdivisions < 1:
        raise ValueError("Subdivisions must be positive")
    with bp.array_products(directory, array, power="both") as cube:
        lat, lon = cube["lat_vec"], cube["lon_vec"]
        st_lat, st_lon = cube["used_lat"], cube["used_lon"]
        shift, t0, dt = cube["used_shift"], float(cube["tr_t0"]), float(cube["tr_dt"])
        trace = bp.normalize_traces(
            cube["tr_bp"], t0, dt, shift, -5.0, info["norm_win_end"]
        )
        assert par["nroot"] == 2
        stored = cube["root"]
        istart = (
            select_pair(
                cube["tau"],
                stored.max(axis=0),
                np.array(
                    [shape_rows[t]["assessment"] == "isolated" for t in cube["tau"]]
                )
                if isolated
                else None,
            )
            if reference_times is None
            else list(cube["tau"]).index(reference_times)
        )
        times = cube["tau"][istart : istart + 2]
        maximum = stored.max()
        archived = {
            "root": stored[:, istart : istart + 2].copy(),
            "lin": cube["lin"][:, istart : istart + 2].copy(),
        }
        del stored
        distance = cube["used_dist"]

    cache = Path(__file__).resolve().parents[2] / "data" / "backprojection" / ev["id"]
    tt = bp.tt_table(ev["depth"], par["ttmodel"], cache)
    weights = bp.station_weights(st_lat, st_lon, bp_params.WEIGHT_DIST_KM)
    win, avg = info["t_win"], par["t_avg"]
    dt_beam = info.get("dt_beam", par["dt_beam"])
    # Keep the original phase of the beam time axis and all samples in both
    # centered Hann windows. The one-second power interpolation is common to both scans.
    full_tau = bp.beam_axis(par["t_start"], par["t_end"], dt_beam, win, avg)
    pad = (
        len(bp.hann_weights(win, dt_beam)) // 2
        + len(bp.hann_weights(avg, dt_beam)) // 2
        + 2
    )
    lo = np.searchsorted(full_tau, times[0]) - 1 - pad
    hi = np.searchsorted(full_tau, times[1]) + pad + 1
    tau = full_tau[max(0, lo) : min(len(full_tau), hi)]
    data, roots, norm_weights, stride = bp.prepare_stack_traces(
        trace, dt, weights, tau, par["nroot"]
    )
    rate = round(1 / dt)
    lookup_rate = lookup_hz or rate
    if lookup_rate < rate or lookup_rate % rate:
        raise ValueError(
            "Lookup rate must be an integer multiple of the input sampling rate"
        )
    factor = lookup_rate // rate
    methods = {"interpolated": bp.add_shifted_seismograms, "nearest": nearest_beams}
    inputs = {
        "interpolated": (data, roots),
        "nearest": (
            lookup_traces(data, factor, stride),
            lookup_traces(roots, factor, stride),
        ),
    }
    # Warm both machine-code paths before timing. Times below include both types
    # of stack, power averaging and sampling for these two frames.
    for name, kernel in methods.items():
        a, b = inputs[name]
        kernel(
            a[:1],
            b[:1],
            np.zeros((1, 1)),
            norm_weights[:1],
            stride * (factor if name == "nearest" else 1),
            len(tau),
        )

    def scan(y, x):
        glat, glon = np.repeat(y, len(x)), np.tile(x, len(y))
        result = {
            (method, beam): np.empty((len(glat), 2), np.float32)
            for method in methods
            for beam in ("lin", "root")
        }
        elapsed = {method: 0.0 for method in methods}
        for g in range(0, len(glat), 256):
            block = slice(g, g + 256)
            delays = bp.time_shifts(
                glat[block], glon[block], st_lat, st_lon, ev["lat"], ev["lon"], *tt
            )[0]
            valid = np.isfinite(delays).all(axis=1)
            delays[~valid] = 0
            offsets = (delays.astype(np.float64) + shift + tau[0] - t0) / dt
            # Alternate which kernel reads the input first.
            order = list(methods) if g // 256 % 2 == 0 else list(reversed(methods))
            for method in order:
                start = perf_counter()
                multiple = factor if method == "nearest" else 1
                sample_offsets = offsets if multiple == 1 else offsets * multiple
                linear, signed = methods[method](
                    *inputs[method],
                    sample_offsets,
                    norm_weights,
                    stride * multiple,
                    len(tau),
                )
                for beam, series in (
                    ("lin", linear),
                    ("root", np.sign(signed) * abs(signed) ** par["nroot"]),
                ):
                    series[~valid] = 0
                    result[method, beam][block] = bp.beam_power(
                        series, tau, times[0], times[1], 1.0, win, avg
                    )[1]
                elapsed[method] += perf_counter() - start
        return result, elapsed

    coarse, elapsed = scan(lat, lon)
    shape = (len(lat), len(lon))
    if map_file:
        np.savez_compressed(
            map_file,
            lat=lat,
            lon=lon,
            times=times,
            maximum=maximum,
            interpolated=coarse["interpolated", "root"],
            nearest=coarse["nearest", "root"],
        )
    rows = []
    for beam in ("root", "lin"):
        fractions = abs(coarse[reference_mode, beam] - archived[beam]).max(
            axis=0
        ) / archived[beam].max(axis=0)
        if max(fractions) > 0.00005:
            raise ValueError(
                f"Short reference replay differs from archived {beam} maps by {fractions}"
            )
        for k, t in enumerate(times):
            images = [coarse[method, beam][:, k].reshape(shape) for method in methods]
            indices = [np.unravel_index(im.argmax(), shape) for im in images]
            if indices[list(methods).index(reference_mode)] != np.unravel_index(
                archived[beam][:, k].argmax(), shape
            ):
                raise ValueError("Reference coarse peak differs from archived peak")
            # Search a common rectangle covering every coarse point within 2%
            # of either peak, with a three-cell margin. If the refined maximum
            # reaches an interior edge, expand the box and repeat.
            candidates = np.where(
                (images[0] >= 0.98 * images[0].max())
                | (images[1] >= 0.98 * images[1].max())
            )
            margin = 3
            while True:
                iy0, ix0 = [max(0, a.min() - margin) for a in candidates]
                iy1, ix1 = [
                    min(v - 1, a.max() + margin) for a, v in zip(candidates, shape)
                ]
                y = np.linspace(lat[iy0], lat[iy1], (iy1 - iy0) * subdivisions + 1)
                x = np.linspace(lon[ix0], lon[ix1], (ix1 - ix0) * subdivisions + 1)
                refined, _ = scan(y, x)
                peaks = [
                    np.unravel_index(refined[m, beam][:, k].argmax(), (len(y), len(x)))
                    for m in methods
                ]
                if not any(
                    (i == 0 and iy0 > 0)
                    or (i == len(y) - 1 and iy1 < len(lat) - 1)
                    or (j == 0 and ix0 > 0)
                    or (j == len(x) - 1 and ix1 < len(lon) - 1)
                    for i, j in peaks
                ):
                    break
                margin *= 2

            def displacement(coords):
                return float(bp.dist_az(*coords[0], *coords[1])[0]) * bp.KM_PER_DEG

            original = [(lat[i], lon[j]) for i, j in indices]
            fine = [(y[i], x[j]) for i, j in peaks]
            p, q = [refined[m, beam][:, k].max() for m in methods]
            rows.append(
                {
                    "event": ev["place"],
                    "array": array,
                    "stations": len(trace),
                    "distance_min_deg": round(distance.min(), 2),
                    "distance_max_deg": round(distance.max(), 2),
                    "low_hz": info["fmin"],
                    "high_hz": info["fmax"],
                    "samples_per_s": rate,
                    "lookup_hz": lookup_rate,
                    "beam": beam,
                    "time_s": t,
                    "reference_root_fraction": round(
                        float(archived["root"][:, k].max() / maximum), 5
                    ),
                    "coarse_peak_move_km": round(displacement(original), 4),
                    "refined_peak_move_km": round(displacement(fine), 4),
                    "interpolated_lat": round(fine[0][0], 6),
                    "interpolated_lon": round(fine[0][1], 6),
                    "nearest_lat": round(fine[1][0], 6),
                    "nearest_lon": round(fine[1][1], 6),
                    "change_peak_power_pct": round(float(100 * (q / p - 1)), 5),
                    "map_correlation": round(
                        float(np.corrcoef(*[im.ravel() for im in images])[0, 1]), 8
                    ),
                    "archived_map_relative_error": float(fractions[k]),
                    "spatial_subdivisions": subdivisions,
                    "root_peak_assessment": shape_rows[t]["assessment"],
                    "root_half_power_inside_response": shape_rows[t][
                        "fraction_inside_array_response"
                    ],
                    "response_major_km": round(info["arf_root"]["major_km"], 2),
                    "response_minor_km": round(info["arf_root"]["minor_km"], 2),
                    "full_grid_points": len(lat) * len(lon),
                    "interpolated_two_frame_s": round(elapsed["interpolated"], 4),
                    "nearest_two_frame_s": round(elapsed["nearest"], 4),
                }
            )
            print(beam, t, "s", rows[-1]["refined_peak_move_km"], "km", flush=True)
    with destination.open("w") as out:
        writer = csv.DictWriter(
            out, fieldnames=rows[0], delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(row for row in rows if row["beam"] == "root")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("array")
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--lookup-hz",
        type=int,
        help="pretabulate fractional delays at this sampling rate",
    )
    parser.add_argument(
        "--reference-mode", choices=("interpolated", "nearest"), default="interpolated"
    )
    parser.add_argument(
        "--time", type=int, help="compare this source time and the next second"
    )
    parser.add_argument(
        "--subdivisions",
        type=int,
        default=8,
        help="subdivide each 2 km cell this many times on each axis",
    )
    parser.add_argument(
        "--isolated",
        action="store_true",
        help="select adjacent peaks with a single half-power lobe consistent with the array response",
    )
    parser.add_argument(
        "--save-maps",
        type=Path,
        help="save the two full signed-root power maps for plotting",
    )
    args = parser.parse_args()
    compare(
        args.directory,
        args.array,
        args.destination,
        args.lookup_hz,
        args.reference_mode,
        args.time,
        args.subdivisions,
        args.isolated,
        args.save_maps,
    )
