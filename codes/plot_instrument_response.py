"""Map the two Wenchuan and Maule response-removal comparisons on the catalog grids."""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path
from textwrap import fill

import bp_plots
import bp_stack as bp
import matplotlib.pyplot as plt
from station_colors import STATION_CMAP
import numpy as np
from matplotlib.lines import Line2D
from prepare_response_comparison import EVENTS, event_inputs


def plot_stations(event, work, results):
    """Show the actual accepted apertures and two examples of the paired P waves."""
    _, ev, _, array, _ = event_inputs(event)
    region = "Europe" if event == "Wenchuan" else "GSN"
    with np.load(work / f"{event}_traces.npz") as z:
        names, v, c = z["names"], z["velocity_used"], z["counts_used"]
        dist, az = bp.dist_az(ev["lat"], ev["lon"], z["lat"], z["lon"])
        angle = np.radians(az)
        x, y = dist * np.sin(angle), dist * np.cos(angle)
        fig = plt.figure(figsize=(7.6, 4.6))
        gs = fig.add_gridspec(
            2,
            2,
            width_ratios=(1, 1.24),
            left=0.05,
            right=0.98,
            bottom=0.28,
            top=0.82,
            wspace=0.24,
            hspace=0.66,
        )
        ax = fig.add_subplot(gs[:, 0])
        bp_plots.station_projection(ax, ev)
        rows = list(
            csv.DictReader(
                (results / f"{event}_stations.tsv").read_text().splitlines(),
                delimiter="\t",
            )
        )
        assert list(names) == [row["station"] for row in rows]
        cc = np.full(len(names), np.nan)
        for i in np.flatnonzero(v | c):
            cc[i] = np.median([float(rows[i][branch + "_stack_CC"]) for branch in ("velocity", "counts")
                               if rows[i][branch + "_used"] == "1"])
        for mask, marker, label in ((v & c, "^", "Both"), (v & ~c, "o", "Velocity only"),
                                     (c & ~v, "s", "Counts only")):
            if mask.any():
                points = ax.scatter(x[mask], y[mask], s=23, marker=marker, c=cc[mask], cmap=STATION_CMAP,
                                    vmin=np.nanmin(cc), vmax=1, edgecolors=".25", linewidths=.4,
                                    label=f"{label} (N={mask.sum()})", zorder=4)
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.015), ncol=2, fontsize=6.5)
        ax.set_title(f"{region} (N={sum(v | c)})", fontsize=9)
        bar = fig.colorbar(points, cax=fig.add_axes([.10, .165, .225, .012]), orientation="horizontal")
        bar.ax.tick_params(labelsize=6, pad=1, length=2)
        bar.ax.set_title("Correlation with the P stack (CCC)", fontsize=7, pad=2)
        # Show a station near the median of the common aperture and one station
        # lost in counts. Both examples have a valid response at origin time.
        correlations = np.array([float(r["counts_velocity_CC"]) for r in rows])
        typical = np.flatnonzero(v & c)[
            np.argmin(abs(correlations[v & c] - np.median(correlations[v & c])))
        ]
        example = "6E.TIL2..HHZ" if event == "Wenchuan" else "IU.SSPA.00.BHZ"
        time = float(z["t0"]) + float(z["dt"]) * np.arange(z["velocity_band"].shape[1])
        cut = (time >= -10) & (time <= 40)
        for j, idx in enumerate((typical, int(np.flatnonzero(names == example)[0]))):
            ax = fig.add_subplot(gs[j, 1])
            ax.axvspan(-5, 35, color=".94", zorder=0)
            for branch, color, ls in (
                ("velocity", "#00796e", "-"),
                ("counts", "#192c4f", "--"),
            ):
                tr = z[branch + "_band"][idx, cut]
                ax.plot(
                    time[cut],
                    tr / np.max(np.abs(tr)),
                    color=color,
                    ls=ls,
                    lw=1.15,
                    label=branch.capitalize(),
                )
            ax.set(
                xlim=(-10, 40),
                ylim=(-1.12, 1.12),
                yticks=[-1, 0, 1],
                title=f"{names[idx]} · {'both' if j == 0 else 'velocity only'} · counts/velocity CC {correlations[idx]:.2f}",
            )
            if j == 1:
                ax.set_xlabel("Time from predicted P (s)")
            if j == 1:
                ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.52), ncol=2, fontsize=7)
    figure_heading(fig,
        f"{str(ev['time'])[:10]} M{ev['mag']:.1f} {ev['place']}  ·  {region}\n"
        f"Station selection and {array['fmin']:g}–{array['fmax']:g} Hz P waves",
        y=0.985,
        fontsize=13,
    )
    caption = (
        "Symbols identify the station selections. Color gives the median stack CCC among reductions accepting each station. "
        "Shading marks the −5 to +35 s counts/velocity correlation before "
        "station corrections. Traces are normalized by peak amplitude."
    )
    fig.text(.055, .103, fill(caption, 114), va="top", fontsize=7.6)
    base = results / (event + "_stations_and_P_waves")
    fig.savefig(base.with_suffix(".png"), dpi=300)
    fig.savefig(base.with_suffix(".pdf"))
    base.with_suffix(".txt").write_text(fill(caption, 88) + "\n")
    plt.close(fig)


def plot(event, work, results):
    _, ev, _, array, _ = event_inputs(event)
    with np.load(work / f"{event}_maps.npz") as archive:
        d = dict(archive)
    with (results / f"{event}_snapshots.tsv").open() as f:
        rows = {
            (r["comparison"], r["pulse"]): r
            for r in csv.DictReader(f, delimiter="\t")
            if r["stack"] == "root"
        }
    y, x = d["lat_vec"], d["lon_vec"]
    region = "Europe" if event == "Wenchuan" else "GSN"
    fig, axes = plt.subplots(2, 2, figsize=(7.3, 8.7))
    fig.subplots_adjust(
        left=0.09, right=0.975, bottom=0.195, top=0.865, wspace=0.15, hspace=0.21
    )
    figure_heading(fig,
        f"{str(ev['time'])[:10]} M{ev['mag']:.1f} {ev['place']}  ·  {region}\n"
        f"Instrument response at {array['fmin']:g}–{array['fmax']:g} Hz",
        y=0.985,
        fontsize=14,
    )
    paint = None
    for row, pulse in enumerate(("strong", "secondary")):
        for col, mode in enumerate(("fixed", "realigned")):
            ax = axes[row, col]
            prefix = mode + "_" + pulse + "_"
            rec = rows[mode, pulse]
            counts = d[prefix + "counts"]
            paint = ax.imshow(
                counts / counts.max(),
                origin="lower",
                cmap=bp_plots.POWER_CMAP,
                extent=bp_plots.map_extent(d),
                vmin=0,
                vmax=1,
                interpolation="nearest",
            )
            bp_plots.draw_base(ax, d, ev, scale=row == 1 and col == 1)
            if region == "Europe":
                bp_plots.array_arrow(ax, array["az_center"], label="to Europe")
            for branch, color, symbol, style in (
                ("velocity", "#00796e", "o", "-"),
                ("counts", "#192c4f", "+", "--"),
            ):
                field = d[prefix + branch]
                ax.contour(
                    x,
                    y,
                    field,
                    [0.5 * field.max()],
                    colors=[color],
                    linewidths=1.05,
                    linestyles=style,
                    zorder=6,
                )
                py, px = d[prefix + branch + "_position"]
                ax.plot(
                    px,
                    py,
                    symbol,
                    markersize=8,
                    mfc="none",
                    mec=color,
                    mew=1.6,
                    zorder=9,
                )
            n1, n2 = rec["velocity_n"], rec["counts_n"]
            title = (
                "Fixed stations and P shifts"
                if col == 0
                else "Repeat station selection and alignment"
            )
            if row == 0:
                ax.set_title(
                    f"{title}\nN stations = {n1} (velocity), {n2} (counts)",
                    fontsize=9.2,
                    pad=5,
                )
            ax.text(
                0.03,
                0.955,
                f"{rec['snapshot_s']} s",
                ha="left",
                va="top",
                transform=ax.transAxes,
                fontsize=9.5,
                bbox=dict(facecolor="white", edgecolor=".65", pad=2),
                zorder=12,
            )
            if row == 0:
                ax.set_xlabel("")
            if col == 1:
                ax.set_ylabel("")
    fig.legend(
        handles=[
            Line2D(
                [],
                [],
                ls="-",
                c="#00796e",
                marker="o",
                mfc="none",
                label="Corrected velocity",
            ),
            Line2D([], [], ls="--", c="#192c4f", marker="+", label="Filtered counts"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, 0.938),
        ncol=2,
        fontsize=8,
    )
    cb = fig.colorbar(
        paint, cax=fig.add_axes([0.31, 0.115, 0.38, 0.011]), orientation="horizontal"
    )
    cb.set_label("Relative second-root beam power from filtered counts", fontsize=8)
    caption = (
        f"M{ev['mag']:.1f} {ev['place']}, {region}, {array['fmin']:g}–{array['fmax']:g} Hz. "
        "Shading shows the counts image divided by its own maximum at the indicated second after origin. "
        "Contours mark half the peak power of each calibration. Circles and crosses locate their "
        "maxima on a 0.5 km search. The blue dashed line marks the plate boundary."
    )
    if region == "GSN":
        caption += " Multiple half-power lobes allow the strongest grid point to change between distant locations."
    fig.text(0.06, 0.061, fill(caption, 111), fontsize=7.6, va="top", linespacing=1.25)
    base = results / (event + "_instrument_response")
    fig.savefig(base.with_suffix(".png"), dpi=300)
    fig.savefig(base.with_suffix(".pdf"))
    base.with_suffix(".txt").write_text(fill(caption, 88) + "\n")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("results", type=Path)
    a = p.parse_args()
    for event in EVENTS:
        plot(event, a.work, a.results)
        plot_stations(event, a.work, a.results)
