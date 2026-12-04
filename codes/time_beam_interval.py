"""Estimate sequential Wenchuan event time using paired regional stack timings.

Use an existing, single-CPU 50 Hz catalog event. Sample evenly distributed
locations from its full grid. Replay every internal beam time for both the
observed seismograms and the synthetic point source. Interleave the control
and trial on the same CPU. Multiply each recorded full-grid stage time by
its own trial/control ratio. Other event stages retain their measured time.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import bp_data
import bp_params
import bp_stack as bp
import numpy as np


def event_estimates(dest, elapsed, arrays):
    """Scale each full observed and point-source stage separately for each repeat."""
    results = {}
    for name in arrays:
        with (dest / f"Wenchuan_timing_{name}.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                step = float(r["trial_interval_s"])
                rep = int(r["repeat"])
                changes = results.setdefault((step, rep), [0.0, 0.0])
                for i, k in enumerate(("observed", "ARF")):
                    ratio = float(r[f"trial_{k}_s"]) / float(r[f"control_{k}_s"])
                    changes[i] += float(r[f"catalog_{k}_s"]) * (1 - ratio)
    with (dest / "Wenchuan_event_time.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "beam_interval_s",
                "measured_entire_control_s",
                "observed_saved_s",
                "ARF_saved_s",
                "estimated_entire_trial_s",
                "estimated_saving_pct",
                "repeat1_saving_pct",
                "repeat2_saving_pct",
            )
        )
        for step in sorted({k[0] for k in results}):
            repeats = np.array([results[step, r] for r in (1, 2)])
            mid = repeats.mean(axis=0)
            w.writerow(
                [
                    step,
                    elapsed,
                    *np.round(mid, 3),
                    round(elapsed - mid.sum(), 3),
                    round(100 * mid.sum() / elapsed, 3),
                    *np.round(100 * repeats.sum(axis=1) / elapsed, 3),
                ]
            )


def measure(args):
    event, name, dest, intervals = args
    s = json.loads((event / "render-state.json").read_text())
    par, ev = s["par"], s["ev"]
    a = next(v for v in s["arrays"] if v["name"] == name)
    with bp.array_products(event, name) as z:
        cut, old_t0, dt = z["tr_bp"], float(z["tr_t0"]), float(z["tr_dt"])
        y, x, shift = z["used_lat"], z["used_lon"], z["used_shift"]
        indices = np.linspace(0, len(z["glat"]) - 1, 3072, dtype=int)
        glat, glon = z["glat"][indices], z["glon"][indices]
    table = bp.tt_table(
        ev["depth"],
        par["ttmodel"],
        Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"],
    )
    delays = bp.time_shifts(glat, glon, y, x, ev["lat"], ev["lon"], *table)[0]
    # Restore the full allocation length for the timing replay. Omitted
    # waveform tails are zero here; scientific locations use the full data.
    t0 = bp_data.T_AXIS_START
    length = round((par["t_end"] + bp_data.T_AXIS_AFTER_END - t0) / dt) + 1
    offset = round((old_t0 - t0) / dt)
    tr = np.zeros((len(x), length), np.float32)
    tr[:, offset : offset + cut.shape[1]] = cut
    tr = bp.normalize_traces(tr, t0, dt, shift, -5.0, a["norm_win_end"])
    w = bp.station_weights(y, x, bp_params.WEIGHT_DIST_KM)
    pulse = bp.arf_traces(1, length, t0, dt, par["tri_width"], a["fmin"], a["fmax"])
    zero = np.zeros_like(shift)

    def timed(step, grid):
        opt = (
            par["t_start"],
            par["t_end"],
            step,
            1.0,
            par["nroot"],
            a["t_win"],
            par["t_avg"],
        )
        begin = perf_counter()
        bp.stack(tr, t0, dt, grid, shift, w, *opt, sampling="nearest")
        mid = perf_counter()
        bp.stack(
            pulse, t0, dt, grid, zero, w, *opt, sampling="nearest", point_source=True
        )
        return mid - begin, perf_counter() - mid

    timed(0.08, delays[:2])
    with (dest / f"Wenchuan_timing_{name}.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "array",
                "N_stations",
                "grid_points",
                "trial_interval_s",
                "repeat",
                "order",
                "control_observed_s",
                "trial_observed_s",
                "control_ARF_s",
                "trial_ARF_s",
                "catalog_observed_s",
                "catalog_ARF_s",
            )
        )
        for repeat in range(2):
            for step in intervals if repeat == 0 else reversed(intervals):
                order = (0.08, step) if repeat == 0 else (step, 0.08)
                times = {k: timed(k, delays) for k in order}
                writer.writerow(
                    [
                        name,
                        len(y),
                        len(glat),
                        step,
                        repeat + 1,
                        "control-first" if repeat == 0 else "trial-first",
                        *[round(times[k][i], 6) for i in (0, 1) for k in (0.08, step)],
                        a["timing"]["observed_beams"],
                        a["timing"]["point_source_beams"],
                    ]
                )
                f.flush()
    return name


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", type=Path)
    p.add_argument("results", type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--intervals", nargs="+", type=float, required=True)
    args = p.parse_args()
    event = args.event
    s = json.loads((event / "render-state.json").read_text())
    receipt_path = event / "original-run.tsv"
    if not receipt_path.exists():
        receipt_path = event.parent / "progress" / (s["ev"]["id"] + ".tsv")
    receipt = dict(
        line.split("\t", 1)
        for line in receipt_path.read_text().splitlines()[1:]
    )
    if int(receipt["cpus"]) != 1 or s["par"]["sampling"] != "nearest" or s["par"]["dt_beam"] != 0.08:
        raise ValueError("Use the one-CPU nearest-sample event with the 0.08 s control stack sampling interval")
    arrays = [
        a["name"]
        for a in s["arrays"]
        if a["kind"] == "regional" and not a.get("dropped")
    ]
    with ProcessPoolExecutor(args.workers) as pool:
        for name in pool.map(
            measure, [(event, n, args.results, args.intervals) for n in arrays]
        ):
            print(name, flush=True)
    event_estimates(args.results, float(receipt["elapsed_s"]), arrays)
