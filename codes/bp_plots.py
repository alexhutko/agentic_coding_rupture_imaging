"""
bp_plots.py - all figures and the animation of the backprojection codes.

What it does
    One function per figure:
      fig_data         fig1: station map, record sections before and after
                       alignment, overlay of the aligned P waves
      fig_summary      fig2: THE MAIN FIGURE: map of beam power with the
                       peak track colored by time, distance against time,
                       and peak beam power against time
      fig_velocity     fig3: position along the rupture axis against time,
                       with 2, 3, 4 km/s reference lines
      fig_arf          fig4: data and array response side by side
      fig_arrays       fig5: all arrays of one event side by side
      fig_lin_vs_root  fig6: linear stack  against Nth-root stack
      animation        data and array response frame by frame (made last)
    and summary_pdf, which turns the text summary of a run into a PDF file.

Inputs:  each function takes the result dictionary `res` of one array
         of one array, which names its compact plotting file
         holding the images, plus the event and parameter dictionaries.
Outputs: PNG (300 dpi), optionally PDF, and a caption text file next to
         each figure.  Each figure is announced with one printed line.

Conventions (the same in every figure, so that events, arrays and later
methods can be compared directly)
    - Power maps run from white through brown to purple as beam power increases.
    - Figure 2 colors locations from the earliest to the latest accepted second.
      Multi-array and two-stack comparisons share the event time scale.
    - Circle area proportional to beam power; bursts have a thick outline.
    - All maps of one event have the same extent (the grid) and are drawn
      in plain longitude/latitude with the aspect ratio 1/cos(latitude).
    - Coastline: Natural Earth (map_data/coast_*.txt).  Dashed blue lines:
      the plate-boundary file of the EarthScope archive.
    - Each beam-power curve is normalized to its event and array maximum.
"""

from figure_titles import heading as figure_heading

import math
import os
import shutil
import textwrap

from station_colors import STATION_CMAP
import numpy as np
import matplotlib

matplotlib.use("Agg")  # draw to files; no window is opened
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects
from matplotlib import animation as mpl_animation  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

import bp_metrics  # noqa: E402
import bp_params  # noqa: E402
from bp_params import event_filename  # noqa: E402
import bp_stack  # noqa: E402

# Source checkouts keep the coastlines alongside codes/. Installed modules
# find the same tables in the map_data package beside them.
from pathlib import Path
MAP_DATA = Path(__file__).resolve().parents[1] / "map_data"
if not MAP_DATA.is_dir():
    MAP_DATA = Path(__file__).resolve().parent / "map_data"
if bp_params.TIME_CMAP not in matplotlib.colormaps:
    from source_time_colors import SOURCE_TIME
    matplotlib.colormaps.register(SOURCE_TIME)
POWER_CMAP = LinearSegmentedColormap.from_list("bp_power", bp_params.POWER_CMAP_COLORS)
LINE_FILES = {}  # coastline files already read

plt.rcParams.update(
    {
        "font.size": bp_params.FONT_SIZE,
        "axes.linewidth": 0.6,
        "axes.titlesize": 9,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
    }
)


# ----------------------------------------------------------------------
# Helpers shared by the figures
# ----------------------------------------------------------------------
def read_lines(name):
    """Read a 'lon lat' text file with NaN lines as segment breaks (cached in memory)."""
    if name not in LINE_FILES:
        a = np.loadtxt(MAP_DATA / name, usecols=(0, 1))
        LINE_FILES[name] = (a[:, 0], a[:, 1])
    return LINE_FILES[name]


def static_maps(fields, par, histories):
    """Keep the maps used on paper and the peak curves. Full time series stay in RAM."""
    out = {}
    shape = (len(fields["lat_vec"]), len(fields["lon_vec"]))
    for key in ("lin", "root", "arf_lin", "arf_root"):
        if key not in histories:
            continue
        peak = histories[key]
        out["peak_" + key] = peak["pow"]
        if key in ("lin", "root", "arf_root"):
            summed = fields[key].sum(axis=1).reshape(shape)
            out["sum_" + key] = summed / max(float(summed.max()), np.finfo("f4").tiny)
        if key in ("root", "arf_root"):
            indices = snapshot_indices(fields["tau"], peak["pow"], par["peak_fraction"],
                                       max(1.0, 0.5 * par["t_avg"]))
            out["snapshot_indices" if key == "root" else "arf_snapshot_indices"] = indices
            out["snap_" + key] = fields[key][:, indices].T.reshape((len(indices), *shape))
        if key in ("lin", "root"):
            for item in ("lat", "lon", "median"):
                out[item + "_" + key] = peak[item]
    out["arf_peak_map"] = fields["arf_root"][
        :, np.argmax(out["peak_arf_root"])
    ].reshape(shape)
    out["arf_peak_lat"] = histories["arf_root"]["lat"]
    out["arf_peak_lon"] = histories["arf_root"]["lon"]
    return out


def load_plot_data(res, par):
    """Read the small plotting products or reduce an older full-grid archive in memory."""
    if "static_plots" in res:
        return res["static_plots"]
    with np.load(res["npz"]) as z:
        d = {k: z[k] for k in ("lat_vec", "lon_vec", "tau", "direct_p") if k in z}
        if "snapshot_indices" in z:
            for k in z.files:
                if (
                    k.startswith(("sum_", "peak_", "snap_", "arf_peak_"))
                    or k in ("snapshot_indices", "arf_snapshot_indices")
                ):
                    d[k] = z[k]
        else:
            fields = {
                **d,
                **{
                    k: z[k]
                    for k in ("lin", "root", "arf_lin", "arf_root", "glat", "glon")
                },
            }
            histories = {
                k: bp_metrics.peaks(
                    fields[k],
                    d["tau"],
                    fields["glat"],
                    fields["glon"],
                    d.get("direct_p"),
                )
                for k in ("lin", "root", "arf_lin", "arf_root")
            }
            d.update(static_maps(fields, par, histories))
    d["n_lat"], d["n_lon"] = len(d["lat_vec"]), len(d["lon_vec"])
    return d


def summed_image(cube, d):
    """Time-summed image of a power cube, as a map [n_lat, n_lon] normalized to 1."""
    image = cube.sum(axis=1).reshape(d["n_lat"], d["n_lon"])
    return image / image.max()


def map_extent(d):
    """Outer edges of the grid cells: west, east, south, north."""
    dlon = d["lon_vec"][1] - d["lon_vec"][0]
    dlat = d["lat_vec"][1] - d["lat_vec"][0]
    return [
        d["lon_vec"][0] - dlon / 2,
        d["lon_vec"][-1] + dlon / 2,
        d["lat_vec"][0] - dlat / 2,
        d["lat_vec"][-1] + dlat / 2,
    ]


def draw_image(ax, image, d):
    """Draw a power map (values 0 to 1) with the common color scale."""
    if "direct_p" in d:
        image = np.ma.masked_where(~d["direct_p"].reshape(image.shape), image)
    return ax.imshow(
        image,
        origin="lower",
        extent=map_extent(d),
        cmap=POWER_CMAP,
        vmin=0.0,
        vmax=1.0,
        aspect=1 / max(.01, math.cos(math.radians(np.mean(d["lat_vec"])))),
        interpolation="bilinear",
        zorder=1,
    )


def draw_base(ax, d, ev, ticks=True, scale=True, bounds=None):
    """Coastline, plate boundaries, epicenter star, scale bar and map limits."""
    x1, x2, y1, y2 = map_extent(d) if bounds is None else bounds
    for fname, color, width, style in [
        ("coast_10m.txt", bp_params.COLOR_COAST, 0.6, "-"),
        ("global_trenches_AV.txt", bp_params.COLOR_TRENCH, 0.8, "--"),
    ]:
        lon, lat = read_lines(fname)
        # Bring longitudes to within 180 deg of the epicenter (date line).
        lon = (lon - ev["lon"] + 180.0) % 360.0 - 180.0 + ev["lon"]
        # Keep only the points inside the map (plus 1 deg); put a break
        # (NaN) wherever points were dropped.
        k = np.where((lon > x1 - 1) & (lon < x2 + 1) & (lat > y1 - 1) & (lat < y2 + 1))[
            0
        ]
        if len(k) == 0:
            continue
        gap = np.where(np.diff(k) > 1)[0] + 1
        ax.plot(
            np.insert(lon[k], gap, np.nan),
            np.insert(lat[k], gap, np.nan),
            color=color,
            lw=width,
            ls=style,
            zorder=3,
        )
    ax.plot(
        ev["lon"],
        ev["lat"],
        marker="*",
        ms=11,
        mfc="white",
        mec=bp_params.COLOR_EPICENTER,
        mew=0.9,
        zorder=7,
    )
    ax.set_xlim(x1, x2)
    ax.set_ylim(y1, y2)
    ax.set_aspect(1.0 / math.cos(math.radians(ev["lat"])))
    if scale:
        km_per_deg_lon = bp_stack.KM_PER_DEG * math.cos(math.radians(ev["lat"]))
        width_km = (x2 - x1) * km_per_deg_lon
        bar = max((b for b in (.1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if b <= width_km / 4.), default=width_km / 4.)
        xb, yb = x1 + (0.05 if ticks else 0.11) * (x2 - x1), y1 + 0.05 * (y2 - y1)
        ax.plot(
            [xb, xb + bar / km_per_deg_lon],
            [yb, yb],
            "k-",
            lw=2,
            zorder=8,
            solid_capstyle="butt",
        )
        ax.text(
            xb + (0.5 * bar / km_per_deg_lon if ticks else 0),
            yb + 0.015 * (y2 - y1),
            "%g km" % bar,
            ha="center" if ticks else "left",
            va="bottom",
            fontsize=7 if ticks else 6.5,
            zorder=8,
        )
    if ticks:
        ax.set_xlabel("Longitude (deg)")
        ax.set_ylabel("Latitude (deg)")
    else:
        ax.set_xticks([])
        ax.set_yticks([])


def time_limits(par):
    """Use the complete post-origin imaging interval for every array of an event."""
    return 0.0, par["t_end"]


def speed_lines(ax, t_hi, s_hi, both_signs=False):
    """Reference lines through the origin for 2, 3 and 4 km/s, labeled along the line."""
    for v in bp_params.SPEED_LINES:
        ax.plot([0.0, t_hi], [0.0, v * t_hi], color="0.6", lw=0.7, zorder=1)
        if both_signs:
            ax.plot([0.0, t_hi], [0.0, -v * t_hi], color="0.6", lw=0.7, zorder=1)
        t_lab = min(0.96 * t_hi, 0.94 * s_hi / v)
        ax.text(
            t_lab,
            v * t_lab,
            "%.0f km/s" % v,
            fontsize=7,
            color="0.25",
            ha="right",
            va="bottom",
            rotation=math.degrees(math.atan2(v, 1.0)),
            rotation_mode="anchor",
            transform_rotates_text=True,
            zorder=6,
            path_effects=[patheffects.withStroke(linewidth=2.6, foreground="white")],
        )


def array_arrow(ax, az, label="to array", left=False):
    """Arrow in the upper right corner pointing from the source toward the array.

    A half-transparent white box, only a little larger than the arrow, keeps it
    visible where it runs along a coastline. Both lie on top of the map.
    """
    cx, cy, half = (0.10 if left else 0.89), 0.89, 0.06
    sx, sy = math.sin(math.radians(az)), math.cos(math.radians(az))
    wide, high = half * abs(sx) + 0.022, half * abs(sy) + 0.022
    ax.add_patch(
        matplotlib.patches.Rectangle(
            (cx - wide, cy - high), 2 * wide, 2 * high,
            transform=ax.transAxes, facecolor="white", edgecolor="none", alpha=0.5, zorder=19,
        )
    )
    ax.annotate(
        "",
        xy=(cx + half * sx, cy + half * sy),
        xytext=(cx - half * sx, cy - half * sy),
        xycoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0, shrinkA=0, shrinkB=0),
        zorder=20,
    )
    ax.text(
        cx,
        cy - 0.075,
        label,
        transform=ax.transAxes,
        ha="center",
        va="top",
        fontsize=6,
        zorder=9,
    )


def track_pulses(m):
    """Choose the times to label on the map of isolated one-second maxima.

    A gap in the location history starts a new series. Within each continuous
    series mark each local power maximum. If power changes monotonically, mark
    the strongest time retained by the spatial resolution test.
    """
    from scipy.signal import find_peaks

    times = np.asarray(m["track_time"])
    powers = np.asarray(m["track_pow"])
    selected = []
    for group in np.split(np.arange(len(times)), np.flatnonzero(np.diff(times) > 1.01) + 1):
        if not len(group):
            continue
        peaks, _ = find_peaks(powers[group])
        selected.extend(group[peaks])
        selected.append(group[np.argmax(powers[group])])
    return np.unique(selected).astype(int)


def label_peak_times(ax, lon, lat, times):
    """Place a boxed time beside every marked pulse, with a leader to its grid cell."""
    if not len(times):
        return
    coords = ax.transAxes.inverted().transform(ax.transData.transform(np.column_stack((lon, lat))))
    # In a dense rupture sequence put boxes in two ordered columns. Placing a
    # box along the same side as its source reduces crossed leaders. Separate
    # neighboring boxes vertically and keep the scale bar clear.
    order = np.argsort(coords[:, 0], kind="stable")
    for side, group in enumerate(np.array_split(order, 2)):
        if not len(group):
            continue
        group = group[np.argsort(coords[group, 1], kind="stable")]
        lo, hi = 0.16, 0.91
        gap = min(0.063, (hi - lo) / max(1, len(group) - 1))
        y = np.clip(coords[group, 1], lo, hi)
        for k in range(1, len(y)):
            y[k] = max(y[k], y[k-1] + gap)
        y[-1] = min(hi, y[-1])
        for k in range(len(y) - 2, -1, -1):
            y[k] = min(y[k], y[k+1] - gap)
        for index, row in zip(group, y):
            col = (max(0.17, min(0.37, coords[index, 0] - 0.13)) if side == 0
                   else min(0.85, max(0.63, coords[index, 0] + 0.13)))
            ax.annotate(f"{times[index]:g} s", (lon[index], lat[index]),
                        xytext=(col, row), textcoords="axes fraction", ha="center", va="center",
                        fontsize=6.8, zorder=9,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="0.70", lw=0.35),
                        arrowprops=dict(arrowstyle="-", color="0.25", lw=0.45,
                                        shrinkA=0, shrinkB=2))


def draw_track(ax, m, par, label_bursts=True, color_limits=None):
    """Draw a continuous track only between consecutive isolated peak locations."""
    from matplotlib.collections import LineCollection

    time = np.asarray(m["track_time"])
    power = np.asarray(m["track_pow"])
    lon, lat = np.asarray(m["track_lon"]), np.asarray(m["track_lat"])
    c1, c2 = color_limits if color_limits is not None else time_limits(par)
    idx = track_pulses(m) if label_bursts else np.arange(len(time))
    if label_bursts and len(time) > 1:
        xy = np.column_stack((lon, lat))
        keep = np.diff(time) <= 1.01
        segments = np.stack((xy[:-1], xy[1:]), axis=1)[keep]
        line = LineCollection(segments, cmap=bp_params.TIME_CMAP, clim=(c1, c2),
                              linewidths=1.45, zorder=5)
        line.set_array(time[:-1][keep])
        ax.add_collection(line)
    sc = ax.scatter(lon[idx], lat[idx], s=8 + 65 * power[idx], c=time[idx],
                    cmap=bp_params.TIME_CMAP, vmin=c1, vmax=c2, edgecolors="k",
                    linewidths=0.65, zorder=6)
    sc.set_path_effects([patheffects.withStroke(linewidth=1.6, foreground="white"),
                         patheffects.Normal()])
    if label_bursts:
        label_peak_times(ax, lon[idx], lat[idx], time[idx])
    return sc


def two_colorbars(
    fig, im, sc, box_power, box_time, power_label="Relative beam power (time sum)"
):
    """
    The two color scales that explain a map: beam power (shading) and time
    of the peak after the origin (color of the circles).
    box_power, box_time: [left, bottom, width, height] in figure fractions.
    """
    cb1 = fig.colorbar(im, cax=fig.add_axes(box_power), orientation="horizontal")
    cb1.set_label(power_label, fontsize=7, labelpad=2)
    cb2 = fig.colorbar(
        sc, cax=fig.add_axes(box_time), orientation="horizontal", extend="both"
    )
    cb2.set_label("Circle color: time after origin (s)", fontsize=7, labelpad=2)
    for cb in [cb1, cb2]:
        cb.ax.tick_params(labelsize=6.5)


def banner_text(res, par):
    """Lines for the red banner: unresolved source, lowest grade, or small magnitude."""
    lines = []
    if not res["m_root"]["resolved"]:
        lines.append(
            "SOURCE SPATIAL EXTENT UNRESOLVED: image is not distinguishable from a point source for this array"
        )
    if res.get("grade", "") == "D":
        lines.append("LOW QUALITY (BP grade D): %s" % "; ".join(res["reasons"]))
    if par["mag"] < bp_params.MAG_DESIGN_MIN:
        lines.append(
            "M %.1f is below the M %.1f design range: the method is not well suited to this event"
            % (par["mag"], bp_params.MAG_DESIGN_MIN)
        )
    return lines


def add_banner(fig, res, par):
    """Red banner across the top of the figure, if there is anything to warn about."""
    lines = banner_text(res, par)
    if len(lines) > 0:
        text = "\n".join([textwrap.fill(line, 120) for line in lines])
        fig.text(
            0.5,
            0.995,
            text,
            ha="center",
            va="top",
            fontsize=7,
            color="white",
            fontweight="bold",
            bbox=dict(facecolor="#c0392b", edgecolor="none", pad=3.0),
            zorder=20,
        )


ARRAY_NAMES = {
    "EU": "Europe",
    "NA": "North America",
    "AK": "Alaska",
    "AU": "Australia",
    "SA": "South America",
    "AS": "Asia",
    "ANT": "Antarctica",
    "AF": "Africa",
    "JP": "East Asia",
    "JK": "Japan and Korea",
    "TW": "Taiwan",
    "CAR": "Caribbean",
    "SEA": "Southeast Asia",
    "WA": "West Asia",
    "EA": "East Asia",
    "NEC": "Northeast China",
    "PAC": "Pacific",
    "GLOBAL": "Global (GSN)",
    "COMBINED": "Regional arrays",
    "Antarctica": "Antarctica",
}


def array_name(code):
    region = ARRAY_NAMES.get(code.split("_")[0], code)
    if "_aperture" in code:
        region += " aperture " + code.split("_aperture", 1)[1].split("_", 1)[0]
    return region + (
        " (azimuth " + format(float(code.split("_az")[1]), ".1f").rstrip("0").rstrip(".") + "°)" if "_az" in code else ""
    )


def title_text(res, ev, par):
    return (
        "%s  ·  %s  ·  M %.1f  ·  %g km depth\n%s  ·  N stations = %d  ·  %.2g–%.2g Hz"
        % (
            ev.get("place", ev["id"]),
            str(ev["time"])[:10],
            par["mag"],
            ev["depth"],
            res.get("region", array_name(res["name"])),
            res["n_used"],
            res["fmin"],
            res["fmax"],
        )
    )


def caption_tail(res, par):
    return (
        " %s. N stations = %d. Passband %.2g–%.2g Hz. Signed Nth-root stack, N = %d."
        % (
            res.get("region", array_name(res["name"])),
            res["n_used"],
            res["fmin"],
            res["fmax"],
            res["nroot"],
        )
    ) + (" Aftershock-calibrated P travel times." if res.get("travel_times") == "SEBP" else "")


def save_figure(fig, ev, out_dir, base, caption, make_pdf):
    """Write PNG (and PDF), the caption file, and announce the figure."""
    base = event_filename(ev, base)
    caption = caption if ev["place"] in caption else ev["place"] + ". " + caption
    png = os.path.join(out_dir, base + ".png")
    from matplotlib.transforms import Bbox

    width, height = fig.get_size_inches()
    lines = textwrap.wrap(caption, max(55, int(width * 15)))
    extra = 0.17 + len(lines) * 0.14
    fig.text(
        0.045,
        -0.045 / height,
        "\n".join(lines),
        va="top",
        ha="left",
        fontsize=8,
        linespacing=1.23,
    )
    area = Bbox.from_extents(0, -extra, width, height)
    fig.savefig(png, dpi=bp_params.FIG_DPI, bbox_inches=area)
    if make_pdf:
        fig.savefig(os.path.join(out_dir, base + ".pdf"), bbox_inches=area)
    plt.close(fig)
    with open(os.path.join(out_dir, base + ".txt"), "w") as f:
        f.write(textwrap.fill(caption, 100) + "\n")
    print("Figure written: %s" % png)


def power_curves(ax, d, res, par, with_dots=True, color_limits=None):
    """
    Peak beam power against time: Nth-root stack (gray fill), linear stack
    (blue line), array response (red dashes); dots colored by time as on
    the map; bars showing the two duration measurements.
    """
    tau = d["tau"]
    m = res["m_root"]
    root = d["peak_root"] / d["peak_root"].max()
    arf = d["peak_arf_root"] / d["peak_arf_root"].max()
    ax.fill_between(tau, 0.0, root, color="0.8", lw=0, zorder=1)
    ax.plot(
        tau,
        root,
        color=bp_params.COLOR_ROOT,
        lw=1.0,
        zorder=3,
        label="Nth-root stack (N = %d)" % res["nroot"],
    )
    if "peak_lin" in d:
        lin = d["peak_lin"] / d["peak_lin"].max()
        ax.plot(tau, lin, color=bp_params.COLOR_LINEAR, lw=1.0, zorder=2, label="linear stack")
    ax.plot(
        tau,
        arf,
        color=bp_params.COLOR_ARF,
        lw=1.0,
        ls="--",
        zorder=2,
        label="array response (point source)",
    )
    if with_dots and len(m["track_time"]) > 0:
        c1, c2 = color_limits if color_limits is not None else time_limits(par)
        idx = track_pulses(m)
        ax.scatter(
            np.asarray(m["track_time"])[idx],
            np.asarray(m["track_pow"])[idx],
            s=10,
            c=np.asarray(m["track_time"])[idx],
            cmap=bp_params.TIME_CMAP,
            vmin=c1,
            vmax=c2,
            edgecolors="k",
            linewidths=0.2,
            zorder=4,
        )
    for level, t1, t2, dur in [
        (bp_params.LEVEL_DUR_LOW, m["t10_first"], m["t10_last"], m["dur10"]),
        (bp_params.LEVEL_DUR_HIGH, m["t25_first"], m["t25_last"], m["dur25"]),
    ]:
        if dur == dur:
            ax.plot(
                [t1, t2], [level, level], color="k", lw=0.8, marker="|", ms=5, zorder=5
            )
            ax.text(
                t2 + 0.012 * (tau[-1] - tau[0]),
                level,
                "%.0f s at %.0f%%" % (dur, 100 * level),
                fontsize=6.5,
                va="center",
                zorder=6,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.6),
            )
    ax.set_xlim(tau[0], tau[-1])
    ax.set_ylim(0.0, 1.12)
    ax.set_xlabel("Time after origin (s)")
    ax.set_ylabel("Relative beam power")
    ax.grid(True, color="0.9", lw=0.4)


def record_section(ax, t, tr, dist, shift, t1, t2, norm_end):
    """Traces plotted at their epicentral distance; each scaled by its largest amplitude near P."""
    n = len(dist)
    spread = max(1.0, dist.max() - dist.min())
    scale = max(0.7, 2.7 * spread / max(10, n))
    for i in range(n):
        ti = t - shift[i]
        sel = (ti >= -5.0) & (ti <= norm_end)
        amp = np.abs(tr[i, sel]).max()
        if amp > 0.0:
            ax.plot(ti, dist[i] + scale * tr[i] / amp, color="k", lw=0.3)
    ax.set_xlim(t1, t2)
    ax.set_ylim(dist.min() - 2 * scale, dist.max() + 2 * scale)
    ax.set_xlabel("Time after predicted P (s)")


def distance_rings(ax, event, meridian, xlim, ylim):
    """Draw epicentral distance on a longitude/latitude station map, below the station symbols."""
    bearings = np.arange(0., 360.51, .5)
    for distance in (30, 60, 90):
        lat, lon = bp_stack.point_at(event["lat"], event["lon"], distance, bearings)
        x = meridian + (lon - meridian + 180) % 360 - 180
        x[1:][np.abs(np.diff(x)) > 180] = np.nan
        ax.plot(x, lat, color=".59", lw=.65, ls=(0, (3, 3)), zorder=0)
        dx, dy = np.diff(xlim)[0], np.diff(ylim)[0]
        inside = np.flatnonzero((x > xlim[0] + .04*dx) & (x < xlim[1] - .04*dx)
                                & (lat > ylim[0] + .06*dy) & (lat < ylim[1] - .06*dy))
        if len(inside):
            j = inside[np.argmin(abs(x[inside] - (xlim[0] + .18*dx)))]
            ax.text(x[j], lat[j], f"{distance}°", fontsize=7, color=".32", zorder=.8,
                    ha="center", va="center", bbox=dict(fc="white", ec="none", pad=.3, alpha=.85))


def arf_oval(ax, lon, lat, response):
    """Red oval: the ARF, the image of a synthetic point source at the star, at 25% of its peak power.

    More than one oval, or a stripe, means that the array also puts false copies of a source there.
    """
    if np.ptp(response) == 0 or not response.min() < bp_params.ARF_CONTOUR * response.max():
        return  # the oval is larger than the map
    for color, width, order in (("white", 2.4, 8), (bp_params.COLOR_ARF_OVAL, 1.4, 8.1)):
        ax.contour(lon, lat, response / response.max(), levels=[bp_params.ARF_CONTOUR], colors=[color],
                   linewidths=width, zorder=order)


def station_projection(ax, ev):
    """Azimuthal equidistant projection centered on the epicenter."""
    lon, lat = read_lines("coast_110m.txt")
    dist, az = bp_stack.dist_az(ev["lat"], ev["lon"], lat, lon)
    dist = np.where(dist <= 99.0, dist, np.nan)
    ax.plot(
        dist * np.sin(np.radians(az)),
        dist * np.cos(np.radians(az)),
        color=".42",
        lw=0.45,
        zorder=0,
    )
    az = np.radians(np.arange(361))
    for radius in (30, 60, 90):
        ax.plot(radius * np.sin(az), radius * np.cos(az), ls=(0,(3,3)), color=".62", lw=.65, zorder=0)
        ax.text(0, -radius, f"{radius}°", fontsize=6, ha="center", va="top")
    ax.plot(0, 0, marker="*", ms=10, mfc="white", mec="k", mew=0.8, zorder=6)
    ax.set(xlim=(-100, 100), ylim=(-100, 100), aspect="equal", xticks=[], yticks=[])
    for spine in ax.spines.values():
        spine.set_visible(True)


def station_map(arrays, ev, out_dir, make_pdf):
    """Show the stations used by each array together, including GSN overlap."""
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    fig.subplots_adjust(right=0.69, left=0.04, top=0.90, bottom=0.04)
    station_projection(ax, ev)
    colors = [
        "#c43b32",
        "#1873a6",
        "#338057",
        "#8d55a4",
        "#b87413",
        "#22767c",
        "#73553b",
        "#a74170",
    ]
    for j, res in enumerate(arrays):
        # The final roster gives a signed first-P correlation for each accepted station.
        table = os.path.join(out_dir, "stations_" + res["name"] + ".txt")
        with open(table) as handle:
            keys = next(handle).lstrip("#").split()
            rows = [dict(zip(keys, line.split())) for line in handle if line.strip()]
        used = [row for row in rows if row["USED"] == "1"]
        az = np.radians([float(row["AZ"]) for row in used])
        dist = np.array([float(row["DIST"]) for row in used])
        if len(arrays) == 1:
            cc = np.array([float(row["CC_LO"]) for row in used])
            measured = np.isfinite(cc) & (cc >= 0)
            if np.any(measured):
                points = ax.scatter((dist*np.sin(az))[measured], (dist*np.cos(az))[measured],
                                    c=cc[measured], cmap=STATION_CMAP, vmin=cc[measured].min(),
                                    vmax=1, marker="^", s=18, edgecolors=".35", linewidths=.25,
                                    label=f"{res.get('region', array_name(res['name']))} (N={len(used)})", zorder=3)
                bar = fig.colorbar(points, cax=fig.add_axes([.74,.31,.20,.025]), orientation="horizontal")
                bar.set_label("First-P CCC", fontsize=8)
                bar.ax.tick_params(labelsize=7)
                bar.locator = matplotlib.ticker.MaxNLocator(4)
                bar.update_ticks()
            continue
        glob = res["kind"] == "global"
        comparison = res.get("overlapping_aperture", False)
        color = "black" if glob else colors[j % len(colors)]
        ax.scatter(
            dist * np.sin(az),
            dist * np.cos(az),
            s=24 if glob else 20 if comparison else 12,
            marker="^" if comparison else "o",
            facecolors="none" if glob or comparison else color,
            edgecolors=color if glob or comparison else "white",
            linewidths=0.7 if glob or comparison else 0.25,
            label=res.get("region", array_name(res["name"])) + " · " + str(len(az)),
            zorder=6 if comparison else 5 if glob else 3,
        )
    ax.legend(
        loc="center left",
        bbox_to_anchor=(1.04, 0.5),
        title="Array · N stations",
        fontsize=7,
        frameon=False,
    )
    figure_heading(fig,
        f"{ev['place']}  ·  M{ev['mag']:.1f}  ·  {str(ev['time'])[:10]}  ·  station coverage",
        fontsize=11,
    )
    save_figure(
        fig,
        ev,
        out_dir,
        "station_arrays",
        f"Station coverage for the M{ev['mag']:.1f} {ev['place']} earthquake"
        + (". Color gives the signed low-frequency first-P CCC." if len(arrays) == 1 else ". Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack.")
        + ""
        + (" Open triangles identify the independent Alaska-centered stack at 0.25–1 Hz. It overlaps the North American array and is excluded from the regional sum."
           if any(r.get("overlapping_aperture") for r in arrays) else ""),
        make_pdf,
    )


def station_cc_panels(res, ev, par, dist, azimuth, cc):
    """Draw the Figure 1 station map with the signed broadband CCC measured on its accepted traces."""
    fig = plt.figure(figsize=(6.35, 8.35))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.58, 1.15, .89],
                          left=.115, right=.97, top=.93, bottom=.065, hspace=.40, wspace=.27)
    figure_heading(fig, title_text(res, ev, par), fontsize=10, y=.985)
    ax = fig.add_subplot(gs[0, 0])
    station_projection(ax, ev)
    az = np.radians(azimuth)
    colored = np.flatnonzero(np.isfinite(cc) & (cc >= 0))
    omitted = len(cc) - len(colored)
    # Some older stacks accepted a station at the imaging band whose broad-band
    # correlation is negative. Keep the signed measurement in the station table.
    cmap = STATION_CMAP
    if len(colored):
        order = colored[np.argsort(cc[colored])[::-1]]
        weakest = float(min(cc[order]))
        dots = ax.scatter((dist*np.sin(az))[order], (dist*np.cos(az))[order], c=cc[order],
                          cmap=cmap, vmin=weakest, vmax=1, s=13, edgecolors=".28",
                          linewidths=.22, zorder=3)
        if weakest >= 1:
            dots.set_array(None)
            dots.set_facecolor(cmap(1.))
    ax.set_title("(a) Stations", loc="left")
    notes = fig.add_subplot(gs[0, 1])
    notes.axis("off")
    lines = [f"N stations = {res['n_used']}",
             "Epicentral distance %.0f°–%.0f°" % tuple(res["dist_range"]),
             "Median 0.02–1 Hz P-stack CCC = %.2f" % np.nanmedian(cc),
             "RMS station correction %.2f s" % res["rms_shift"]]
    if omitted:
        lines.append(f"On map: {len(colored)} of {len(cc)} accepted stations")
    lines.extend(["", "Station selection"])
    lines.extend(f"{reason}  ·  {count}" for reason,count in res["culls"].items())
    notes.text(0,.98,"\n".join(lines),va="top",fontsize=6.8,linespacing=1.23)
    if len(colored) and weakest < 1:
        ticks = np.linspace(weakest, 1., 4)
        digits = min(8, max(3, int(np.ceil(-np.log10((1.-weakest)/3)))+1))
        bar = fig.colorbar(dots, cax=notes.inset_axes([.01,.056,.89,.044]),
                           orientation="horizontal", ticks=ticks)
        bar.set_ticklabels([f"{v:.{digits}f}".rstrip("0").rstrip(".") for v in ticks])
        bar.set_label("0.02–1 Hz first-P stack CCC",fontsize=7)
        bar.ax.tick_params(labelsize=6)
    elif len(colored):
        notes.text(.01, .05, "All mapped stations have CCC = 1", fontsize=7)
    return fig, gs, omitted


def station_cc_caption(ev, omitted):
    """Explain the map scale and account for any accepted station absent from the map."""
    return (f"Figure 1. Vertical P seismograms for {ev['place']}. The map colors accepted stations by "
             "0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces."
             + (f" {omitted} accepted station{'s' if omitted != 1 else ''} with negative or undefined "
                "broadband CCC omitted from the map." if omitted else "")
)


def fig_data(res, ev, par, phase_dist, phase_delay, out_dir, make_pdf):
    """Locate the stations and show their P arrivals on the same time axes before and after MCCC."""
    from p_wave_sections import (
        correlation_comb, display_bands, display_end, distance_comb, load_records,
        normalize_rows, shifted_records, stack_cc,
    )

    d = res.get("records") or load_records(res["npz"])
    broad, band, dt = display_bands(d["tr_bb"], d["tr_bp"], float(d["tr_dt"]))
    t0, dist, shifts = float(d["tr_t0"]), d["used_dist"], d["used_shift"]
    cc = stack_cc(broad, t0, dt, shifts, res["first_P_s"], res["kind"] == "global")
    end = display_end(broad, t0, dt, shifts, par["t_end"])
    seconds = np.arange(-5, end + dt / 2, dt)
    shifted = normalize_rows(shifted_records(band, t0, dt, shifts, seconds))
    from bp_align import p_correlation_window
    cc_window = p_correlation_window(res["first_P_s"], res["kind"] == "global")
    stations = distance_comb(dist)
    overlays = correlation_comb(cc, maximum=12)
    fig, gs, omitted = station_cc_panels(res, ev, par, dist, d["used_az"], cc)
    # A shared amplitude scale for each station permits a visual timing comparison.
    corrected = shifted_records(band[stations],t0,dt,shifts[stations],seconds)
    predicted = shifted_records(band[stations],t0,dt,np.zeros(len(stations)),seconds)
    peak = np.maximum(abs(corrected).max(axis=1),abs(predicted).max(axis=1))
    gain = .81 * max(1.,np.ptp(dist))/max(1,24-1)
    for col,(title,waves) in enumerate((("(b) Predicted P",predicted),("(c) MCCC shifted",corrected))):
        ax=fig.add_subplot(gs[1,col])
        if col == 1:
            ax.axvspan(*cc_window, color="#f0efeb", zorder=0)
        for i,w in enumerate(waves):
            ax.plot(seconds,dist[stations[i]] + gain*w/max(peak[i],1.e-20),color=".14",lw=.51)
        ax.axvline(0,color=".62",lw=.55,zorder=0)
        ax.set(xlim=(-5,end),ylim=(dist.min()-1.2*gain,dist.max()+1.2*gain),xlabel="Time after P (s)")
        ax.set_title(title, loc="left")
        if col==0: ax.set_ylabel("Epicentral distance (°)")
    for col,(title,waves) in enumerate((("(d) MCCC shifted · 0.02–1 Hz",normalize_rows(shifted_records(broad,t0,dt,shifts,seconds))),
                                    (f"(e) MCCC shifted · {res['fmin']:.2g}–{res['fmax']:.2g} Hz",shifted))):
        ax=fig.add_subplot(gs[2,col])
        ax.axvspan(*cc_window, color="#f0efeb", zorder=0)
        for w in waves[overlays]:
            ax.plot(seconds,w,color=".53",lw=.53,alpha=.78)
        ax.plot(seconds,waves.mean(axis=0),color="black",lw=1.1)
        ax.axvline(0,color=".62",lw=.55,zorder=0)
        ax.set(xlim=(-5,end),ylim=(-1.06,1.06),xlabel="Time after P (s)")
        ax.set_title(title,loc="left",fontsize=8)
        if col==0: ax.set_ylabel("Normalized amplitude")
    caption=(station_cc_caption(ev, omitted)
             + " "
             f"Panels b and c show the same {len(stations)} stations sampled by distance at the imaging band. "
             f"Panels d and e show {len(overlays)} traces sampled across the accepted CCC range and the arithmetic mean of all "
             f"{len(dist)} peak-normalized traces (black). All four panels span −5 to +{end} s."
             + f" {res.get('region', array_name(res['name']))}. N stations = {len(dist)}.")
    save_figure(fig,ev,out_dir,"fig1_data_"+res["name"],caption,make_pdf)


def migration_limits(arrays):
    """Use the same distance and source-time limits for all arrays of an event."""
    ms = [r["m_root"] for r in arrays]
    last = max((t for m in ms for t in m["track_time"]), default=0.0)
    far = max((d for m in ms for d in m["track_dist"]), default=0.0)
    return max(20.0, 10 * np.ceil((last + 2.0) / 10)), max(
        40.0, 20 * np.ceil(1.05 * far / 20)
    )


def fig_summary(res, ev, par, out_dir, make_pdf):
    """Time-integrated power, source migration and the peak beam-power history."""
    d = load_plot_data(res, par)
    m = res["m_root"]
    tau = np.asarray(m["track_time"])
    color_limits = (tau.min(), tau.max()) if len(tau) else (0., 1.)
    if len(tau) == 1:
        color_limits = (tau[0] - 0.5, tau[0] + 0.5)
    fig = plt.figure(figsize=(7.6, 6.5))
    gs = fig.add_gridspec(
        3,
        2,
        height_ratios=[2.6, 0.13, 1.15],
        width_ratios=[1.18, 1.0],
        left=0.10,
        right=0.975,
        bottom=0.09,
        top=0.845,
        wspace=0.36,
        hspace=0.64,
    )
    figure_heading(fig, title_text(res, ev, par), fontsize=10.5, y=0.986)
    ax = fig.add_subplot(gs[0, 0])
    im = draw_image(ax, d["sum_root"], d)
    draw_base(ax, d, ev)
    sc = draw_track(ax, m, par, color_limits=color_limits)
    if res["kind"] == "regional":
        array_arrow(ax, res["az_center"], left=True)
    x1, x2, y1, y2 = map_extent(d)
    # Use the same instantaneous point-source response as the isolation test.
    ref = d["arf_peak_map"]
    i, j = np.unravel_index(np.argmax(ref), ref.shape)
    xc = x1 + 0.77 * (x2 - x1)
    yc = y1 + 0.20 * (y2 - y1)
    ax.contour(
        d["lon_vec"] + xc - d["lon_vec"][j],
        d["lat_vec"] + yc - d["lat_vec"][i],
        ref / ref.max(),
        levels=[bp_params.ARF_CONTOUR],
        colors=[bp_params.COLOR_ARF_OVAL],
        linewidths=1.1,
        zorder=3,
    )
    ax.set_title("(a) Time-integrated beam power", loc="left", fontsize=9)
    ax = fig.add_subplot(gs[0, 1])
    dist = np.asarray(m["track_dist"])
    power = np.asarray(m["track_pow"])
    t_hi, d_hi = par.get("migration_axes", migration_limits([res]))
    speed_lines(ax, t_hi, d_hi)
    if len(tau):
        ax.scatter(
            tau,
            dist,
            s=7 + 47 * power,
            c=tau,
            cmap=bp_params.TIME_CMAP,
            vmin=color_limits[0],
            vmax=color_limits[1],
            edgecolors=".18",
            lw=0.45,
            zorder=2,
        )
    else:
        ax.text(
            0.5,
            0.5,
            "No isolated maximum",
            transform=ax.transAxes,
            ha="center",
            fontsize=8,
        )
    ax.set(
        xlim=(0, t_hi),
        ylim=(0, d_hi),
        xlabel="Time after origin (s)",
        ylabel="Distance from epicenter (km)",
    )
    ax.set_title("(b) Rupture migration vs. time", loc="left", fontsize=9)
    fit = bp_metrics.migration_fit(m, "radial")
    if fit:
        tt = np.array([fit["start"], fit["end"]])
        ax.plot(tt, fit["intercept"] + fit["speed"] * tt, "--", color="black",
                lw=1.1, label=f"{fit['speed']:.2f} km/s")
        ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="none")
    for col, artist, title in [
        (0, im, "Time-integrated relative beam power"),
        (1, sc, "Time after origin (s)"),
    ]:
        cax = fig.add_subplot(gs[1, col])
        if col == 1 and len(tau) <= 1:
            cax.set_axis_off()
            if len(tau):
                cax.scatter(.44, .5, s=25, color=sc.cmap(.5), edgecolors="k", lw=.5,
                            transform=cax.transAxes)
                cax.text(.5, .5, f"{tau[0]:g} s", va="center", transform=cax.transAxes)
            continue
        bar = fig.colorbar(artist, cax=cax, orientation="horizontal")
        if col == 1:
            # Print both endpoints so a reader can recover the time of the
            # first and last symbols even when they fall between round ticks.
            lo, hi = color_limits
            ticks = [v for v in bar.get_ticks() if lo + .12*(hi-lo) < v < hi - .12*(hi-lo)]
            bar.set_ticks([lo, *ticks, hi])
        bar.set_label(title, fontsize=8)
        bar.ax.tick_params(labelsize=7)
    ax = fig.add_subplot(gs[2, :])
    power_curves(ax, d, res, par, color_limits=color_limits)
    ax.legend(loc="upper right", fontsize=6.8, frameon=False)
    ax.set_title("(c) Peak beam power", loc="left", fontsize=9)
    caption = (
        "Figure 2. "
        + ev["place"]
        + ". Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above "
        + format(par["peak_fraction"], ".0%")
        + " of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 25% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. "
        "Gray lines mark constant radial speeds. "
        + (f"The dashed line fits epicentral distance at {fit['n']} isolated maxima from "
           f"{fit['start']:g} to {fit['end']:g} s, weighted by beam power. Its slope is "
           f"{fit['speed']:.2f} km/s and its free intercept is {fit['intercept']:.1f} km. "
           if fit else ("The array does not resolve the spatial extent of the source. "
                        if not m["resolved"] else "Too few peaks for a best fit line. "))
        + "Each curve in panel c is normalized to its own maximum."
        + caption_tail(res, par)
    )
    save_figure(fig, ev, out_dir, "fig2_summary_" + res["name"], caption, make_pdf)


def fig_velocity(res, ev, par, out_dir, make_pdf):
    """Figure 3: position of the peaks along the rupture axis against time."""
    d = load_plot_data(res, par)
    m = res["m_root"]
    t_tr, s_tr, p_tr = (
        np.array(m["track_time"]),
        np.array(m["track_s"]),
        np.array(m["track_pow"]),
    )
    fig, ax = plt.subplots(figsize=(6.0, 5.0))
    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.11, top=0.86)
    figure_heading(fig, title_text(res, ev, par), fontsize=8.5, y=0.925)
    add_banner(fig, res, par)
    if not len(t_tr):
        # There is no rupture axis to project onto. Show the recorded power
        # history so that the absence of a velocity estimate is unambiguous.
        peak = d["peak_root"] / max(float(d["peak_root"].max()), np.finfo(float).tiny)
        ax.fill_between(d["tau"], 0, peak, color=".81")
        ax.plot(d["tau"], peak, color=".25", lw=1)
        ax.set(xlim=(d["tau"][0], d["tau"][-1]), ylim=(0,1.24),
               xlabel="Time after origin (s)", ylabel="Relative peak beam power")
        ax.text(.5, .95, "No isolated source locations for a migration fit",
                transform=ax.transAxes, ha="center", va="top", fontsize=9)
        save_figure(fig, ev, out_dir, "fig3_velocity_" + res["name"],
                    "Figure 3. " + ev["place"] + ". The curve is the signed Nth-root peak beam power "
                    "normalized to its maximum. No source maximum passed the isolation and power "
                    "criteria, so this array gives no estimate of rupture velocity." + caption_tail(res,par), make_pdf)
        return
    t_hi = max(20.0, (m["t10_last"] if m["t10_last"] == m["t10_last"] else 20.0) + 5.0)
    s_hi = max(50.0, 1.25 * (np.abs(s_tr).max() if len(s_tr) > 0 else 0.0))
    speed_lines(ax, t_hi, s_hi, both_signs=True)
    ax.axhline(0.0, color="0.3", lw=0.6)

    # Where the array response peak would sit along the same axis: a point
    # source also "moves" (toward the array), and this shows how fast.
    axis_az = m["axis_az"]
    if axis_az == axis_az:
        strong = d["peak_arf_root"] >= bp_params.LEVEL_TRACK * d["peak_arf_root"].max()
        x, y = bp_stack.local_km(
            ev["lat"], ev["lon"], d["arf_peak_lat"][strong], d["arf_peak_lon"][strong]
        )
        s_arf = x * math.sin(math.radians(axis_az)) + y * math.cos(
            math.radians(axis_az)
        )
        ax.plot(
            d["tau"][strong],
            s_arf,
            color=bp_params.COLOR_ARF,
            lw=1.0,
            ls="--",
            marker=".",
            ms=3,
            zorder=3,
            label="array response peak (point source at the epicenter)",
        )
    ax.scatter(
        t_tr,
        s_tr,
        s=8 + 90 * p_tr,
        c="0.75",
        edgecolors="k",
        linewidths=0.4,
        zorder=4,
        label="data peak, each second (area = power)",
    )
    if m["resolved"]:
        if m["speed"] == m["speed"]:
            tt = np.array([0.0, m["t_lplus"]])
            ax.plot(
                tt,
                m["speed"] * tt,
                color="k",
                lw=1.5,
                zorder=5,
                label="weighted fit through the origin: %.2f +- %.2f km/s"
                % (m["speed"], m["speed_err"]),
            )
        if m["speed_free"] == m["speed_free"] and m["speed_free"] > 0:
            tt = np.array(
                [max(0.0, -m["speed_free_a"] / m["speed_free"]), m["t_lplus"]]
            )
            ax.plot(
                tt,
                m["speed_free_a"] + m["speed_free"] * tt,
                color="k",
                lw=0.9,
                ls="--",
                zorder=5,
                label="same points, free intercept: %.2f +- %.2f km/s"
                % (m["speed_free"], m["speed_free_err"]),
            )
        backward = bp_metrics.migration_fit(m, "backward")
        if backward:
            tt = np.array([0.0, backward["end"]])
            ax.plot(
                tt,
                -m["speed_neg"] * tt,
                color="k",
                lw=1.5,
                ls=":",
                zorder=5,
                label="backward, through origin: %.2f km/s" % m["speed_neg"],
            )
            tt = np.array([backward["start"], backward["end"]])
            ax.plot(tt, -(backward["intercept"] + backward["speed"] * tt),
                    color="#542788", lw=1.4, ls="--", zorder=5,
                    label=f"backward, free intercept: {backward['speed']:.2f} km/s")
        for side, sign in [("l_plus", 1.0), ("l_minus", -1.0)]:
            if m[side] > 0.0:
                ax.axhline(sign * m[side], color="0.35", lw=0.6, ls="-.", zorder=2)
        if m["l_plus"] > 0.0:
            ax.text(
                0.012,
                0.5 + 0.5 * m["l_plus"] / s_hi - 0.008,
                "ends used for the length (5% and 95% of power)",
                ha="left",
                va="top",
                fontsize=6,
                color="0.25",
                transform=ax.transAxes,
            )
    ax.set_xlim(min(-10.0, (t_tr.min() if len(t_tr) > 0 else 0.0) - 2.0), t_hi)
    ax.set_ylim(-s_hi, s_hi)
    ax.set_xlabel("Time after origin (s)")
    if axis_az == axis_az:
        ax.set_ylabel(
            "Position along rupture axis (km), positive toward azimuth %.0f deg"
            % axis_az
        )
    else:
        ax.set_ylabel("Position along rupture axis (km)")
    ax.grid(True, color="0.9", lw=0.4)
    ax.legend(
        loc="lower left", fontsize=6.5, frameon=True, framealpha=0.9, edgecolor="none"
    )
    caption = (
        "Figure 3. Rupture speed estimate for the event of %s, array %s. Position of the largest beam "
        "power (Nth-root stack) at each second, projected on the rupture axis through the epicenter "
        "(positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both "
        "directions. Thick black line: power-weighted least-squares line through the origin (the "
        "hypocenter at the origin time) for the points on the positive side up to the time the far end is "
        "reached; this is the speed quoted. Thin dashed black line: the same points with a free "
        "intercept. On a measurable backward branch, dotted black and dashed purple lines show the "
        "origin-constrained and free-intercept fits to the same points. A positive backward speed "
        "denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90%% of "
        "the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the "
        "same projection for the array response, i.e. the apparent motion that a stationary point "
        "source would show. The slope measures apparent migration along this axis."
        % (str(ev["time"])[:19], res["name"])
    )
    save_figure(
        fig,
        ev,
        out_dir,
        "fig3_velocity_%s" % res["name"],
        caption + caption_tail(res, par),
        make_pdf,
    )


# ----------------------------------------------------------------------
# Figure 4: data and array response side by side
# ----------------------------------------------------------------------
def snapshot_indices(times, power, fraction=0.05, separation_s=5.0, limit=6):
    """Select local maxima of one power history, always including its strongest pulse.

    A flat peak is represented once. Rank the remaining local maxima by power
    and require the stated time separation from every stronger selected pulse.
    Use post-origin samples for additional peaks. A maximum at a boundary has
    just one neighbor and may be selected.
    """
    from scipy.signal import find_peaks

    power = np.asarray(power, dtype=float)
    times = np.asarray(times)
    if not len(power) or not np.any(power > 0):
        return np.empty(0, dtype=int)
    peaks = find_peaks(np.r_[-np.inf, power, -np.inf])[0] - 1
    greatest = int(peaks[np.argmax(power[peaks])])
    selected = [greatest]
    candidates = sorted(peaks, key=lambda j: (-power[j], times[j]))
    for j in candidates:
        if j == greatest or times[j] < 0 or power[j] < fraction * power[greatest]:
            continue
        if len(selected) >= limit:
            break
        if all(abs(times[j] - times[k]) >= separation_s for k in selected):
            selected.append(int(j))
    return np.asarray(sorted(selected), dtype=int)


def response_snapshots(d, res, par):
    """Recover the synthetic maps at their own peak times from either archive format.

    Older compact files saved synthetic maps at the observed pulse times plus the
    strongest synthetic map. Replay only the point source if a secondary peak is
    missing. The observed station seismograms never need to be stacked for this.
    """
    if "arf_snapshot_indices" in d:
        return d["arf_snapshot_indices"], d["snap_arf_root"]
    curve = d["peak_arf_root"]
    selected = snapshot_indices(d["tau"], curve, par["peak_fraction"], max(1., 0.5 * par["t_avg"]))
    stored = dict(zip(d["snapshot_indices"], d["snap_arf_root"]))
    stored[int(np.argmax(curve))] = d["arf_peak_map"]
    missing = [j for j in selected if j not in stored]
    if missing:
        with bp_stack.array_products(Path(res["npz"]).parent, res["name"], power="arf_root") as saved:
            data = saved["arf_root"][:, missing].T
            if not np.allclose(data.max(axis=1), curve[missing], rtol=1e-5, atol=0):
                raise ValueError(f"Replayed point-source power differs from the saved history for {res['name']}")
            for j, frame in zip(missing, data):
                stored[j] = frame.reshape(len(d["lat_vec"]), len(d["lon_vec"]))
    return selected, [stored[j] for j in selected]


def fig_arf(res, ev, par, out_dir, make_pdf):
    """Figure 4: data (left) and array response (right), same extent and colors."""
    d = load_plot_data(res, par)
    tau = d["tau"]
    separation = max(1.0, 0.5 * par["t_avg"])
    arf_indices, arf_maps = response_snapshots(d, res, par)
    series = [("root", "DATA", d["snapshot_indices"], d["snap_root"]),
              ("arf_root", "ARRAY RESPONSE", arf_indices, arf_maps)]
    with open(os.path.join(out_dir, event_filename(ev, "fig4_snapshot_times_" + res["name"] + ".tsv")), "w") as out:
        print("series\ttime_after_origin_s\tpeak_fraction", file=out)
        for key, _, indices, _ in series:
            curve = d["peak_" + key]
            for j in indices:
                print(f"{'observed' if key == 'root' else 'point_source'}\t{tau[j]:g}\t{curve[j]/curve.max():.7f}", file=out)
    fig = plt.figure(figsize=(7.5, 9.2))
    outer = fig.add_gridspec(
        3,
        2,
        height_ratios=[3.2, 2.55, 1.2],
        left=0.08,
        right=0.97,
        bottom=0.115,
        top=0.895,
        hspace=0.24,
        wspace=0.16,
    )
    figure_heading(fig, title_text(res, ev, par), fontsize=9, y=0.95)
    add_banner(fig, res, par)
    for col, (key, label, snapshots, maps) in enumerate(series):
        times = tau[snapshots]
        peak = d["peak_" + key]
        curve = peak / peak.max()
        # top: time-summed image
        ax = fig.add_subplot(outer[0, col])
        im = draw_image(ax, d["sum_" + key], d)
        draw_base(ax, d, ev)
        if col == 1:
            ax.set_ylabel("")
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"])
        ax.set_title("%s: summed over time" % label, loc="left")
        # A response with just one peak has one readable map. All maps cover
        # the same geographic bounds and use one amplitude scale per series.
        columns = max(1, min(3, len(snapshots)))
        inner = outer[1, col].subgridspec(max(1, math.ceil(len(snapshots) / columns)),
                                          columns, hspace=0.20, wspace=0.06)
        for k, j in enumerate(snapshots):
            ax = fig.add_subplot(inner[k // columns, k % columns])
            draw_image(ax, maps[k] / peak.max(), d)
            draw_base(ax, d, ev, ticks=False, scale=(k == len(snapshots) - 1))
            percent = 100 * curve[j]
            power_text = "<0.1%" if 0 < percent < 0.1 else f"{percent:.1f}%"
            ax.set_title(f"{tau[j]:g} s · {power_text}", fontsize=7, pad=2)
        # bottom: peak power against time
        ax = fig.add_subplot(outer[2, col])
        ax.fill_between(tau, 0.0, curve, color="0.8", lw=0)
        ax.plot(
            tau,
            curve,
            color=bp_params.COLOR_ROOT if col == 0 else bp_params.COLOR_ARF,
            lw=1.0,
        )
        for t in times:
            ax.axvline(t, color="0.5", lw=0.4, ls=":")
        ax.scatter(times, curve[snapshots], s=15, fc="white", ec="black", lw=0.65, zorder=4)
        ax.set_xlim(tau[0], tau[-1])
        ax.set_ylim(0.0, 1.1)
        ax.set_xlabel("Time after origin (s)")
        if col == 0:
            ax.set_ylabel("Relative beam power")
        ax.grid(True, color="0.9", lw=0.4)
    cax = fig.add_axes([0.36, 0.045, 0.3, 0.008])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.ax.tick_params(labelsize=6)
    cb.set_label(
        "Relative beam power",
        fontsize=6.5,
        labelpad=1,
    )
    caption = (
        f"Figure 4. Observed beam power (left) and the response to a point source at the hypocenter "
        f"(right). The synthetic P pulse is a triangle {par['tri_width']:g} s wide, filtered and "
        "stacked with the observed array geometry. Top maps show time-integrated power, each scaled "
        "to its maximum. Each column shows local maxima of its own power history. Open circles below "
        f"identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least {separation:g} s "
        f"are shown. Additional pulses must reach {par['peak_fraction']:.0%} after origin. "
        "Snapshot color and printed percentages are relative to the maximum over all times in "
        "that column. The final snapshot in each series carries a distance scale."
    )
    save_figure(
        fig,
        ev,
        out_dir,
        "fig4_arf_%s" % res["name"],
        caption + caption_tail(res, par),
        make_pdf,
    )


# ----------------------------------------------------------------------
# Figure 5: all arrays of one event
# ----------------------------------------------------------------------
def fig_arrays(good, combined, ev, par, out_dir, make_pdf):
    """Figure 5: one map per array, the combined image, and all beam power curves together."""
    panels = [res for res in good if res["kind"] == "regional"]
    if combined is not None:
        panels.append(combined)
    panels += [res for res in good if res["kind"] == "global"]
    n = len(panels)
    n_col = min(3, n)
    n_row = int(math.ceil(n / 3.0))
    height = 2.75 * n_row + 3.77  # page height in inches
    fig = plt.figure(figsize=(7.5, height))
    top = fig.add_gridspec(
        n_row,
        n_col,
        left=0.07,
        right=0.98,
        top=1.0 - 0.62 / height,
        bottom=3.75 / height,
        hspace=0.26,
        wspace=0.12,
    )
    figure_heading(fig,
        "%s  ·  %s   M %.1f   depth %.0f km   |   all arrays, Nth-root stack N = %d"
        % (ev["place"], str(ev["time"])[:10], par["mag"], ev["depth"], par["nroot"]),
        fontsize=9,
        y=1.0 - 0.12 / height,
    )
    ax_curve = fig.add_axes([0.09, 1.45 / height, 0.88, 1.3 / height])
    colors = [
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#9467bd",
        "#000000",
        "#8c564b",
        "#e377c2",
    ]
    styles = ["-", "-", "-", "-", "-", "--", "--"]
    table = [
        "%-12s %4s %11s %7s %7s %6s %7s %6s %9s %5s"
        % (
            "array",
            "nsta",
            "band(Hz)",
            "dur25",
            "dur10",
            "tmax",
            "length",
            "az",
            "speed",
            "grade",
        )
    ]
    for k, res in enumerate(panels):
        d = load_plot_data(res, par)
        m = res["m_root"]
        ax = fig.add_subplot(top[k // 3, k % 3])
        im = draw_image(ax, d["sum_root"], d)
        draw_base(ax, d, ev, ticks=False)
        sc = draw_track(ax, m, par, label_bursts=False)
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"], "")
        note = "" if m["resolved"] else "\nSPATIAL EXTENT UNRESOLVED"
        ax.set_title(
            "%s (%d sta, %.2f-%.2f Hz)%s"
            % (res["name"], res["n_used"], res["fmin"], res["fmax"], note),
            fontsize=7.5,
            loc="left",
            color="k",
        )
        curve = d["peak_root"] / d["peak_root"].max()
        ax_curve.plot(
            d["tau"],
            curve,
            color=colors[k % 7],
            ls=styles[k % 7],
            lw=1.3 if res["kind"] == "combined" else 0.9,
            label=res["name"],
        )
        mm = bp_metrics.hide_unresolved(m)
        table.append(
            "%-12s %4d %11s %7s %7s %6s %7s %6s %9s %5s"
            % (
                res["name"],
                res["n_used"],
                "%.2f-%.2f" % (res["fmin"], res["fmax"]),
                bp_metrics.fmt(mm["dur25"], "%.0f", " s"),
                bp_metrics.fmt(mm["dur10"], "%.0f", " s"),
                bp_metrics.fmt(mm["t_max"], "%.0f", " s"),
                bp_metrics.fmt(mm["length"], "%.0f", " km"),
                bp_metrics.fmt(mm["axis_az"], "%.0f"),
                bp_metrics.fmt(mm["speed"], "%.1f", " km/s"),
                res.get("grade", "-"),
            )
        )
    ax_curve.set_xlim(d["tau"][0], d["tau"][-1])
    ax_curve.set_ylim(0.0, 1.1)
    ax_curve.set_xlabel("Time after origin (s)")
    ax_curve.set_ylabel("Relative beam power")
    ax_curve.grid(True, color="0.9", lw=0.4)
    ax_curve.legend(loc="upper right", fontsize=6.5, ncol=2)
    two_colorbars(
        fig,
        im,
        sc,
        [0.12, 3.42 / height, 0.32, 0.07 / height],
        [0.58, 3.42 / height, 0.32, 0.07 / height],
    )
    fig.text(
        0.07,
        1.0 / height,
        "\n".join(table),
        va="top",
        ha="left",
        fontsize=6.3,
        family="monospace",
    )
    caption = (
        "Figure 5. All arrays for the event of %s (M %.1f). Each map shows the time-summed beam power of "
        "the Nth-root stack for one array, normalized to its maximum; circles are the location of the "
        "largest beam power at each second, colored by time after origin, area proportional to power "
        "(same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays "
        "with BP quality grade A; each array was aligned separately, so this is an incoherent sum, "
        "not a joint stack. "
        "GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where "
        "needed. Bottom: largest beam power against time for every array, and a table of the rupture "
        'numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power '
        "is relative beam power." % (str(ev["time"])[:19], par["mag"])
    )
    save_figure(fig, ev, out_dir, "fig5_arrays", caption, make_pdf)


# ----------------------------------------------------------------------
# Figure 6: linear against Nth-root stack
# ----------------------------------------------------------------------
def fig_lin_vs_root(res, ev, par, out_dir, make_pdf):
    """Figure 6: the linear stack  next to the Nth-root stack."""
    d = load_plot_data(res, par)
    fig = plt.figure(figsize=(7.5, 7.2))
    gs = fig.add_gridspec(
        2,
        2,
        height_ratios=[2.6, 1.0],
        left=0.08,
        right=0.97,
        bottom=0.075,
        top=0.90,
        hspace=0.52,
        wspace=0.16,
    )
    figure_heading(fig, title_text(res, ev, par), fontsize=9, y=0.945)
    add_banner(fig, res, par)
    for col, (key, label) in enumerate(
        [("lin", "Linear stack "), ("root", "Nth-root stack, N = %d" % res["nroot"])]
    ):
        ax = fig.add_subplot(gs[0, col])
        im = draw_image(ax, d["sum_" + key], d)
        draw_base(ax, d, ev)
        sc = draw_track(ax, res["m_" + key], par)
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"], left=True)
        if col == 1:
            ax.set_ylabel("")
        ax.set_title(label, loc="left")
    two_colorbars(fig, im, sc, [0.14, 0.352, 0.30, 0.009], [0.60, 0.352, 0.30, 0.009])
    ax = fig.add_subplot(gs[1, :])
    power_curves(ax, d, res, par, with_dots=False)
    # The same circles on the two curves: a circle on a map and a circle
    # on a curve with the same color belong to the same second.
    c1, c2 = time_limits(par)
    for key in ["lin", "root"]:
        m = res["m_" + key]
        idx = track_pulses(m)
        ax.scatter(
            np.asarray(m["track_time"])[idx],
            np.asarray(m["track_pow"])[idx],
            s=9,
            c=np.asarray(m["track_time"])[idx],
            cmap=bp_params.TIME_CMAP,
            vmin=c1,
            vmax=c2,
            edgecolors="k",
            linewidths=0.2,
            zorder=4,
        )
    ax.legend(loc="upper right", fontsize=6.5)
    ax.set_title(
        "Peak beam power (circles: the peaks shown on the maps, same colors)",
        loc="left",
        fontsize=7.5,
    )
    caption = (
        "Figure 6. Linear (left) and signed Nth-root (right) beam power from the same stations "
        "and time windows. Shading gives time-integrated power, normalized separately for each map. "
        "Colored tracks join consecutive isolated one-second locations. Each circle has a boxed "
        "time in seconds after origin and marks a local power maximum or the strongest retained "
        "sample in a continuous interval. Circle area scales with beam power. The lower panel "
        "shows peak power across the grid for both stacks and the point-source response."
    )
    save_figure(
        fig,
        ev,
        out_dir,
        "fig6_linear_vs_root_%s" % res["name"],
        caption + caption_tail(res, par),
        make_pdf,
    )


# ----------------------------------------------------------------------
# Text summary as a PDF file
# ----------------------------------------------------------------------
def summary_pdf(text_file, pdf_file):
    """
    Write the text summary of a run (summary_<id>.txt) as a PDF file with
    the same content, in a fixed-width font on letter-size pages.  Lines
    longer than 120 characters are continued on the next line.
    """
    from matplotlib.backends.backend_pdf import PdfPages

    lines = []
    with open(text_file) as f:
        for line in f.read().split("\n"):
            indent = " " * (len(line) - len(line.lstrip()) + 4)
            lines += textwrap.wrap(line, 120, subsequent_indent=indent) or [""]
    per_page = 78
    n_pages = int(math.ceil(len(lines) / float(per_page)))
    with PdfPages(pdf_file) as pdf:
        for k in range(n_pages):
            fig = plt.figure(figsize=(8.5, 11.0))
            fig.text(
                0.06,
                0.965,
                "\n".join(lines[k * per_page : (k + 1) * per_page]),
                va="top",
                ha="left",
                fontsize=6.5,
                family="monospace",
                linespacing=1.3,
            )
            fig.text(
                0.94,
                0.025,
                "page %d of %d" % (k + 1, n_pages),
                ha="right",
                fontsize=6.5,
            )
            pdf.savefig(fig)
            plt.close(fig)


# ----------------------------------------------------------------------
# Animation from the current array or a reconstruction using the station traces
# ----------------------------------------------------------------------
def animation(res, ev, par, out_dir, fields=None):
    """
    Animation: data (left) and array response (right) at each second, with
    the beam power curves and a moving time cursor below.  Six frames per
    second of video.  MP4 if ffmpeg is installed, otherwise GIF.
    Returns the name of the file written.
    """
    if fields is None:
        with bp_stack.array_products(
            Path(res["npz"]).parent, res["name"], power="root"
        ) as saved:
            d = {
                k: saved[k]
                for k in (
                    "tau",
                    "lat_vec",
                    "lon_vec",
                    "glat",
                    "glon",
                    "root",
                    "arf_root",
                )
            }
            if "direct_p" in saved:
                d["direct_p"] = saved["direct_p"]
    else:
        d = fields
    d["n_lat"], d["n_lon"] = len(d["lat_vec"]), len(d["lon_vec"])
    tau = d["tau"]
    data = d["root"] / d["root"].max()
    arf = d["arf_root"] / d["arf_root"].max()
    fig = plt.figure(figsize=(8.0, 6.3))
    gs = fig.add_gridspec(
        2,
        2,
        height_ratios=[2.7, 1.0],
        left=0.08,
        right=0.97,
        bottom=0.09,
        top=0.854,
        hspace=0.67,
        wspace=0.16,
    )
    figure_heading(fig, title_text(res, ev, par), fontsize=11.5, y=0.988, linespacing=1.22)
    images, circles, dots = [], [], []
    for col, (cube, label) in enumerate(
        [
            (data, "Data, Nth-root stack N = %d" % res["nroot"]),
            (arf, "Array response (point source)"),
        ]
    ):
        ax = fig.add_subplot(gs[0, col])
        images.append(draw_image(ax, cube[:, 0].reshape(d["n_lat"], d["n_lon"]), d))
        draw_base(ax, d, ev)
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"])
        if col == 1:
            ax.set_ylabel("")
        ax.set_title(label, loc="center", fontsize=9, pad=5)
        # Peak of each frame: open circle if it reaches the track level,
        # otherwise a small dot, so that the peak can be followed in weak frames.
        (circle,) = ax.plot(
            [], [], marker="o", ms=6, mfc="none", mec="k", mew=1.0, ls="", zorder=8
        )
        (dot,) = ax.plot(
            [], [], marker="o", ms=3.4, mfc="k", mec="white", mew=0.5, ls="", zorder=8
        )
        circles.append(circle)
        dots.append(dot)
        if col == 0:
            time_label = ax.text(
                0.03,
                0.96,
                "",
                transform=ax.transAxes,
                fontsize=10,
                va="top",
                fontweight="bold",
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5),
                zorder=9,
            )
    fig.colorbar(images[0], cax=fig.add_axes([0.30, 0.366, 0.43, 0.011]),
                 orientation="horizontal", ticks=[0, 0.25, 0.5, 0.75, 1]).set_label(
                     "Relative beam power", fontsize=7, labelpad=0)
    ax = fig.add_subplot(gs[1, :])
    ax.fill_between(tau, 0.0, data.max(axis=0), color="0.8", lw=0)
    ax.plot(tau, data.max(axis=0), color=bp_params.COLOR_ROOT, lw=1.0, label="data")
    ax.plot(
        tau,
        arf.max(axis=0),
        color=bp_params.COLOR_ARF,
        lw=1.0,
        ls="--",
        label="array response",
    )
    cursor = ax.axvline(tau[0], color="k", lw=1.0)
    ax.set_xlim(tau[0], tau[-1])
    ax.set_ylim(0.0, 1.1)
    ax.set_xlabel("Time after origin (s)")
    ax.set_ylabel("Relative beam power")
    ax.legend(loc="upper right", fontsize=7)
    banner = banner_text(res, par)
    if len(banner) > 0:
        fig.text(
            0.5,
            0.005,
            " | ".join(banner)[:150],
            ha="center",
            va="bottom",
            fontsize=6.5,
            color="#c0392b",
        )

    if shutil.which("ffmpeg"):
        fname = os.path.join(
            out_dir, event_filename(ev, "anim_" + res["name"] + ".mp4")
        )
        from movie_frames import BeamMovieWriter
        writer = BeamMovieWriter(
            maps=images, markers=[*circles, *dots], time_label=time_label,
            cursor=cursor, legend=ax.get_legend(),
            fps=6,
            codec="h264",
            extra_args=[
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "1",
                "-preset",
                "veryfast",
                "-crf",
                "18",
            ],
        )
    else:
        fname = os.path.join(
            out_dir, event_filename(ev, "anim_" + res["name"] + ".gif")
        )
        writer = mpl_animation.PillowWriter(fps=6)
    # One frame per output time: change the two images, the peak marker,
    # the time label and the cursor, then hand the page to the movie writer.
    with writer.saving(fig, fname, dpi=110):
        sums = [summed_image(cube, d) for cube in (data, arf)]
        clean = set(res["m_root"]["track_time"])
        for k in [-1, *range(len(tau)), -1]:
            integrated = k < 0
            for col, cube in enumerate((data, arf)):
                frame_field = (
                    sums[col]
                    if integrated
                    else cube[:, k].reshape(d["n_lat"], d["n_lon"])
                )
                if "direct_p" in d:
                    frame_field = np.ma.masked_where(
                        ~d["direct_p"].reshape(frame_field.shape), frame_field
                    )
                images[col].set_data(frame_field)
                circles[col].set_data([], [])
                dots[col].set_data([], [])
                if integrated:
                    continue
                g = int(np.ma.argmax(frame_field))
                positive = float(frame_field.max()) > 0
                resolved = (tau[k] in clean if col == 0 else cube[g, k] >= par["peak_fraction"])
                marker = circles[col] if resolved and positive else dots[col]
                # A field that vanishes identically has no maximum location.
                # Put its reference dot at the known synthetic source only.
                if positive:
                    marker.set_data([d["glon"][g]], [d["glat"][g]])
                else:
                    # A dot in the legend margin identifies an all-zero frame
                    # without assigning a fictitious grid location.
                    dots[col].set_transform(images[col].axes.transAxes)
                    dots[col].set_data([0.04], [0.09])
                if positive and marker is dots[col]:
                    dots[col].set_transform(images[col].axes.transData)
            time_label.set_text("Time-integrated beam power" if integrated else f"t = {tau[k]:g} s")

            cursor.set_visible(not integrated)
            if not integrated:
                cursor.set_xdata([tau[k], tau[k]])
            writer.grab_frame()
    plt.close(fig)
    with open(os.path.splitext(fname)[0] + ".txt", "w") as f:
        f.write(
            textwrap.fill(
                "Movie. "
                + ev["place"]
                + ". The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column."
                + caption_tail(res, par),
                100,
            )
            + "\n"
        )
    # The event driver announces the movie once it is in the event directory.
    return fname
