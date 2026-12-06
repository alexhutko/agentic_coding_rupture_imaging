#!/usr/bin/env python3
"""Plot locations measured before display to show how the threshold and footprint change a rupture map."""

import argparse
import ast
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from source_time_colors import SOURCE_TIME
import numpy as np

import bp_plots
import bp_stack
from compare_imaging import LABELS, METHODS
from plot_paired_imaging import footer
from summarize_imaging_comparison import CASES, EVENTS, read
import csv


def plot_arrays(root, event, arrays, ev, out):
    """Show both accepted apertures relative to the epicenter on a geographic base."""
    fig, ax = plt.subplots(figsize=(5.9, 5.9))
    fig.subplots_adjust(left=0.08, right=0.92, top=0.87, bottom=0.23)
    bp_plots.station_projection(ax, ev)
    for array, color in zip(arrays, ("#ad3430", "#285988"), strict=True):
        stations = [r for r in read(root / event / array, "stations") if r["trial"] == "common"]
        lat = np.array([float(s["latitude"]) for s in stations])
        lon = np.array([float(s["longitude"]) for s in stations])
        distance, az = bp_stack.dist_az(ev["lat"], ev["lon"], lat, lon)
        az = np.radians(az)
        ax.scatter(
            distance * np.sin(az),
            distance * np.cos(az),
            s=12,
            marker="^",
            c=color,
            linewidth=0.2,
            edgecolors="white",
            label=f"{bp_plots.array_name(array)} (N={len(stations)})",
        )
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.045), frameon=False, fontsize=8, ncol=2)
    fig.suptitle(f"{ev['date']} M{ev['mag']:.1f} {EVENTS[event]}   ·   Stations used", fontsize=14, y=0.955)
    fig.text(
        0.065,
        0.055,
        f"{EVENTS[event]}. Triangles mark the accepted vertical P stations. The star marks the\nepicenter, at the center of the equal-distance projection. Circles are at 30°, 60° and 90°.",
        fontsize=8,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / event / f"{event}_station_arrays.{ext}", dpi=190)
    plt.close(fig)


def run(root, catalog, out, threshold, ring_threshold, selected_event):
    if not 0 <= threshold <= ring_threshold <= 1:
        raise ValueError(
            "Use fractional cutoffs from 0 to 1 with the ring at or above the dot threshold"
        )
    with catalog.open() as f:
        events = {r["event_name"]: r for r in csv.DictReader(f)}
    for event, arrays in CASES.items():
        if selected_event and event != selected_event:
            continue
        for array in arrays:
            d = root / event / array
            destination = out / event / array
            destination.mkdir(parents=True, exist_ok=True)
            settings = {r["quantity"]: r["value"] for r in read(d, "settings")}
            origin = events[settings["event"]]
            ev = {k: float(origin[k]) for k in ("lat", "lon", "mag")}
            ev["date"] = origin["utc"][:10]
            if array == arrays[0]:
                plot_arrays(root, event, arrays, ev, out)
            stations = [r for r in read(d, "stations") if r["trial"] == "common"]
            vals = [r for r in read(d, "peaks") if r["trial"] == "common"]
            distance, bearing = bp_stack.dist_az(
                ev["lat"],
                ev["lon"],
                np.array([float(s["latitude"]) for s in stations]),
                np.array([float(s["longitude"]) for s in stations]),
            )
            az = np.degrees(np.angle(np.exp(1j * np.radians(bearing)).mean())) % 360
            lo, hi = ast.literal_eval(settings['band_Hz'])
            w, e, s, n = map(float, settings["bounds_lon_lat"].split())
            dt = 2 / bp_stack.KM_PER_DEG
            grid = dict(
                lat_vec=np.linspace(s, n, 1 + round((n - s) / dt)),
                lon_vec=np.linspace(w, e, 1 + round((e - w) * np.cos(np.radians(ev["lat"])) / dt)),
            )
            fig, axes = plt.subplots(2, len(METHODS), figsize=(6.8, 6.6))
            fig.subplots_adjust(
                left=0.074, right=0.978, top=0.845, bottom=0.233, hspace=0.19, wspace=0.17
            )
            fig.suptitle(
                f"{ev['date']} M{ev['mag']:.1f} {EVENTS[event]}\n{bp_plots.array_name(array)} (N={len(stations)})",
                fontsize=12,
                y=0.977,
            )
            fig.text(
                0.5,
                0.878,
                "Effect of peak selection on the rupture map",
                ha="center",
                fontsize=11,
            )
            for i, m in enumerate(METHODS):
                for j, ax in enumerate(axes[:, i]):
                    rows = [
                        r
                        for r in vals
                        if r["method"] == m
                        and float(r["relative_height"]) >= threshold
                        and (not j or int(r["isolated"]))
                    ]
                    t = [float(r["source_time_s"]) for r in rows]
                    x = [float(r["longitude"]) for r in rows]
                    y = [float(r["latitude"]) for r in rows]
                    high = [float(r["relative_height"]) >= ring_threshold for r in rows]
                    bp_plots.draw_base(ax, grid, ev, ticks=True, scale=i == len(METHODS) - 1 and j == 1)
                    bp_plots.array_arrow(ax, az, label="")
                    sm = ax.scatter(
                        x,
                        y,
                        c=t,
                        vmin=0,
                        vmax=float(settings["source_end_s"]),
                        cmap=SOURCE_TIME,
                        s=14,
                        edgecolors="white",
                        linewidth=0.38,
                        zorder=5,
                    )
                    ax.scatter(
                        np.asarray(x)[high],
                        np.asarray(y)[high],
                        facecolors="none",
                        s=28,
                        edgecolors="#252525",
                        linewidth=0.55,
                        zorder=6,
                    )
                    ax.text(
                        0.03,
                        0.97,
                        f"{len(rows)} of {sum(r['method'] == m for r in vals)}",
                        ha="left",
                        va="top",
                        transform=ax.transAxes,
                        fontsize=7,
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.2),
                    )
                    ax.xaxis.set_major_locator(MaxNLocator(3))
                    ax.yaxis.set_major_locator(MaxNLocator(3))
                    ax.set_xlabel("")
                    ax.set_ylabel("")
                    ax.tick_params(labelsize=7, labelbottom=bool(j), labelleft=i == 0)
                    if not i:
                        ax.set_ylabel(
                            (f"Above {threshold:.0%}", f"Above {threshold:.0%} and isolated")[j],
                            fontsize=8,
                        )
                    if not j:
                        ax.set_title(LABELS[i], fontsize=9)
            cb = fig.colorbar(
                sm, cax=fig.add_axes([0.33, 0.156, 0.34, 0.018]), orientation="horizontal"
            )
            cb.set_label("Time after origin (s)", fontsize=8)
            cb.ax.tick_params(labelsize=7)
            footer(
                fig,
                f"{ev['date']} {EVENTS[event]}, {lo:g}–{hi:g} Hz. Stations lie {distance.min():.1f}°–{distance.max():.1f}° from the epicenter (star). Dots mark source maxima at successive times. Black rings mark peaks above {ring_threshold:.0%}. The lower row also requires one compact half-power lobe.",
            )
            for ext in ("png", "pdf"):
                fig.savefig(destination / f"{event}_{array}_peak_thresholds.{ext}", dpi=190)
            plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    p.add_argument(
        "--catalog", type=Path, default=Path(__file__).resolve().parents[1] / "catalog/events.csv"
    )
    p.add_argument(
        "--out",
        type=Path,
        help="Destination for the new figures (defaults to the results directory)",
    )
    p.add_argument("--event", choices=CASES, help="Draw one earthquake")
    p.add_argument(
        "--threshold", type=float, default=0.05, help="Minimum relative height for a dot"
    )
    p.add_argument(
        "--ring-threshold", type=float, default=0.20, help="Minimum relative height for a ring"
    )
    a = p.parse_args()
    run(a.results, a.catalog, a.out or a.results, a.threshold, a.ring_threshold, a.event)
