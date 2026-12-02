"""Locate the Wenchuan temporal power maxima on a local 0.5 km grid.

The complete 2 km grid has already located the strongest lobe at each
reported second. Around that lobe, repeat the actual station stack on a
0.5 km mesh, keeping both tapers and the original beam clock. Start within
6 km of the catalog-grid maximum and enlarge the patch if the refined
maximum reaches an edge. A distant jump between lobes in the full scan
therefore remains a distant jump in the results.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import bp_stack as bp
import numpy as np
from compare_beam_intervals import REGIONS, compare_peaks, save, separation


def refine(case):
    folder, steps, dest = case
    s = json.loads((folder / "settings.json").read_text())
    with np.load(folder / "traces.npz") as f:
        tr, shift, weights, lat, lon = [
            f[k] for k in ("tr", "shift", "weights", "lat", "lon")
        ]
        dt, t0 = float(f["dt"]), float(f["t0"])
    region = s["region"]
    coords = np.genfromtxt(
        dest / f"Wenchuan_{region}_stations.tsv",
        delimiter="\t",
        names=True,
        dtype=None,
        encoding="utf-8",
    )
    # Use full station coordinates from the input, including decimals beyond
    # the public roster, to preserve half-sample ties in the time shifts.
    prepared_input = next(
        (folder.parent / "inputs").glob(
            "*/spacing_input_" + REGIONS[region][0] + ".npz"
        )
    )
    with np.load(prepared_input) as z:
        keep = coords[f"used_at_target_{s['station_target']}"].astype(bool)
        if not np.array_equal(z["station"], coords["station"]):
            raise ValueError("Station order differs from the saved roster")
        sy, sx = z["lat"][keep], z["lon"][keep]
    cache = (
        Path(__file__).resolve().parents[2]
        / "data/backprojection"
        / prepared_input.parent.name
    )
    event_depth = 19.0
    table = bp.tt_table(event_depth, "iasp91", cache)
    ref = dict(np.load(folder / "scan-008-00.npz"))
    saved = {}

    def locate(run, k, j):
        step, phase = float(run["dt_beam"]), float(run["phase"])
        key = (step, phase, k, j)
        if key in saved:
            return saved[key]
        win, avg = s["t_win"], s["t_avg"]
        clock = bp.beam_axis(s["t_start"], s["t_end"], step, win, avg) + phase
        inc = clock[1] - clock[0]
        pad = (
            len(bp.hann_weights(win, inc)) // 2
            + len(bp.hann_weights(avg, inc)) // 2
            + 3
        )
        middle = np.searchsorted(clock, run["time"][j])
        a, b = max(0, middle - pad), min(len(clock), middle + pad + 1)
        tau = clock[a:b]
        data, root, w, stride = bp.prepare_stack_traces(
            tr, dt, weights, clock, s["nroot"], "nearest"
        )
        iy = np.argmin(abs(lat - run[k + "_lat"][j]))
        ix = np.argmin(abs(lon - run[k + "_lon"][j]))
        margin = 3
        while True:
            y0, y1 = max(0, iy - margin), min(len(lat) - 1, iy + margin)
            x0, x1 = max(0, ix - margin), min(len(lon) - 1, ix + margin)
            ys = np.linspace(lat[y0], lat[y1], 4 * (y1 - y0) + 1)
            xs = np.linspace(lon[x0], lon[x1], 4 * (x1 - x0) + 1)
            glat, glon = np.repeat(ys, len(xs)), np.tile(xs, len(ys))
            delay = bp.time_shifts(
                glat, glon, sy, sx, s["latitude"], s["longitude"], *table
            )[0]
            valid = np.isfinite(delay).all(axis=1)
            values = np.zeros(len(glat))
            for first in range(0, len(glat), 256):
                part = slice(first, first + 256)
                d = np.where(valid[part, None], delay[part], 0.0).astype(np.float64)
                # Reference every rounded delay to the first full-event beam
                # sample. Starting a new clock here can change a half-sample tie.
                offsets = np.floor((d + shift + clock[0] - t0) / dt + 0.5) + a * stride
                linear, signed = bp.nearest_beams(
                    data, root, offsets, w, stride, len(tau)
                )
                beam = (
                    linear
                    if k == "lin"
                    else np.sign(signed) * abs(signed) ** s["nroot"]
                )
                beam[~valid[part]] = 0.0
                time = float(run["time"][j])
                values[part] = bp.beam_power(
                    beam, tau, time, time, 1.0, win, avg, beam_interval=inc
                )[1][:, 0]
            img = values.reshape(len(ys), len(xs))
            orig = img[4 * (iy - y0), 4 * (ix - x0)]
            if abs(orig / run[k + "_pow"][j] - 1) > 4e-5:
                raise ValueError(
                    f"Local and full-grid powers disagree at {folder.name} {key}"
                )
            iy2, ix2 = np.unravel_index(np.argmax(img), img.shape)
            if (
                (iy2 == 0 and y0 > 0)
                or (iy2 + 1 == len(ys) and y1 + 1 < len(lat))
                or (ix2 == 0 and x0 > 0)
                or (ix2 + 1 == len(xs) and x1 + 1 < len(lon))
            ):
                margin *= 2
                continue
            saved[key] = (ys[iy2], xs[ix2])
            return saved[key]

    rows = []
    for file in sorted(folder.glob("scan-*.npz")):
        if ".tmp." in file.name:
            continue
        with np.load(file) as f:
            run = dict(f)
        step = float(run["dt_beam"])
        if round(step, 2) not in steps:
            continue
        for k in ("root", "lin"):
            tag = {
                "region": region,
                "stations": s["count"],
                "stack": k,
                "interval_s": step,
                "phase_s": float(run["phase"]),
            }
            peaks, _ = compare_peaks(ref, run, k, tag)
            for row in peaks:
                i = int(row["control_time_s"] - s["t_start"])
                y, x = locate(ref, k, i)
                if np.isfinite(row["trial_time_s"]):
                    j = int(row["trial_time_s"] - s["t_start"])
                    yy, xx = locate(run, k, j)
                else:
                    yy = xx = np.nan
                rows.append(
                    dict(
                        tag,
                        control_time_s=row["control_time_s"],
                        trial_time_s=row["trial_time_s"],
                        control_latitude=y,
                        control_longitude=x,
                        trial_latitude=yy,
                        trial_longitude=xx,
                        coarse_shift_km=row["shift_km"],
                        refined_shift_km=separation(y, x, yy, xx),
                    )
                )
    save(dest / f"Wenchuan_{folder.name}_refined.tsv", rows)
    return folder.name, len(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("results", type=Path)
    p.add_argument("--intervals", nargs="+", type=float, required=True)
    p.add_argument("--workers", type=int, default=1)
    args = p.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        cases = [
            (args.work / f"{r}{n}", args.intervals, args.results)
            for r, (_, ns) in REGIONS.items()
            for n in ns
        ]
        for result in pool.map(refine, cases):
            print(*result, flush=True)
