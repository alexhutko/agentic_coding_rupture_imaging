"""Show Wenchuan Hann-taper trials on the catalog movie scale and at two source pulses."""

from figure_titles import heading as figure_heading

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import bp_plots as plot
import bp_stack as bp
import matplotlib.pyplot as plt
import numpy as np
from check_hann_tapers import STATION_ROSTERS
from matplotlib.animation import FFMpegWriter
from matplotlib.ticker import MaxNLocator

EVENT = {"lat": 31.002, "lon": 103.322}
REGION = {"EU": "Europe", "AK": "Alaska"}
COLS = (0, 10, 20, 30, 50)


def load(inputs, work, name, pct):
    case = f"both-{pct}" if pct else "full"
    with np.load(inputs / name / "traces.npz") as f:
        lat, lon = f["lat"], f["lon"]
    with np.load(work / name / (case + "_history.npz")) as f:
        h = dict(f)
    maps = np.load(work / name / (case + "_maps.npy"), mmap_mode="r")
    return maps.reshape(-1, len(lat), len(lon)), h, {"lat_vec": lat, "lon_vec": lon}


def array_azimuth(name):
    roster = np.genfromtxt(
        STATION_ROSTERS / f"Wenchuan_{name[:2]}_stations.tsv",
        delimiter="\t",
        names=True,
        dtype=None,
        encoding="utf-8",
    )
    used = roster[f"used_at_target_{int(name[2:])}"].astype(bool)
    _, az = bp.dist_az(
        EVENT["lat"],
        EVENT["lon"],
        roster["latitude_deg"][used],
        roster["longitude_deg"][used],
    )
    return np.degrees(np.angle(np.exp(1j * np.deg2rad(az)).mean())) % 360


def movie(args):
    inputs, work, dest, region = args
    fig, axes = plt.subplots(2, 5, figsize=(13.6, 6.7))
    fig.subplots_adjust(
        left=0.071, right=0.985, bottom=0.133, top=0.863, wspace=0.08, hspace=0.10
    )
    figure_heading(fig,
        f"2008-05-12 M7.9 Wenchuan, China  ·  {REGION[region]}  ·  0.25–1 Hz",
        fontsize=16,
        y=0.976,
    )
    clock = fig.text(0.5, 0.908, "", ha="center", fontsize=11)
    panels = []
    for row, count in enumerate((100, 25)):
        name = f"{region}{count}"
        az = array_azimuth(name)
        for col, pct in enumerate(COLS):
            maps, h, grid = load(inputs, work, name, pct)
            ax = axes[row, col]
            integrated = maps.sum(axis=0)
            integrated /= integrated.max()
            im = plot.draw_image(ax, integrated, grid)
            plot.draw_base(ax, grid, EVENT, ticks=False, scale=(col == 4))
            plot.array_arrow(ax, az)
            if col == 0:
                ax.set_yticks([29, 31, 33], labels=["29°N", "31°N", "33°N"])
                ax.set_ylabel(f"N stations = {count}", fontsize=11, labelpad=6)
            if row == 1:
                ax.set_xticks([101, 103, 105], labels=["101°E", "103°E", "105°E"])
            if row == 0:
                ax.set_title(
                    "Full tapers" if pct == 0 else f"Cutoff {pct}%", fontsize=11, pad=5
                )
            ax.tick_params(labelsize=8)
            (circle,) = ax.plot(
                [], [], "o", ms=6, mfc="none", mec="black", mew=1, zorder=10
            )
            (dot,) = ax.plot(
                [], [], "o", ms=3.3, mfc="black", mec="white", mew=0.5, zorder=10
            )
            panels.append((maps, h, im, integrated, circle, dot))
    bar = fig.colorbar(
        panels[0][2],
        cax=fig.add_axes([0.30, 0.064, 0.43, 0.014]),
        orientation="horizontal",
        ticks=[0, 0.12, 0.25, 0.5, 0.75, 1],
    )
    bar.set_label("Relative second-root beam power", fontsize=10)
    fig.patch.set_facecolor("white")
    stem = f"Wenchuan_{region}_Hann_tapers"
    video = FFMpegWriter(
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
            "17",
        ],
    )
    times = panels[0][1]["time"]
    with video.saving(fig, dest / (stem + ".mp4"), dpi=120):
        for i in [-1, *range(len(times)), -1]:
            clock.set_text(
                "Time-integrated beam power"
                if i < 0
                else f"Time after origin  {times[i]:.0f} s"
            )
            for maps, h, im, integrated, circle, dot in panels:
                circle.set_data([], [])
                dot.set_data([], [])
                if i < 0:
                    im.set_data(integrated)
                else:
                    im.set_data(maps[i] / h["root_pow"].max())
                    marker = circle if h["root_clean"][i] else dot
                    marker.set_data([h["root_lon"][i]], [h["root_lat"][i]])
            video.grab_frame()
    plt.close(fig)
    (dest / (stem + ".txt")).write_text(
        f"M7.9 Wenchuan, China, 12 May 2008. {REGION[region]} with 100 stations (top) and 25 (bottom). "
        "Columns show the full Hann tapers and four cutoffs applied to both the 5 s power estimate and the 10 s power average. "
        "Each one-second map shows 0.25–1 Hz second-root beam power relative to that run’s event maximum. "
        "The open circle marks a compact isolated maximum above 5%, the small dot marks other maxima, and the arrow points toward the array. "
        "Dashed blue lines show mapped plate boundaries. The opening and closing maps give the time sum scaled to its own maximum. All maps share the same geographic bounds.\n"
    )
    print(stem, flush=True)


def snapshots(inputs, work, dest):
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 7.1))
    fig.subplots_adjust(
        left=0.102, right=0.970, bottom=0.141, top=0.841, hspace=0.45, wspace=0.21
    )
    figure_heading(fig,
        "2008-05-12 M7.9 Wenchuan, China  ·  Sensitivity to Hann taper truncation",
        y=0.987,
        fontsize=15,
    )
    subtitles = (
        "Alaska  ·  N stations = 100  ·  27 s  ·  power relative to the event maximum",
        "Europe  ·  N stations = 100  ·  99 s  ·  common power scale at 99 s",
    )
    for row, (name, t) in enumerate((("AK100", 27), ("EU100", 99))):
        fig.text(
            0.535,
            0.916 if row == 0 else 0.489,
            subtitles[row],
            ha="center",
            fontsize=11,
            fontweight="semibold",
        )
        _, control, _ = load(inputs, work, name, 0)
        it = int(np.flatnonzero(control["time"] == t)[0])
        y, x = control["root_lat"][it], control["root_lon"][it]
        common_peak = max(
            load(inputs, work, name, p)[1]["root_pow"][it] for p in (0, 20, 50)
        )
        for col, pct in enumerate((0, 20, 50)):
            maps, h, grid = load(inputs, work, name, pct)
            ax = axes[row, col]
            maxpow = h["root_pow"].max() if row == 0 else common_peak
            frame = maps[it] / maxpow
            im = plot.draw_image(ax, frame, grid)
            lat, lon = grid["lat_vec"], grid["lon_vec"]
            if row == 0:
                # Include the visible off-source patches around the moving peak.
                ax.set_xlim(102.7, 104.8)
                ax.set_ylim(30.55, 32.22)
                ax.contour(
                    lon, lat, frame, levels=[0.12], colors="#704625", linewidths=0.8
                )
                if ax.get_xlim()[0] < EVENT["lon"] < ax.get_xlim()[1]:
                    ax.plot(
                        EVENT["lon"], EVENT["lat"], "*", ms=10, mfc="white", mec="black"
                    )
                bar_km = 30
            else:
                ax.set_xlim(x - 0.20, x + 0.20)
                ax.set_ylim(y - 0.15, y + 0.15)
                ax.plot(x, y, "+", ms=10, color="white", mew=2, zorder=6)
                ax.plot(x, y, "+", ms=9, color="black", mew=0.9, zorder=7)
                bar_km = 5
            ax.set_aspect(1 / np.cos(np.radians(y)))
            ax.plot(
                h["root_lon"][it],
                h["root_lat"][it],
                "o",
                ms=8,
                mfc="none",
                mec="black",
                mew=1.2,
                zorder=8,
            )
            plot.array_arrow(ax, array_azimuth(name))
            a, b = ax.get_xlim()
            c, d = ax.get_ylim()
            xb = a + 0.06 * (b - a)
            yb = c + 0.075 * (d - c)
            length = bar_km / (bp.KM_PER_DEG * np.cos(np.radians(y)))
            ax.plot([xb, xb + length], [yb, yb], "k-", lw=1.5)
            ax.text(
                xb + length / 2,
                yb + 0.025 * (d - c),
                f"{bar_km} km",
                ha="center",
                fontsize=7,
            )
            ax.xaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_locator(MaxNLocator(3))
            ax.ticklabel_format(style="plain", useOffset=False)
            ax.tick_params(labelsize=8)
            if col == 0:
                ax.set_ylabel("Latitude (°N)", fontsize=9)
            if row == 1:
                ax.set_xlabel("Longitude (°E)", fontsize=9)
            ax.set_title(
                "Full tapers" if pct == 0 else f"Cutoff {pct}%", fontsize=10, pad=4
            )
    fig.colorbar(
        im,
        cax=fig.add_axes([0.275, 0.055, 0.47, 0.013]),
        orientation="horizontal",
        ticks=[0, 0.12, 0.25, 0.5, 0.75, 1],
    ).set_label("Relative second-root beam power", fontsize=9)
    stem = "Wenchuan_Hann_taper_comparison"
    fig.savefig(dest / (stem + ".png"), dpi=300)
    fig.savefig(dest / (stem + ".pdf"))
    plt.close(fig)
    caption = (
        "M7.9 Wenchuan, China, 12 May 2008. Left to right, full Hann tapers and 20% and 50% cutoffs on both the 5 s and 10 s averages. "
        "The upper panels show 0.25–1 Hz second-root beam power for the 100-station Alaskan array at 27 s, scaled to each run’s event maximum as in the movies. "
        "Brown contours mark 12% power, the first light-brown color measured in this test. "
        "Lower panels enlarge the weak 99 s source from the 100-station European array. All three use the largest power at 99 s across the three panels as their common color scale. "
        "Circles mark each 2 km grid maximum, crosses in the lower panels mark the untrimmed 2 km grid location, and arrows point toward the array.\n"
    )
    (dest / (stem + ".txt")).write_text(caption)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "work", "dest"):
        p.add_argument(name, type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--figure-only", action="store_true")
    a = p.parse_args()
    snapshots(a.inputs, a.work, a.dest)
    if not a.figure_only:
        with ProcessPoolExecutor(a.workers) as pool:
            list(pool.map(movie, [(a.inputs, a.work, a.dest, r) for r in REGION]))
