"""Plot the two-source-time sample-delay test for the Wenchuan and Mandalay European arrays.

Run check_fractional_delays.py for each event with --save-maps, naming the
two products EVENT.npz and EVENT.tsv. The event directories hold the original
earthquake coordinates and the mean azimuth of the stations used in the test.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from bp_plots import POWER_CMAP, array_arrow
from bp_stack import local_km


def plot(inputs, original, output):
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 7.7))
    fig.subplots_adjust(left=.12, right=.83, bottom=.175, top=.89, wspace=.22, hspace=.40)
    figure_heading(fig, "Effect of rounding direct-P delays to 0.01 s", fontsize=14, y=.98)
    for pair, name in zip(axes, ("Wenchuan", "Mandalay"), strict=True):
        state_file, = original.glob(f"*_{name}_*/render-state.json")
        state = json.loads(state_file.read_text())
        event = state["ev"]
        with (inputs / (name + ".tsv")).open() as f:
            rows = [r for r in csv.DictReader(f, delimiter="\t") if r["beam"] == "root"]
        with np.load(inputs / (name + ".npz")) as maps:
            t = maps["times"]
            assert [float(row["time_s"]) for row in rows] == list(t)
            lon, lat = np.meshgrid(maps["lon"], maps["lat"])
            x, y = local_km(event["lat"], event["lon"], lat, lon)
            fields = [maps[key].reshape(*lat.shape, len(t)) / maps["maximum"]
                      for key in ("interpolated", "nearest")]
        # Keep the complete half-power lobes in both frames at the same map scale.
        region = np.zeros(lat.shape, bool)
        for field in fields:
            region |= np.any(field >= .45 * field.max(axis=(0, 1)), axis=2)
        cx = .5 * (x[region].min() + x[region].max())
        cy = .5 * (y[region].min() + y[region].max())
        half = max(45, np.ptp(x[region]) / 2 + 16, np.ptp(y[region]) / 2 + 16)
        info = next(a for a in state["arrays"] if a["name"] == rows[0]["array"])
        for i, (ax, row) in enumerate(zip(pair, rows, strict=True)):
            assert int(row["stations"]) == info["n_used"]
            image = ax.pcolormesh(x, y, fields[0][:, :, i], cmap=POWER_CMAP,
                                  vmin=0, vmax=.6, shading="auto", rasterized=True)
            for field, color, style, mark, method in zip(
                fields, ("white", "black"), ("-", "--"), ("x", "o"),
                ("interpolated", "nearest"), strict=True
            ):
                z = field[:, :, i]
                ax.contour(x, y, z, levels=[.5 * z.max()], colors=[color],
                           linestyles=[style], linewidths=1.25)
                px, py = local_km(event["lat"], event["lon"], float(row[method + "_lat"]),
                                  float(row[method + "_lon"]))
                ax.plot(px, py, marker=mark, color=color, ms=6.5, mew=1.2, mfc="none")
            ax.set(xlim=(cx-half, cx+half), ylim=(cy-half, cy+half), aspect="equal")
            ax.set_title(f'{str(event["time"])[:10]}  M{event["mag"]:.1f} {name}\n'
                         f'Europe (N={int(row["stations"]):,})  ·  {t[i]:g} s', fontsize=9)
            array_arrow(ax, info["az_center"], "Europe", left=True)
            ax.text(.97, .045, f'Δ {float(row["refined_peak_move_km"]):.2f} km',
                    transform=ax.transAxes, ha="right", fontsize=8,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=.9, pad=1.5))
            ax.tick_params(labelsize=8)
            if i == 0:
                ax.set_ylabel("North of epicenter (km)", fontsize=9)
            if name == "Mandalay":
                ax.set_xlabel("East of epicenter (km)", fontsize=9)
        pair[1].text(1.035, .5, f'{float(rows[0]["distance_min_deg"]):.1f}–'
                     f'{float(rows[0]["distance_max_deg"]):.1f}° to stations', rotation=90,
                     transform=pair[1].transAxes, va="center", ha="left", fontsize=8)
    bar = fig.colorbar(image, cax=fig.add_axes([.91, .32, .018, .42]))
    bar.set_label("Relative second-root beam power", fontsize=8)
    bar.ax.tick_params(labelsize=8)
    handles = [Line2D([], [], color=".5", marker="x", label="Fractional delay"),
               Line2D([], [], color=".12", ls="--", marker="o", mfc="none", label="100 Hz lookup")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .067),
               ncol=2, fontsize=8.5, frameon=False)
    fig.text(.5, .024, "Contours enclose half the peak power in each time slice. Symbols mark the refined maxima.",
             ha="center", fontsize=8)
    for ext in ("pdf", "png"):
        fig.savefig(output / f"Wenchuan_Mandalay_paired_snapshots.{ext}", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("inputs", "original", "output"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    plot(args.inputs, args.original, args.output)
