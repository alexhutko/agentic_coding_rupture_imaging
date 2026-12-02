"""Time the observed Palu beam at two waveform rates on identical stations and beam times.

Supply the 50 Hz and 100 Hz event directories followed by the array name and TSV.
The recorded waveforms were preprocessed independently at each rate. Use their
common stations, the 50 Hz MCCC corrections, and the complete source-time interval.
Sample every fourth grid point for the timing replay. Exclude file reads, travel
times and initial compilation. Repeat in reversed order on a single CPU.
"""

import argparse
import csv
import json
import time
from pathlib import Path

import bp_params
import bp_stack as bp
import numpy as np
from numba import set_num_threads


def records(directory, array):
    with (directory / f"stations_{array}.txt").open() as stream:
        codes = [
            tuple(f[:4])
            for row in stream
            if not row.startswith("#") and (f := row.split()) and f[15] == "1"
        ]
    with np.load(directory / f"cube_{array}.npz") as z:
        values = {
            k: z[k]
            for k in (
                "tr_bp",
                "tr_t0",
                "tr_dt",
                "used_shift",
                "used_lat",
                "used_lon",
                "glat",
                "glon",
            )
        }
    if len(codes) != len(values["tr_bp"]):
        raise ValueError("Station list and seismogram counts differ")
    return codes, values


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directories", nargs=2, type=Path)
    p.add_argument("array")
    p.add_argument("output", type=Path)
    args = p.parse_args()
    set_num_threads(1)
    state = json.loads((args.directories[0] / "render-state.json").read_text())
    par, ev = state["par"], state["ev"]
    info = next(v for v in state["arrays"] if v["name"] == args.array)
    data = [records(d, args.array) for d in args.directories]
    other = set(data[1][0])
    shared = [code for code in data[0][0] if code in other]
    indices = [[codes.index(code) for code in shared] for codes, _ in data]
    geom = data[0][1]
    lat, lon, shift = [
        geom[k][indices[0]] for k in ("used_lat", "used_lon", "used_shift")
    ]
    weights = bp.station_weights(lat, lon, bp_params.WEIGHT_DIST_KM)
    cache = Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"]
    table = bp.tt_table(ev["depth"], par["ttmodel"], cache)
    delays = bp.time_shifts(
        geom["glat"][::4], geom["glon"][::4], lat, lon, ev["lat"], ev["lon"], *table
    )[0]
    norm = []
    for (_, z), ix in zip(data, indices):
        if not np.allclose(z["used_lat"][ix], lat) or not np.allclose(
            z["used_lon"][ix], lon
        ):
            raise ValueError("Station coordinates differ")
        t0, dt = float(z["tr_t0"]), float(z["tr_dt"])
        norm.append(
            (
                bp.normalize_traces(
                    z["tr_bp"][ix], t0, dt, shift, -5.0, info["norm_win_end"]
                ),
                t0,
                dt,
            )
        )
    opt = (
        par["t_start"],
        par["t_end"],
        info.get("dt_beam", par["dt_beam"]),
        bp_params.DT_OUT,
        par["nroot"],
        info["t_win"],
        par["t_avg"],
    )
    tau = bp.beam_axis(*opt[:3], *opt[-2:])
    for x, t0, dt in norm:
        bp.stack(x, t0, dt, delays[:4], shift, weights, *opt, sampling="nearest")

    # Time production functions separately, keeping their ordinary 256-cell blocks.
    with args.output.open("w") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "repeat",
                "rate_Hz",
                "stations",
                "grid_points",
                "beam_times",
                "phase_arrays_MiB",
                "preparation_s",
                "beam_sum_s",
                "power_s",
                "total_s",
                "cpu_s",
            ]
        )
        for rep, i in enumerate([0, 1, 1, 0, 0, 1, 1, 0], 1):
            x, t0, dt = norm[i]
            begin, cpu = time.perf_counter(), time.process_time()
            prepared = bp.prepare_stack_traces(
                x, dt, weights, tau, par["nroot"], "nearest"
            )
            prep = time.perf_counter() - begin
            add, average = 0.0, 0.0
            for first in range(0, len(delays), 256):
                block = delays[first : first + 256]
                good = np.isfinite(block).all(axis=1)
                block = np.where(good[:, None], block, 0.0)
                t = time.perf_counter()
                beams = bp.beams_on_grid(
                    prepared, t0, dt, block, shift, tau, par["nroot"], "nearest"
                )
                add += time.perf_counter() - t
                t = time.perf_counter()
                for b in beams:
                    b[~good] = 0.0
                    bp.beam_power(b, tau, opt[0], opt[1], opt[3], opt[5], opt[6])
                average += time.perf_counter() - t
            wall = time.perf_counter() - begin
            out.writerow(
                [
                    rep,
                    round(1 / dt),
                    len(shift),
                    len(delays),
                    len(tau),
                    round(sum(z.nbytes for z in prepared[:2]) / 2**20, 2),
                    *[
                        round(v, 4)
                        for v in (prep, add, average, wall, time.process_time() - cpu)
                    ],
                ]
            )
            stream.flush()


if __name__ == "__main__":
    main()
