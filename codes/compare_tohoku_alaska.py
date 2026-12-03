"""Compare the Tohoku Alaska passbands on the same stations at fixed source times.

First run run_BP.py with -prepared -arrays Alaska -nolf for each passband.
Keep its temporary plotting file through this comparison. Source times come
from the independently selected arrays. Then hold the station list, shifts,
weights, normalization window, beam clock and both power windows fixed. This
isolates the effect of filtering the same observations. The ideal point-source
pulse is filtered separately in each band using the same station weights.
"""

import argparse
import csv
import json
from pathlib import Path

import bp_metrics
import bp_params
import bp_stack as bp
import numpy as np
from check_station_spacing import local_scan
from scipy import ndimage


def write_tsv(path, keys, rows):
    with path.open("w") as f:
        writer = csv.DictWriter(f, keys, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(directories, output):
    output.mkdir(parents=True, exist_ok=True)
    bands = []
    for directory in directories:
        state = json.loads((directory / "render-state.json").read_text())
        (array,) = state["arrays"]
        with np.load(directory / "plot_Alaska.npz") as f:
            data = {
                k: f[k]
                for k in (
                    "used_id",
                    "used_shift",
                    "used_lat",
                    "used_lon",
                    "beam_t0",
                    "tr_dt",
                    "beam_traces",
                    "tt_dist",
                    "tt_seconds",
                    "tau",
                    "peak_root",
                    "arf_peak_map",
                    "lat_vec",
                    "lon_vec",
                )
            }
        bands.append((array, data))
    ev, par = state["ev"], state["par"].copy()
    baseline, ref = bands[0]
    ids = sorted(set.intersection(*(set(d["used_id"].astype(str)) for _, d in bands)))

    def indices(data):
        by_id = {str(station): k for k, station in enumerate(data["used_id"])}
        return np.array([by_id[station] for station in ids])

    ix = indices(ref)
    lat, lon = ref["used_lat"][ix], ref["used_lon"][ix]
    shifts = ref["used_shift"][ix]
    weights = bp.station_weights(lat, lon, bp_params.WEIGHT_DIST_KM)
    write_tsv(
        output / "Tohoku_Alaska_common_stations.tsv",
        ["station", "latitude", "longitude", "P_correction_s", "weight"],
        [
            {
                "station": s,
                "latitude": la,
                "longitude": lo,
                "P_correction_s": f"{t:.6f}",
                "weight": f"{w:.8f}",
            }
            for s, la, lo, t, w in zip(ids, lat, lon, shifts, weights, strict=True)
        ],
    )

    # Cover the early, middle and late mainshock pulses in the standard band,
    # plus the event maximum of any higher band that peaks at a different second.
    times, peak = ref["tau"], ref["peak_root"]
    selected = set()
    for first, last in ((0, 45), (45, 125), (125, 165)):
        window = np.flatnonzero((times >= first) & (times < last))
        selected.add(int(times[window[np.argmax(peak[window])]]))
    for _, d in bands:
        selected.add(int(d["tau"][np.argmax(d["peak_root"])]))
    seconds = sorted(selected)
    glat, glon, ys, xs = bp.make_grid(
        ev["lat"],
        ev["lon"],
        par["grid_hw"],
        par["grid_step"],
        par.get("grid_bounds_km"),
    )
    shape = len(ys), len(xs)
    delays = bp.time_shifts(
        glat, glon, lat, lon, ev["lat"], ev["lon"], ref["tt_dist"], ref["tt_seconds"]
    )[0]
    dt, t0 = float(ref["tr_dt"]), float(ref["beam_t0"])
    par["dt_beam"] = min(a["dt_beam"] for a, _ in bands)
    win = baseline["t_win"]
    snapshots, responses = [], []
    for array, data in bands:
        key = f"{array['fmin']:g}-{array['fmax']:g}"
        ids_in_band = indices(data)
        np.testing.assert_allclose(data["used_lat"][ids_in_band], lat)
        np.testing.assert_allclose(data["used_lon"][ids_in_band], lon)
        np.testing.assert_equal(
            [float(data["tr_dt"]), float(data["beam_t0"])], [dt, t0]
        )
        # Prior station amplitude factors cancel when each trace is rescaled
        # over the standard-band normalization window and P correction.
        traces = bp.normalize_traces(
            data["beam_traces"][ids_in_band],
            t0,
            dt,
            shifts,
            -5.0,
            baseline["norm_win_end"],
        )
        pulse = bp.arf_traces(
            1, traces.shape[1], t0, dt, par["tri_width"], array["fmin"], array["fmax"]
        )
        # Use the same simulated source time in every band. The production
        # peak histories report the full time-dependent point-source power.
        response, valid = local_scan(
            pulse,
            t0,
            dt,
            delays,
            shifts * 0,
            weights,
            np.array([0.0]),
            par,
            win,
            point_source=True,
        )
        arf = response[:, 0]
        image = arf.reshape(shape)
        size = bp_metrics.half_max_size(image, ys, xs, ev["lat"], ev["lon"])
        labels, n_lobes = ndimage.label(image >= 0.5 * image.max(), np.ones((3, 3)))
        iy, ixmax = np.unravel_index(image.argmax(), shape)
        other_peaks = (
            (ndimage.maximum_filter(image, size=5) == image)
            & (labels != labels[iy, ixmax])
            & (image > 0)
        )
        side = (
            float(image[other_peaks].max() / image.max()) if other_peaks.any() else 0.0
        )
        responses.append(
            {
                "band_Hz": key,
                "stations": len(ids),
                "time_s": 0,
                "major_km": round(size["major_km"], 2),
                "minor_km": round(size["minor_km"], 2),
                "area_km2": round(size["area_km2"], 1),
                "major_az_deg": round(size["major_az"], 2),
                "n_half_power_lobes": n_lobes,
                "other_spatial_peak_fraction": round(side, 5),
                "grid_edge": int(size["clipped"]),
                "beam_spacing_s": par["dt_beam"],
                "power_window_s": win,
                "smoothing_s": par["t_avg"],
                "normalization_end_s": round(baseline["norm_win_end"], 3),
            }
        )
        for second in seconds:
            field, _ = local_scan(
                traces, t0, dt, delays, shifts, weights, np.array([second]), par, win
            )
            idx = int(field.argmax())
            # Test shape at this fixed time. Event-level amplitude eligibility
            # is listed separately in the full independently selected stacks.
            _, details = bp_metrics.isolated_power_peaks(
                field, arf[:, None], shape, 0.0, valid
            )
            n, cells, fraction, assessment = details[0]
            snapshots.append(
                {
                    "band_Hz": key,
                    "stations": len(ids),
                    "time_s": second,
                    "latitude": f"{glat[idx]:.5f}",
                    "longitude": f"{glon[idx]:.5f}",
                    "peak_power": f"{field[idx, 0]:.8g}",
                    "n_half_power_lobes": n,
                    "main_lobe_area_km2": round(
                        cells * (bp.KM_PER_DEG * (ys[1] - ys[0])) ** 2, 1
                    ),
                    "fraction_inside_response": f"{fraction:.4f}",
                    "assessment": assessment,
                }
            )
        print(key, len(ids), "stations; compared seconds", seconds, flush=True)
    base = {
        r["time_s"]: r for r in snapshots if r["band_Hz"] == snapshots[0]["band_Hz"]
    }
    for r in snapshots:
        b = base[r["time_s"]]
        r["km_from_standard_band"] = round(
            float(
                bp.dist_az(
                    float(b["latitude"]),
                    float(b["longitude"]),
                    float(r["latitude"]),
                    float(r["longitude"]),
                )[0]
            )
            * bp.KM_PER_DEG,
            2,
        )
    write_tsv(
        output / "Tohoku_Alaska_common_snapshots.tsv", list(snapshots[0]), snapshots
    )
    write_tsv(
        output / "Tohoku_Alaska_common_point_sources.tsv", list(responses[0]), responses
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument(
        "bands",
        nargs="+",
        type=Path,
        help="standard band first, then comparison band event directories",
    )
    args = p.parse_args()
    run(args.bands, args.output)
