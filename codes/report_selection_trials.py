"""Plot the archived station-funnel, distance trials and GSN polarity controls."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from station_maps import StationMap
from plot_paired_imaging import save, footer


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def plots(checks, out):
    checks = Path(checks)
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    hub = checks / "Hubbard_Glacier"
    all_stations = read(hub / "stations.tsv")
    results = read(hub / "trials.tsv")
    accepted = read(hub / "accepted.tsv")
    recovered = hub / "recovered/review"
    additional = (
        read(recovered / "trials.tsv") if (recovered / "trials.tsv").exists() else []
    )
    pool = [q for q in all_stations if q["stage"] == "offered"]
    keep = [
        q
        for q in accepted
        if q["max_distance_deg"] == "90" and q["window"] == "from -5 s"
    ]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.5, 4.9), width_ratios=(1.4, 1))
    fig.subplots_adjust(left=0.035, right=0.965, top=0.81, bottom=0.25, wspace=0.25)
    geo = StationMap(ax, [-130, -70, -70, -130], [24, 24, 54, 54], center=(-100, 40))
    for stage, data, color, size, marker in (
        ("Offered", pool, "#c0c1c0", 10, "o"),
        (
            "Downloaded",
            [q for q in all_stations if q["stage"] == "downloaded"],
            "#b86b38",
            16,
            "^",
        ),
        ("Accepted", keep, "#255b76", 20, "^"),
    ):
        geo.stations(
            [float(q["longitude"]) for q in data],
            [float(q["latitude"]) for q in data],
            c=color,
            s=size,
            marker=marker,
            edgecolors="none",
            zorder=2 + size / 20,
            label=stage,
        )
    if additional:
        original_ids = {
            r["station"] for r in all_stations if r["stage"] == "downloaded"
        }
        new = [
            r
            for r in read(recovered / "stations.tsv")
            if r["stage"] == "targeted download" and r["station"] not in original_ids
        ]
        geo.stations(
            [float(r["longitude"]) for r in new],
            [float(r["latitude"]) for r in new],
            s=46,
            marker="+",
            c="#873951",
            linewidths=1.2,
            zorder=6,
            label="Recovered",
        )
    geo.line(
        [-104, -91, -91, -104, -104],
        [33, 33, 49, 49, 33],
        color="#433845",
        lw=1,
        zorder=5,
    )
    ax.set_title("Archive coverage and accepted stations", fontsize=10)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=4,
        frameon=False,
        fontsize=7,
        columnspacing=0.65,
        handletextpad=0.17,
    )
    for j, (window, color) in enumerate(
        (("original", "#6b6b70"), ("from zero", "#7b8f4c"), ("from -5 s", "#386c87"))
    ):
        rows = [q for q in results if q["window"] == window]
        xs = np.arange(len(rows)) + (j - 1) * 0.25
        bars = bx.bar(
            xs,
            [int(q["accepted"]) for q in rows],
            width=0.23,
            color=color,
            label=window,
        )
        bx.bar_label(bars, padding=2, fontsize=7)
    bx.set(
        xticks=range(3),
        xticklabels=("30–55°", "30–70°", "30–90°"),
        ylabel="Accepted stations",
        title="Distance and correlation-window tests",
    )
    bx.set_ylim(0, max(int(q["accepted"]) for q in results) * 1.29)
    bx.legend(loc="upper left", frameon=False, fontsize=7)
    figure_heading(fig,
        "2025-12-06  M7.0 Hubbard Glacier   ·   North America (azimuth 100°)",
        fontsize=13,
        y=0.95,
    )
    footer(
        fig,
        "Box: 33–49°N, 104–91°W. The map includes offered and downloaded stations in this box and in the published 75°–125° swath. Only 14 of 218 stations in the box had downloaded seismograms. The bars use the original seismograms. A targeted request recovered US.KSU1 and US.ECSD, adding US.KSU1 to the 90° array.",
    )
    save(fig, out, "Hubbard_Glacier_station_coverage_and_windows")
    fig, axes = plt.subplots(1, 3, figsize=(9.7, 4.4), sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.78, bottom=0.32, wspace=0.16)
    controls = []
    for i, (tag, label) in enumerate(
        (
            ("Maule", "2010-02-27  M8.8 Maule"),
            ("Tohoku", "2011-03-11  M9.1 Tohoku"),
            ("Wharton_Basin", "2012-04-11  M8.6 Wharton"),
        )
    ):
        rows = read(checks / tag / "trials.tsv")
        controls += rows
        ax = axes[i]
        ax.set_title(label, fontsize=9.5)
        for k, window in enumerate(("from -5 s", "from -5 s, extended")):
            rr = [r for r in rows if r["window"] == window]
            for j, r in enumerate(rr):
                x = j + (k - 0.5) * 0.32
                num = int(r["accepted"])
                nflip = int(r["flipped"])
                ax.bar(x, num, 0.30, color=("#788da3", "#c29762")[k])
                if nflip:
                    ax.bar(x, nflip, 0.30, color="#6f365f")
                ax.text(x, num + 0.65, str(num), size=7, ha="center")
        ax.set_xticks(
            range(3),
            ["Recorded\nsign", "Allow flip\n±5 s", "Allow flip\n±2 s"],
            fontsize=8,
        )
        ax.set_xlabel(
            "N=" + rows[0]["downloaded"] + " downloaded IU + II stations", fontsize=8
        )
    axes[0].set_ylabel("Accepted stations")
    figure_heading(fig,
        "First-P polarity and lag in the global low-frequency array", size=13, y=0.946
    )
    from matplotlib.patches import Patch

    fig.legend(
        handles=[
            Patch(color="#788da3", label="−5 s to onset + 10 s"),
            Patch(color="#c29762", label="−5 s to at least +20 s"),
            Patch(color="#6f365f", label="Reversed among accepted"),
        ],
        loc="lower center",
        bbox_to_anchor=(0.5, 0.135),
        frameon=False,
        ncol=3,
        fontsize=8,
    )
    footer(
        fig,
        "Each test uses all downloaded IU and II verticals between 30° and 90°, the same SNR and CCC thresholds, and the 0.05–0.25 Hz band. A reversal is relative to the reference first P. Longer windows and larger allowed shifts can select a different pulse.",
    )
    save(fig, out, "GSN_Maule_Tohoku_Wharton_polarity_and_windows")
    with (out / "GSN_and_Hubbard_trials.tsv").open("w") as f:
        wr = csv.DictWriter(
            f,
            fieldnames=["station_pool", *results[0]],
            delimiter="\t",
            lineterminator="\n",
        )
        wr.writeheader()
        for label, trials in (
            ("downloaded IU and II", controls),
            ("original regional download", results),
            ("with targeted records", additional),
        ):
            wr.writerows(dict(station_pool=label, **r) for r in trials)


if __name__ == "__main__":
    import sys

    plots(*sys.argv[1:])
