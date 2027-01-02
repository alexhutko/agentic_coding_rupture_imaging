"""One figure for an earthquake: BP, BP smearing removed (the sources after the deconvolution), and their strength through time."""

from pathlib import Path

import numpy as np

import bp_params
import bp_plots
import deconvolution


def rupture_window(event, places):
    """West, east, south, north of a square map around the epicenter and nearly all sources."""
    points = np.concatenate([q[:, 1:3] for q in places] + [[[event["lon"], event["lat"]]]])
    across = np.cos(np.radians(event["lat"]))
    low, high = np.percentile(points, 2, axis=0), np.percentile(points, 98, axis=0)
    low, high = np.minimum(low, points[-1]), np.maximum(high, points[-1])
    middle = (low + high) / 2
    half = max(0.6, 0.62 * max((high[0] - low[0]) * across, high[1] - low[1]))
    return middle[0] - half / across, middle[0] + half / across, middle[1] - half, middle[1] + half


def cropped(grid, window):
    west, east, south, north = window
    lon, lat = grid["lon_vec"], grid["lat_vec"]
    x, y = lon[(lon >= west) & (lon <= east)], lat[(lat >= south) & (lat <= north)]
    return {"lon_vec": x, "lat_vec": y} if len(x) > 2 and len(y) > 2 else grid


def event_deconvolution(out, event, arrays, letter=None):
    """Draw every regional array of grade A or B that has a *_deconvolved.tsv. Returns the file name, or None.

    letter: grade for each (array, method), as in the overview figure.
    """
    import matplotlib.pyplot as plt
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    from matplotlib.ticker import MaxNLocator
    from figure_titles import heading as figure_heading
    from plot_integrated_comparison import GRADE_COLORS, draw_oval, integrated_map, read_table, source_grid
    from plot_paired_imaging import footer, save
    from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME

    letter, rows = letter or {}, []
    for name, folder in arrays:
        table = list(Path(folder).glob("*_deconvolved.tsv"))
        grade = letter.get((name, "third_root_BP"))
        if not table or grade in ("C", "D"):
            continue
        info = {r["quantity"]: r["value"] for r in read_table(next(Path(folder).glob("*_settings.tsv")))}
        sources = np.array([[float(r[k]) for k in ("source_time_s", "longitude", "latitude", "relative_strength")]
                            for r in read_table(table[0]) if r["kept"] == "1"]).reshape(-1, 4)
        now = np.array([[float(r[k]) for k in ("source_time_s", "longitude", "latitude", "relative_height")]
                        for r in read_table(next(Path(folder).glob("*_peaks.tsv")))
                        if r["trial"] == "common" and r["method"] == "third_root_BP" and float(r["source_time_s"]) >= 0
                        and float(r["relative_height"]) >= 0.05 and r["isolated"] == "1" and r["edge"] == "0"]).reshape(-1, 4)
        rows.append((name, folder, info, source_grid(info, event["lat"]), now, sources, grade))
    if not rows:
        return None
    latest = max([1.0] + [q[:, 0].max() for r in rows for q in r[4:6] if len(q)])
    norm, height = Normalize(0, latest), 2.50 * len(rows) + 1.63
    window = rupture_window(event, [q for r in rows for q in r[4:6]])
    fig, axes = plt.subplots(len(rows), 3, figsize=(8.4, height), squeeze=False)
    fig.subplots_adjust(left=0.105, right=0.965, bottom=1.06 / height, top=1 - 0.58 / height, wspace=0.25, hspace=0.32)
    for k, title in enumerate(("BP (N=3)", bp_params.SMEARING_REMOVED, "Strength of the sources")):
        box = axes[0, k].get_position(original=True)
        fig.text((box.x0 + box.x1) / 2, 1 - 0.41 / height, title, ha="center", fontsize=10)
    for row, (name, folder, info, grid, now, sources, grade) in enumerate(rows):
        for col, places in enumerate((now, sources)):
            ax = axes[row, col]
            ax.imshow(integrated_map(folder, "BP"), origin="upper", extent=bp_plots.map_extent(grid),
                      interpolation="nearest", zorder=1, alpha=1.0 if col == 0 else 0.45)
            bp_plots.draw_base(ax, cropped(grid, window), event, scale=col == 0)
            draw_oval(ax, folder, grid)
            size = DOT_AREA * 10 * (1.0 if col == 0 else 0.5 + 3 * places[:, 3])
            ax.scatter(places[:, 1], places[:, 2], c=places[:, 0], norm=norm, cmap=SOURCE_TIME, s=size, zorder=9, **DOT_EDGE)
            ax.set(xlabel="", ylabel="")
            ax.xaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_locator(MaxNLocator(3))
            ax.tick_params(labelsize=7, pad=1)
        if grade:
            axes[row, 0].text(0.03, 0.965, grade, transform=axes[row, 0].transAxes, ha="left", va="top", fontsize=10,
                              fontweight="bold", color="white", zorder=20,
                              bbox=dict(boxstyle="square,pad=0.22", fc=GRADE_COLORS[grade], ec="none"))
        axes[row, 0].set_title(f"{bp_plots.array_name(name)} (N={info['accepted_stations']})", fontsize=8, loc="left", pad=3)
        ax = axes[row, 2]
        seconds = np.arange(0, latest * 1.05, 0.25)
        curve = (sources[:, 3] * np.exp(-0.5 * ((seconds[:, None] - sources[:, 0]) / 1.5) ** 2)).sum(axis=1)
        curve /= max(curve.max(), 1e-9) if len(curve) else 1.0
        for a, b, c in zip(seconds[:-1], seconds[1:], curve[:-1], strict=True):
            ax.fill_between([a, b], 0, [c, c], color=SOURCE_TIME(norm(a)), lw=0)
        ax.plot(seconds, curve, color="black", lw=0.7)
        ax.set(xlim=(0, latest * 1.05), ylim=(0, 1.08), yticks=[])
        ax.tick_params(labelsize=7, pad=1)
        ax.spines[["top", "right", "left"]].set_visible(False)
        if row == len(rows) - 1:
            ax.set_xlabel("Time after origin (s)", fontsize=8)
    bar = fig.colorbar(ScalarMappable(norm=norm, cmap=SOURCE_TIME),
                       cax=fig.add_axes([0.2, 0.66 / height, 0.36, 0.075 / height]), orientation="horizontal")
    bar.set_label("Time after origin (s)", fontsize=8)
    bar.ax.tick_params(labelsize=7)
    footer(fig, "Circles: sources, sized by strength after the deconvolution. Red oval: image of one point (ARF) at "
                f"{100 * bp_params.ARF_CONTOUR:.0f}% of its peak. A source is kept if the stations agree on its waveform "
                f"(mean correlation of at least {deconvolution.DOT_AGREEMENT:g}). In development.")
    figure_heading(fig, f"{str(event['time'])[:10]}   M{event['mag']:.1f} {event['place']}   ·   {bp_params.SMEARING_REMOVED}",
                   y=1 - 0.075 / height, fontsize=13)
    name = event["id"] + "_deconvolved"
    save(fig, Path(out), name)
    return name
