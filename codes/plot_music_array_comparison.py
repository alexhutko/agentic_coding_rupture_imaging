#!/usr/bin/env python3
"""Compare MUSIC peak locations on two independent arrays against common source times."""

import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.stats import theilslopes
from scipy.optimize import linear_sum_assignment
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import bp_plots
import bp_stack
from compare_music_arrays import CASES


def rows(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def compare(event, directory):
    _, codes, bounds, last, _ = CASES[event]
    if event == "Gorkha":
        lat, lon, mag, title = 28.2305, 84.7314, 7.8, "Gorkha, Nepal"
    else:
        lat, lon, mag, title = 38.297, 142.373, 9.1, "Tohoku, Japan"
    ev = dict(lat=lat, lon=lon, mag=mag, place=title)
    _, _, latvec, lonvec = bp_stack.make_grid(
        lat, lon, 3.0, 2.0 / bp_stack.KM_PER_DEG, bounds
    )
    colors = ("#b33b30", "#225d88")
    fig = plt.figure(figsize=(8.2, 4.45))
    gs = fig.add_gridspec(
        1, 2, left=0.095, right=0.98, bottom=0.16, top=0.8, wspace=0.31
    )
    ax = fig.add_subplot(gs[0])
    bx = fig.add_subplot(gs[1])
    bp_plots.draw_base(ax, dict(lat_vec=latvec, lon_vec=lonvec), ev)
    ax.set_title("Locations of the MUSIC maximum", fontsize=9)
    coord = "east_km" if event == "Gorkha" else "north_km"
    bx.axhline(0, color=".65", lw=0.65)
    out = []
    tracks = []
    for code, c in zip(codes, colors, strict=True):
        raw = [
            r
            for r in rows(directory / f"{event}_MUSIC_{code}_peaks.tsv")
            if r["method"] == "MUSIC"
        ]
        valid = {
            float(r["aligned_center_s"]): r
            for r in raw
            if r["grid_edge"] == "False"
            and float(r["relative_conventional_power_at_peak"]) >= 0.2
        }
        tracks.append(valid)
        n = len(rows(directory / f"{event}_MUSIC_{code}_stations.tsv"))
        place = bp_plots.array_name(code).split(" (")[0]
        label = f"{place} · N = {n}"
        t = [float(r["source_center_s"]) for r in valid.values()]
        e = [float(r[coord]) for r in valid.values()]
        ax.scatter(
            [float(r["longitude"]) for r in valid.values()],
            [float(r["latitude"]) for r in valid.values()],
            c=c,
            s=20,
            alpha=0.78,
            ec="white",
            lw=0.38,
            zorder=6,
        )
        bx.scatter(t, e, c=c, s=25, alpha=0.85, ec="white", lw=0.4, label=label)
        out.append(
            [code, n, len(raw), len(valid), sum(r["grid_edge"] == "True" for r in raw)]
        )
    bx.set(
        xlabel="Time after origin (s)",
        ylabel=("East" if event == "Gorkha" else "North") + " of epicenter (km)",
        xlim=(-5, last + 8),
    )
    bx.set_title(
        "Eastward migration"
        if event == "Gorkha"
        else "Northward and southward migration",
        fontsize=9,
    )
    handles, labels = bx.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.54, 0.915),
        ncol=2,
        frameon=False,
        fontsize=8,
    )
    # Match in corrected source time. A wavefront arrives at different offsets
    # from hypocentral P on these two arrays. Equal arrival windows can sample
    # different source times during rupture propagation.
    rows_by_time = []
    for track in tracks:
        rows_by_time.append(
            [
                r
                for r in track.values()
                if event != "Gorkha" or 10 <= float(r["source_center_s"]) <= 45
            ]
        )
    t1, t2 = [
        np.array([float(r["source_center_s"]) for r in group]) for group in rows_by_time
    ]
    difference = np.abs(t1[:, None] - t2)
    tolerance = 2.0 if event == "Gorkha" else 2.5
    a_idx, b_idx = linear_sum_assignment(
        np.where(difference <= tolerance, difference, 1.0e6)
    )
    use = difference[a_idx, b_idx] <= tolerance
    matched = [
        [group[j] for j in indices[use]]
        for group, indices in zip(rows_by_time, (a_idx, b_idx), strict=True)
    ]
    separation = []
    for a, b in zip(*matched, strict=True):
        dx, dy = bp_stack.local_km(
            float(a["latitude"]),
            float(a["longitude"]),
            np.array([float(b["latitude"])]),
            np.array([float(b["longitude"])]),
        )
        separation.append(np.hypot(dx, dy)[0])
    for i, records in enumerate(matched):
        tv = np.array([float(r["source_center_s"]) for r in records])
        positions = np.array([float(r[coord]) for r in records])
        slope = float("nan")
        if event == "Gorkha" and len(records) >= 3:
            slope, intercept, *_ = theilslopes(positions, tv)
            section = np.array([min(tv), max(tv)])
            bx.plot(section, intercept + slope * section, c=colors[i], lw=1.0)
        out[i].extend(
            [
                len(records),
                min(tv),
                max(tv),
                slope,
                np.median(separation),
                max(separation),
                theilslopes(
                    [float(r[coord]) for r in rows_by_time[i]],
                    [float(r["source_center_s"]) for r in rows_by_time[i]],
                )[0]
                if event == "Gorkha"
                else np.nan,
            ]
        )
    with (directory / f"{event}_array_comparison.tsv").open("w") as f:
        wt = csv.writer(f, delimiter="\t", lineterminator="\n")
        wt.writerow(
            [
                "array",
                "stations",
                "windows",
                "interior_power_ge_20pct",
                "grid_edge_windows",
                "common_windows",
                "minimum_source_center_s",
                "maximum_source_center_s",
                "common_eastward_slope_km_s",
                "median_between_array_km",
                "largest_between_array_km",
                "all_independent_windows_east_km_s",
            ]
        )
        wt.writerows(out)
    fig.suptitle(
        f"M{mag:.1f} {title}  ·  Two-array MUSIC, 0.5–1 Hz", y=0.97, fontsize=12
    )
    for ext in ("png", "pdf"):
        fig.savefig(directory / f"{event}_MUSIC_array_comparison.{ext}", dpi=220)
    plt.close(fig)
    print(event, out, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", choices=CASES)
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    compare(a.event, a.directory)
