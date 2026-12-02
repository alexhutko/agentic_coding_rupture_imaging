"""Time the Wenchuan taper trials through the native observed and point-source scans.

Use the same 100 or 25 aligned traces as the source-location experiment.
Each single-CPU replay covers the entire source time range on an evenly
distributed sample of the catalog grid. Remove the unused beam samples only
at the start and end. Overlapping windows still need all interior samples.
Alternate the order of control and trial. An additional calculation checks
that shortening the padded beam leaves the reported power unchanged.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

import bp_stack as bp
import numpy as np
from check_hann_tapers import STATION_SETS, STEP, cases, truncate


def time_array(args):
    inputs, work, name, points, repeats = args
    source = inputs / name
    par = json.loads((source / "settings.json").read_text())
    with np.load(source / "traces.npz") as d:
        traces, pulse, shift, weight = [
            d[k] for k in ("tr", "pulse", "shift", "weights")
        ]
        t0, dt = float(d["t0"]), float(d["dt"])
    delays = np.load(source / "delays.npy", mmap_mode="r")
    grid = delays[np.linspace(0, len(delays) - 1, points, dtype=int)]
    zero = np.zeros_like(shift)
    start, end, win, avg = [par[k] for k in ("t_start", "t_end", "t_win", "t_avg")]
    whole = bp.beam_axis(start, end, STEP, win, avg)
    h1, h2 = [bp.hann_weights(v, whole[1] - whole[0]) for v in (win, avg)]
    settings = {}
    for label, a, b in cases():
        kernels = {win: truncate(h1, a), avg: truncate(h2, b)}
        drop = (len(h1) + len(h2) - sum(map(len, kernels.values()))) // 2
        times = whole[drop : len(whole) - drop]
        settings[label] = (kernels, times)

    def evaluate(label, delays, shorten=True, check=False):
        kernels, times = settings[label]
        # Override the two functions only in this private timing process.
        # Control and trial use identical code, including the two FFTs and
        # resampling smoothed power to the reporting seconds. Precompute the
        # windows in both to isolate the cost of shorter supports.
        with (
            patch.object(bp, "hann_weights", lambda length, dt: kernels[length]),
            patch.object(bp, "beam_axis", lambda *args: times if shorten else whole),
        ):
            stages, fields = [], []
            for data, corr, synthetic in ((traces, shift, False), (pulse, zero, True)):
                begin = perf_counter()
                result = bp.stack(
                    data,
                    t0,
                    dt,
                    delays,
                    corr,
                    weight,
                    start,
                    end,
                    STEP,
                    1.0,
                    par["nroot"],
                    win,
                    avg,
                    sampling="nearest",
                    point_source=synthetic,
                )
                stages.append(perf_counter() - begin)
                if check:
                    fields.extend([result[k] for k in ("lin", "root")])
            return fields if check else stages

    labels = list(settings)[1:]
    small = grid[:: max(1, points // 65)]
    max_error = {}
    for label in labels:
        control = evaluate(label, small, shorten=False, check=True)
        shortened = evaluate(label, small, check=True)
        max_error[label] = max(
            float(abs(x - y).max() / x.max()) for x, y in zip(control, shortened)
        )
        if max_error[label] > 1e-5:
            raise ValueError(
                f"{name} {label}: shortening edges changed power by {max_error[label]}"
            )
    evaluate("full", grid)
    report = work / name / "paired_timing.tsv"
    with report.open("w") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "station_set",
                "case",
                "repeat",
                "order",
                "grid_points",
                "full_grid_points",
                "control_observed_s",
                "trial_observed_s",
                "control_arf_s",
                "trial_arf_s",
                "edge_check_over_max",
            ]
        )
        for rep in range(repeats):
            for label in labels if rep % 2 == 0 else labels[::-1]:
                trial_first = (labels.index(label) + rep) % 2
                order = (label, "full") if trial_first else ("full", label)
                times = {k: evaluate(k, grid) for k in order}
                out.writerow(
                    [
                        name,
                        label,
                        rep + 1,
                        "trial-first" if trial_first else "control-first",
                        len(grid),
                        len(delays),
                        *[
                            round(times[k][i], 6)
                            for i in (0, 1)
                            for k in ("full", label)
                        ],
                        max_error[label],
                    ]
                )
                f.flush()
    print(name, "timing pairs complete", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("work", type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--points", type=int, default=4096)
    p.add_argument("--repeats", type=int, default=6)
    a = p.parse_args()
    with ProcessPoolExecutor(a.workers) as pool:
        list(
            pool.map(
                time_array,
                [(a.inputs, a.work, n, a.points, a.repeats) for n in STATION_SETS],
            )
        )
