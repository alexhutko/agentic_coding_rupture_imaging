"""Maps, P seismograms and source-time movie for a common-station comparison."""

import subprocess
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
    names=None, make_movie=True,
):
    from compare_imaging import LABELS, METHODS

    names = names or METHODS
    labels = dict(zip(METHODS, LABELS))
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
    region = bp_plots.array_name(array)
    title = f"M{ev['mag']:.1f} {event}   ·   {region}   ·   N stations = {len(ids)}"
    height = [np.maximum(v - floor, 0) for v, floor in zip(fields, [nfreq if name == "MUSIC" else 0 for name in names], strict=True)]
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
        bp_plots.array_arrow(ax, az, label="")
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.tick_params(labelsize=7, pad=2)
        ax.set_xlabel("")
        ax.set_ylabel("")
        if col:
            ax.tick_params(labelleft=False)
        return im

    fig, axes = plt.subplots(2, n, figsize=(6.8 if n == 2 else 6.1, 6.7), squeeze=False)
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
    ax.plot(np.where(visible, cx, np.nan), np.where(visible, coast_y, np.nan), color=".3", lw=0.45)
    ax.scatter(slon, slat, s=9, marker="^", facecolor="#a32f35", edgecolor="white", linewidth=0.22)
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
        f"{event}. Red triangles show accepted stations. Seismograms ({band[0]:g}–{band[1]:g} Hz) are scaled to peak amplitude in −5 to 30 s. CCC is the signed 0.02–1 Hz first-P correlation with the other stations.",
    )
    save(fig, out, prefix + "_stations_and_P")
    # Both source maps use event-wide peak scaling. A small dot remains visible
    # in frames which fail the common half-power isolation criterion.
    if not make_movie:
        return
    fig, axs = plt.subplots(1, n, figsize=(7.2 if n == 2 else 5.7, 5.3), dpi=105, squeeze=False)
    fig.subplots_adjust(left=0.11, right=0.96, top=0.795, bottom=0.28, wspace=0.20)
    fig.suptitle(title, y=0.967, fontsize=12)
    clock = fig.text(0.5, 0.918, "", ha="center", fontsize=11)
    images = []
    marks = []
    for i, ax in enumerate(axs.flat):
        im = draw(ax, np.zeros(len(valid)), i % 2, i == n - 1)
        images.append(im)
        ax.set_title(labels[names[i]], fontsize=9)
        marks.append(ax.plot([], [], "o", mec="black", ms=6, zorder=9)[0])
    cb = fig.colorbar(
        images[0], cax=fig.add_axes([0.30, 0.19, 0.40, 0.019]), orientation="horizontal"
    )
    cb.set_label("Fraction of each estimator’s event peak", fontsize=8)
    footer(
        fig,
        f"{event}, {band[0]:g}–{band[1]:g} Hz. Open circles mark isolated peaks above 5% and dots mark other maxima. Stars mark the epicenter. First and last frames show the time integral, scaled to its own maximum.",
    )
    width, h = fig.canvas.get_width_height()
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{width}x{h}",
        "-r",
        "4",
        "-i",
        "-",
        "-an",
        "-vf",
        "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-vcodec",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out / (prefix + "_comparison.mp4")),
    ]
    totals = [v.sum(axis=0) for v in height]
    maxima = [v.max() for v in height]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for frame in [None, *range(len(times)), None]:
                clock.set_text(
                    "Time-integrated image" if frame is None else f"{times[frame]:g} s after origin"
                )
                for i, name in enumerate(names):
                    field = (
                        totals[i] / max(totals[i].max(), 1e-30)
                        if frame is None
                        else height[i][frame] / max(maxima[i], 1e-30)
                    )
                    images[i].set_data(
                        np.ma.array(field.reshape(shape), mask=~valid.reshape(shape))
                    )
                    marks[i].set_visible(frame is not None)
                    if frame is not None:
                        y, x = np.unravel_index(peaks[name][0][frame], shape)
                        good = peaks[name][2][frame] and peaks[name][1][frame] >= 0.05
                        marks[i].set_data([lon[x]], [lat[y]])
                        marks[i].set_markersize(6 if good else 2.5)
                        marks[i].set_markerfacecolor("none" if good else "black")
                fig.canvas.draw()
                proc.stdin.write(memoryview(fig.canvas.buffer_rgba()))
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg did not complete the comparison movie")
    plt.close(fig)
