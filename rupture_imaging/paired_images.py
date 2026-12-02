"""Compare recorded P-wave and station-weighted point-source images for two estimators.

The stills share a source-scale crop. Both movies show the entire computational
mesh and the complete output time interval. Normalize each cube just once so
that weak frames, sidelobes and the time–location trade-off remain visible.
"""

import argparse
import csv
import json
from pathlib import Path
import subprocess

import matplotlib

matplotlib.use("Agg")
from matplotlib.animation import FFMpegWriter
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.basemap import Basemap
from obspy.geodetics import gps2dist_azimuth
import numpy as np
from scipy.signal import find_peaks

from .compare import load_table
from .fdsn import atomic
from .figures import save_figure
from .resolution import compare_response


def draw_maps(figure, geo_axes, color_axis, xs, ys, images, indices, bounds, epicenter, labels):
    """Map native cells without interpolation. Use identical decibel limits on every panel."""
    west, east, south, north = bounds
    meshes = []
    for ax, z, k, label in zip(geo_axes, images, indices, labels):
        globe = Basemap(
            projection="cyl",
            llcrnrlon=west,
            urcrnrlon=east,
            llcrnrlat=south,
            urcrnrlat=north,
            resolution="i",
            ax=ax,
        )
        mesh = ax.pcolormesh(
            xs,
            ys,
            z[:, :, k],
            shading="nearest",
            cmap="magma",
            vmin=-20,
            vmax=0,
            rasterized=True,
        )
        globe.drawcoastlines(linewidth=0.55, color="#6fc6d6", zorder=3)
        ax.scatter(
            *epicenter,
            marker="+",
            color="white",
            s=68,
            linewidths=1.2,
            zorder=4,
            path_effects=[pe.withStroke(linewidth=2.7, foreground="black")],
        )
        ax.set(xlim=(west, east), ylim=(south, north), xlabel="Longitude (°E)")
        ax.set_title(label, fontsize=10)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4, steps=[1, 2, 2.5, 5, 10]))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.ticklabel_format(useOffset=False)
        ax.tick_params(labelsize=8)
        meshes.append(mesh)
    geo_axes[0].set_ylabel("Latitude (°N)")
    geo_axes[1].tick_params(labelleft=False)
    bar = figure.colorbar(meshes[0], cax=color_axis, ticks=[-20, -15, -10, -5, 0])
    bar.set_label("Relative beam power (dB)", fontsize=9)
    return meshes


def render_pair(root2, linear, weighted2, weighted1, reference_file, destination):
    """Validate estimator/receiver identity, measure injection recovery and render both pairs."""
    destination.mkdir(exist_ok=True, parents=True)
    modes = [("root2", root2, weighted2), ("linear", linear, weighted1)]
    first = json.loads((root2 / "manifest.json").read_text())
    event = first["event"]
    lat, lon = float(event["Latitude"]), float(event["Longitude"])
    name = "Palu, Indonesia" if event.get("ForeignId") == "10953070" else event["Region"]
    reference = load_table(reference_file)
    points = [
        np.array([[lat, lon]]),
        reference[(reference[:, 0] >= 0) & (reference[:, 3] >= 0.15), 1:3],
    ]
    accepted = (root2 / "figures" / "accepted-stations.csv").read_bytes()
    recovery, cubes, tracks = {}, [], {}
    grid = times = None
    for tag, observed, control in modes:
        m = json.loads((observed / "manifest.json").read_text())
        expected = (2, "native") if tag == "root2" else (1, "square_then_average")
        if (m["root"], m.get("power_order", "native")) != expected:
            raise ValueError(f"Wrong stacking root or power estimator for {tag}")
        if (
            m["event"] != event
            or m["array"] != first["array"]
            or m["upstream"] != first["upstream"]
            or m["grid_factor"] != first["grid_factor"]
            or m["inputs"] != first["inputs"]
            or (observed / "figures" / "accepted-stations.csv").read_bytes() != accepted
        ):
            raise ValueError(
                "Both estimators require the same origin, raw inputs, station delays and weights"
            )
        compare_response(observed, control, destination / tag)
        (peak_file,) = (observed / "data").glob("*PeakAmps*.txt")
        observed_track = load_table(peak_file)
        frame_times = observed_track[:, 0]
        if times is not None and not np.array_equal(times, frame_times):
            raise ValueError("Different frame times across estimators")
        times = frame_times
        if tag == "root2":
            points.append(observed_track[(times >= 0) & (observed_track[:, 3] >= 0.15), 1:3])
        for run, kind in [(observed, "observed"), (control, "point_source")]:
            with np.load(run / "data" / "beam-power.npz", allow_pickle=False) as src:
                src_time, geo = src["time_s"], src["locations_deg"]
                j = np.searchsorted(src_time, times)
                if np.any(j >= len(src_time)) or not np.array_equal(src_time[j], times):
                    raise ValueError("Frame centers differ")
                if grid is not None and not np.array_equal(geo, grid):
                    raise ValueError("Spatial grids differ")
                grid = geo
                z = src["data_power"][:, j]
                if np.any(~np.isfinite(z)) or z.min() < 0 or z.max() <= 0:
                    raise ValueError("Power must be finite, nonnegative and nonzero")
                z /= z.max()
                maxima = z.argmax(axis=0)
                envelope = z.max(axis=0)
                tracks[tag + "_" + kind] = np.column_stack((geo[maxima], envelope))
                peak = int(np.argmax(envelope))
                points.append(geo[[maxima[peak]]])
                if kind == "point_source":
                    points.append(geo[z[:, peak] >= 0.1])
                    plat, plon = geo[maxima[peak]]
                    km = gps2dist_azimuth(lat, lon, plat, plon)[0] / 1000
                    dy, dx = (np.median(np.diff(np.unique(grid[:, a]))) for a in (0, 1))
                    cell = gps2dist_azimuth(lat, lon, lat + dy, lon + dx)[0] / 1000
                    step = float(np.median(np.diff(times)))
                    recovery[tag] = dict(
                        peak_lat_lon=[plat, plon],
                        time_s=times[peak],
                        error_km=km,
                        cell_diagonal_km=cell,
                        frame_interval_s=step,
                        recovered=bool(km <= cell and abs(times[peak]) <= step),
                    )
                cubes.append(z)
    xs, ys = np.unique(grid[:, 1]), np.unique(grid[:, 0])
    dx, dy = np.median(np.diff(xs)), np.median(np.diff(ys))
    # Close-ups include bright historical and native observed locations, both
    # observed global peaks and both -10 dB injection footprints, plus two cells.
    points = np.vstack(points)
    close = [
        max(xs.min(), points[:, 1].min() - 2 * dx),
        min(xs.max(), points[:, 1].max() + 2 * dx),
        max(ys.min(), points[:, 0].min() - 2 * dy),
        min(ys.max(), points[:, 0].max() + 2 * dy),
    ]
    full = [xs[0] - dx / 2, xs[-1] + dx / 2, ys[0] - dy / 2, ys[-1] + dy / 2]
    sequence = np.lexsort((grid[:, 1], grid[:, 0]))
    info = dict(
        still_bounds_lon_lat=close,
        movie_bounds_lon_lat=full,
        frames=len(times),
        first_time_s=times[0],
        last_time_s=times[-1],
        roots={},
    )
    with (destination / "frame-peaks.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["source_time_s"]
            + [
                name + "_" + unit
                for name in tracks
                for unit in ("latitude_deg", "longitude_deg", "relative_power")
            ]
        )
        writer.writerows(np.column_stack([times, *tracks.values()]))
    for i, (tag, _, _) in enumerate(modes):
        selected = cubes[2 * i : 2 * i + 2]
        images = [
            10 * np.log10(np.maximum(v[sequence].reshape(len(ys), len(xs), len(times)), 0.01))
            for v in selected
        ]
        powers = [v.max(axis=0) for v in selected]
        peaks = [int(np.argmax(p)) for p in powers]
        desc = "square-root stack" if tag == "root2" else "linear-power stack"
        heading = f"{name}  ·  {first['array']}  ·  {desc}"
        if not recovery[tag]["recovered"]:
            heading += "  ·  failed injection"
        labels = ["(a) Observed P waves", "(b) Weighted point source"]
        figure = plt.figure(figsize=(7.1, 4.1), layout="constrained")
        gs = figure.add_gridspec(1, 3, width_ratios=[1, 1, 0.045])
        axes = [figure.add_subplot(gs[0, k]) for k in (0, 1)]
        draw_maps(
            figure,
            axes,
            figure.add_subplot(gs[0, 2]),
            xs,
            ys,
            images,
            peaks,
            close,
            (lon, lat),
            [f"{label} · {times[k]:g} s" for label, k in zip(labels, peaks)],
        )
        figure.suptitle(heading, fontsize=13)
        folder = destination / tag
        save_figure(figure, folder / "data-and-point-source.png")
        plt.close(figure)

        figure = plt.figure(figsize=(8.4, 6.1), layout="constrained")
        gs = figure.add_gridspec(2, 3, width_ratios=[1, 1, 0.045], height_ratios=[3.1, 1.0])
        axes = [figure.add_subplot(gs[0, k]) for k in (0, 1)]
        meshes = draw_maps(
            figure,
            axes,
            figure.add_subplot(gs[0, 2]),
            xs,
            ys,
            images,
            peaks,
            full,
            (lon, lat),
            labels,
        )
        timeline = figure.add_subplot(gs[1, :2])
        for power, label, color, style in zip(
            powers, ("Observed", "Point source"), ("#253e57", "#b25018"), ("-", "--")
        ):
            timeline.plot(times, power, lw=1.2, ls=style, color=color, label=label)
        timeline.set(
            xlim=(times[0], times[-1]),
            ylim=(-0.03, 1.07),
            yticks=[0, 0.5, 1],
            xlabel="Source time relative to origin (s)",
            ylabel="Relative peak\npower",
        )
        timeline.legend(loc="upper right", frameon=False, fontsize=8, ncol=2)
        cursor = timeline.axvline(times[0], color="#51575e", lw=0.8)
        clock = figure.suptitle(heading, fontsize=13)
        movie = folder / "data-and-point-source.mp4"
        temp = movie.with_name("." + movie.name)
        writer = FFMpegWriter(
            fps=6,
            codec="libx264",
            metadata={
                "title": heading,
                "comment": "Left: observed P waves. Right: station-weighted stationary synthetic. Each field is normalized by its full-movie maximum. The plus marks the epicenter.",
            },
            extra_args=[
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "2",
                "-movflags",
                "+faststart",
            ],
        )
        try:
            with writer.saving(figure, str(temp), dpi=135):
                # Resolve constrained layout once and keep the map projection and
                # all axes fixed even when the source clock gains a digit.
                figure.canvas.draw()
                figure.set_layout_engine("none")
                for j, t in enumerate(times):
                    for mesh, z in zip(meshes, images):
                        mesh.set_array(z[:, :, j])
                    cursor.set_xdata([t, t])
                    clock.set_text(f"{heading}  ·  {t:+g} s")
                    writer.grab_frame()
            probe = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-count_frames",
                    "-show_entries",
                    "stream=nb_read_frames",
                    "-of",
                    "csv=p=0",
                    str(temp),
                ],
                text=True,
            )
            if int(probe) != len(times):
                raise ValueError("Incorrect encoded frame count")
            temp.replace(movie)
        finally:
            temp.unlink(missing_ok=True)
            plt.close(figure)
        track = tracks[tag + "_observed"]
        post = np.where(times >= 0)[0]
        bursts = post[find_peaks(track[post, 2], height=0.15, prominence=0.03)[0]]
        info["roots"][tag] = dict(
            observed_peak_s=times[peaks[0]],
            weighted_point_source_peak_s=times[peaks[1]],
            point_source_recovery=recovery[tag],
            observed_local_maxima_time_lat_lon_relative_power=np.column_stack(
                (times[bursts], track[bursts])
            ).tolist(),
        )
    atomic(destination / "paired-images.json", (json.dumps(info, indent=2) + "\n").encode())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("root2", "linear", "weighted2", "weighted1", "reference", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    render_pair(a.root2, a.linear, a.weighted2, a.weighted1, a.reference, a.output)
