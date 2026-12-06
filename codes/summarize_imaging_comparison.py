#!/usr/bin/env python3
"""Summarize paired location differences on the same eligible source times in each array."""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from bp_stack import dist_az, KM_PER_DEG
from compare_imaging import write_table

CASES = {
    "Gorkha": ("EU_az315", "AK_az035"),
    "Wenchuan": ("EU_az320", "AK_az020"),
    "Tohoku": ("NA_az040", "EU_az330"),
    "Wharton": ("EU_az325", "AU_az120"),
    "Maule": ("NA_az345","ANT_az175"),
    "Illapel": ("NA_az345","ANT_az170"),
}
REGIONS = {"NA": "North America", "EU": "Europe", "AK": "Alaska", "AU": "Australia","ANT":"Antarctica"}
EVENTS = {
    "Gorkha": "Gorkha",
    "Wenchuan": "Wenchuan",
    "Tohoku": "Tohoku",
    "Wharton": "Wharton Basin",
    "Maule":"Maule",
    "Illapel":"Illapel",
}
# Hold every factor except the named change fixed. All seven contrasts share
# the same interior source times within each array, including the QC trial.
CONTRASTS = {
    "root_MUSIC": ("common", "third_root_BP", "common", "MUSIC"),
    "root_density": ("common", "third_root_BP", "peak_equal", "third_root_BP"),
    "root_high_CCC": ("std_equal", "third_root_BP", "high_CCC", "third_root_BP"),
    "MUSIC_density": ("common", "MUSIC", "peak_equal", "MUSIC"),
    "MUSIC_peak": ("common", "MUSIC", "std_density", "MUSIC"),
    "MUSIC_high_CCC": ("std_equal", "MUSIC", "high_CCC", "MUSIC"),
}


def read(directory, suffix):
    with next(directory.glob("*_" + suffix + ".tsv")).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def dist(a, b):
    return (
        KM_PER_DEG
        * dist_az(
            float(a["latitude"]), float(a["longitude"]), float(b["latitude"]), float(b["longitude"])
        )[0]
    )


def run(root):
    stats = []
    station_counts = []
    station_labels = {}
    aperture = []
    dots = []
    full = []
    for event, arrays in CASES.items():
        histories = {}
        for array in arrays:
            d = root / event / array
            pairs = read(d, "comparisons")
            stations = read(d, "stations")
            history = read(d, "peaks")
            histories[array] = {
                (r["method"], float(r["source_time_s"])): r
                for r in history
                if r["trial"] == "common"
            }
            counts = {t: sum(r["trial"] == t for r in stations) for t in ("common", "high_CCC")}
            settings = {r["quantity"]: r["value"] for r in read(d, "settings")}
            date = settings["event"][:10].replace("_", "-")
            station_labels[event, array] = f"{date} {EVENTS[event]}\n{REGIONS[array.split('_')[0]]} (N={counts['common']})"
            by_contrast = {}
            eligible = None
            for key, (t0, m0, t1, m1) in CONTRASTS.items():
                grp = {
                    float(r["source_time_s"]): r
                    for r in pairs
                    if (r["first_trial"], r["first_method"], r["second_trial"], r["second_method"])
                    == (t0, m0, t1, m1)
                }
                if not grp and t0=="std_equal" and t1=="high_CCC":
                    # The station cutoff trials share normalization and weights.
                    # Archived peak coordinates suffice for distance. A map
                    # correlation would require both full spatial fields.
                    before={float(r["source_time_s"]):r for r in history if r["trial"]==t0 and r["method"]==m0}
                    for r in history:
                        t=float(r["source_time_s"])
                        if r["trial"]!=t1 or r["method"]!=m1 or t not in before:continue
                        b=before[t]
                        grp[t]=dict(both_interior=not(int(b["edge"]) or int(r["edge"])),
                                    first_relative_height=b["relative_height"],second_relative_height=r["relative_height"],
                                    separation_km=dist(b,r),spatial_spearman=np.nan,top_decile_jaccard=np.nan)
                if not grp:
                    raise ValueError(f"Missing {key} comparison for {event} {array}")
                bright = {
                    t
                    for t, r in grp.items()
                    if t >= 0 and int(r["both_interior"])
                    and min(
                        float(r[k]) for k in ("first_relative_height", "second_relative_height")
                    )
                    >= 0.05
                }
                eligible = bright if eligible is None else eligible & bright
                by_contrast[key] = grp
            for key, rows in by_contrast.items():
                selected = [rows[t] for t in sorted(eligible)]

                def med(col):
                    return (
                        float(np.median([float(r[col]) for r in selected])) if selected else np.nan
                    )

                stats.append(
                    (
                        event,
                        array,
                        key,
                        len(selected),
                        med("separation_km"),
                        med("spatial_spearman"),
                        med("top_decile_jaccard"),
                    )
                )
                full.extend(
                    (event, array, key, t, rows[t]["separation_km"]) for t in sorted(eligible)
                )
            station_counts.append(
                (
                    event,
                    array,
                    counts["common"],
                    counts["high_CCC"],
                    len({t for method, t in histories[array]}),
                    len(eligible),
                )
            )
            dots.extend(
                (
                    event,
                    array,
                    r["method"],
                    r["threshold"],
                    r["raw_above"],
                    r["above"],
                    r["isolated_above"],
                    r["source_times"],
                )
                for r in read(d, "thresholds")
                if r["trial"] == "common"
            )
        aa, bb = (histories[a] for a in arrays)
        for m in ("third_root_BP", "MUSIC"):
            values = []
            for k, r in aa.items():
                if k[0] != m or k not in bb:
                    continue
                s = bb[k]
                if (
                    int(r["edge"])
                    or int(s["edge"])
                    or min(float(r["relative_height"]), float(s["relative_height"])) < 0.05
                ):
                    continue
                values.append(dist(r, s))
            aperture.append(
                (event, *arrays, m, len(values), np.median(values) if values else np.nan)
            )
    write_table(
        root / "summary.tsv",
        (
            "event",
            "array",
            "contrast",
            "common_source_times",
            "median_peak_separation_km",
            "median_spatial_spearman",
            "median_top_decile_jaccard",
        ),
        stats,
    )
    write_table(
        root / "eligible_times.tsv",
        ("event", "array", "contrast", "source_time_s", "peak_separation_km"),
        full,
    )
    write_table(
        root / "station_counts.tsv",
        ("event", "array", "accepted", "CCC_ge_0.85", "source_times", "eligible_common_times"),
        station_counts,
    )
    write_table(
        root / "independent_arrays.tsv",
        (
            "event",
            "first_array",
            "second_array",
            "method",
            "common_times",
            "median_peak_separation_km",
        ),
        aperture,
    )
    write_table(
        root / "dot_counts.tsv",
        (
            "event",
            "array",
            "method",
            "threshold",
            "raw_above",
            "above_background",
            "isolated_above",
            "source_times",
        ),
        dots,
    )
    groups = [(e, a) for e, arr in CASES.items() for a in arr]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 2.3 + 0.5 * len(groups)), gridspec_kw={"width_ratios": (1.15, 1)})
    fig.subplots_adjust(left=0.267, right=0.975, top=0.92, bottom=0.24, wspace=0.27)
    figure_heading(fig, "Rupture locations on common stations", fontsize=15, y=0.97)
    grid = {(e, a, k): (n, x, r, j) for e, a, k, n, x, r, j in stats}

    def vals(k, col):
        return [grid[e, a, k][col] for e, a in groups]

    yy = np.arange(len(groups))
    for k, lab, off, c, marker in [
        ("root_density", "Third-root BP, density weighted", -0.24, "#663a78", "o"),
        ("root_MUSIC", "Third-root BP vs MUSIC", -0.08, "#30548c", "s"),
        ("MUSIC_density", "MUSIC, density weighted", 0.08, "#9b5810", "^"),
        ("MUSIC_high_CCC", "MUSIC, stricter P selection", 0.24, "#287462", "D"),
    ]:
        ax.plot(vals(k, 1), yy + off, marker, ms=5, color=c, label=lab)
    bx.plot(
        vals("root_MUSIC", 2),
        yy - 0.12,
        "o",
        color="#30548c",
        ms=5,
        label="Spatial rank correlation",
    )
    bx.plot(
        vals("root_MUSIC", 3),
        yy + 0.12,
        "s",
        color="#9b5810",
        ms=5,
        label="Top-decile overlap",
    )
    labels = [
        f"{station_labels[e, a]} · {grid[e, a, 'root_MUSIC'][0]} times" for e, a in groups
    ]
    ax.set_yticks(yy, labels)
    bx.set_yticks(yy, [])
    for a in (ax, bx):
        a.set_ylim(len(yy) - 0.5, -0.5)
        a.grid(axis="x", c="#dfdfdf", linewidth=0.5)
        a.tick_params(labelsize=8)
        for y in np.arange(1.5,len(yy)-1,2):
            a.axhline(y, color=".84", lw=0.6)
    ax.set_xscale("symlog", linthresh=5)
    ax.set_xlim(-0.2, max(100, max(vals("root_MUSIC", 1)) * 1.2))
    ticks = [0, 2, 5, 10, 25, 50, 100]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.set_xlabel("Median peak separation (km)")
    ax.set_title("Change in source location", fontsize=10)
    bx.set(xlim=(-0.02, 1.03), xlabel="Median coefficient", title="Third-root BP vs MUSIC")
    bx.title.set_fontsize(10)
    fig.legend(
        *ax.get_legend_handles_labels(),
        loc="lower left",
        bbox_to_anchor=(0.04, 0.115),
        ncol=2,
        frameon=False,
        fontsize=7.8,
    )
    fig.legend(
        *bx.get_legend_handles_labels(),
        loc="lower right",
        bbox_to_anchor=(0.99, 0.115),
        frameon=False,
        fontsize=7.8,
    )
    fig.text(
        0.045,
        0.032,
        "Effect of station weighting by N neighbors. The MUSIC authors give each station equal weight. The BP default is 1/(1 + N within 250 km).\nEach row uses the same accepted source times. Both maxima lie inside the 2 km grid and exceed 5% of their event maxima.",
        fontsize=8,
    )
    for ext in ("pdf", "png"):
        fig.savefig(root / ("Six_earthquakes_peak_diagnostics." + ext), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    run(p.parse_args().directory)
