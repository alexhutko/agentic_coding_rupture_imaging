"""Maps side by side for one array: BP, MUSIC and CS, summed over the rupture, and BP smearing removed."""

import csv

import numpy as np
from matplotlib.ticker import MaxNLocator

import bp_params
import bp_plots
import bp_stack
from plot_integrated_comparison import draw_oval, integrated_map, source_grid
from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME

PANELS = (("third_root_BP", "BP", "BP (N=3)"), ("MUSIC", "MUSIC", "MUSIC"), ("CS", "CS", "CS"))


def table(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def settings(path):
    return {r["quantity"]: r["value"] for r in table(path)}


def draw_maps(axes, folder, event, point_source=True, titles=True, dot=14):
    """Draw the maps on three axes. Returns the circles, for a color bar.

    point_source: a red oval on the BP map, the contour at 25% of the peak of the array response function (ARF).
    The ARF is the BP image of a synthetic point source at the star, with the same stations and weights.
    """
    info = settings(next(folder.glob("*_settings.tsv")))
    where = {"lat": float(event["lat"]), "lon": float(event["lon"])}
    grid = source_grid(info, where["lat"])
    stations = [r for r in table(next(folder.glob("*_stations.tsv"))) if r["trial"] == "common"]
    _, bearings = bp_stack.dist_az(where["lat"], where["lon"],
                                   np.array([float(r["latitude"]) for r in stations]),
                                   np.array([float(r["longitude"]) for r in stations]))
    azimuth = np.rad2deg(np.angle(np.mean(np.exp(1j * np.deg2rad(bearings))))) % 360
    peaks = [r for r in table(next(folder.glob("*_peaks.tsv")))
             if r["trial"] == "common" and r["isolated"] == "1" and float(r["source_time_s"]) >= 0
             and float(r["relative_height"]) >= 0.05]
    end = max([10.0] + [float(r["source_time_s"]) for r in peaks])
    for ax, (method, short, name) in zip(axes, PANELS):
        ax.imshow(integrated_map(folder, short), origin="upper", extent=bp_plots.map_extent(grid), zorder=1)
        bp_plots.draw_base(ax, grid, where, scale=short == "CS")
        bp_plots.array_arrow(ax, azimuth, "")
        rows = [r for r in peaks if r["method"] == method]
        dots = ax.scatter([float(r["longitude"]) for r in rows], [float(r["latitude"]) for r in rows],
                          c=[float(r["source_time_s"]) for r in rows], vmin=0, vmax=end, cmap=SOURCE_TIME,
                          s=DOT_AREA * dot, zorder=12, **DOT_EDGE)
        if point_source and short == "BP":
            draw_oval(ax, folder, grid)
        if titles:
            ax.set_title(name, fontsize=15)
        ax.set(xlabel="", ylabel="")
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.tick_params(labelsize=10, pad=2)
    return dots


def smearing_removed(folder):
    """The kept sources of the deconvolution: time, longitude, latitude and strength, or None without a table."""
    found = list(folder.glob("*_deconvolved.tsv"))
    if not found:
        return None
    rows = [r for r in table(found[0]) if r["kept"] == "1" and float(r["source_time_s"]) >= 0]
    return np.array([[float(r[k]) for k in ("source_time_s", "longitude", "latitude", "relative_strength")]
                     for r in rows]).reshape(-1, 4)


def draw_smearing_removed(ax, folder, event, clim, titles=True, dot=14):
    """BP smearing removed on one axis: the BP map faded, the red oval, and the kept sources sized by strength.

    clim: the time range of the colors of the other maps.
    """
    sources = smearing_removed(folder)
    info = settings(next(folder.glob("*_settings.tsv")))
    where = {"lat": float(event["lat"]), "lon": float(event["lon"])}
    grid = source_grid(info, where["lat"])
    stations = [r for r in table(next(folder.glob("*_stations.tsv"))) if r["trial"] == "common"]
    _, bearings = bp_stack.dist_az(where["lat"], where["lon"],
                                   np.array([float(r["latitude"]) for r in stations]),
                                   np.array([float(r["longitude"]) for r in stations]))
    ax.imshow(integrated_map(folder, "BP"), origin="upper", extent=bp_plots.map_extent(grid), zorder=1, alpha=0.45)
    bp_plots.draw_base(ax, grid, where, scale=False)
    bp_plots.array_arrow(ax, np.rad2deg(np.angle(np.mean(np.exp(1j * np.deg2rad(bearings))))) % 360, "")
    draw_oval(ax, folder, grid)
    if sources is not None and len(sources):
        order = np.argsort(sources[:, 3])[::-1]
        ax.scatter(sources[order, 1], sources[order, 2], c=sources[order, 0], vmin=clim[0], vmax=clim[1],
                   cmap=SOURCE_TIME, s=DOT_AREA * dot * (0.5 + 3 * sources[order, 3]), zorder=12, **DOT_EDGE)
    if titles:
        ax.set_title(bp_params.SMEARING_REMOVED, fontsize=15)
    ax.set(xlabel="", ylabel="")
    ax.xaxis.set_major_locator(MaxNLocator(3))
    ax.yaxis.set_major_locator(MaxNLocator(3))
    ax.tick_params(labelsize=10, pad=2)
