#!/usr/bin/env python3
"""Measure first-P alignment sensitivity on every accepted catalog station.

Use the polarity and station selection that actually entered each beam. Repeat
the low-frequency MCCC on all pairs in the original and extended windows and
two amplitude-guided windows. Save signed first-P correlations, relative shifts
and small record sections. No earthquake beam or array response is recalculated.
"""

import argparse
import csv
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import signal

import bp_align
import bp_stack
from p_wave_sections import (
    catalog_records,
    correlation_comb,
    display_bands,
    display_end,
    load_records,
    normalize_rows,
    shifted_records,
    stack_cc,
)

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ("production", "fixed", "30s", "30pct", "50pct")
SUMMARY_FIELDS = (
    "event",
    "place",
    "mag",
    "array",
    "stations",
    "display_end_s",
    "stack_reference_end_s",
    "archived_window_end_s",
    "fixed_end_s",
    "long_end_s",
    "end30_s",
    "end50_s",
    "cross30_s",
    "cross50_s",
    "achieved30",
    "achieved50",
    "median_CCC",
    "p10_CCC",
    "p90_window_spread_s",
    "fraction_over_1s",
    "poor_CCC_fraction",
    "review",
    "reason",
)
STATION_FIELDS = [
    "array",
    "station",
    "distance_deg",
    *[v for key in SETTINGS for v in (key + "_shift_s", key + "_CCC")],
]


def stack_amplitude(low, t0, dt, shifts, end):
    return bp_align.stack_for_first_pass(
        low, t0, dt, np.arange(len(low)), shifts, np.ones(len(low)), end
    )


def choose_endpoint(seconds, stack, fraction, start_end, limit):
    """Use the first threshold crossing plus 2 s for the taper; flag later crossings."""
    hits = np.flatnonzero((seconds >= 0) & (abs(stack) >= fraction - 1e-9))
    crossing = float(seconds[hits[0]]) if len(hits) else np.nan
    if np.isfinite(crossing) and crossing <= start_end:
        return start_end, crossing
    return min(limit, max(start_end, crossing + 2)) if np.isfinite(
        crossing
    ) else limit, crossing


def pair_shifts(low, t0, dt, end, lag):
    """Solve all station pairs twice with fixed polarity and membership."""
    first = bp_align.mccc(low, t0, dt, -5, end + 5, lag, False)[0]
    final = bp_align.mccc(low, t0, dt, -5, end + 5, lag, False, shift0=first)[0]
    return final - np.median(final)


def late_stack_cc(broad, t0, dt, shifts, end):
    """Correlate each trace with the other stations over the final 10 s shown."""
    seconds = np.arange(end - 10, end + dt / 2, dt)
    waves = shifted_records(broad, t0, dt, shifts, seconds)
    waves -= waves.mean(axis=1, keepdims=True)
    waves /= np.maximum(np.linalg.norm(waves, axis=1)[:, None], 1e-15)
    others = waves.sum(axis=0) - waves
    norm = np.linalg.norm(others, axis=1)
    cc = np.full(len(shifts), np.nan)
    good = norm > 1e-9
    cc[good] = np.clip(np.sum(waves[good] * others[good], axis=1) / norm[good], -1, 1)
    return cc


def measure_array(event, array, par, source):
    """Repeat four MCCC windows on one fixed station set and measure the displayed P waves."""
    if isinstance(source, dict):
        d = source.copy()
    elif source.is_file():
        d = load_records(source)
    else:
        d = catalog_records(source.parent, array, event, par)
    shift = d["used_shift"]
    t0 = float(d["tr_t0"])
    broad, band, dt = display_bands(d.pop("tr_bb"), d.pop("tr_bp"), float(d["tr_dt"]))
    # The archived traces already carry each station's original polarity. At
    # 5 Hz the 0.25 Hz shortest alignment period is sampled twenty times.
    low = bp_stack.bandpass(
        signal.resample_poly(broad, 1, 2, axis=1), 0.2, array["first_highpass_Hz"], 0.25
    )
    earlier = float(array["first_window_end_s"])
    end = min(
        float(par["t_end"]), t0 + 0.2 * (low.shape[1] - 1) - max(6.0, max(abs(shift)))
    )
    times, pilot = stack_amplitude(low, t0, 0.2, shift, end)
    cap = min(25.0, end)
    earliest = min(earlier, cap)
    stop30, x30 = choose_endpoint(times, pilot, 0.3, earliest, cap)
    stop50, x50 = choose_endpoint(times, pilot, 0.5, earliest, cap)
    ends = [earlier, 25.0, stop30, stop50]
    # Round the four window boundaries to the actual low-band sampling grid.
    ends = [round(min(end, v) / 0.2) * 0.2 for v in ends]
    unique = {
        v: (
            pair_shifts(low, t0, 0.2, v, float(array["first_max_lag_s"]))
            if len(shift) > 1
            else np.full(1, np.nan)
        )
        for v in dict.fromkeys(ends)
    }
    shifts = [shift, *[unique[v] for v in ends]]
    onset = float(array["first_P_s"])
    global_array = array["kind"] == "global"
    # MCCC gives relative timing. Put all variants on the production array's
    # median time reference before measuring the same early broadband P.
    shifts = [s - np.median(s - shift) for s in shifts]
    ccs = [stack_cc(broad, t0, dt, s, onset, global_array) for s in shifts]
    achieved = []
    for stop, s in zip(ends[-2:], shifts[-2:], strict=True):
        if not np.all(np.isfinite(s)):
            achieved.append(np.nan)
            continue
        t, a = stack_amplitude(low, t0, 0.2, s, end)
        achieved.append(float(abs(a[(t >= -5) & (t <= stop + 0.001)]).max()))
    stop = display_end(broad, t0, dt, shift, end)
    seconds = np.arange(-5, stop + 0.05, dt)
    # The late-window check uses the same filtered traces as the first-P panel.
    # Save one coefficient per station so plotting needs no second raw-data pass.
    previews = {
        "cc_window": bp_align.p_correlation_window(onset, global_array),
        "late_id": d["used_id"],
        "late_cc": late_stack_cc(broad, t0, dt, shift, stop),
    }
    for k, s, cc in zip(SETTINGS, shifts, ccs, strict=True):
        ids = correlation_comb(cc)
        if len(shift) == 1:
            ids = np.array([0]) if k == "production" else np.array([], dtype=int)
        previews[k + "_cc"] = cc[ids].astype("f4")
        previews[k + "_id"] = d["used_id"][ids].astype(str)
        previews[k + "_wave"] = (
            normalize_rows(shifted_records(broad[ids], t0, dt, s[ids], seconds)).astype(
                "f4"
            )
            if len(ids)
            else np.empty((0, len(seconds)), dtype="f4")
        )
    spread = np.ptp(np.stack(shifts[1:]), axis=0)
    p90 = np.quantile(spread, 0.9)
    frac = np.mean(spread > 1.0)
    c = ccs[0]
    finite = c[np.isfinite(c)]
    poor = np.mean(finite < 0.70) if finite.size else np.nan
    reasons = []
    if frac >= 0.15 and np.sum(spread > 1.0) >= 3:
        reasons.append("window-sensitive delays")
    if finite.size and (np.quantile(finite, 0.1) < 0.45 or poor >= 0.25):
        reasons.append("weak first-P correlation")
    if x30 > cap or not np.isfinite(x30) or achieved[0] < 0.29:
        reasons.append("late or weak 30% crossing")
    if not np.isfinite(c).all():
        reasons.append("undefined first-P correlation")
    if (
        np.max(abs(shifts[0] - shifts[1])) > 2
        and np.mean(abs(shifts[0] - shifts[1]) > 2) >= 0.15
    ):
        reasons.append("production and repeated first pass differ")
    summary = [
        event["id"],
        event["place"],
        event["mag"],
        array["name"],
        len(shift),
        stop,
        end,
        earlier,
        *ends,
        x30,
        x50,
        *achieved,
        np.median(finite) if finite.size else np.nan,
        np.quantile(finite, 0.1) if finite.size else np.nan,
        p90,
        frac if len(shift) > 1 else np.nan,
        poor,
        "review" if reasons else "screened",
        "; ".join(reasons),
    ]
    stations = []
    for i, sid in enumerate(d["used_id"]):
        stations.append(
            [
                array["name"],
                sid,
                d["used_dist"][i],
                *[
                    v
                    for sh, cc in zip(shifts, ccs, strict=True)
                    for v in (sh[i], cc[i])
                ],
            ]
        )
    return summary, stations, previews


def table(path, head, rows):
    with path.open("w") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(head)
        for row in rows:
            out.writerow(
                [f"{v:.5f}" if isinstance(v, (float, np.floating)) else v for v in row]
            )


def measure_event(task):
    directory, out, force = task
    dest = out / directory.name
    if (dest / "arrays.tsv").is_file() and not force:
        return directory.name
    state = json.loads((directory / "render-state.json").read_text())
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        temp = Path(tmp)
        sums = []
        stations = []
        for a in state["arrays"]:
            s, r, p = measure_array(
                state["ev"], a, state["par"], directory / Path(a["npz"]).name
            )
            sums.append(s)
            stations.extend(r)
            np.savez_compressed(temp / (a["name"] + ".npz"), **p)
        table(temp / "stations.tsv", STATION_FIELDS, stations)
        table(temp / "arrays.tsv", SUMMARY_FIELDS, sums)
        for f in temp.iterdir():
            if f.name != "arrays.tsv":
                os.replace(f, dest / f.name)
        os.replace(temp / "arrays.tsv", dest / "arrays.tsv")
    return directory.name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--event")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    from resource_monitoring.common import nice_catalog_work

    nice_catalog_work()
    paths = sorted(
        f.parent
        for f in args.results.glob("*/render-state.json")
        if not args.event or args.event == f.parent.name
    )
    if not paths:
        raise SystemExit("No imaged events matched")

    # Start dense arrays early while independent events run on the other CPUs.
    def workload(p):
        return sum(
            a["n_used"] ** 2
            for a in json.loads((p / "render-state.json").read_text())["arrays"]
        )

    paths.sort(key=workload, reverse=True)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for name in pool.map(
            measure_event, [(f, args.out, args.force) for f in paths], chunksize=1
        ):
            print(name, flush=True)
