#!/usr/bin/env python3
"""Repeat four first-P window choices on the same 2,464 Mandalay European candidates.

Read cached MiniSEED and StationXML once. The trial uses a 10 Hz time axis for
the low-frequency MCCC, follows each window through the same station culling,
and writes the resulting station corrections and CCC values as text. The
published production before/after comparison was run separately at 50 Hz.
"""

import argparse
import csv
import json
from pathlib import Path
import numpy as np
from obspy import UTCDateTime
from scipy import signal
import bp_align
import bp_data
import bp_stack
from p_wave_sections import shifted_records, stack_cc
from review_catalog_mccc import choose_endpoint, stack_amplitude, table

EVENT = "2025_03_28_M7.7_Mandalay_Myanmar_us7000pn9s"


def run(project, out, processed_records=None):
    event = project / "results/backprojection" / EVENT
    cache = project / "data/backprojection" / EVENT
    state = json.loads((event / "render-state.json").read_text())
    ev = dict(state["ev"], time=UTCDateTime(state["ev"]["time"]))
    par = dict(state["par"], fmin=0.25, fmax=1.0, ccmin=0.55)
    if not (cache / "federated_channels.tsv").is_file():
        raise FileNotFoundError("The frozen local station inventory is required")
    all_stations, _ = bp_data.find_stations(
        ev, 30, 90, ["federated"], ["HHZ", "BHZ"], str(cache), available_only=True
    )
    all_stations["tt_p"] = np.interp(
        all_stations["dist"], *bp_stack.tt_table(ev["depth"], cache_dir=str(cache))
    )
    lookup = {
        bp_data.station_id(all_stations, i): i for i in range(len(all_stations["sta"]))
    }
    with (event / "stations_EU_az320.txt").open() as f:
        next(f)
        codes = [r.split()[:4] for r in f if r.strip()]
    ids = np.array(
        [
            ".".join([net, sta, "" if loc == "--" else loc, cha])
            for net, sta, loc, cha in codes
        ]
    )
    ix = np.array([lookup[s] for s in ids])
    if processed_records:
        # This test varies the correlation window. Reuse the original filtered
        # records in their original order when that archive is available.
        with np.load(processed_records, allow_pickle=False) as saved:
            if not np.array_equal(ids, saved["sid"]):
                raise ValueError("The archived channels differ from the event roster")
            low, band, broad = (saved[key] for key in ("lo", "band", "broad"))
            t0, dt = float(saved["t0"]), float(saved["dt"])
            keep, snr = saved["keep"], saved["snr"]
        if not np.isclose(dt, 0.1):
            raise ValueError("The window comparison uses 10 Hz filtered records")
    else:
        low, band, broad, t0, dt, keep, _, snr, _ = bp_data.preprocess(
            all_stations, ix, ev, str(cache), par["t_end"], 0.25, 1.0, 2.0, sample_rate=50.0
        )
        low, band, broad = [
            signal.resample_poly(x, 1, round(0.1 / dt), axis=-1).astype("f4")
            for x in (low, band, broad)
        ]
        dt = 0.1
    pilot = bp_align.align_array(low, band, t0, dt, keep, par, False, False)
    good = pilot["keep"]
    seconds, stack = stack_amplitude(
        low[good], t0, dt, pilot["shift"][good], par["t_end"]
    )
    first = par["xc_win_lo"] - 5
    endpoints = [("original length", first), ("fixed 30 s", 25.0)]
    for frac in (0.3, 0.5):
        end, _ = choose_endpoint(seconds, stack, frac, first, 25.0)
        endpoints.append((f"{frac:.0%} pilot target", end))
    out.mkdir(exist_ok=True, parents=True)
    summary = []
    original = (
        Path(__file__).resolve().parents[1]
        / "validation/mandalay-selection/Mandalay_Europe_station_changes.tsv"
    )
    with original.open() as f:
        before = {
            r["station"]
            for r in csv.DictReader(f, delimiter="\t")
            if r["before_shift_s"] and np.isfinite(float(r["before_shift_s"]))
        }
    for label, end in endpoints:
        solution = bp_align.align_array(
            low, band, t0, dt, keep, dict(par, xc_win_lo=end + 5), False
        )
        shift, accepted, _, onset = bp_align.check_first_arrivals(
            broad, t0, dt, solution["shift"], solution["pol"], solution["keep"]
        )
        cc = bp_align.correlation_with_p_stack(
            band, t0, dt, shift, solution["pol"], accepted, onset
        )
        accepted &= cc >= 0.55
        retain = bp_data.spaced_stations(
            all_stations["lat"][ix],
            all_stations["lon"][ix],
            ids,
            accepted,
            cc,
            snr,
            10.0,
        )
        display = signal.sosfiltfilt(
            signal.butter(4, 1.0, fs=10, btype="lowpass", output="sos"),
            broad[retain],
            axis=-1,
        )
        early = stack_cc(display, t0, dt, shift[retain], onset)
        cut = shifted_records(
            display, t0, dt, shift[retain], np.arange(-0.5, 25.0, 0.1) + onset
        )
        cut -= cut.mean(axis=1, keepdims=True)
        cut /= np.linalg.norm(cut, axis=1)[:, None]
        other = cut.sum(axis=0) - cut
        extended = np.sum(cut * other, axis=1) / np.linalg.norm(other, axis=1)
        table(
            out / f"Mandalay_Europe_window_end_{end:.2f}s.tsv",
            ["station", "shift_s", "first_P_CCC", "extended_CCC"],
            zip(ids[retain], shift[retain], early, extended, strict=True),
        )
        summary.append(
            [
                label,
                end,
                int(retain.sum()),
                len(before & set(ids[retain])),
                *np.quantile(early, [0, 0.1, 0.5]),
                *np.quantile(extended, [0.1, 0.5]),
            ]
        )
    table(
        out / "Mandalay_Europe_window_trials.tsv",
        [
            "first_window",
            "end_s",
            "retained_stations",
            "also_in_original_50Hz_run",
            "early_min_CCC",
            "early_p10_CCC",
            "early_median_CCC",
            "extended_p10_CCC",
            "extended_median_CCC",
        ],
        summary,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--processed-records", type=Path, help="original 10 Hz window-test records in station-table order")
    a = p.parse_args()
    run(a.project, a.output, a.processed_records)
