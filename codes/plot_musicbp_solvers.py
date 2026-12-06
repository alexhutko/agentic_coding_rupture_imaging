#!/usr/bin/env python3
"""Show the authors' MUSIC map alongside the two Python frequency selections."""

from figure_titles import heading as figure_heading

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import bp_plots
import matplotlib.pyplot as plt
import numpy as np
from bp_stack import dist_az
from compare_musicbp_solvers import python_fields
from run_MUSIC import save
from scipy.io import loadmat


def plot(name, source, scratch, output):
    """Draw the last tested ten-second window on identical axes and one color scale."""
    work = scratch / name
    par = loadmat(work / "aligned.mat", simplify_cells=True)["ret"]
    freq = np.atleast_1d(loadmat(work / "reference_bins.mat", squeeze_me=True)["used"])
    start = int(par["end"])
    upstream = loadmat(work / "Input/Reference_MUSIC_Dir" / f"{start}smat")["Pm"].real
    lat, lon, trials = python_fields(source, par, [start], freq)
    native = trials[0][2][0][0].reshape(upstream.shape)
    matched = trials[1][2][0][0].reshape(upstream.shape)
    maps = [upstream, native, matched]
    low, high = min(v.min() for v in maps), max(v.max() for v in maps)
    grid = {"lat_vec": lat, "lon_vec": lon}
    ev = {"lat": par["lat0"], "lon": par["lon0"]}
    az = dist_az(ev["lat"], ev["lon"], par["r"][:, 1], par["r"][:, 0])[1]
    az = np.degrees(np.angle(np.exp(1j * np.radians(az)).mean())) % 360
    date = "2018-09-28" if name == "Palu" else "2011-03-11"
    mag, country, array = ("7.5", "Indonesia", "AU") if name == "Palu" else ("9.1", "Japan", "NA")
    fig, axs = plt.subplots(1, 3, figsize=(8.0, 5.3))
    fig.subplots_adjust(left=0.076, right=0.98, top=0.79, bottom=0.36, wspace=0.16)
    alignment = "archive-aligned P" if name == "Palu" else "MCCC-shifted P"
    figure_heading(fig,
        f"{date} M{mag} {name}, {country}   ·   MUSIC solver comparison\n"
        f"{start}–{start + 10} s from {alignment}   ·   N stations = {len(set(par['nm']))}",
        y=0.965,
        fontsize=13,
    )
    titles = ["MUSICBP", "Python · default bins", "Python · MUSICBP bins"]
    for i, (ax, field, title) in enumerate(zip(axs, maps, titles, strict=True)):
        im = bp_plots.draw_image(ax, (field - low) / (high - low), grid)
        bp_plots.draw_base(ax, grid, ev, scale=i == 2)
        bp_plots.array_arrow(ax, az, label=array)
        row, col = np.unravel_index(np.argmax(field), field.shape)
        ax.plot(
            lon[col], lat[row], marker="o", fillstyle="none", mec="black", mew=1.35, ms=8, zorder=10
        )
        ax.set_title(title, fontsize=10)
        ax.set_xticks([119.5, 120.0] if name == "Palu" else [141.8, 142.4, 143.0])
        ax.tick_params(labelsize=8)
        if i:
            ax.set_ylabel("")
            ax.tick_params(labelleft=False)
    bar = fig.colorbar(im, cax=fig.add_axes([0.28, 0.256, 0.46, 0.023]), orientation="horizontal")
    bar.set_label("MUSIC pseudospectrum, relative to common map range", fontsize=8.5)
    freqlab = lambda a: ", ".join(f"{f:g}" for f in a)
    caption = (
        f"{name}, {start}–{start + 10} s from aligned P. Colors span the same minimum and maximum in all three maps. "
        "Circles mark grid maxima. Arrows point toward the array. "
        f"MUSICBP sums {freqlab(freq)} Hz. The default Python calculation sums {freqlab(trials[0][1])} Hz. "
        "The right panel uses the MUSICBP frequencies on the same records."
    )
    save(fig, output / f"{name}_MUSICBP_matched_maps", caption, 0.16)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", choices=["Palu", "Tohoku"])
    p.add_argument("source", type=Path)
    p.add_argument("scratch", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    plot(args.event, args.source, args.scratch, args.output)
