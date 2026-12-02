"""Estimate the effect of thinning the largest array on measured full-event wall time.

Pass an existing 50 Hz catalog event directory, its dense regional array, a
spacing in km and an output TSV. Reuse the stations actually stacked in the
archived event, then rank them by their MCCC-shifted P correlation. Rerun
both observed and synthetic scans on evenly spaced rows of the full source
grid and every original beam time. Scale the two recorded stage times by
their separate measured ratios. Leave all other event stages at their actual
durations. This estimates one array's contribution to whole-event savings.
"""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import bp_align
import bp_data
import bp_params
import bp_stack as bp
import numpy as np
from numba import set_num_threads


def measure(directory, array, spacing, output):
    set_num_threads(1)
    state = json.loads((directory / "render-state.json").read_text())
    par, ev = state["par"], state["ev"]
    info = next(a for a in state["arrays"] if a["name"] == array)
    if par["sampling"] != "nearest" or info["kind"] != "regional":
        raise ValueError("Use a regional array with nearest-sample delays")
    receipt = dict(
        line.split("\t", 1)
        for line in (directory.parent / "progress" / (ev["id"] + ".tsv"))
        .read_text()
        .splitlines()[1:]
    )
    if int(receipt["cpus"]) != 1:
        raise ValueError("Use a one-CPU event for this sequential wall-time estimate")
    with np.load(directory / f"cube_{array}.npz") as cube:
        short, old_t0, dt = cube["tr_bp"], float(cube["tr_t0"]), float(cube["tr_dt"])
        lat, lon, shift = cube["used_lat"], cube["used_lon"], cube["used_shift"]
        interval = max(1, int(np.ceil(len(cube["glat"]) / 2048)))
        glat, glon = cube["glat"][::interval], cube["glon"][::interval]
    with (directory / f"stations_{array}.txt").open() as stream:
        rows = [
            f
            for line in stream
            if not line.startswith("#") and (f := line.split()) and f[15] == "1"
        ]
    ids = np.array([".".join(r[:4]) for r in rows])
    snr = np.array([float(r[13]) for r in rows])
    if not np.allclose(lat, [float(r[4]) for r in rows], atol=0.00006, rtol=0):
        raise ValueError("Station list and cube differ")
    all_stations = np.ones(len(lat), bool)
    cc = bp_align.correlation_with_p_stack(
        short, old_t0, dt, shift, np.ones(len(shift)), all_stations, info["first_P_s"]
    )
    eligible = cc >= par["ccmin"]
    keep = bp_data.spaced_stations(lat, lon, ids, eligible, cc, snr, spacing)
    cache = Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"]
    table = bp.tt_table(ev["depth"], par["ttmodel"], cache)
    delays = bp.time_shifts(glat, glon, lat, lon, ev["lat"], ev["lon"], *table)[0]
    # Saved figure files omit the beginning and end of the complete record.
    # Restore their lengths to reproduce the memory footprint and time-loop
    # bounds. The omitted amplitudes are never used to assess source position.
    t0 = bp_data.T_AXIS_START
    n = round((par["t_end"] + bp_data.T_AXIS_AFTER_END - t0) / dt) + 1
    first = round((old_t0 - t0) / dt)
    x = np.zeros((len(lat), n), np.float32)
    x[:, first : first + short.shape[1]] = short
    x = bp.normalize_traces(x, t0, dt, shift, -5.0, info["norm_win_end"])
    pulse = bp.arf_traces(1, n, t0, dt, par["tri_width"], info["fmin"], info["fmax"])
    opt = (
        par["t_start"],
        par["t_end"],
        info.get("dt_beam", par["dt_beam"]),
        1.0,
        par["nroot"],
        info["t_win"],
        par["t_avg"],
    )
    cases = {}
    for name, mask in [("archived", all_stations), ("spaced", keep)]:
        cases[name] = (
            np.ascontiguousarray(x[mask]),
            np.ascontiguousarray(delays[:, mask]),
            shift[mask],
            bp.station_weights(lat[mask], lon[mask], bp_params.WEIGHT_DIST_KM),
        )

    def run(case, warm=False):
        tr, d, sh, w = cases[case]
        if warm:
            d = d[:2]
        start = perf_counter()
        bp.stack(tr, t0, dt, d, sh, w, *opt, sampling="nearest")
        middle = perf_counter()
        bp.stack(
            pulse,
            t0,
            dt,
            d,
            np.zeros(len(sh)),
            w,
            *opt,
            sampling="nearest",
            point_source=True,
        )
        return middle - start, perf_counter() - middle

    run("archived", True)
    run("spaced", True)
    with output.open("w") as f:
        write = csv.writer(f, delimiter="\t", lineterminator="\n")
        write.writerow(
            [
                "array",
                "repeat",
                "selection",
                "spacing_km",
                "stations",
                "grid_points",
                "full_event_s",
                "full_observed_s",
                "full_arf_s",
                "replay_observed_s",
                "replay_arf_s",
            ]
        )
        for i, case in enumerate(("archived", "spaced", "spaced", "archived"), 1):
            observed, arf = run(case)
            write.writerow(
                [
                    array,
                    i,
                    case,
                    "archived" if case == "archived" else spacing,
                    len(cases[case][2]),
                    len(glat),
                    receipt["elapsed_s"],
                    round(info["timing"]["observed_beams"], 3),
                    round(info["timing"]["point_source_beams"], 3),
                    round(observed, 3),
                    round(arf, 3),
                ]
            )
            f.flush()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("array")
    p.add_argument("spacing", type=float)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    measure(args.directory, args.array, args.spacing, args.output)
