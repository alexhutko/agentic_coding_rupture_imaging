"""Maps, P seismograms and source-time movie for a common-station comparison."""

from textwrap import fill

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
import numpy as np
from scipy.stats import rankdata

import bp_plots
import bp_stack
from p_wave_sections import correlation_comb


def footer(fig, caption):
    fig.text(0.055, 0.023, fill(caption, int(fig.get_figwidth() * 15)), fontsize=7.6, va="bottom", ha="left")


def save(fig, out, name):
    heading = fig._suptitle
    if heading is not None:
        width = heading.get_window_extent(fig.canvas.get_renderer()).width
        if width > .95 * fig.bbox.width:
            heading.set_fontsize(heading.get_fontsize() * .95 * fig.bbox.width / width)
    fig.savefig(out / (name + ".png"), dpi=185)
    fig.savefig(out / (name + ".pdf"))
    plt.close(fig)


def products(
    out,
    prefix,
    ev,
    array,
    geometry,
    times,
    fields,
    peaks,
    valid,
    nfreq,
    ids,
    slat,
    slon,
    tr,
    t0,
    dt,
    sh,
    cc,
    band,
    correction,
    names=None, make_movie=True, footprint=None, region=None, cc_window=None,
):
    from compare_imaging import LABELS, METHODS

    names = names or METHODS
    labels = {**dict(zip(METHODS, LABELS)), "CS": "Compressive sensing"}
    n = len(names)
    _, _, lat, lon = geometry
    shape = (len(lat), len(lon))
    grid = dict(lat_vec=lat, lon_vec=lon)
    dist, bearings = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)
    az = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(bearings))))) % 360
    event = ev.get("place", prefix.rsplit("_" + array, 1)[0]).split(",")[0]
    if prefix.startswith(("Gorkha_", "Tohoku_", "Wharton_", "Wenchuan_")):
        event = prefix.split("_")[0]
    event = "Wharton Basin" if event == "Wharton" else event
    region = region or bp_plots.array_name(array)
    title = f"{str(ev['time'])[:10]}  M{ev['mag']:.1f} {event}   ·   {region} (N={len(ids)})"
    height = [np.where(valid, np.maximum(v - floor, 0), 0) for v, floor in zip(fields, [nfreq if name == "MUSIC" else 0 for name in names], strict=True)]
    if correction:
        title += "  ·  aftershock calibration"
    preferred = names.index("second_root_BP") if "second_root_BP" in names else names.index("MUSIC")
    j = int(np.argmax(height[preferred][:, valid].max(axis=1)))
    caption = (
        f"{event}, {times[j]:g} s after origin. The upper row scales each map from zero to its own peak. "
        "The lower row shows the percentile of each grid point in the same map. Circles mark the same maxima in both rows. "
        "Stars mark the epicenter and arrows point toward the array. MUSIC is plotted above its theoretical background."
    )

    def draw(ax, values, col, scale):
        im = bp_plots.draw_image(
            ax, np.ma.array(values.reshape(shape), mask=~valid.reshape(shape)), grid
        )
        bp_plots.draw_base(ax, grid, ev, ticks=True, scale=scale)
        if array != "GLOBAL_LF":
            bp_plots.array_arrow(ax, az, label="")
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.tick_params(labelsize=7, pad=2)
        ax.set_xlabel("")
        ax.set_ylabel("")
        if col:
            ax.tick_params(labelleft=False)
        return im

    fig, axes = plt.subplots(2, n, figsize=(max(6.1, 3.4*n), 6.7), squeeze=False)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.83, bottom=0.23, hspace=0.17, wspace=0.14)
    fig.suptitle(
        title + f"\nSource time {times[j]:g} s   ·   {band[0]:g}–{band[1]:g} Hz",
        y=0.966,
        fontsize=13,
    )
    for i, (v, name) in enumerate(zip(height, names, strict=True)):
        row = v[j]
        ranks = np.zeros(len(row))
        ranks[valid] = rankdata(row[valid]) / valid.sum()
        y, x = np.unravel_index(peaks[name][0][j], shape)
        for k, vals in enumerate((row / max(row.max(), 1e-30), ranks)):
            ax = axes[k, i]
            im = draw(ax, vals, i, i == n - 1 and k == 1)
            if row.max() > 0:
                ax.plot(lon[x], lat[y], "o", ms=6, mec="black", mfc="none", zorder=9)
            if not k:
                ax.set_title(labels[name], fontsize=9)
                ax.tick_params(labelbottom=False)
        if i == 0:
            axes[0, i].set_ylabel("Relative height", fontsize=8)
            axes[1, i].set_ylabel("Spatial percentile", fontsize=8)
    c = fig.colorbar(im, cax=fig.add_axes([0.33, 0.155, 0.34, 0.018]), orientation="horizontal")
    c.set_label("Relative height or percentile / 100", fontsize=8)
    c.ax.tick_params(labelsize=7)
    footer(fig, caption)
    save(fig, out, prefix + "_source_maps")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.2, 4.45), gridspec_kw={"width_ratios": (1.2, 1)})
    fig.subplots_adjust(left=0.085, right=0.935, top=0.81, bottom=0.25, wspace=0.31)
    fig.suptitle(title, y=0.97, fontsize=13)
    ax.set_title("Accepted stations", fontsize=10)
    bx.set_title("MCCC-shifted P seismograms", fontsize=10)
    mid = np.degrees(np.angle(np.exp(1j * np.radians(slon)).mean()))
    slon = mid + (slon - mid + 180) % 360 - 180
    xl = [slon.min() - 3, slon.max() + 3]
    yl = [max(-89, slat.min() - 3), min(89, slat.max() + 3)]
    coast_x, coast_y = bp_plots.read_lines("coast_10m.txt")
    cx = mid + (coast_x - mid + 180) % 360 - 180
    visible = (
        (cx >= xl[0] - 1) & (cx <= xl[1] + 1) & (coast_y >= yl[0] - 1) & (coast_y <= yl[1] + 1)
    )
    bp_plots.distance_rings(ax, ev, mid, xl, yl)
    ax.plot(np.where(visible, cx, np.nan), np.where(visible, coast_y, np.nan), color=".3", lw=0.45)
    points = ax.scatter(slon, slat, s=13, marker="^", c=cc, cmap="viridis",
                        vmin=min(float(min(cc)), .9999), vmax=1, edgecolor="white", linewidth=.22, zorder=3)
    bar = fig.colorbar(points, ax=ax, orientation="horizontal", fraction=.05, pad=.17, aspect=28)
    bar.set_label("First-P correlation (CCC)", fontsize=7)
    bar.ax.tick_params(labelsize=7)
    if cc_window is not None:
        bx.axvspan(*cc_window, color="#f0efeb", zorder=0)
    ax.set(
        xlim=xl,
        ylim=yl,
        aspect=1 / max(0.15, np.cos(np.deg2rad(slat.mean()))),
        xlabel="Longitude (°)",
        ylabel="Latitude (°)",
    )
    ax.xaxis.set_major_locator(MaxNLocator(4))
    ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{(x + 180) % 360 - 180:g}"))
    time = np.arange(-5, 30 + dt / 2, dt)
    native = t0 + np.arange(tr.shape[1]) * dt
    shown = correlation_comb(cc, 10)
    for z, idx in enumerate(shown):
        wave = np.interp(time + sh[idx], native, tr[idx])
        amp = max(abs(wave))
        bx.plot(time, z + 0.82 * wave / max(amp, 1e-30), color="#252525", lw=0.49)
        bx.text(
            1.012, z, f"{cc[idx]:.2f}", transform=bx.get_yaxis_transform(), va="center", fontsize=7
        )
    bx.set(
        xlim=(-5, 30),
        ylim=(-1, len(shown)),
        xlabel="Time from aligned P (s)",
        yticks=range(len(shown)),
    )
    bx.set_yticklabels([ids[i].split(".")[1] for i in shown], fontsize=7)
    bx.text(1.01, 1.015, "CCC", transform=bx.transAxes, fontsize=7)
    for a in (ax, bx):
        a.tick_params(labelsize=8)
    footer(
        fig,
        f"{event}. Station color gives the accepted first-P correlation. Shading marks its measurement window. Seismograms ({band[0]:g}–{band[1]:g} Hz) are scaled to peak amplitude in the displayed window. CCC is the first-P correlation with the stack of the other stations in the displayed band.",
    )
    save(fig, out, prefix + "_stations_and_P")
    from comparison_figures import report, SHORT

    report(out, prefix, title, ev, geometry, valid, az if array != "GLOBAL_LF" else np.nan,
           band, times, height, [peaks[name] for name in names], [footprint] * n,
           [labels[name] for name in names], [SHORT[name] for name in names],
           make_movie, "comparison")
