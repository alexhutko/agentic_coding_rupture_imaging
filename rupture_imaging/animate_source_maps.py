"""Render concurrent array images on one source clock; verify the encoded movie against its frames."""

import argparse
import csv
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter
from PIL import Image

from .image_event import write_table
from .plot_reference_event import array_name, coastlines
from .reference_events import CASES


def animate(case, runs, output):
    output.mkdir(exist_ok=True, parents=True)
    fig, axes = plt.subplots(1, len(runs), figsize=(max(5, 4 * len(runs)), 5.7), squeeze=False)
    fig.subplots_adjust(
        left=0.105 if len(runs) == 1 else 0.075, right=0.98, bottom=0.265, top=0.81, wspace=0.36
    )
    layers = []
    arrays = []
    for ax, folder in zip(axes[0], runs):
        with np.load(folder / "coordinates.npz") as c:
            x, y, t = c["east"], c["north"], c["time"]
            lat, lon = c["event_lat"], c["event_lon"]
            array = str(c["array"])
            band = c["band"]
        if layers and not np.array_equal(t, layers[0][-1]):
            raise ValueError("Array source clocks differ")
        with (folder / "peaks.tsv").open() as f:
            peaks = list(csv.DictReader(f, delimiter="\t"))
        cube = np.load(folder / "power.npy", mmap_mode="r")
        peak_cell = max(
            (r for r in peaks if r["relative_beam_power"]),
            key=lambda r: float(r["relative_beam_power"]),
        )
        k = int(np.argmin(abs(t - float(peak_cell["source_time_s"]))))
        scale = np.nanmax(cube[:, :, k])
        step = x[1] - x[0]
        extent = [x[0] - step / 2, x[-1] + step / 2, y[0] - step / 2, y[-1] + step / 2]
        im = ax.imshow(
            cube[:, :, 0] / scale,
            origin="lower",
            extent=extent,
            cmap="magma_r",
            vmin=0,
            vmax=1,
            interpolation="nearest",
            rasterized=True,
            zorder=0,
        )
        coastlines(ax, float(lat), float(lon), (x[0], x[-1]), (y[0], y[-1]))
        ax.plot(0, 0, "*", ms=8, mec="black", mfc="white", mew=0.7, zorder=4)
        (point,) = ax.plot([], [], "o", ms=7, mec="#008887", mfc="none", mew=1.4, zorder=5)
        n = sum(1 for _ in (folder / "stations.tsv").open()) - 1
        ax.set(
            title=f"{array_name(array)}\n{band[0]:g}–{band[1]:g} Hz  ·  N stations = {n}",
            xlabel="East of epicenter (km)",
            aspect="equal",
        )
        if ax is axes[0, 0]:
            ax.set_ylabel("North of epicenter (km)")
        layers.append((cube, scale, im, point, peaks, t))
        arrays.append(array)
    bar = fig.add_axes((0.27, 0.15, 0.46, 0.025))
    fig.colorbar(
        im,
        cax=bar,
        orientation="horizontal",
        label="Beam power / earthquake maximum for this array",
    )
    clock = fig.suptitle("", fontsize=13, fontweight="semibold", y=0.97)
    fig.text(
        0.5,
        0.045,
        "Star = epicenter     Circle = interior peak above 15% with full map coverage",
        ha="center",
        fontsize=8,
    )
    indices = np.arange(0, len(t), 4)
    if indices[-1] != len(t) - 1:
        indices = np.r_[indices, len(t) - 1]
    samples = set(np.round(np.linspace(0, len(indices) - 1, 6)).astype(int))
    chosen = {}
    movie = output / "array-comparison.mp4"
    caption = f"{CASES[case][0]}. {', '.join(array_name(a) for a in arrays)}. Observed beam power at 2 s intervals plus the final time, normalized to each array's own event peak. All panels use the same map extent and source clock. The tables give half-second measurements."
    writer = FFMpegWriter(
        fps=8,
        codec="libx264",
        metadata={"title": CASES[case][0], "comment": caption},
        extra_args=["-crf", "17", "-pix_fmt", "yuv420p", "-threads", "1"],
    )
    with writer.saving(fig, str(movie), dpi=100):
        for frame, k in enumerate(indices):
            clock.set_text(f"{CASES[case][0]}   ·   Source time {t[k]:g} s")
            for cube, scale, img, point, peaks, _ in layers:
                img.set_data(cube[:, :, k] / scale)
                r = peaks[k]
                if (
                    r["relative_beam_power"]
                    and float(r["relative_beam_power"]) >= 0.15
                    and int(r["on_map_edge"]) == 0
                    and int(r["finite_trial_count"]) == cube.shape[0] * cube.shape[1]
                ):
                    point.set_data([float(r["east_km"])], [float(r["north_km"])])
                else:
                    point.set_data([], [])
            if frame in samples:
                fig.canvas.draw()
                chosen[frame] = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
            writer.grab_frame(facecolor="white")
    plt.close(fig)
    h, w = next(iter(chosen.values())).shape[:2]
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "1",
        "-i",
        str(movie),
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    rows = []
    proof = []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as ff:
        for n, k in enumerate(indices):
            raw = ff.stdout.read(h * w * 3)
            if len(raw) != h * w * 3:
                raise ValueError("Encoded movie ended before the last source time")
            if n in chosen:
                rgb = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
                err = np.abs(rgb.astype(np.int16) - chosen[n])
                mae = float(err.mean())
                if mae > 5:
                    raise ValueError(f"Encoded frame {n} differs from the source map: {mae}")
                rows.append((n, t[k], round(mae, 4), round(float(np.percentile(err, 99)), 2)))
                proof.append(Image.fromarray(rgb).resize((w // 2, h // 2)))
        if ff.stdout.read(1) or ff.wait():
            raise ValueError("Encoded frame count or decoder exit invalid")
    write_table(
        output / "movie-check.tsv",
        ("decoded_frame", "source_time_s", "mean_abs_rgb_error_of_255", "p99_abs_rgb_error_of_255"),
        rows,
    )
    sheet = Image.new("RGB", (proof[0].width * 2, proof[0].height * 3), "white")
    for i, p in enumerate(proof):
        sheet.paste(p, ((i % 2) * p.width, (i // 2) * p.height))
    sheet.save(output / "movie-proof.jpg", quality=91)
    (output / "movie-caption.txt").write_text(
        caption + f"\nFrames decoded\t{len(indices)}\nPlayback\t8 frames/s\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("runs", type=Path, nargs="+")
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    animate(a.case, a.runs, a.output)
