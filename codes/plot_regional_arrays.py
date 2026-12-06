"""Map the accepted vertical seismograms for the regional-array examples in the guide."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
from bp_plots import distance_rings, read_lines
from figure_titles import heading
from station_colors import STATION_CMAP


def plot(directory):
    with (directory / "arrays.tsv").open() as f:
        cases = list(csv.DictReader(f, delimiter="\t"))
    repo = Path(__file__).resolve().parents[1]
    with (repo / "catalog/events.csv").open() as f:
        origins = {r["event_name"]: r for r in csv.DictReader(f)}
    coast_x, coast_y = read_lines("coast_10m.txt")
    fig, axes = plt.subplots(2, 3, figsize=(10.8, 6.7))
    fig.subplots_adjust(
        left=0.06, right=0.94, top=0.845, bottom=0.12, wspace=0.45, hspace=0.46
    )
    heading(
        fig,
        "Regional arrays recording large earthquakes\nAccepted 0.25–1 Hz direct P seismograms",
        y=0.969,
        fontsize=14,
    )
    for ax, case in zip(axes.flat, cases, strict=True):
        with (repo / case["station_file"]).open() as f:
            stations = [
                r for r in csv.DictReader(f, delimiter="\t") if r["trial"] == "common"
            ]
        lat, lon, cc = np.array(
            [
                (float(s["latitude"]), float(s["longitude"]), float(s["first_P_CCC"]))
                for s in stations
            ]
        ).T
        xpad, ypad = max(np.ptp(lon) * 0.12, 0.65), max(np.ptp(lat) * 0.12, 0.65)
        xlim, ylim = (
            (lon.min() - xpad, lon.max() + xpad),
            (lat.min() - ypad, lat.max() + ypad),
        )
        inside = (
            (coast_x >= xlim[0] - 1)
            & (coast_x <= xlim[1] + 1)
            & (coast_y >= ylim[0] - 1)
            & (coast_y <= ylim[1] + 1)
        )
        ax.plot(
            np.where(inside, coast_x, np.nan),
            np.where(inside, coast_y, np.nan),
            lw=0.55,
            color=".42",
        )
        origin = origins[case["event_id"]]
        distance_rings(
            ax, {k: float(origin[k]) for k in ("lat", "lon")}, np.mean(xlim), xlim, ylim
        )
        points = ax.scatter(
            lon,
            lat,
            s=18,
            marker="^",
            c=cc,
            cmap=STATION_CMAP,
            vmin=cc.min(),
            vmax=1,
            edgecolor=".30",
            linewidth=0.25,
            zorder=4,
        )
        bar = fig.colorbar(points, ax=ax, fraction=0.043, pad=0.025)
        bar.ax.tick_params(labelsize=6)
        bar.locator = MaxNLocator(4)
        bar.update_ticks()
        ax.set(xlim=xlim, ylim=ylim, aspect=1 / np.cos(np.deg2rad(lat.mean())))
        ax.set_title(
            f"{case['region']} (N = {len(stations)})\n{origin['utc'][:10]} M{float(origin['mag']):.1f} {case['earthquake']}",
            fontsize=9,
        )
        ax.xaxis.set_major_locator(MaxNLocator(4))
        ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.tick_params(labelsize=8)
    fig.text(
        0.06,
        0.039,
        "Station color gives the correlation of each shifted P seismogram with the stack of the other accepted stations.",
        fontsize=9,
    )
    for ext in ("pdf", "png"):
        fig.savefig(directory / ("Regional_arrays_M7.8_and_larger." + ext), dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    plot(p.parse_args().directory)
