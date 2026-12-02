"""Draw the earthquake, receiver geometry, aligned observations and known-source controls.

All arrays of an earthquake share source map and time limits. The plotted
points are individual beam-power maxima. The tables retain weaker maxima
and frames whose station coverage is incomplete at part of the map.
"""

import argparse
import csv
import shutil
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.basemap import Basemap

from .reference_events import CASES

ARRAYS = {
    "EU": "European sector",
    "NA": "North American sector",
    "AU": "Australian sector",
    "GSN": "Global Seismographic Network",
    "JP": "Japanese sector",
    "AK": "Alaskan sector",
    "AF": "African sector",
}


def array_name(code):
    if code.startswith("AZ"):
        start = int(code[2:])
        return f"Azimuth {start}–{start + 45}°"
    return ARRAYS.get(code, code)


def coastlines(ax, lat, lon, xlim, ylim, resolution="i"):
    """Draw coastlines in km on the same ellipsoidal projection as the source grid."""
    halfx = max(abs(float(v)) for v in xlim) + 12
    halfy = max(abs(float(v)) for v in ylim) + 12
    # Basemap accepts width/height for local maps. The full azimuthal globe is
    # needed when drawing the 90-degree receiver circle.
    kwargs = (
        {"rsphere": 6371000.0}
        if max(halfx, halfy) > 8000
        else {"ellps": "WGS84", "width": 2 * halfx * 1000, "height": 2 * halfy * 1000}
    )
    m = Basemap(
        projection="aeqd",
        lat_0=lat,
        lon_0=lon,
        resolution=resolution,
        suppress_ticks=False,
        **kwargs,
    )
    cx, cy = m(lon, lat)
    segments = [(np.asarray(seg) - [cx, cy]) / 1000 for seg in m.coastsegs]
    ax.add_collection(LineCollection(segments, colors="#535b62", linewidths=0.53, zorder=3))
    if resolution == "i":
        # Inland ruptures need geographic landmarks even when the whole map
        # lies hundreds of kilometres from the coast. Basemap supplies the
        # WDBII river and national boundary geometry in projection metres.
        for draw, color, width in [
            (m.drawrivers, "#87aab7", 0.45),
            (m.drawcountries, "#88837c", 0.65),
        ]:
            original = draw(ax=ax)
            paths = [(np.asarray(seg) - [cx, cy]) / 1000 for seg in original.get_segments()]
            original.remove()
            ax.add_collection(LineCollection(paths, colors=color, linewidths=width, zorder=2))
        ax.text(
            0.025,
            0.975,
            f"Epicenter {abs(lat):.2f}°{'N' if lat >= 0 else 'S'}, {abs(lon):.2f}°{'E' if lon >= 0 else 'W'}",
            transform=ax.transAxes,
            va="top",
            fontsize=7,
            color="#344851",
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.3},
            zorder=6,
        )
    ax.set(xlim=xlim, ylim=ylim, aspect="equal")
    if resolution == "i":
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.yaxis.set_major_locator(MaxNLocator(6))
    return m, cx, cy


def waveforms(data, stations, indices, title, caption=None):
    """Show the same stations on the predicted and corrected P clocks from −5 to +30 s."""
    n = len(indices)
    fig, axes = plt.subplots(
        1, 2, figsize=(8.0, 2.0 + 0.235 * n), sharex=True, sharey=True, layout="constrained"
    )
    fig.suptitle(title, fontsize=12)
    t = data["time"]
    sel = (t >= -5) & (t <= 30)
    t = t[sel]
    for k, i in enumerate(indices):
        for ax, raw in zip(axes, (data["before"][i, sel], data["traces"][i, sel])):
            amp = np.nanmax(abs(raw))
            if amp > 0:
                ax.plot(t, k + 0.41 * raw / amp, color="#173642", lw=0.53)
    for ax, label in zip(axes, ("Predicted P arrival", "After onset alignment")):
        ax.axvline(0, color="#b44b29", lw=0.75, zorder=0)
        ax.set(xlim=(-5, 30), ylim=(-0.65, n - 0.35), xlabel="Time relative to P (s)", title=label)
        ax.set_xticks([-5, 0, 5, 10, 15, 20, 25, 30])
    axes[0].set_yticks(range(n), [stations[i]["nslc"] for i in indices], fontsize=7)
    if caption:
        fig.supxlabel(caption, fontsize=8)
    return fig


def render(case, run, aligned, destination):
    destination.mkdir(exist_ok=True, parents=True)
    name, _bounds = CASES[case]
    with np.load(aligned / "aligned.npz") as f:
        data = {k: f[k] for k in f.files}
    with np.load(run / "coordinates.npz") as f:
        coord = {k: f[k] for k in f.files}
    with (run / "stations.tsv").open() as f:
        stations = list(csv.DictReader(f, delimiter="\t"))
    with (run / "peaks.tsv").open() as f:
        peaks = list(csv.DictReader(f, delimiter="\t"))
    count = len(stations)
    array = str(data["array"])
    band = data["band"]
    title = f"{name}   ·   {array_name(array)}   ·   N stations = {count}\n{str(data['utc'])[:10]}   ·   {band[0]:g}–{band[1]:g} Hz"
    context = f"{name}, {str(data['utc'])[:10]}, {array_name(array)}, {count} vertical records, {band[0]:g}–{band[1]:g} Hz."
    lat, lon = float(data["event_lat"]), float(data["event_lon"])
    captions = []

    def save(fig, slug, title_, description):
        caption = context + " " + description
        captions.append((slug, title_, caption))
        fig.savefig(destination / (slug + ".png"), dpi=300, metadata={"Description": caption})
        plates.savefig(fig)
        # A printed caption occupies its own space below the same vector figure.
        plt.close(fig)

    def foot(fig, description):
        fig.supxlabel(
            "\n".join(textwrap.wrap(description, 115)), fontsize=8, ha="center", color="#303d42"
        )

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.titleweight": "semibold",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
        }
    )
    with PdfPages(
        destination / "figures.pdf", metadata={"Title": title, "Subject": context}
    ) as plates:
        fig, (a, b) = plt.subplots(1, 2, figsize=(8.5, 4.9), layout="constrained")
        fig.suptitle(title, fontsize=13)
        world, cx, cy = coastlines(a, lat, lon, (-10500, 10500), (-10500, 10500), "c")
        xx, yy = world(data["longitude"], data["latitude"])
        xx = (np.asarray(xx) - cx) / 1000
        yy = (np.asarray(yy) - cy) / 1000
        # Reuse the identical projection and crop for the receiver close-up.
        for distance in (30, 60, 90):
            radius = distance * np.pi * 6371 / 180
            a.add_patch(
                plt.Circle((0, 0), radius, fill=False, ls=":", lw=0.7, color=".55", zorder=1)
            )
            a.text(
                -0.707 * radius,
                0.707 * radius,
                f"{distance}°",
                fontsize=7,
                color=".32",
                backgroundcolor="white",
                zorder=4,
            )
        a.scatter(
            0, 0, marker="*", s=75, color="#ab4b28", edgecolor="black", linewidth=0.4, zorder=6
        )
        span = max(np.ptp(xx), np.ptp(yy), 250)
        xb = (xx.min() - 0.08 * span, xx.max() + 0.08 * span)
        yb = (yy.min() - 0.08 * span, yy.max() + 0.08 * span)
        # Coast segments are already on the true epicenter-centered axes.
        b.add_collection(
            LineCollection(a.collections[0].get_segments(), colors="#525d61", linewidths=0.55)
        )
        b.set(xlim=xb, ylim=yb, aspect="equal")
        for chan, marker, color in (("BHZ", "^", "#176381"), ("HHZ", "o", "#c45d24")):
            mask = np.array([r["nslc"].endswith(chan) for r in stations])
            for ax in (a, b):
                ax.scatter(
                    xx[mask],
                    yy[mask],
                    s=13 if count < 200 else 8,
                    color=color,
                    marker=marker,
                    edgecolor="white",
                    linewidth=0.27,
                    zorder=5,
                    label=f"{chan} ({mask.sum()})",
                )
        a.set_title("Epicenter and direct-P aperture")
        b.set_title("Contributing receivers")
        b.legend(loc="lower center", bbox_to_anchor=(0.5, -0.17), ncol=2, frameon=False, fontsize=8)
        for ax in (a, b):
            ax.set_xticks([])
            ax.set_yticks([])
        desc = "The star marks the epicenter. Circles mark epicentral distance. The right map enlarges the participating receivers in the same azimuthal equidistant projection. Every station used in the image is shown."
        foot(fig, desc)
        save(fig, "stations", "Receiver geometry", desc)

        order = np.argsort([float(r["distance_deg"]) for r in stations], kind="stable")
        indices = order[np.unique(np.round(np.linspace(0, count - 1, min(24, count))).astype(int))]
        desc = f"Showing {len(indices)} of {count} receivers, ordered by distance. Each wiggle is divided by its own largest absolute sample in this window. The vertical line marks predicted or empirically aligned P. All stations appear in the waveform atlas."
        fig = waveforms(data, stations, indices, title)
        foot(fig, desc)
        save(fig, "waveforms", "Observed P waveforms", desc)

        fig = plt.figure(figsize=(8.6, 6.9), layout="constrained")
        grid = fig.add_gridspec(2, 2, width_ratios=(1, 1.12), height_ratios=(1, 1))
        a = fig.add_subplot(grid[:, 0])
        b = fig.add_subplot(grid[0, 1])
        c = fig.add_subplot(grid[1, 1], sharex=b)
        fig.suptitle(title, fontsize=13)
        x, y, t = coord["east"], coord["north"], coord["time"]

        def col(key):
            return np.array([float(r[key]) if r[key] else np.nan for r in peaks])

        east, north, pow_ = col("east_km"), col("north_km"), col("relative_beam_power")
        eligible = (
            (t >= 0)
            & (pow_ >= 0.15)
            & (col("finite_trial_count") == len(x) * len(y))
            & (col("on_map_edge") == 0)
        )
        display = eligible & (np.round(2 * t).astype(int) % 4 == 0)
        coastlines(a, lat, lon, (x[0], x[-1]), (y[0], y[-1]))
        a.set(
            xlabel="East of epicenter (km)",
            ylabel="North of epicenter (km)",
            title="Locations of high beam power",
        )
        sc = a.scatter(
            east[display],
            north[display],
            c=t[display],
            s=12 + 38 * pow_[display],
            cmap="viridis",
            norm=Normalize(0, t[-1]),
            edgecolor="white",
            linewidth=0.35,
            zorder=4,
        )
        a.scatter(
            0, 0, marker="*", s=92, facecolor="white", edgecolor="black", linewidth=0.8, zorder=5
        )
        cb = fig.colorbar(sc, ax=a, orientation="horizontal", shrink=0.9, pad=0.075)
        cb.set_label("Source time (s)")
        b.plot(t, pow_, color="#24495b", lw=1)
        b.axhline(0.15, ls=":", lw=0.8, color=".4")
        b.set(
            ylabel="Relative beam power",
            ylim=(-0.03, 1.06),
            title="Maximum over all trial locations",
        )
        k = int(np.nanargmax(pow_))
        b.plot(t[k], pow_[k], marker="o", ms=4, color="#bd592a")
        b.text(0.98, 0.9, f"Peak at {t[k]:g} s", transform=b.transAxes, ha="right")
        c.scatter(t[eligible], east[eligible], s=7, color="#147491", label="East")
        c.scatter(
            t[eligible],
            north[eligible],
            s=9,
            marker="+",
            linewidths=0.7,
            color="#b44929",
            label="North",
        )
        c.axhline(0, color=".7", lw=0.6)
        c.set(
            xlim=(t[0], t[-1]),
            ylim=(min(x[0], y[0]), max(x[-1], y[-1])),
            xlabel="Source time after origin (s)",
            ylabel="Displacement (km)",
            title="Position of the strongest source",
        )
        c.legend(loc="best", frameon=False, ncol=2, fontsize=8)
        desc = f"The map shows the strongest trial source every 2 s when power reaches 15% of the array maximum, the full map is sampled and the peak is interior. Color is time, symbol area increases with power, and the star is the epicenter. Blue lines are rivers and gray lines are coastlines or national borders. The lower panel shows all qualifying half-seconds. Grid spacing is {x[1] - x[0]:g} km."
        foot(fig, desc)
        save(fig, "source-motion", "Source position and beam power", desc)

        with np.load(run / "response.npz") as control:
            ax_e, ax_n, tc, cube = [control[k] for k in ("east", "north", "time", "power")]
        with (run / "moving-source.tsv").open() as f:
            tests = list(csv.DictReader(f, delimiter="\t"))
        fig, axes = plt.subplots(
            1, 2, figsize=(8.2, 5.0), layout="constrained", sharex=True, sharey=True
        )
        fig.suptitle(title + "\nTwo known source positions", fontsize=12)
        for ax, r in zip(axes, tests):
            k = int(np.argmin(abs(tc - float(r["recovered_time_s"]))))
            field = cube[:, :, k] / np.nanmax(cube[:, :, k])
            ex = [ax_e[0] - 1, ax_e[-1] + 1, ax_n[0] - 1, ax_n[-1] + 1]
            im = ax.imshow(
                field,
                origin="lower",
                extent=ex,
                cmap="magma_r",
                vmin=0,
                vmax=1,
                interpolation="nearest",
            )
            ax.contour(ax_e, ax_n, field, levels=[0.5], colors=["#31b9c3"], linewidths=1.1)
            ax.scatter(
                float(r["true_east_km"]),
                float(r["true_north_km"]),
                s=70,
                marker="+",
                color="white",
                lw=1.5,
            )
            ax.scatter(
                float(r["recovered_east_km"]),
                float(r["recovered_north_km"]),
                s=84,
                marker="o",
                facecolor="none",
                edgecolor="white",
                lw=1,
            )
            ax.set(
                title=f"Pulse at {r['true_time_s']} s",
                xlabel="East of epicenter (km)",
                aspect="equal",
            )
        axes[0].set_ylabel("North of epicenter (km)")
        fig.colorbar(
            im,
            ax=axes,
            orientation="horizontal",
            shrink=0.65,
            pad=0.04,
            label="Beam power / maximum in this map",
        )
        desc = "Two noiseless, band-filtered pulses were placed 43.5 km apart and 28 s apart. Each map is centered on the earthquake epicenter. The plus marks the input, the open circle the recovered source, and the cyan line half power. A well-located isolated pulse can still produce a broad image."
        foot(fig, desc)
        save(fig, "resolution", "Moving-source recovery", desc)
    with PdfPages(
        destination / "all-waveforms.pdf", metadata={"Title": title + " · P waveforms"}
    ) as atlas:
        for start in range(0, len(order), 32):
            fig = waveforms(
                data,
                stations,
                order[start : start + 32],
                title,
                "Filtered vertical P waves. Each displayed trace is normalized in this window. Receivers ordered by epicentral distance.",
            )
            atlas.savefig(fig)
            plt.close(fig)
    for fn in (
        "peaks.tsv",
        "moving-source.tsv",
        "grid-convergence.tsv",
        "run.txt",
        "stations.tsv",
        "input.txt",
        "station-qc.tsv",
        "excluded-stations.tsv",
        "competing-peaks.tsv",
    ):
        if (run / fn).is_file():
            shutil.copyfile(run / fn, destination / fn)
    md = (
        "# "
        + title
        + "\n\n[Vector figures with captions](figures.pdf) · [All observed waveforms](all-waveforms.pdf) · [Peak locations and times](peaks.tsv) · [Moving-source test](moving-source.tsv)\n"
    )
    for slug, label, caption in captions:
        md += f"\n## {label}\n\n![{label}]({slug}.png)\n\n{caption}\n"
    files = [
        ("Stations and applied delays", "stations.tsv"),
        ("Raw waveform intervals", "input-waveforms.tsv"),
        ("Provider and input digests", "input-batches.tsv"),
        ("Grid sensitivity", "grid-convergence.tsv"),
        ("Competing source locations and their relative power", "competing-peaks.tsv"),
        ("Run time and sampling", "run.txt"),
        ("Station QC", "station-qc.tsv"),
        ("Excluded channels and reasons", "excluded-stations.tsv"),
        ("Full observed and injected-source power fields at every time", "power-grids/files.tsv"),
    ]
    md += (
        "\n### Numerical files\n\n"
        + " · ".join(
            f"[{label}]({link})" for label, link in files if (destination / link).is_file()
        )
        + "\n"
    )
    (destination / "README.md").write_text(md)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("run", type=Path)
    p.add_argument("aligned", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    render(a.case, a.run, a.aligned, a.destination)
