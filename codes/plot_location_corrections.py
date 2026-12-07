"""Map earthquake location corrections and compare them against independent epicenters.

The mainshock panels show the same compact rupture peaks for the ordinary and
spatial corrections. Station travel times are changed before imaging. The other
two corrections move the ordinary locations after imaging.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.spatial.distance import cdist

from calibrate_aftershocks import read_rows, table
from compare_location_corrections import (
    geographic,
    local_offsets,
    position,
    smoothing_length,
    training_set,
)
from figure_titles import heading

LABELS = {
    "ordinary": "Ordinary P times",
    "station_time": "Station travel times",
    "static": "One map shift",
    "smooth": "Local map shifts",
}
COLORS = {
    "ordinary": "#333333",
    "station_time": "#0074a7",
    "static": "#b5482e",
    "smooth": "#80529c",
}
MARKS = {"ordinary": "o", "station_time": "^", "static": "s", "smooth": "D"}


def coordinates(rows, prefix, center):
    lat = np.array([float(r[prefix + "_lat"]) for r in rows])
    lon = np.array([float(r[prefix + "_lon"]) for r in rows])
    return position(lat, lon, center)


def map_field(axis, event, apparent, catalog, half_width, folder, method):
    """Draw displacement from an apparent epicenter to the independent catalog epicenter."""
    keep = training_set(apparent, catalog)
    app, cat = apparent[keep], catalog[keep]
    delta = cat - app
    width = smoothing_length(app, cat)
    x = np.arange(-half_width, half_width + 1.0, 10.0)
    east, north = np.meshgrid(x, x)
    grid = np.column_stack((east.ravel(), north.ravel()))
    displacement = local_offsets(app, delta, grid, width)
    count = (cdist(grid, app) <= width).sum(axis=1)
    valid = np.isfinite(displacement).all(axis=1)
    output = []
    for point, offset, n in zip(
        grid[valid], displacement[valid], count[valid], strict=True
    ):
        lat, lon = geographic(point, event)
        size = np.linalg.norm(offset)
        azimuth = np.degrees(np.arctan2(*offset)) % 360.0 if size else ""
        output.append(
            dict(
                latitude=lat,
                longitude=lon,
                east_km=offset[0],
                north_km=offset[1],
                distance_km=size,
                azimuth_deg=azimuth,
                earthquakes_within_bandwidth=n,
                bandwidth_km=width,
            )
        )
    table(
        folder / f"{method}_grid_shifts.tsv",
        (
            "latitude",
            "longitude",
            "east_km",
            "north_km",
            "distance_km",
            "azimuth_deg",
            "earthquakes_within_bandwidth",
            "bandwidth_km",
        ),
        output,
    )
    # Thin the arrows for print only. Their lengths on the map are in kilometres.
    stride = max(2, int(np.ceil(len(x) / 14)))
    visible = np.zeros_like(east, dtype=bool)
    visible[::stride, ::stride] = True
    show = visible.ravel() & valid
    if valid.any():
        axis.contourf(
            east,
            north,
            valid.reshape(east.shape).astype(float),
            levels=[0.5, 1.5],
            colors=["#e9edf9"],
            zorder=0,
        )
    if show.any():
        axis.quiver(
            *grid[show].T,
            *displacement[show].T,
            angles="xy",
            scale_units="xy",
            scale=1,
            color="#76568d",
            width=0.006,
            zorder=2,
        )
    if len(keep):
        axis.quiver(
            *app.T,
            *delta.T,
            angles="xy",
            scale_units="xy",
            scale=1,
            color="#252525",
            width=0.006,
            zorder=3,
        )
        axis.scatter(*cat.T, marker="+", s=33, color="black", linewidth=0.9, zorder=4)
    rejected = np.setdiff1d(np.arange(len(apparent)), keep)
    if len(rejected):
        axis.scatter(*apparent[rejected].T, marker="x", s=26, c="#b5482e")
    axis.scatter(
        0, 0, marker="*", s=65, c="#bb5b32", edgecolor="white", lw=0.5, zorder=5
    )
    axis.set(
        xlim=(-half_width, half_width),
        ylim=(-half_width, half_width),
        aspect="equal",
        xlabel="East (km)",
        ylabel="North (km)",
    )
    noun = "earthquake" if len(keep) == 1 else "earthquakes"
    support = f"{width:g} km smoothing" if valid.any() else "no local shift"
    axis.set_title(f"{len(keep)} calibration {noun}   ·   {support}", fontsize=9)
    return app, cat, width


def locations_through_time(path, method, trial, center):
    """Extract isolated interior peaks above 5% of the event maximum from the named trial."""
    if not path or not path.is_file():
        return {}
    wanted = "third_root_BP" if method == "BP" else method
    return {
        float(r["source_time_s"]): position(
            float(r["latitude"]), float(r["longitude"]), center
        )
        for r in read_rows(path)
        if r["trial"] == trial
        and r["method"] == wanted
        and float(r["source_time_s"]) >= 0
        and int(r["isolated"])
        and not int(r["edge"])
        and float(r["relative_height"]) >= 0.05
    }


def plot_one(
    out, title, region, center, nstations, measured, ordinary_peaks, corrected
):
    """Publish one figure per array with BP first and MUSIC second."""
    fig, axes = plt.subplots(2, 3, figsize=(10.6, 6.8), layout=None)
    fig.subplots_adjust(
        left=0.082, right=0.975, top=0.835, bottom=0.17, hspace=0.57, wspace=0.39
    )
    heading(
        fig,
        title + "\n" + region + f" (N = {nstations}) · Earthquake location corrections",
        fontsize=13,
        y=0.977,
    )
    for method, axs in zip(("BP", "MUSIC"), axes, strict=True):
        loc = read_rows(measured / (method + "_apparent.tsv"))
        checks = read_rows(measured / (method + "_withheld.tsv"))
        apparent, catalog = (
            coordinates(loc, "apparent", center),
            coordinates(loc, "catalog", center),
        )
        pair = corrected.get(method)
        baseline = locations_through_time(
            pair or ordinary_peaks, method, "ordinary" if pair else "common", center
        )
        full = locations_through_time(pair, method, "common", center)
        span = max(
            70,
            10
            * np.ceil(
                1.10
                * max(
                    np.abs(apparent).max(initial=0),
                    np.abs(catalog).max(initial=0),
                    max((abs(v).max() for v in baseline.values()), default=0),
                )
                / 10
            ),
        )
        app, cat, width = map_field(
            axs[0], center, apparent, catalog, span, out, method
        )
        axs[0].set_ylabel(method + "\nNorth (km)", fontweight="medium")
        sets = {
            k: {
                r["event"]: float(r["error_km"])
                for r in checks
                if r["correction"] == k and r["error_km"]
            }
            for k in LABELS
        }
        for i, k in enumerate(LABELS):
            common = sorted(sets[k])
            values = [sets[k][e] for e in common]
            if not values:
                continue
            if i:
                for e in common:
                    axs[1].plot(
                        [0, i],
                        [sets["ordinary"][e], sets[k][e]],
                        color=".75",
                        lw=0.5,
                        zorder=0,
                    )
            axs[1].scatter(
                np.full(len(values), i),
                values,
                color=COLORS[k],
                marker=MARKS[k],
                s=15,
                zorder=2,
            )
            axs[1].plot(
                [i - 0.15, i + 0.15], [np.median(values)] * 2, color="black", lw=1.5
            )
        axs[1].set(
            xticks=range(4),
            xticklabels=["Ordinary", "Station\ntimes", "One\nshift", "Local\nshifts"],
            xlim=(-0.40, 3.4),
            ylabel="Epicentral error (km)",
            ylim=(0, None),
        )
        axs[1].set_title("Errors for withheld earthquakes", fontsize=9)
        track_rows = []
        for t, xy in sorted(baseline.items()):
            points = {"ordinary": xy}
            if t in full:
                points["station_time"] = full[t]
            if len(app):
                points["static"] = xy + np.median(cat - app, axis=0)
            move = local_offsets(app, cat - app, xy, width)[0]
            if np.isfinite(move).all():
                points["smooth"] = xy + move
            for k, pt in points.items():
                track_rows.append(
                    dict(
                        source_time_s=t,
                        correction=k,
                        east_km=pt[0],
                        north_km=pt[1],
                        distance_to_mainshock_km=np.linalg.norm(pt),
                    )
                )
        table(
            out / (method + "_mainshock.tsv"),
            (
                "source_time_s",
                "correction",
                "east_km",
                "north_km",
                "distance_to_mainshock_km",
            ),
            track_rows,
        )
        for k in LABELS:
            v = [r for r in track_rows if r["correction"] == k]
            axs[2].scatter(
                [r["source_time_s"] for r in v],
                [r["distance_to_mainshock_km"] for r in v],
                marker=MARKS[k],
                s=11 if k == "ordinary" else 15,
                facecolors="none",
                edgecolors=COLORS[k],
                lw=0.75,
            )
        axs[2].set(
            xlabel="Time after origin (s)",
            ylabel="Distance from hypocenter (km)",
            ylim=(0, None),
        )
        axs[2].set_title("Mainshock rupture peaks", fontsize=9)
        for ax in axs:
            ax.tick_params(labelsize=8)
        if not loc:
            axs[0].text(
                0.5,
                0.80,
                "No usable calibration earthquakes",
                ha="center",
                transform=axs[0].transAxes,
                size=8,
            )
            axs[1].text(
                0.5,
                0.5,
                "No independent test",
                ha="center",
                transform=axs[1].transAxes,
                size=8,
            )
    fig.legend(
        handles=[
            Line2D([], [], marker=MARKS[k], ls="", mec=COLORS[k], mfc="none", label=v)
            for k, v in LABELS.items()
        ],
        ncol=4,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.071),
        fontsize=8,
        frameon=False,
    )
    fig.text(
        0.082,
        0.025,
        "Black arrows join apparent and catalog epicenters. Purple arrows show the local shift where three earthquakes constrain it.\nEach gray line joins two locations of the same withheld earthquake. Mainshock distances use the isolated peaks in the ordinary image.",
        fontsize=8.1,
    )
    for ext in ("pdf", "png"):
        fig.savefig(out / ("location_corrections." + ext), dpi=175)
    plt.close(fig)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path, help="Directory with BP and MUSIC withheld-event locations")
    parser.add_argument("--center", nargs=2, type=float, required=True, metavar=("LAT", "LON"))
    parser.add_argument("--title", required=True, help="Earthquake date, magnitude and name")
    parser.add_argument("--region", required=True, help="Name of the station array")
    parser.add_argument("--stations", required=True, type=int, help="Accepted mainshock stations")
    parser.add_argument("--ordinary-peaks", type=Path, help="Ordinary mainshock peaks with trial=common")
    parser.add_argument("--bp-station-peaks", type=Path, help="Matched ordinary and corrected BP trials")
    parser.add_argument("--music-station-peaks", type=Path, help="Matched ordinary and corrected MUSIC trials")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    plot_one(args.out, args.title, args.region, args.center, args.stations, args.measurements,
             args.ordinary_peaks, {"BP": args.bp_station_peaks, "MUSIC": args.music_station_peaks})
