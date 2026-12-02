"""Display native observed and station-weighted point-source beams from both stack roots.

All four maps use the same source-scale viewport, geographic projection, time
axis and decibel scale. Each cube is scaled once by its own peak over the entire
movie. Later frames retain their real relative amplitudes. The solver produces
the grids; this module only verifies, orders and displays them.
"""

import argparse
import json
from pathlib import Path
import subprocess

import matplotlib

matplotlib.use("Agg")
from matplotlib.animation import FFMpegWriter
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.basemap import Basemap
import numpy as np

from .compare import load_table
from .fdsn import atomic
from .resolution import compare_response


def render_pair(root2, linear, weighted2, weighted1, reference_file, destination):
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
    cubes = []
    grid = None
    times = None
    for tag, observed, control in modes:
        m = json.loads((observed / "manifest.json").read_text())
        if (
            m["event"] != event
            or m["array"] != first["array"]
            or m["inputs"] != first["inputs"]
            or (observed / "figures" / "accepted-stations.csv").read_bytes() != accepted
        ):
            raise ValueError(
                "Stack modes must share their raw inputs, origin, receivers, weights and delays"
            )
        compare_response(observed, control, destination / tag)
        (table_path,) = (observed / "data").glob("*PeakAmps*.txt")
        observed_track = load_table(table_path)
        frame_times = observed_track[:, 0]
        if times is not None and not np.array_equal(times, frame_times):
            raise ValueError("Frame times differ across roots")
        times = frame_times
        points.append(observed_track[(times >= 0) & (observed_track[:, 3] >= 0.15), 1:3])
        for run in (observed, control):
            with np.load(run / "data" / "beam-power.npz", allow_pickle=False) as src:
                src_time = src["time_s"]
                j = np.searchsorted(src_time, times)
                geo = src["locations_deg"]
                if not np.array_equal(src_time[j], times):
                    raise ValueError("Frame centers differ")
                if grid is not None and not np.array_equal(geo, grid):
                    raise ValueError("Spatial grids differ")
                grid = geo
                z = src["data_power"][:, j]
                z /= z.max()
                if run == control:
                    peak_frame = np.argmax(z.max(axis=0))
                    points.append(grid[z[:, peak_frame] >= 0.1])
                cubes.append(z)
    # Show the full set of strong observed positions and both point-source
    # main lobes with two native grid cells of margin on all sides.
    xs, ys = np.unique(grid[:, 1]), np.unique(grid[:, 0])
    dx, dy = np.median(np.diff(xs)), np.median(np.diff(ys))
    points = np.vstack(points)
    west = max(xs.min(), points[:, 1].min() - 2 * dx)
    east = min(xs.max(), points[:, 1].max() + 2 * dx)
    south = max(ys.min(), points[:, 0].min() - 2 * dy)
    north = min(ys.max(), points[:, 0].max() + 2 * dy)
    sequence = np.lexsort((grid[:, 1], grid[:, 0]))
    info = dict(
        bounds_lon_lat=[west, east, south, north],
        frames=len(times),
        first_time_s=times[0],
        last_time_s=times[-1],
        roots={},
    )
    for i, (tag, observed, _) in enumerate(modes):
        selected = cubes[2 * i : 2 * i + 2]
        data = np.array(
            [
                10
                * np.log10(np.maximum(v[sequence, :].reshape(len(ys), len(xs), len(times)), 0.01))
                for v in selected
            ]
        )
        k0, k1 = [int(np.argmax(v.max(axis=0))) for v in selected]
        f, axes = plt.subplots(1, 2, figsize=(9.0, 5.0), sharex=True, sharey=True)
        f.subplots_adjust(left=0.105, right=0.83, bottom=0.15, top=0.82, wspace=0.12)
        meshes = []
        for ax, title, z, k in zip(
            axes, ("Observed P waves", "Weighted point source"), data, (k0, k1)
        ):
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
                xs, ys, z[:, :, k], shading="nearest", cmap="magma", vmin=-20, vmax=0
            )
            globe.drawcoastlines(linewidth=0.65, color="#73c9db", zorder=3)
            ax.scatter(lon, lat, marker="+", color="white", s=78, linewidths=1.4, zorder=4)
            ax.set(
                xlim=(west, east),
                ylim=(south, north),
                xlabel="Longitude (°)",
                title=f"{title} at {times[k]:g} s",
            )
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
            ax.ticklabel_format(useOffset=False)
            meshes.append(mesh)
        axes[0].set_ylabel("Latitude (°)")
        cax = f.add_axes((0.855, 0.22, 0.018, 0.51))
        f.colorbar(mesh, cax=cax, label="Power relative to panel maximum (dB)")
        desc = "square-root stack" if tag == "root2" else "linear stack"
        heading = f"{name}  ·  {first['array']}  ·  {desc}"
        clock = f.suptitle(heading)
        folder = destination / tag
        f.savefig(folder / "data-and-point-source.png", dpi=150)
        for ax, label in zip(axes, ("Observed P waves", "Weighted point source")):
            ax.set_title(label)
        movie = folder / "data-and-point-source.mp4"
        temp = movie.with_name("." + movie.name)
        writer = FFMpegWriter(
            fps=6,
            codec="libx264",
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
            with writer.saving(f, str(temp), dpi=100):
                for j, source_time in enumerate(times):
                    for mesh, z in zip(meshes, data):
                        mesh.set_array(z[:, :, j])
                    clock.set_text(f"{heading}  ·  source time {source_time:g} s")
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
            ).strip()
            if int(probe) != len(times):
                raise ValueError("Incorrect encoded frame count")
            temp.replace(movie)
        finally:
            temp.unlink(missing_ok=True)
            plt.close(f)
        info["roots"][tag] = dict(observed_peak_s=times[k0], weighted_point_source_peak_s=times[k1])
    atomic(destination / "paired-images.json", (json.dumps(info, indent=2) + "\n").encode())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("root2", "linear", "weighted2", "weighted1", "reference", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    render_pair(a.root2, a.linear, a.weighted2, a.weighted1, a.reference, a.output)
