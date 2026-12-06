#!/usr/bin/env python3
"""Compare the original and reviewed European P selections for the Mandalay earthquake.

Inputs are two finished event directories, each run's first-P correlation
tables, and its MCCC-shifted 0.02–1 Hz seismograms from −5 to +30 s. Both
lower panels use the same station identifiers, time axis and normalization.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
import gzip
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from p_wave_sections import correlation_comb
from bp_align import p_correlation_window

ARRAY = "EU_az320"


def table(src):
    with src.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write(path, header, records):
    with path.open("w") as handle:
        out = csv.writer(handle, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        for r in records:
            out.writerow(
                [f"{v:.6g}" if isinstance(v, (np.floating, float)) else v for v in r]
            )


def load_run(directory, measurements, section):
    state = json.loads((directory / "render-state.json").read_text())
    array = next(a for a in state["arrays"] if a["name"] == ARRAY)
    measured = {
        r["station"]: r
        for r in table(measurements / "stations.tsv")
        if r["array"] == ARRAY
    }
    late = {
        r["station"]: float(r["CCC"])
        for r in table(measurements / "late_stack_cc.tsv")
        if r["array"] == ARRAY
    }
    with gzip.open(section, "rt") as f:
        data = csv.reader(f, delimiter="\t")
        seconds = np.array(next(data)[1:], float)
        traces = {r[0]: np.array(r[1:], float) for r in data}
    if traces.keys() != measured.keys() or traces.keys() != late.keys():
        raise ValueError(
            "The plotted traces must match the complete accepted station set"
        )
    history = np.loadtxt(directory / f"Mandalay_{ARRAY}_PeakAmps.txt", skiprows=1)
    maximum = history[np.argmax(history[:, 3])]
    return dict(
        array=array,
        stations=measured,
        late=late,
        traces=traces,
        seconds=seconds,
        maximum=maximum,
        origin=state["ev"],
        fig=directory / f"Mandalay_fig1_data_{ARRAY}.png",
    )


def plot_pair(old, new, out):
    before, after = old["stations"], new["stations"]
    common = sorted(before.keys() & after.keys())
    all_ids = sorted(before.keys() | after.keys())
    rows = []
    for sid in all_ids:
        vals = []
        for run in (old, new):
            sta = run["stations"].get(sid)
            vals.extend(
                (sta["production_shift_s"], sta["production_CCC"], run["late"][sid])
                if sta
                else ("nan", "nan", "nan")
            )
        rows.append([sid, *vals])
    write(
        out / "Mandalay_Europe_station_changes.tsv",
        [
            "station",
            "before_shift_s",
            "before_first_P_CCC",
            "before_20to30s_CCC",
            "after_shift_s",
            "after_first_P_CCC",
            "after_20to30s_CCC",
        ],
        rows,
    )
    section = np.array(common)[
        correlation_comb(
            np.array([float(before[s]["production_CCC"]) for s in common]), 8
        )
    ]
    write(
        out / "Mandalay_Europe_matched_panel.tsv",
        ["time_s", *[p + "_" + s for p in ("before", "after") for s in section]],
        zip(
            old["seconds"],
            *[run["traces"][s] for run in (old, new) for s in section],
            strict=True,
        ),
    )
    fig, axes = plt.subplots(
        2, 2, figsize=(8.0, 5.9), gridspec_kw={"height_ratios": [0.8, 1.3]}
    )
    fig.subplots_adjust(
        left=0.10, right=0.944, top=0.83, bottom=0.09, hspace=0.40, wspace=0.30
    )
    figure_heading(fig,
        "2025-03-28 M7.7 Mandalay, Myanmar  ·  Europe\nBroadband P seismograms before and after station selection",
        y=0.985,
        fontsize=12,
    )
    for col, (run, label, box) in enumerate(
        (
            (old, "Original Figure 1d", (0.009, 0.700, 0.51, 0.890)),
            (new, "Revised Figure 1d", (0.014, 0.658, 0.51, 0.88)),
        )
    ):
        with Image.open(run["fig"]) as im:
            w, h = im.size
            crop = im.crop(
                tuple(round(v * (w if i % 2 == 0 else h)) for i, v in enumerate(box))
            )
        ax = axes[0, col]
        ax.imshow(crop)
        ax.axis("off")
        ax.set_title(f"{label}  ·  N = {len(run['stations']):,}", fontsize=9)
        ax = axes[1, col]
        ax.axvspan(*p_correlation_window(run["array"]["first_P_s"]), color=".94", zorder=0)
        ax.axvline(0, color=".7", lw=0.65)
        for j, s in enumerate(section):
            ax.plot(run["seconds"], j + 0.68 * run["traces"][s], color=".17", lw=0.72)
            ax.text(1.01, j, f'{float(run["stations"][s]["production_CCC"]):.2f}',
                    transform=ax.get_yaxis_transform(), fontsize=6.5, va="center")
        ax.set(xlim=(-5, 30), ylim=(-1, len(section)), xlabel="Time from shifted P (s)")
        ax.set_title(
            ("Original" if col == 0 else "Revised")
            + " shifts · same 8 stations, 0.02–1 Hz",
            fontsize=8.7,
        )
        ax.set_yticks(
            range(len(section)), [s.split(".")[1] for s in section], fontsize=7.5
        )
        ax.tick_params(axis="y", length=0)
    for suffix in ("pdf", "png"):
        fig.savefig(out / f"Mandalay_Europe_first_P_before_after.{suffix}", dpi=230)
    plt.close(fig)
    metrics = []
    for run, label in [(old, "original"), (new, "revised")]:
        ar = run["array"]
        early = np.array([float(r["production_CCC"]) for r in run["stations"].values()])
        late = np.array(list(run["late"].values()))
        t, lat, lon = run["maximum"][:3]
        metrics.append(
            [
                label,
                len(early),
                len(common),
                ar["first_window_end_s"],
                ar["first_P_s"],
                *np.quantile(early, [0, 0.1, 0.5]),
                np.mean(early < 0.70),
                *np.quantile(late, [0.1, 0.5]),
                np.mean(late < 0.70),
                *ar["dist_range"],
                *ar["az_range"],
                t,
                lat,
                lon,
            ]
        )
    write(
        out / "Mandalay_Europe_selections.tsv",
        [
            "selection",
            "stations",
            "common_stations",
            "first_window_end_s",
            "first_P_s",
            "early_min_CCC",
            "early_p10_CCC",
            "early_median_CCC",
            "early_fraction_below_070",
            "late_p10_CCC",
            "late_median_CCC",
            "late_fraction_below_070",
            "min_distance_deg",
            "max_distance_deg",
            "first_azimuth_deg",
            "last_azimuth_deg",
            "peak_time_s",
            "peak_latitude",
            "peak_longitude",
        ],
        metrics,
    )
    print(metrics, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in (
        "before",
        "before_measurements",
        "before_section",
        "after",
        "after_measurements",
        "after_section",
        "out",
    ):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    plot_pair(
        load_run(a.before, a.before_measurements, a.before_section),
        load_run(a.after, a.after_measurements, a.after_section),
        a.out,
    )
