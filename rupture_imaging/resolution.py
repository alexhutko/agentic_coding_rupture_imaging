"""Measure the point-source image near the injected epicenter on the native grid.

The native run and the per-station-weighted control must use identical stations,
event, root and sampling. Each image is divided by its own strongest value at
the selected source time. Half-power widths follow geographic east and north
through the brightest cell. The widths describe the image of a point source
with these receivers, band, travel-time model and smoothing.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.basemap import Basemap
from obspy.geodetics import gps2dist_azimuth

from .fdsn import atomic


def crossings(axis, line):
    """Interpolate outward from the maximum to the nearest half-power crossings.

    Return None when a half-power contour stays above threshold at a grid edge.
    """
    peak = int(np.argmax(line))
    half = line[peak] / 2

    def side(indices):
        last = peak
        for i in indices:
            if line[i] <= half:
                return float(
                    axis[i] + (axis[last] - axis[i]) * (half - line[i]) / (line[last] - line[i])
                )
            last = i
        return None

    return side(range(peak - 1, -1, -1)), side(range(peak + 1, len(line)))


def measure(locations, power):
    """Locate the peak and measure cardinal widths without circularizing an asymmetric beam."""
    ys = np.unique(locations[:, 0])
    xs = np.unique(locations[:, 1])
    if len(xs) * len(ys) != len(locations) or len(np.unique(locations, axis=0)) != len(locations):
        raise ValueError("A unique rectangular native grid is required")
    field = np.zeros((len(ys), len(xs)))
    field[np.searchsorted(ys, locations[:, 0]), np.searchsorted(xs, locations[:, 1])] = power
    row, col = np.unravel_index(np.argmax(field), field.shape)
    if field[row, col] <= 0 or np.any(~np.isfinite(field)):
        raise ValueError("Invalid point-source power")
    field = field / field[row, col]
    west, east = crossings(xs, field[row, :])
    south, north = crossings(ys, field[:, col])
    lat, lon = float(ys[row]), float(xs[col])

    def km(a, b, c, d):
        return round(gps2dist_azimuth(a, b, c, d)[0] / 1000, 2)

    details = dict(
        peak_lat_lon=[lat, lon],
        east_west_half_power_width_km=None
        if west is None or east is None
        else km(lat, west, lat, east),
        north_south_half_power_width_km=None
        if south is None or north is None
        else km(south, lon, north, lon),
    )
    return xs, ys, field, details


def compare_response(native, weighted, destination):
    destination.mkdir(parents=True, exist_ok=True)
    runs = [json.loads((r / "manifest.json").read_text()) for r in (native, weighted)]
    if (
        runs[0].get("input_type", "observed") != "observed"
        or runs[1].get("input_type") != "weighted_point_source"
    ):
        raise ValueError("Need an observational run and an independent per-station control")
    if any(d.get("status") != "completed" for d in runs):
        raise ValueError("Both runs must complete")
    if any(
        runs[0][k] != runs[1][k]
        for k in ("array", "upstream", "event", "root", "grid_factor", "inputs")
    ):
        raise ValueError("Inputs, array or calculation differ")
    if (native / "figures" / "accepted-stations.csv").read_bytes() != (
        weighted / "figures" / "accepted-stations.csv"
    ).read_bytes():
        raise ValueError("Station identifiers, weights or MCCC corrections differ")
    with (
        np.load(native / "data" / "beam-power.npz", allow_pickle=False) as a,
        np.load(weighted / "data" / "beam-power.npz", allow_pickle=False) as b,
    ):
        t = a["time_s"]
        loc = a["locations_deg"]
        if not np.array_equal(t, b["time_s"]) or not np.array_equal(loc, b["locations_deg"]):
            raise ValueError("Different grid or frame times")
        p, q = a["point_source_power"], b["data_power"]
        # The imposed pulse is at zero; search the actual published frame interval.
        (native_table,) = (native / "data").glob("*PeakAmps*.txt")
        centers = np.loadtxt(native_table, skiprows=1, ndmin=2)[:, 0]
        j = np.flatnonzero(np.isin(t, centers))
        k = j[np.argmax(p[:, j].max(axis=0))]
        kw = j[np.argmax(q[:, j].max(axis=0))]
        xs, ys, first, d1 = measure(loc, p[:, k])
        _, _, second, d2 = measure(loc, q[:, k])
    event = runs[0]["event"]
    array = runs[0]["array"]
    lon, lat = float(event["Longitude"]), float(event["Latitude"])
    figure, axes = plt.subplots(
        1, 2, figsize=(9, 4.5), sharex=True, sharey=True, layout="constrained"
    )
    # A common source-scale view includes the union of both -10 dB lobes.
    yy, xx = np.where((first >= 0.1) | (second >= 0.1))
    dx = np.median(np.diff(xs))
    dy = np.median(np.diff(ys))
    xlim = max(xs[0], min(xs[xx].min(), lon) - 2 * dx), min(xs[-1], max(xs[xx].max(), lon) + 2 * dx)
    ylim = max(ys[0], min(ys[yy].min(), lat) - 2 * dy), min(ys[-1], max(ys[yy].max(), lat) + 2 * dy)
    for ax, z, name in zip(
        axes, [first, second], ["Upstream synthetic arm", "Each station’s weighted synthetic"]
    ):
        world = Basemap(
            projection="cyl",
            llcrnrlon=xlim[0],
            urcrnrlon=xlim[1],
            llcrnrlat=ylim[0],
            urcrnrlat=ylim[1],
            resolution="i",
            ax=ax,
        )
        im = ax.pcolormesh(
            xs,
            ys,
            10 * np.log10(np.maximum(z, 0.01)),
            shading="nearest",
            cmap="magma",
            vmin=-20,
            vmax=0,
        )
        ax.contour(xs, ys, z, levels=[0.5], colors=["white"], linewidths=0.85)
        world.drawcoastlines(color="#57b5ce", linewidth=0.7)
        ax.scatter(lon, lat, marker="+", color="white", s=72, lw=1.4)
        ax.set(xlim=xlim, ylim=ylim, xlabel="Longitude (°)", title=name)
        ax.set_xticks(np.linspace(*xlim, 5).round(2)[1:-1])
        ax.set_yticks(np.linspace(*ylim, 5).round(2)[1:-1])
        ax.ticklabel_format(useOffset=False)
    axes[0].set_ylabel("Latitude (°)")
    figure.colorbar(im, ax=axes, label="Power at this time (dB relative to peak)", shrink=0.84)
    title = "Palu, Indonesia" if event.get("ForeignId") == "10953070" else event["Region"]
    figure.suptitle(f"{title}  ·  {array} point-source response  ·  source time {t[k]:g} s")
    figure.savefig(destination / "point-source.png", dpi=155)
    plt.close(figure)
    out = dict(
        native_peak_s=float(t[k]),
        weighted_peak_s=float(t[kw]),
        comparison_source_time_s=float(t[k]),
        native=d1,
        weighted=d2,
        grid_increment_lon_lat_deg=[dx, dy],
        normalized_map_max_abs_difference=float(np.max(np.abs(first - second))),
    )
    atomic(destination / "point-source.json", (json.dumps(out, indent=2) + "\n").encode())
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("native", "weighted", "output"):
        p.add_argument("--" + k, type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(compare_response(a.native, a.weighted, a.output), indent=2))
