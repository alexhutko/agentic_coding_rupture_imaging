"""Draw the station distribution and source stability for the three-array station-spacing experiment."""

from figure_titles import heading as figure_heading

import csv
import bp_plots
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from station_colors import STATION_CMAP
import numpy as np
from matplotlib.ticker import MaxNLocator


def main():
    root = Path(__file__).resolve().parents[1]
    dest = root / "validation/station-spacing"
    distance = float(sys.argv[1])
    fig, axs = plt.subplots(
        3,
        3,
        figsize=(10.3, 7.05),
        height_ratios=[1.4, 0.70, 0.90],
        layout="constrained",
    )
    plt.rcParams["pdf.fonttype"] = 42
    fig.set_constrained_layout_pads(w_pad=0.07, h_pad=0.075, hspace=0.04, wspace=0.06)
    coast = np.loadtxt(root / "map_data/coast_110m.txt")
    cases = [
        ("Elbistan", "2023-02-06 M7.5 Elbistan", "Europe", "30–50°"),
        ("Illapel", "2015-09-16 M8.3 Illapel", "North America", "70–90°"),
        ("Mandalay", "2025-03-28 M7.7 Mandalay", "Europe", "70–90°"),
    ]
    with (root / "catalog/events.csv").open() as f:
        origins = {r["event_name"]: {"lat":float(r["lat"]), "lon":float(r["lon"])} for r in csv.DictReader(f)}
    max_dist = 0
    for col, (name, title, region, band) in enumerate(cases):
        a, b, c = axs[:, col]
        with (dest / (name + "-stations.tsv")).open() as f:
            r = list(csv.DictReader(f, delimiter="\t"))
        y = np.array([float(v["latitude"]) for v in r])
        x = np.array([float(v["longitude"]) for v in r])
        kept = np.array([v[f"used_{distance:g}km"] == "1" for v in r])
        event = next(v for k, v in origins.items() if k.startswith(title[:10].replace("-", "_")) and "_"+name+"_" in k)
        bp_plots.distance_rings(a, event, 0, (x.min()-1.5, x.max()+1.5), (y.min()-1.5, y.max()+1.5))
        a.plot(*coast.T, color="#7c8284", lw=0.54, zorder=1)
        a.scatter(
            x[~kept],
            y[~kept],
            c="#777e81",
            marker="o",
            s=9,
            linewidths=0,
            alpha=0.85,
            label="Omitted",
            zorder=2,
        )
        cc = np.array([float(v["stack_cc"]) for v in r])[kept]
        points = a.scatter(
            x[kept],
            y[kept],
            c=cc, cmap=STATION_CMAP, vmin=cc.min(), vmax=1.0,
            edgecolors="white",
            linewidths=0.35,
            marker="^",
            s=28,
            label="Retained",
            zorder=3,
        )
        bar = fig.colorbar(points, ax=a, orientation="horizontal", shrink=.76, pad=.02, aspect=32)
        bar.set_label("First-P correlation (CCC)", fontsize=7)
        bar.ax.tick_params(labelsize=7)
        mx, my = (
            max(2, (x.max() - x.min()) * 0.07),
            max(1.3, (y.max() - y.min()) * 0.07),
        )
        aspect = 1 / np.cos(np.deg2rad(np.median(y)))
        span = max(np.ptp(x) + 2 * mx, (np.ptp(y) + 2 * my) * aspect / 0.72)
        xm, ym = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2
        a.set_xlim(xm - span / 2, xm + span / 2)
        a.set_ylim(ym - span * 0.36 / aspect, ym + span * 0.36 / aspect)
        a.set_aspect(aspect, adjustable="box")
        a.set_title(f"{title}\n{region} (N={kept.sum()}/{len(kept)}) · {band}", fontsize=10)
        a.set_xlabel("Longitude (°)")
        a.set_ylabel("Latitude (°)")
        a.yaxis.set_major_locator(MaxNLocator(4))
        a.xaxis.set_major_locator(MaxNLocator(5))
        a.legend(loc="best", fontsize=7, framealpha=0.94, handletextpad=0.3)
        with (dest / (name + "-peaks.tsv")).open() as f:
            records = list(csv.DictReader(f, delimiter="\t"))
        main = sorted(
            [v for v in records if v["pulse"] == "strongest"],
            key=lambda v: float(v["spacing_km"]),
        )
        radii = [int(float(v["spacing_km"])) for v in main]
        idx = np.arange(len(radii))
        chosen = radii.index(distance)
        b.plot(
            idx,
            [int(v["stations"]) for v in main],
            ".-",
            color="#454d51",
            lw=1.2,
            markersize=5,
        )
        b.plot(chosen, int(main[chosen]["stations"]), "o", color="#b42c31", ms=6)
        b.set_ylabel("Stations retained")
        b.yaxis.set_major_locator(MaxNLocator(4, integer=True))
        b.set_ylim(bottom=0)
        b.set_title(
            f"{len(r)} stations before thinning · {kept.sum()} at {distance:g} km",
            fontsize=9,
        )
        for pulse, color, marker in [
            ("strongest", "#114c70", "o"),
            ("secondary", "#bc5c1d", "s"),
        ]:
            rows = sorted(
                [v for v in records if v["pulse"] == pulse],
                key=lambda v: float(v["spacing_km"]),
            )
            dx = [float(v["shifted_peak_km"]) for v in rows]
            max_dist = max(max_dist, max(dx))
            c.plot(
                idx,
                dx,
                linestyle="-" if pulse == "strongest" else "--",
                marker=marker,
                ms=4,
                markerfacecolor=color if pulse == "strongest" else "white",
                mew=0.95,
                color=color,
                lw=1.1,
                label=f"{rows[0]['control_time_s'].split('.')[0]} s · {float(rows[0]['control_fraction']):.0%}",
            )
        c.axhline(3, color="#555", ls=":", lw=1)
        c.legend(fontsize=7, loc="upper left", frameon=False, ncol=2, handlelength=2)
        c.set_ylabel("Peak displacement (km)")
        c.set_xlabel("Minimum station spacing (km)")
        for axis in (b, c):
            axis.set_xlim(-0.35, len(radii) - 0.6)
            axis.set_xticks(idx, radii, fontsize=7)
            axis.axvline(chosen, color="#b42c31", lw=0.8, alpha=0.5, zorder=0.5)
            axis.grid(axis="y", lw=0.4, color="#ddd")
            axis.set_axisbelow(True)
        for i, axis in enumerate([a, b, c]):
            axis.tick_params(labelsize=7)
            axis.text(
                -0.12 if i else -0.11,
                1.015,
                chr(ord("a") + i * 3 + col),
                transform=axis.transAxes,
                fontsize=10,
                fontweight="bold",
                va="bottom",
            )
    for axis in axs[2]:
        axis.set_ylim(-0.55, max(6, max_dist * 1.18))
    figure_heading(fig,
        "Station spacing and P-wave backprojection", fontsize=13, fontweight="medium"
    )
    for suffix in ("pdf", "png"):
        fig.savefig(
            dest / f"Elbistan_Illapel_Mandalay_station_spacing.{suffix}",
            dpi=300,
            bbox_inches="tight",
            pad_inches=0.08,
        )
    plt.close(fig)


if __name__ == "__main__":
    main()
