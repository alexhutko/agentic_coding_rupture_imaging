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
import matplotlib.patheffects as pe
from matplotlib.ticker import MaxNLocator
import numpy as np
from mpl_toolkits.basemap import Basemap
from obspy.geodetics import gps2dist_azimuth
from scipy.ndimage import label, maximum_filter
from pyproj import Geod
from scipy.interpolate import RegularGridInterpolator

from .fdsn import atomic
from .figures import save_figure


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


def measure(locations, power, strike_deg=None):
    """Measure two peak-crossing widths and search the full grid for secondary maxima.

    The primary lobe is the eight-connected region above or at half power that
    contains the maximum. On the remaining grid, compare each positive sample
    with its eight neighbors, including at the boundary. Report the strongest
    such local maximum and flag an edge result, whose lobe can extend beyond
    the grid. A shoulder sloping away from the primary peak is not a sidelobe.
    """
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

    regions, _ = label(field >= 0.5, structure=np.ones((3, 3)))
    secondary = (regions != regions[row, col]) & (field > 0)
    secondary &= field == maximum_filter(field, size=3, mode="constant", cval=-np.inf)
    sidelobe = None
    if secondary.any():
        y, x = np.unravel_index(np.argmax(np.where(secondary, field, -np.inf)), field.shape)
        sidelobe = dict(
            relative_power=float(field[y, x]),
            peak_lat_lon=[float(ys[y]), float(xs[x])],
            distance_from_main_peak_km=km(lat, lon, ys[y], xs[x]),
            on_grid_edge=bool(y in (0, len(ys) - 1) or x in (0, len(xs) - 1)),
        )
    # Sample through the peak along WGS84 geodesics. Bilinear interpolation
    # defines the half-power crossings between native cells without smoothing.
    # Quantify anisotropy, which two cardinal cuts alone can conceal.
    geod = Geod(ellps="WGS84")
    cell_km = min(km(lat, xs[0], lat, xs[1]), km(ys[0], lon, ys[1], lon))
    radius = max(km(lat, lon, y, x) for y in ys[[0, -1]] for x in xs[[0, -1]])
    step_km = max(cell_km / 25, 0.01)
    offsets = np.arange(-np.ceil(radius / step_km), np.ceil(radius / step_km) + 1) * step_km
    bearings = np.arange(180)
    angles, distances = np.broadcast_arrays(bearings[:, None], offsets[None, :])
    px, py, _ = geod.fwd(
        np.full(angles.shape, lon), np.full(angles.shape, lat), angles, distances * 1000
    )
    interp = RegularGridInterpolator((ys, xs), field, bounds_error=False, fill_value=np.nan)
    profiles = interp(np.stack([py, px], axis=-1))
    widths = {}
    for bearing, profile in zip(bearings, profiles):
        kept = np.isfinite(profile)
        left, right = crossings(offsets[kept], profile[kept])
        if left is not None and right is not None:
            widths[int(bearing)] = round(right - left, 2)
    details = dict(
        peak_lat_lon=[lat, lon],
        strongest_secondary_spatial_maximum=sidelobe,
        diameters_measured_of_180=len(widths),
        widest_half_power_cut_deg_km=max(widths.items(), key=lambda w: w[1]) if widths else None,
        narrowest_half_power_cut_deg_km=min(widths.items(), key=lambda w: w[1]) if widths else None,
        east_west_half_power_width_km=None
        if west is None or east is None
        else km(lat, west, lat, east),
        north_south_half_power_width_km=None
        if south is None or north is None
        else km(south, lon, north, lon),
    )
    if strike_deg is not None:
        details.update(
            reference_strike_deg=strike_deg,
            along_strike_half_power_width_km=widths.get(strike_deg % 180),
            across_strike_half_power_width_km=widths.get((strike_deg + 90) % 180),
        )
    return xs, ys, field, details


def compare_response(native, weighted, destination):
    destination.mkdir(parents=True, exist_ok=True)
    runs = [json.loads((r / "manifest.json").read_text()) for r in (native, weighted)]
    strike = 174 if runs[0]["event"].get("ForeignId") == "10953070" else None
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
    if runs[0].get("power_order", "native") != runs[1].get("power_order", "native"):
        raise ValueError("Data and point-source control use different power estimators")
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
        q = b["data_power"]
        # The imposed pulse is at zero; search the actual published frame interval.
        (native_table,) = (native / "data").glob("*PeakAmps*.txt")
        centers = np.loadtxt(native_table, skiprows=1, ndmin=2)[:, 0]
        j = np.flatnonzero(np.isin(t, centers))
        kw = j[np.argmax(q[:, j].max(axis=0))]
        if "point_source_power" not in a:
            # An observed-only run of the energy-first linear estimator has
            # one independent, station-weighted response. There is no second
            # (historical estimator) image with which to make a matched pair.
            _, _, _, weighted_measurement = measure(loc, q[:, kw], strike)
            out = dict(
                weighted_peak_s=float(t[kw]),
                weighted=weighted_measurement,
                comparison_source_time_s=float(t[kw]),
                power_order=runs[0].get("power_order", "native"),
            )
            atomic(
                destination / "point-source.json",
                (json.dumps(out, indent=2) + "\n").encode(),
            )
            return out
        p = a["point_source_power"]
        k = j[np.argmax(p[:, j].max(axis=0))]
        xs, ys, first, d1 = measure(loc, p[:, k], strike)
        _, _, second, d2 = measure(loc, q[:, k], strike)
    event = runs[0]["event"]
    array = runs[0]["array"]
    lon, lat = float(event["Longitude"]), float(event["Latitude"])
    figure, axes = plt.subplots(
        1, 2, figsize=(7.1, 3.7), sharex=True, sharey=True, layout="constrained"
    )
    # A common source-scale view includes the union of both -10 dB lobes.
    yy, xx = np.where((first >= 0.1) | (second >= 0.1))
    dx = np.median(np.diff(xs))
    dy = np.median(np.diff(ys))
    xlim = (
        max(xs[0], min(xs[xx].min(), lon) - 2 * dx),
        min(xs[-1], max(xs[xx].max(), lon) + 2 * dx),
    )
    ylim = (
        max(ys[0], min(ys[yy].min(), lat) - 2 * dy),
        min(ys[-1], max(ys[yy].max(), lat) + 2 * dy),
    )
    for ax, z, name in zip(
        axes,
        [first, second],
        ["(a) Native synthetic", "(b) Station-weighted synthetic"],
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
            rasterized=True,
        )
        ax.contour(xs, ys, z, levels=[0.5], colors=["white"], linewidths=0.85)
        world.drawcoastlines(color="#57b5ce", linewidth=0.7)
        ax.scatter(
            lon,
            lat,
            marker="+",
            color="white",
            s=88,
            lw=1.3,
            zorder=5,
            path_effects=[pe.withStroke(linewidth=3.0, foreground="black")],
        )
        ax.set(xlim=xlim, ylim=ylim, xlabel="Longitude (°E)")
        ax.set_title(name, fontsize=10)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.ticklabel_format(useOffset=False)
    axes[0].set_ylabel("Latitude (°N)")
    figure.colorbar(
        im,
        ax=axes,
        label="Relative beam power (dB)",
        shrink=0.84,
        ticks=[-20, -15, -10, -5, 0],
    )
    title = "Palu, Indonesia" if event.get("ForeignId") == "10953070" else event["Region"]
    figure.suptitle(f"{title}  ·  {array} point-source response  ·  source time {t[k]:g} s")
    save_figure(figure, destination / "point-source.png")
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
