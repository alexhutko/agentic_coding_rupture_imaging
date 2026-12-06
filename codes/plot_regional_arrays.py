"""Map stations retained in five regional BP tests from their final station lists."""

from figure_titles import heading as figure_heading
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from station_colors import STATION_CMAP
import numpy as np
from matplotlib.ticker import MaxNLocator
from bp_plots import distance_rings, read_lines


def plot(directory):
    with (directory / "arrays.tsv").open() as f:
        cases = list(csv.DictReader(f, delimiter="\t"))
    coast_x, coast_y = read_lines("coast_10m.txt")
    fig, axes = plt.subplots(2, 3, figsize=(11.0, 6.5))
    fig.subplots_adjust(left=.06, right=.95, top=.85, bottom=.13, wspace=.34, hspace=.44)
    figure_heading(fig, "Regional arrays that recorded teleseismic P", y=.97, fontsize=16)
    with (Path(__file__).resolve().parents[1] / "catalog/events.csv").open() as f:
        origins = {r["event_name"]: r for r in csv.DictReader(f)}
    for ax, case in zip(axes.flat, cases):
        with (directory / case["code"] / "stations.tsv").open() as f:
            stations = list(csv.DictReader(f, delimiter="\t"))
        lat, lon = np.array([(float(s["latitude"]),float(s["longitude"])) for s in stations]).T
        xpad = max(np.ptp(lon)*.12, 1.2)
        ypad = max(np.ptp(lat)*.12, 1.2)
        xlim = (lon.min()-xpad, lon.max()+xpad)
        ylim = (lat.min()-ypad, lat.max()+ypad)
        inside = (coast_x >= xlim[0]-1) & (coast_x <= xlim[1]+1) & (coast_y >= ylim[0]-1) & (coast_y <= ylim[1]+1)
        ax.plot(np.where(inside, coast_x, np.nan), np.where(inside, coast_y, np.nan), lw=.55, color=".42")
        origin = origins[case["event_id"]]
        distance_rings(ax, {k: float(origin[k]) for k in ("lat","lon")}, np.mean(xlim), xlim, ylim)
        cc = np.array([float(st["first_P_CCC"]) for st in stations])
        points = ax.scatter(lon, lat, s=17, marker="^", c=cc, cmap=STATION_CMAP, vmin=min(cc), vmax=1,
                            edgecolor=".35", linewidth=.25, zorder=4)
        bar = fig.colorbar(points, ax=ax, fraction=.035, pad=.025)
        bar.ax.tick_params(labelsize=6)
        bar.locator = MaxNLocator(3)
        bar.update_ticks()

        ax.set(xlim=xlim, ylim=ylim, aspect=1/np.cos(np.deg2rad(lat.mean())))
        ax.set_title(f"{case['region']}   ·   N = {len(stations)}\n{origin['utc'][:10]} {case['event_label'].split(' ', 1)[1]}", fontsize=10)
        ax.xaxis.set_major_locator(MaxNLocator(4)); ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.tick_params(labelsize=8)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(.06,.67,"▲   Accepted station\nColor gives first-P CCC",fontsize=11)
    axes.flat[-1].text(.06,.42,"30°–90° epicentral distance\n0.25–1 Hz regional P waves",fontsize=10,linespacing=1.6)
    fig.text(.06,.045,"Station coordinates in degrees. Each panel has its own geographic extent. The station count is measured after waveform selection.",fontsize=9)
    for ext in ("pdf","png"):
        fig.savefig(directory / ("Vanuatu_Bengkulu_Illapel_Tadine_Mandalay_station_arrays."+ext),dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    plot(p.parse_args().directory)
