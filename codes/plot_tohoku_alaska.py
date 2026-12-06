"""Illustrate how passband and station selection affect the Tohoku Alaska images.

The left map identifies stations common to all three independently selected
arrays. The two source maps share axes. Contours show the observed arrays'
responses to a pulse at the hypocenter; symbols show observed P-wave maxima
on the fixed common stations at the same source times.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
import json
from pathlib import Path

import bp_plots
import bp_stack
import matplotlib.pyplot as plt
from station_colors import STATION_CMAP
import numpy as np
from compare_tohoku_alaska import write_tsv
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from p_wave_sections import display_bands, stack_cc

COLORS = ("#216285", "#bb581c", "#802c79")
STYLES = ("-", "--", ":")
MARKERS = ("o", "^", "s")


def read_table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def geography(ax, xs, ys, center, trenches=False):
    """Draw coastlines within the requested bounds. Preserve breaks at the date line."""
    layers = [("coast_10m.txt", ".39", "-")]
    if trenches:
        layers.append(("global_trenches_AV.txt", "#50779c", "--"))
    for file, color, style in layers:
        lon, lat = bp_plots.read_lines(file)
        lon = center + (lon - center + 180) % 360 - 180
        within = (
            (lon >= xs[0] - 1)
            & (lon <= xs[1] + 1)
            & (lat >= ys[0] - 1)
            & (lat <= ys[1] + 1)
        )
        ax.plot(
            np.where(within, lon, np.nan),
            np.where(within, lat, np.nan),
            style,
            c=color,
            lw=0.65,
            zorder=1,
        )
    ax.set(xlim=xs, ylim=ys, aspect=1 / np.cos(np.deg2rad(np.mean(ys))))
    ax.xaxis.set_major_locator(MaxNLocator(4, integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(4, integer=True))
    ax.tick_params(labelsize=7)
    ax.set_xlabel("Longitude (°)", fontsize=8)
    ax.set_ylabel("Latitude (°N)", fontsize=8)
    for side in ax.spines.values():
        side.set_visible(True)


def first_p_sections(directories, output, waveform_dir=None):
    """Show the same first-P correlation test in three Alaska passbands."""
    from p_wave_sections import catalog_records
    from plot_mccc_review import panel
    from review_catalog_mccc import SUMMARY_FIELDS, measure_array

    fig, axes = plt.subplots(1, len(directories), figsize=(8.7, 3.1))
    fig.subplots_adjust(left=.062, right=.95, bottom=.29, top=.73, wspace=.45)
    for ax, folder in zip(axes, directories, strict=True):
        state = json.loads((folder / "render-state.json").read_text())
        event, (array,) = state["ev"], state["arrays"]
        source = folder / "plot_Alaska.npz"
        if not source.is_file():
            source = catalog_records(folder, array, event, state["par"], data_dir=waveform_dir)
        summary, _, traces = measure_array(event, array, state["par"], source)
        record = dict(zip(SUMMARY_FIELDS, summary, strict=True))
        band = f"{array['fmin']:g}–{array['fmax']:g} Hz"
        record["region"] = "Alaska"
        panel(ax, record, traces, "production")
        ax.set_title(f"{band}  ·  N={array['n_used']}", fontsize=9)
    figure_heading(fig, f"{str(event['time'])[:10]} M{event['mag']:.1f} Tohoku, Japan  ·  First P recorded in Alaska", fontsize=12, y=.97)
    fig.text(.06, .048, "MCCC-shifted seismograms span the accepted first-P correlations in each band. Shading marks the correlation window.\n"
             "Numbers give CCC with the stack of the other stations. Each trace is normalized by peak amplitude.", fontsize=8)
    for ext in ("png", "pdf"):
        fig.savefig(output / ("Tohoku_Alaska_first_P." + ext), dpi=190)
    plt.close(fig)


def plot(directories, output):
    cases, rows, accepted = [], [], {}
    stack_orders = set()
    for folder in directories:
        state = json.loads((folder / "render-state.json").read_text())
        (a,) = state["arrays"]
        ev = state["ev"]
        stack_orders.add(a["nroot"])
        with np.load(folder / "plot_Alaska.npz") as data:
            broad, _, dt = display_bands(
                data["tr_bb"], data["tr_bp"], float(data["tr_dt"])
            )
            cc = stack_cc(
                broad, float(data["tr_t0"]), dt, data["used_shift"], a["first_P_s"]
            )
            band = f"{a['fmin']:g}-{a['fmax']:g}"
            ids = data["used_id"].astype(str)
            for sid, la, lo, correlation in zip(ids, data["used_lat"], data["used_lon"], cc, strict=True):
                accepted.setdefault(sid, (la, lo, []))[2].append(float(correlation))
            peak = data["peak_root"]
            time = data["tau"]
            j = peak.argmax()
            size = a["arf_root"]
            cases.append(
                {
                    "band": band,
                    "title": band.replace("-", "–") + " Hz",
                    "lat": data["lat_vec"],
                    "lon": data["lon_vec"],
                    "response": data["arf_peak_map"],
                    "tau": time,
                    "power": peak / peak[j],
                    "az": a["az_center"],
                }
            )
            shapes = read_table(folder / "peak-shape_Alaska_root.tsv")
            rows.append(
                {
                    "band_Hz": band,
                    "available": a["n_assigned"],
                    "stations": len(ids),
                    "near_deg": round(a["dist_range"][0], 3),
                    "far_deg": round(a["dist_range"][1], 3),
                    "az_min_deg": round(a["az_range"][0], 3),
                    "az_max_deg": round(a["az_range"][1], 3),
                    "native_beam_spacing_s": a["dt_beam"],
                    "power_window_s": a["t_win"],
                    "smoothing_s": state["par"]["t_avg"],
                    "median_imaging_P_CCC": round(
                        float(np.median(data["used_stack_cc"])), 5
                    ),
                    "min_broad_P_CCC": round(float(min(cc)), 5),
                    "median_broad_P_CCC": round(float(np.median(cc)), 5),
                    "peak_time_s": int(time[j]),
                    "peak_latitude": round(float(data["lat_root"][j]), 5),
                    "peak_longitude": round(float(data["lon_root"][j]), 5),
                    "peak_shape": shapes[j]["assessment"],
                    "isolated_seconds": a["m_root"]["n_track"],
                    "integrated_major_km": round(size["major_km"], 2),
                    "integrated_minor_km": round(size["minor_km"], 2),
                    "integrated_area_km2": round(size["area_km2"], 1),
                    "spatial_extent_resolved": int(a["m_root"]["resolved"]),
                }
            )
    if len(stack_orders) != 1:
        raise ValueError("Use the same stacking root for every passband.")
    (order,) = stack_orders
    write_tsv(output / "Tohoku_Alaska_passbands.tsv", list(rows[0]), rows)
    fixed = read_table(output / "Tohoku_Alaska_common_snapshots.tsv")
    seconds = sorted({int(r["time_s"]) for r in fixed})
    fig = plt.figure(figsize=(8.1, 7.1))
    gs = fig.add_gridspec(
        2, 2, left=0.088, right=0.976, top=0.853, bottom=0.11, wspace=0.29, hspace=0.42
    )
    figure_heading(fig,
        "2011-03-11 M9.1 Tohoku, Japan  ·  Alaska-centered backprojection", y=0.98, fontsize=13
    )
    ax = fig.add_subplot(gs[0, 0])
    bounds = (-178, -123), (50, 72.5)
    bp_plots.distance_rings(ax, ev, -150, *bounds)
    geography(ax, *bounds, -150)
    cc_min = min(np.median(values) for lat, lon, values in accepted.values())
    for all_bands, mark, label in ((False, "o", "One or two bands"), (True, "^", "All three bands")):
        points = [(lon, lat, np.median(values)) for lat, lon, values in accepted.values()
                  if (len(values) == 3) == all_bands]
        if not points:
            continue
        lon, lat, cc = np.array(points).T
        artist = ax.scatter(lon, lat, s=16 if all_bands else 19, c=cc, cmap=STATION_CMAP,
                            vmin=cc_min, vmax=1, marker=mark, edgecolors=".25", linewidths=.35,
                            zorder=3 if all_bands else 4, label=f"{label} (N={len(points)})")
    bar = fig.colorbar(artist, cax=fig.add_axes([.115, .914, .265, .010]), orientation="horizontal")
    bar.set_ticks([round(cc_min, 2), .8, 1.0])
    bar.ax.tick_params(labelsize=6, pad=1, length=2)
    bar.ax.set_title("First-P correlation with the stack (CCC)", fontsize=7, pad=2)
    ax.text(-160, 69.5, "Alaska", fontsize=8, color=".3")
    ax.text(-139.8, 66.5, "Yukon", fontsize=7, color=".3")
    ax.legend(
        loc="lower left",
        fontsize=6.4,
        frameon=True,
        framealpha=0.98,
        edgecolor="none",
        handletextpad=0.25,
    )
    ax.set_title("(a) Accepted stations", loc="left", fontsize=10)
    ax = fig.add_subplot(gs[0, 1])
    lines = []
    for i, c in enumerate(cases):
        (h,) = ax.plot(
            c["tau"], c["power"], STYLES[i], color=COLORS[i], lw=1.45, label=c["title"]
        )
        lines.append(h)
    ax.set(
        xlim=(-30, 240),
        ylim=(0, 1.07),
        xlabel="Time after origin (s)",
        ylabel="Relative peak beam power",
    )
    ax.legend(handles=lines, loc="upper right", fontsize=7, frameon=False)
    ax.set_title("(b) Observed peak beam power", loc="left", fontsize=10)
    for side in ax.spines.values():
        side.set_visible(True)

    # Include every fixed-station maximum on identical map axes in c and d.
    xx = [float(r["longitude"]) for r in fixed] + [ev["lon"]]
    yy = [float(r["latitude"]) for r in fixed] + [ev["lat"]]
    west, east = min(140, min(xx) - 0.25), max(144.0, max(xx) + 0.25)
    south, north = min(36.2, min(yy) - 0.25), max(39.6, max(yy) + 0.25)
    axes = [fig.add_subplot(gs[1, k]) for k in range(2)]
    for ax in axes:
        geography(ax, (west, east), (south, north), ev["lon"], trenches=True)
        ax.scatter(
            ev["lon"],
            ev["lat"],
            c="white",
            edgecolors="black",
            linewidths=0.9,
            marker="*",
            s=88,
            zorder=6,
        )
    ax = axes[0]
    ax.set_title("(c) Point-source half-power contours", loc="left", fontsize=9.5)
    for i, c in enumerate(cases):
        ax.contour(
            c["lon"],
            c["lat"],
            c["response"] / c["response"].max(),
            levels=[0.5],
            colors=[COLORS[i]],
            linestyles=[STYLES[i]],
            linewidths=1.5,
        )
    bp_plots.array_arrow(ax, cases[0]["az"], "Alaska", left=True)
    x, y = west + 0.06 * (east - west), south + 0.065 * (north - south)
    dx = 100 / (bp_stack.KM_PER_DEG * np.cos(np.radians(y)))
    ax.plot([x, x + dx], [y, y], lw=2, color=".15")
    ax.text(x + dx / 2, y + 0.035, "100 km", ha="center", va="bottom", fontsize=7)
    ax = axes[1]
    ax.set_title("(d) Same stations and P corrections", loc="left", fontsize=9.5)
    # Label one centroid per source time. Offset near-coincident late groups
    # on alternating sides, with a leader to the corresponding stations' beam maxima.
    offsets = [(7, 15), (12, -9), (-12, 12), (-12, -15), (10, -15)]
    for k, t in enumerate(seconds):
        group = [r for r in fixed if int(r["time_s"]) == t]
        x = [float(r["longitude"]) for r in group]
        y = [float(r["latitude"]) for r in group]
        ax.plot(x, y, color=".58", lw=0.65, zorder=2)
        for i, (lon, lat) in enumerate(zip(x, y, strict=True)):
            ax.scatter(
                lon,
                lat,
                s=(62, 36, 12)[i],
                marker=MARKERS[i],
                facecolors="none" if i < 2 else COLORS[i],
                edgecolors=COLORS[i],
                linewidths=0.9,
                zorder=8 + i,
            )
        dx, dy = offsets[k % len(offsets)]
        ax.annotate(
            f"{t} s",
            (np.mean(x), np.mean(y)),
            (dx, dy),
            textcoords="offset points",
            ha="left" if dx > 0 else "right",
            va="center",
            fontsize=6.8,
            zorder=7,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.7, "alpha": 0.91},
            arrowprops={"arrowstyle": "-", "lw": 0.45, "color": ".3"},
        )
    handles = [
        Line2D(
            [],
            [],
            ls=STYLES[i],
            color=COLORS[i],
            marker=MARKERS[i],
            ms=4,
            label=c["title"],
        )
        for i, c in enumerate(cases)
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.014),
        frameon=False,
        ncol=3,
        fontsize=8,
    )
    bp_plots.save_figure(
        fig,
        ev,
        output,
        "Alaska_frequency_comparison",
        f"2011-03-11 M9.1 Tohoku, Japan. (a) Stations accepted in at least one band. Color gives the median first-P CCC across the bands that accepted each station. (b) One-second peak BP power (N={order}), normalized to each independently selected array’s maximum. (c) Half-power contour at the strongest point-source time for each of those arrays. The arrow points toward Alaska. Dashed blue lines follow the Japan Trench. (d) Global maxima at the labeled source times on the common stations, using identical shifts, weights and time windows. Gray lines join estimates for the same second. Multiple half-power lobes can make a maximum ambiguous. See the table of lobe counts.",
        True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("bands", nargs=3, type=Path)
    p.add_argument("--waveform-dir", type=Path, help="Event directory containing the archived vertical seismograms")
    p.add_argument("--first-p-only", action="store_true", help="Rebuild the seismograms from the station list and archived waveforms")
    args = p.parse_args()
    if not args.first_p_only:
        plot(args.bands, args.output)
    first_p_sections(args.bands, args.output, args.waveform_dir)
