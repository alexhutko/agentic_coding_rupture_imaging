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
         (from run_BP.process_array), which names the file cube_<array>.npz
         holding the images, plus the event and parameter dictionaries.
Outputs: PNG (300 dpi), optionally PDF, and a caption text file next to
         each figure.  Each figure is announced with one printed line.

Conventions (the same in every figure, so that events, arrays and later
methods can be compared directly)
    - Power maps: white = 0, clear yellow at 25%, dark red = 1 (the
      maximum of that image).
    - Source time: viridis colors from 0 to 1.5 times the rough rupture
      duration for the magnitude (time_limits), the same for every array.
    - Circle area proportional to beam power; bursts have a thick outline.
    - All maps of one event have the same extent (the grid) and are drawn
      in plain longitude/latitude with the aspect ratio 1/cos(latitude).
    - Coastline: Natural Earth (assets/coast_*.txt).  Dashed blue lines:
      the plate-boundary file of the EarthScope archive.
    - Each beam-power curve is normalized to its event and array maximum.
"""

import math
import os
import shutil
import textwrap

import numpy as np
import matplotlib

matplotlib.use("Agg")  # draw to files; no window is opened
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects
from matplotlib import animation as mpl_animation  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

import bp_metrics  # noqa: E402
import bp_params  # noqa: E402
import bp_stack  # noqa: E402

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
if bp_params.TIME_CMAP not in matplotlib.colormaps:
    time_colors = ["#005a52", "#33a291", "#b8e2c8", "#f5ac84", "#db514a", "#8d1635"]
    matplotlib.colormaps.register(
        LinearSegmentedColormap.from_list(bp_params.TIME_CMAP, time_colors)
    )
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
        a = np.loadtxt(os.path.join(ASSETS, name), usecols=(0, 1))
        LINE_FILES[name] = (a[:, 0], a[:, 1])
    return LINE_FILES[name]


def load_cube(res):
    """Read cube_<array>.npz into a dictionary and add the grid dimensions."""
    d = dict(np.load(res["npz"]))
    d["n_lat"] = len(d["lat_vec"])
    d["n_lon"] = len(d["lon_vec"])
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
        aspect="auto",
        interpolation="bilinear",
        zorder=1,
    )


def draw_base(ax, d, ev, ticks=True, scale=True):
    """Coastline, plate boundaries, epicenter star, scale bar and map limits."""
    x1, x2, y1, y2 = map_extent(d)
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
        bar = [b for b in [10, 20, 50, 100, 200, 500, 1000] if b <= width_km / 4.0][-1]
        xb, yb = x1 + 0.05 * (x2 - x1), y1 + 0.05 * (y2 - y1)
        ax.plot(
            [xb, xb + bar / km_per_deg_lon],
            [yb, yb],
            "k-",
            lw=2,
            zorder=8,
            solid_capstyle="butt",
        )
        ax.text(
            xb + 0.5 * bar / km_per_deg_lon,
            yb + 0.015 * (y2 - y1),
            "%d km" % bar,
            ha="center",
            va="bottom",
            fontsize=7,
            zorder=8,
        )
    if ticks:
        ax.set_xlabel("Longitude (deg)")
        ax.set_ylabel("Latitude (deg)")
    else:
        ax.set_xticks([])
        ax.set_yticks([])


def time_limits(par):
    """
    Limits of the time color scale: 0 to 1.5 times the rough rupture
    duration (rounded up to 10 s), but not beyond the BP end time.  They
    depend only on magnitude and depth, so every array and every method
    of one event uses the same colors.  Later times get the last color.
    """
    return 0.0, par["t_end"]


def speed_lines(ax, t_hi, s_hi, both_signs=False):
    """Reference lines through the origin for 2, 3 and 4 km/s, labeled along the line."""
    for v in bp_params.SPEED_LINES:
        ax.plot([0.0, t_hi], [0.0, v * t_hi], color="0.6", lw=0.7, zorder=1)
        if both_signs:
            ax.plot([0.0, t_hi], [0.0, -v * t_hi], color="0.6", lw=0.7, zorder=1)
        t_lab = min(0.97 * t_hi, 0.97 * s_hi / v)
        ax.text(
            t_lab,
            v * t_lab,
            "%.0f km/s " % v,
            fontsize=6.5,
            color="0.25",
            ha="right",
            va="bottom",
            rotation=math.degrees(math.atan2(v, 1.0)),
            rotation_mode="anchor",
            transform_rotates_text=True,
            zorder=2,
        )


def array_arrow(ax, az, label="to array"):
    """Arrow in the upper right corner pointing from the source toward the array."""
    cx, cy, half = 0.89, 0.89, 0.06
    sx, sy = math.sin(math.radians(az)), math.cos(math.radians(az))
    ax.annotate(
        "",
        xy=(cx + half * sx, cy + half * sy),
        xytext=(cx - half * sx, cy - half * sy),
        xycoords="axes fraction",
        arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0),
        zorder=9,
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


def draw_track(ax, m, par, label_bursts=True):
    """Peak locations colored by time, area by power; bursts with a thick outline."""
    t = np.array(m["track_time"])
    p = np.array(m["track_pow"])
    c1, c2 = time_limits(par)
    sc = ax.scatter(
        m["track_lon"],
        m["track_lat"],
        s=6 + 70 * p,
        c=t,
        cmap=bp_params.TIME_CMAP,
        vmin=c1,
        vmax=c2,
        edgecolors="k",
        linewidths=0.3,
        zorder=5,
    )
    bp_ = np.array(m["burst_pow"])
    ax.scatter(
        m["burst_lon"],
        m["burst_lat"],
        s=6 + 70 * bp_,
        facecolors="none",
        edgecolors="k",
        linewidths=1.4,
        zorder=6,
    )
    if label_bursts:
        for k in range(len(m["burst_time"])):
            ax.annotate(
                "%.0f s" % m["burst_time"][k],
                (m["burst_lon"][k], m["burst_lat"][k]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=6.5,
                zorder=8,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=0.5),
            )
    sc.set_path_effects(
        [
            patheffects.withStroke(linewidth=1.6, foreground="white"),
            patheffects.Normal(),
        ]
    )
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
        lines.append("LOW QUALITY (grade D): %s" % "; ".join(res["reasons"]))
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
    "PAC": "Pacific",
    "GLOBAL": "Global (GSN)",
    "COMBINED": "Regional arrays",
    "Antarctica": "Antarctica",
}


def array_name(code):
    region = ARRAY_NAMES.get(code.split("_")[0], code)
    return region + (
        " (azimuth " + str(int(code.split("_az")[1])) + "°)" if "_az" in code else ""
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
    )


def event_filename(ev, base):
    """Prefix every figure, caption and movie with the earthquake's place name."""
    import re
    import unicodedata

    name = ev["place"].split(",")[0]
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    prefix = re.sub(r"[^A-Za-z0-9]+", "_", ascii_name).strip("_")
    return prefix + "_" + base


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


def power_curves(ax, d, res, par, with_dots=True):
    """
    Peak beam power against time: Nth-root stack (gray fill), linear stack
    (blue line), array response (red dashes); dots colored by time as on
    the map; bars showing the two duration measurements.
    """
    tau = d["tau"]
    m = res["m_root"]
    root = d["root"].max(axis=0) / d["root"].max()
    lin = d["lin"].max(axis=0) / d["lin"].max()
    arf = d["arf_root"].max(axis=0) / d["arf_root"].max()
    ax.fill_between(tau, 0.0, root, color="0.8", lw=0, zorder=1)
    ax.plot(
        tau,
        root,
        color=bp_params.COLOR_ROOT,
        lw=1.0,
        zorder=3,
        label="Nth-root stack (N = %d)" % res["nroot"],
    )
    ax.plot(
        tau, lin, color=bp_params.COLOR_LINEAR, lw=1.0, zorder=2, label="linear stack"
    )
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
        c1, c2 = time_limits(par)
        ax.scatter(
            m["track_time"],
            m["track_pow"],
            s=10,
            c=m["track_time"],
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
        ax.plot(radius * np.sin(az), radius * np.cos(az), ls=":", color=".65", lw=0.55)
        ax.text(0, -radius, f"{radius}°", fontsize=6, ha="center", va="top")
    ax.plot(0, 0, marker="*", ms=10, mfc="white", mec="k", mew=0.8, zorder=6)
    ax.set(xlim=(-100, 100), ylim=(-100, 100), aspect="equal", xticks=[], yticks=[])
    for spine in ax.spines.values():
        spine.set_visible(True)


def station_map(arrays, ev, out_dir, make_pdf):
    """Show the stations used by each array together, including GSN overlap."""
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    fig.subplots_adjust(right=0.72, left=0.04, top=0.90, bottom=0.04)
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
        with np.load(res["npz"]) as data:
            az = np.radians(data["used_az"])
            dist = data["used_dist"]
        glob = res["kind"] == "global"
        color = "black" if glob else colors[j % len(colors)]
        ax.scatter(
            dist * np.sin(az),
            dist * np.cos(az),
            s=24 if glob else 12,
            facecolors="none" if glob else color,
            edgecolors=color if glob else "white",
            linewidths=0.7 if glob else 0.25,
            label=res.get("region", array_name(res["name"])) + " · " + str(len(az)),
            zorder=5 if glob else 3,
        )
    ax.legend(
        loc="center left",
        bbox_to_anchor=(1.04, 0.5),
        title="Array · N stations",
        fontsize=7,
        frameon=False,
    )
    fig.suptitle(
        ev["place"] + "  ·  " + str(ev["time"])[:10] + "  ·  station coverage",
        fontsize=11,
    )
    save_figure(
        fig,
        ev,
        out_dir,
        "station_arrays",
        "Station coverage for "
        + ev["place"]
        + ". Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°.",
        make_pdf,
    )


def fig_data(res, ev, par, phase_dist, phase_delay, out_dir, make_pdf):
    """Station coverage and the first 35 seconds surrounding the direct P onset."""
    with np.load(res["npz"]) as z:
        d = {
            k: z[k]
            for k in (
                "tr_t0",
                "tr_dt",
                "tr_bp",
                "tr_bb",
                "used_dist",
                "used_shift",
                "used_az",
                "all_keep",
                "all_az",
                "all_dist",
            )
        }
    t = d["tr_t0"] + d["tr_dt"] * np.arange(d["tr_bp"].shape[1])
    dist, shift = d["used_dist"], d["used_shift"]
    fig = plt.figure(figsize=(7.2, 7.25))
    gs = fig.add_gridspec(
        3,
        2,
        height_ratios=[1.3, 1.18, 0.85],
        left=0.09,
        right=0.98,
        top=0.9,
        bottom=0.07,
        hspace=0.44,
        wspace=0.23,
    )
    fig.suptitle(title_text(res, ev, par), fontsize=10, y=0.986)
    ax = fig.add_subplot(gs[0, 0])
    station_projection(ax, ev)
    for mask, color, size, label in [
        (~d["all_keep"], ".69", 5, "excluded"),
        (d["all_keep"], "#cb3434", 13, "used"),
    ]:
        az = np.radians(d["all_az"][mask])
        dd = d["all_dist"][mask]
        ax.scatter(
            dd * np.sin(az),
            dd * np.cos(az),
            s=size,
            facecolor=color,
            edgecolor="white",
            linewidth=0.2,
            label=label,
            zorder=3,
        )
    ax.set_title("(a) Stations", loc="left")
    ax.legend(loc="lower left", fontsize=6, framealpha=0.9)
    ax = fig.add_subplot(gs[0, 1])
    ax.axis("off")
    notes = [
        "N stations = %d" % res["n_used"],
        "Epicentral distance %.0f°–%.0f°" % tuple(res["dist_range"]),
        "Mean long-period correlation %.2f" % res["mean_cc_lo"],
        "RMS static correction %.2f s" % res["rms_shift"],
        "Peak normalization window −5 to %+.1f s" % res["norm_win_end"],
        "",
        "Station exclusions",
    ]
    notes.extend(
        "%s  ·  %d" % (reason, count) for reason, count in res["culls"].items()
    )
    ax.text(0.01, 0.98, "\n".join(notes), va="top", fontsize=7.4, linespacing=1.3)
    for col, sh in enumerate((np.zeros(len(dist)), shift)):
        ax = fig.add_subplot(gs[1, col])
        record_section(ax, t, d["tr_bp"], dist, sh, -5, 30, res["norm_win_end"])
        ax.axvline(0, color=".5", lw=0.55)
        ax.set_title("(b) Predicted P" if col == 0 else "(c) MCCC shifted", loc="left")
        ax.set_xlabel("Time after P (s)")
        ax.set_ylabel("Epicentral distance (°)" if col == 0 else "")
    x = np.arange(-5, 30 + d["tr_dt"] / 2, d["tr_dt"])
    for j, key in enumerate(("tr_bb", "tr_bp")):
        ax = fig.add_subplot(gs[2, j])
        waves = []
        for i in range(len(dist)):
            w = np.interp(x + shift[i], t, d[key][i])
            peak = np.max(abs(w))
            if peak > 0:
                w = w / peak
                waves.append(w)
                ax.plot(
                    x,
                    w,
                    color=".34",
                    alpha=max(0.07, min(0.35, 8 / len(dist))),
                    lw=0.45,
                )
        if waves:
            ax.plot(x, np.mean(waves, axis=0), color="k", lw=1.0)
        ax.axvline(0, color=".5", lw=0.5)
        ax.set(xlim=(-5, 30), ylim=(-1.08, 1.08), xlabel="Time after P (s)")
        ax.set_title(
            "(d) MCCC shifted · 0.02–2 Hz"
            if j == 0
            else "(e) MCCC shifted · %.2g–%.2g Hz" % (res["fmin"], res["fmax"]),
            loc="left",
        )
        if j == 0:
            ax.set_ylabel("Normalized amplitude")
    caption = (
        "Figure 1. Vertical P seismograms for "
        + ev["place"]
        + ". Red stations enter the stack. Gray stations were excluded. "
        "Panels b and c show the same records at their epicentral distances before and after the static corrections. "
        "Traces are normalized by peak amplitude. Panels d and e show the shifted broadband and imaging-band seismograms and their mean (black). "
        "All four seismogram panels span −5 to +30 s relative to P."
        + caption_tail(res, par)
    )
    save_figure(fig, ev, out_dir, "fig1_data_" + res["name"], caption, make_pdf)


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
    d = load_cube(res)
    m = res["m_root"]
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
    fig.suptitle(title_text(res, ev, par), fontsize=10.5, y=0.986)
    ax = fig.add_subplot(gs[0, 0])
    im = draw_image(ax, summed_image(d["root"], d), d)
    draw_base(ax, d, ev)
    sc = draw_track(ax, m, par, label_bursts=False)
    if res["kind"] == "regional":
        array_arrow(ax, res["az_center"])
    x1, x2, y1, y2 = map_extent(d)
    # Use the same instantaneous point-source response as the isolation test.
    arf = d["arf_root"]
    it = int(np.argmax(arf.max(axis=0)))
    ref = arf[:, it].reshape(d["n_lat"], d["n_lon"])
    i, j = np.unravel_index(np.argmax(ref), ref.shape)
    xc = x1 + 0.77 * (x2 - x1)
    yc = y1 + 0.20 * (y2 - y1)
    ax.contour(
        d["lon_vec"] + xc - d["lon_vec"][j],
        d["lat_vec"] + yc - d["lat_vec"][i],
        ref / ref.max(),
        levels=[0.5],
        colors=["#b33838"],
        linewidths=0.9,
        zorder=3,
    )
    ax.set_title("(a) Time-integrated beam power", loc="left", fontsize=9)
    ax = fig.add_subplot(gs[0, 1])
    tau = np.asarray(m["track_time"])
    dist = np.asarray(m["track_dist"])
    power = np.asarray(m["track_pow"])
    t_hi, d_hi = par.get("migration_axes", migration_limits([res]))
    for v in (2.0, 3.0, 4.0):
        ax.plot([0, t_hi], [0, v * t_hi], color=".80", lw=0.65, zorder=1)
    if len(tau):
        ax.scatter(
            tau,
            dist,
            s=7 + 47 * power,
            c=tau,
            cmap=bp_params.TIME_CMAP,
            vmin=0,
            vmax=par["t_end"],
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
    for col, artist, title in [
        (0, im, "Time-integrated relative beam power"),
        (1, sc, "Time after origin (s)"),
    ]:
        cax = fig.add_subplot(gs[1, col])
        bar = fig.colorbar(artist, cax=cax, orientation="horizontal")
        bar.set_label(title, fontsize=8)
        bar.ax.tick_params(labelsize=7)
    ax = fig.add_subplot(gs[2, :])
    power_curves(ax, d, res, par)
    ax.legend(loc="upper right", fontsize=6.8, frameon=False)
    ax.set_title("(c) Peak beam power", loc="left", fontsize=9)
    caption = (
        "Figure 2. "
        + ev["place"]
        + ". Time-integrated beam power is normalized to its maximum. Colored circles locate isolated maxima at one-second intervals above "
        + format(par["peak_fraction"], ".0%")
        + " of the largest power for this earthquake and array. Circle area scales with power. The red half-power contour is the point-source response at its strongest time, shifted on the map for visibility. "
        "The star is the epicenter. Gray lines in panel b give 2, 3 and 4 km/s. Each curve in panel c is normalized to its own maximum."
        + caption_tail(res, par)
    )
    save_figure(fig, ev, out_dir, "fig2_summary_" + res["name"], caption, make_pdf)


def fig_velocity(res, ev, par, out_dir, make_pdf):
    """Figure 3: position of the peaks along the rupture axis against time."""
    d = load_cube(res)
    m = res["m_root"]
    t_tr, s_tr, p_tr = (
        np.array(m["track_time"]),
        np.array(m["track_s"]),
        np.array(m["track_pow"]),
    )
    fig, ax = plt.subplots(figsize=(6.0, 5.0))
    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.11, top=0.86)
    fig.suptitle(title_text(res, ev, par), fontsize=8.5, y=0.925)
    add_banner(fig, res, par)
    t_hi = max(20.0, (m["t10_last"] if m["t10_last"] == m["t10_last"] else 20.0) + 5.0)
    s_hi = max(50.0, 1.25 * (np.abs(s_tr).max() if len(s_tr) > 0 else 0.0))
    speed_lines(ax, t_hi, s_hi, both_signs=True)
    ax.axhline(0.0, color="0.3", lw=0.6)

    # Where the array response peak would sit along the same axis: a point
    # source also "moves" (toward the array), and this shows how fast.
    axis_az = m["axis_az"]
    if axis_az == axis_az:
        pk_arf = bp_metrics.peaks(d["arf_root"], d["tau"], d["glat"], d["glon"])
        strong = pk_arf["pow"] >= bp_params.LEVEL_TRACK * pk_arf["pow"].max()
        x, y = bp_stack.local_km(
            ev["lat"], ev["lon"], pk_arf["lat"][strong], pk_arf["lon"][strong]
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
        if m["speed_neg"] == m["speed_neg"]:
            tt = np.array([0.0, t_hi])
            ax.plot(
                tt,
                -m["speed_neg"] * tt,
                color="k",
                lw=1.5,
                ls=":",
                zorder=5,
                label="backward side, through the origin: %.2f +- %.2f km/s"
                % (m["speed_neg"], m["speed_neg_err"]),
            )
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
        "intercept. Dash-dotted lines: the two ends used for the rupture length, between which 90%% of "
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
def fig_arf(res, ev, par, out_dir, make_pdf):
    """Figure 4: data (left) and array response (right), same extent and colors."""
    d = load_cube(res)
    tau = d["tau"]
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
    fig.suptitle(title_text(res, ev, par), fontsize=9, y=0.95)
    add_banner(fig, res, par)
    for col, (key, label) in enumerate(
        [("root", "DATA"), ("arf_root", "ARRAY RESPONSE")]
    ):
        cube = d[key] / d[key].max()
        curve = cube.max(axis=0)
        # top: time-summed image
        ax = fig.add_subplot(outer[0, col])
        im = draw_image(ax, summed_image(cube, d), d)
        draw_base(ax, d, ev)
        if col == 1:
            ax.set_ylabel("")
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"])
        ax.set_title("%s: summed over time" % label, loc="left")
        # middle: six snapshots between the first and last time above 10%
        t1, t2 = bp_metrics.first_last_above(curve, tau, bp_params.LEVEL_DUR_LOW)
        times = np.round(np.linspace(t1, t2, 6))
        inner = outer[1, col].subgridspec(2, 3, hspace=0.16, wspace=0.05)
        for k in range(6):
            ax = fig.add_subplot(inner[k // 3, k % 3])
            j = int(np.argmin(np.abs(tau - times[k])))
            # Each snapshot is scaled to its own maximum so that weak
            # frames can be seen; the title gives that maximum as a
            # percentage of the largest value of the whole sequence.
            draw_image(ax, cube[:, j].reshape(d["n_lat"], d["n_lon"]) / curve[j], d)
            draw_base(ax, d, ev, ticks=False, scale=False)
            ax.set_title(
                "t = %.0f s (%.0f%%)" % (tau[j], 100 * curve[j]), fontsize=7, pad=2
            )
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
        "Relative beam power (each map normalized to its own maximum)",
        fontsize=6.5,
        labelpad=1,
    )
    caption = (
        "Figure 4. Data (left) and array response function (right) for the event of %s, array %s, "
        "Nth-root stack, with identical map extent, color scale and processing. The array response is "
        "obtained by replacing every seismogram by a triangle of %.1f s base width at the predicted P "
        "time (a point source at the hypocenter at the origin time), filtered and stacked like the "
        "data. Top: beam power summed over time. Middle: six snapshots between the first and last time "
        "the peak power exceeds 10%% of its maximum (dotted lines in the bottom panels); each snapshot "
        "is scaled to its own maximum, given in the title as a percentage of the largest value of the "
        "sequence. Bottom: largest beam power on the grid against time. "
        "Features of the data image that are no larger and no longer-lasting than the array response "
        "carry no information about the rupture."
        % (str(ev["time"])[:19], res["name"], par["tri_width"])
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
    fig.suptitle(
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
        d = load_cube(res)
        m = res["m_root"]
        ax = fig.add_subplot(top[k // 3, k % 3])
        im = draw_image(ax, summed_image(d["root"], d), d)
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
        curve = d["root"].max(axis=0) / d["root"].max()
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
        "with quality grade A or B; each array was aligned separately, so this is an incoherent sum, "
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
    d = load_cube(res)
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
    fig.suptitle(title_text(res, ev, par), fontsize=9, y=0.945)
    add_banner(fig, res, par)
    for col, (key, label) in enumerate(
        [("lin", "Linear stack "), ("root", "Nth-root stack, N = %d" % res["nroot"])]
    ):
        ax = fig.add_subplot(gs[0, col])
        im = draw_image(ax, summed_image(d[key], d), d)
        draw_base(ax, d, ev)
        sc = draw_track(ax, res["m_" + key], par)
        if res["kind"] == "regional":
            array_arrow(ax, res["az_center"])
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
        ax.scatter(
            m["track_time"],
            m["track_pow"],
            s=9,
            c=m["track_time"],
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
        "Figure 6. Linear stack (left) and Nth-root stack (right) for the event of %s, array %s, from "
        "the same aligned traces, grid and windows. Shading: beam power summed over time (left color "
        "bar). Circles: location of the largest beam power at each second with an isolated half-power lobe above the plotting threshold relative to the "
        "maximum; their color is the time after origin (right color bar; times beyond the end of the "
        "bar keep the last color), their area is proportional to power; thick outlines with labels "
        "are bursts. Bottom: largest beam power against time for both stacks and for the array "
        "response; the circles on the two curves are the same peaks as on the maps, with the same "
        "colors. The linear stack keeps true relative "
        "amplitudes but has a higher background; the Nth-root stack is sharper but distorts amplitudes."
        % (str(ev["time"])[:19], res["name"])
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
# Animation (made last)
# ----------------------------------------------------------------------
def animation(res, ev, par, out_dir):
    """
    Animation: data (left) and array response (right) at each second, with
    the beam power curves and a moving time cursor below.  Six frames per
    second of video.  MP4 if ffmpeg is installed, otherwise GIF.
    Returns the name of the file written.
    """
    d = load_cube(res)
    tau = d["tau"]
    data = d["root"] / d["root"].max()
    arf = d["arf_root"] / d["arf_root"].max()
    fig = plt.figure(figsize=(8.0, 6.0))
    gs = fig.add_gridspec(
        2,
        2,
        height_ratios=[2.7, 1.0],
        left=0.08,
        right=0.97,
        bottom=0.09,
        top=0.9,
        hspace=0.25,
        wspace=0.16,
    )
    fig.suptitle(title_text(res, ev, par), fontsize=9, y=0.975)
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
        ax.set_title(label, loc="left")
        # Peak of each frame: open circle if it reaches the track level,
        # otherwise a small dot, so that the peak can be followed in weak frames.
        (circle,) = ax.plot(
            [], [], marker="o", ms=6, mfc="none", mec="k", mew=1.0, ls="", zorder=8
        )
        (dot,) = ax.plot(
            [], [], marker="o", ms=3.0, mfc="k", mec="k", mew=0.0, ls="", zorder=8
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
        writer = mpl_animation.FFMpegWriter(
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
                g = int(np.argmax(cube[:, k]))
                show = not integrated and (
                    tau[k] in clean if col == 0 else cube[g, k] >= par["peak_fraction"]
                )
                circles[col].set_data(
                    [d["glon"][g]] if show else [], [d["glat"][g]] if show else []
                )
            time_label.set_text(
                "Time-integrated beam power" if integrated else "t = %.0f s" % tau[k]
            )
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
                + ". The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. Stars identify the epicenter. The arrow points toward the regional array. An open circle marks an isolated observed maximum above the plotting threshold. Below, the cursor follows the peak beam power."
                + caption_tail(res, par),
                100,
            )
            + "\n"
        )
    # The file name is returned and announced by run_BP.py: lines printed
    # by a worker process can get lost when several workers end together.
    return fname
