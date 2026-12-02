"""Compare an observed EarthScope peak table with the historical product.

Use the same event origin, array, and filter. Normalize each power time series
by its own post-origin peak. Match frame centers in source seconds; never
interpolate a peak location. The archive and the new station rosters can differ.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.basemap import Basemap
import numpy as np
from obspy.geodetics import gps2dist_azimuth
from scipy.signal import find_peaks

from .fdsn import atomic
from .figures import save_figure


def load_table(path):
    with path.open() as f:
        header = f.readline().split()
        if header[:5] != ["Time", "Lat", "Lon", "DataPeak", "DataMedian"]:
            raise ValueError(f"Unexpected EarthScope columns in {path}")
        table = np.loadtxt(f, ndmin=2)
    if len(table) < 3 or np.any(np.diff(table[:, 0]) <= 0) or not np.all(np.isfinite(table[:, :4])):
        raise ValueError("Invalid frame times, locations or powers")
    if np.any(table[:, 3] < 0) or not np.any((table[:, 0] >= 0) & (table[:, 3] > 0)):
        raise ValueError("The table has no usable post-origin beam-power peak")
    table[:, 3] /= table[table[:, 0] >= 0, 3].max()
    return table


def dist(a, b):
    return gps2dist_azimuth(a[1], a[2], b[1], b[2])[0] / 1000


def strongest(table):
    nonnegative = table[table[:, 0] >= 0]
    return nonnegative[np.argmax(nonnegative[:, 3])]


def match(reference, local):
    """Return exact, independent frame matches. Both files must use the archive origin."""
    _, ir, il = np.intersect1d(
        reference[:, 0], local[:, 0], assume_unique=True, return_indices=True
    )
    ir, il = ir[reference[ir, 0] >= 0], il[reference[ir, 0] >= 0]
    if not len(ir):
        raise ValueError("No matching post-origin frames")
    return ir, il


def draw(reference, local, event, array, output):
    fig = plt.figure(figsize=(7.1, 5.6), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1.6, 1])
    selections = [t[(t[:, 0] >= 0) & (t[:, 3] >= 0.15)] for t in (reference, local)]
    points = np.vstack([rows[:, :4] for rows in selections])
    center = float(event["Longitude"])

    def unwrap(lon):
        return center + (np.asarray(lon) - center + 180) % 360 - 180

    lat0, lat1 = (
        min(points[:, 1].min(), float(event["Latitude"])),
        max(points[:, 1].max(), float(event["Latitude"])),
    )
    lon0, lon1 = (
        min(unwrap(points[:, 2]).min(), center),
        max(unwrap(points[:, 2]).max(), center),
    )
    pad = max(0.20, 0.15 * max(lat1 - lat0, lon1 - lon0))
    bounds = dict(
        llcrnrlat=max(-89.0, lat0 - pad),
        urcrnrlat=min(89.0, lat1 + pad),
        llcrnrlon=lon0 - pad,
        urcrnrlon=lon1 + pad,
    )
    norm = Normalize(0, max(1, points[:, 0].max()))
    axes = []
    for i, (selected, name) in enumerate(
        zip(selections, ["(a) 2018 archive", "(b) Frozen-input rerun"])
    ):
        ax = fig.add_subplot(grid[0, i])
        axes.append(ax)
        m = Basemap(projection="cyl", resolution="i", ax=ax, **bounds)
        m.drawcoastlines(linewidth=0.75, color=".35")
        data = ax.scatter(
            unwrap(selected[:, 2]),
            selected[:, 1],
            s=18 + 43 * selected[:, 3],
            c=selected[:, 0],
            norm=norm,
            cmap="viridis",
            edgecolors=".15",
            linewidths=0.3,
        )
        ax.scatter(
            center,
            float(event["Latitude"]),
            marker="*",
            s=95,
            facecolor="white",
            edgecolor="black",
            zorder=4,
        )
        ax.set(
            xlim=(lon0 - pad, lon1 + pad),
            ylim=(bounds["llcrnrlat"], bounds["urcrnrlat"]),
            title=name,
            xlabel="Longitude (°E)",
            ylabel="Latitude (°N)" if i == 0 else "",
        )
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.ticklabel_format(useOffset=False)
    fig.colorbar(data, ax=axes, label="Source time (s)", shrink=0.85)
    ax = fig.add_subplot(grid[1, :])
    common_end = min(reference[-1, 0], local[-1, 0])
    for table, style, color, title in (
        (reference, "-", "#32363b", "Archive"),
        (local, "--", "#ad4723", "Fresh run"),
    ):
        win = (table[:, 0] >= 0) & (table[:, 0] <= common_end)
        ax.plot(table[win, 0], table[win, 3], style, color=color, lw=1.4, label=title)
    ax.axhline(0.15, color=".65", linewidth=0.7, linestyle=":", label="Map inclusion threshold")
    ax.set(
        xlim=(0, common_end),
        ylim=(0, 1.06),
        xlabel="Seconds since the archived origin",
        ylabel="Relative peak beam power",
    )
    ax.set_title("(c) Peak power across the search grid", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=8)
    fig.suptitle(
        f"{'Palu, Indonesia' if event['ForeignId'] == '10953070' else event['Region']}  ·  {event['Time'][:10]}  ·  {array}",
        fontsize=15,
    )
    save_figure(fig, output)
    plt.close(fig)


def palu_migration(reference, local, event, output):
    """Resolve WGS84 peak displacements along and across the published 174° strike.

    Keep above-threshold frames as individual observations. Connecting them
    would imply continuity across weak or missing signal. Guide slopes describe
    hypothetical steady motion beginning at the archived hypocenter and origin.
    """
    f, axes = plt.subplots(1, 2, figsize=(7.1, 3.3), sharex=True, layout="constrained")
    strong = [t[(t[:, 0] >= 0) & (t[:, 3] >= 0.15)] for t in (reference, local)]
    for selected, label, col, mark in zip(
        strong, ("Archive", "Fresh run"), ("#444b50", "#ae4927"), ("o", "x")
    ):
        along = []
        across = []
        for _, lat, lon, *_ in selected:
            meters, az, _ = gps2dist_azimuth(
                float(event["Latitude"]), float(event["Longitude"]), lat, lon
            )
            angle = np.deg2rad(az - 174.0)
            along.append(meters / 1000 * np.cos(angle))
            across.append(meters / 1000 * np.sin(angle))
        for ax, distance in zip(axes, (along, across)):
            ax.scatter(
                selected[:, 0],
                distance,
                s=26,
                marker=mark,
                color=col,
                label=label,
                linewidths=0.9,
                alpha=0.83,
                zorder=3,
            )
    end = max(t[:, 0].max() for t in strong) + 2
    for ax, title in zip(axes, ("(a) Along strike (174°)", "(b) Across strike (264°)")):
        ax.set(
            xlim=(0, end),
            title=title,
            xlabel="Source time (s)",
            ylabel="Displacement (km)",
        )
        ax.axhline(0, lw=0.65, color=".55")
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - 2, hi + 2)
    for speed, ls in ((2, ":"), (3, "--"), (4, "-.")):
        axes[0].plot(
            [0, end],
            [0, speed * end],
            ls=ls,
            lw=0.8,
            color=".48",
            label=f"{speed} km/s",
        )
    axes[0].legend(
        fontsize=8,
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        frameon=False,
    )
    f.suptitle("Palu, Indonesia  ·  AU  ·  migration of peak beam power")
    save_figure(f, output)
    plt.close(f)


def compare(run, metadata, reference_path, dest):
    dest.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((run / "manifest.json").read_text())
    if manifest.get("input_type", "observed") != "observed":
        raise ValueError("An observational comparison requires real waveform input")
    if manifest.get("status") != "completed":
        raise ValueError("Only a completed, verified run can be compared as a reference")
    archive = json.loads(metadata.read_text())["BackProjection"]
    event = archive["Event"]
    if any(
        str(manifest["event"][k]) != str(event[k])
        for k in ("Time", "Latitude", "Longitude", "Depth", "Magnitude")
    ):
        raise ValueError("Rerun using the archived origin, depth and magnitude")
    array = manifest["array"]
    expected = [
        row["Filename"]
        for row in archive["Attachment"]
        if row["Filename"].endswith("." + array + ".PeakAmps.txt")
    ]
    if reference_path.name not in expected:
        raise ValueError("Reference file is not the archive attachment for this array")
    if f".N.{manifest['root']}." not in reference_path.name:
        raise ValueError("Stack root differs from the archive")
    (local_file,) = (run / "data").glob("*PeakAmps*.txt")
    # Explicit band check uses numeric endpoints because both filenames include decimal points.
    import re

    regional = re.search(r"\.N\.\d+\.(\d+\.\d+)to(\d+\.\d+)Hz", reference_path.name)
    local_band = re.search(r"_(\d+\.\d+)_to_(\d+\.\d+)Hz", local_file.name)
    if not (regional and local_band) or tuple(map(float, regional.groups())) != tuple(
        map(float, local_band.groups())
    ):
        raise ValueError("Archive and local frequency bands differ")
    reference, local = load_table(reference_path), load_table(local_file)
    ir, il = match(reference, local)
    ref, now = reference[ir], local[il]
    distance = np.array([dist(a, b) for a, b in zip(ref, now)])
    a, b = strongest(reference), strongest(local)
    (stations,) = (run / "data").glob("*stations.txt")
    roster = [r.split() for r in stations.read_text().splitlines() if len(r.split()) == 6]
    thresholds = []
    for fraction in (0.15, 0.25, 0.50):
        selected = (ref[:, 3] >= fraction) & (now[:, 3] >= fraction)
        d = distance[selected]
        thresholds.append(
            dict(
                fraction=fraction,
                archive_bright=int(np.sum(ref[:, 3] >= fraction)),
                fresh_bright=int(np.sum(now[:, 3] >= fraction)),
                joint_bright=len(d),
                median_km=round(float(np.median(d)), 2) if len(d) else None,
                p90_km=round(float(np.percentile(d, 90)), 2) if len(d) else None,
            )
        )

    def bursts(tab):
        z = tab[tab[:, 0] >= 0]
        idx = find_peaks(z[:, 3], height=0.15, prominence=0.03)[0]
        return [
            [float(t), round(float(la), 4), round(float(lo), 4), round(float(power), 4)]
            for t, la, lo, power in z[idx, :4]
        ]

    outcome = dict(
        array=array,
        event=event["Time"],
        elapsed_s=manifest["seconds"],
        grid_factor=manifest["grid_factor"],
        station_count=len({tuple(row[:2]) for row in roster}),
        channels={k: sum(r[3] == k for r in roster) for k in ("BHZ", "HHZ")},
        common_post_origin_frames=len(ref),
        common_end_s=ref[-1, 0],
        fresh_peak_s=b[0],
        archive_peak_s=a[0],
        fresh_peak_lat_lon=b[1:3].tolist(),
        archive_peak_lat_lon=a[1:3].tolist(),
        peak_time_difference_s=b[0] - a[0],
        peak_separation_km=round(dist(a, b), 2),
        envelope_correlation=round(float(np.corrcoef(ref[:, 3], now[:, 3])[0, 1]), 4),
        strong_frames=thresholds,
        archive_bursts=bursts(reference),
        fresh_bursts=bursts(local),
        archive_file_sha256=hashlib.sha256(reference_path.read_bytes()).hexdigest(),
        fresh_file_sha256=hashlib.sha256(local_file.read_bytes()).hexdigest(),
    )
    # These two windows were chosen from the archived Palu AU product before
    # inspecting full-resolution rerun output. Report even a weak later burst.
    if event.get("ForeignId") == "10953070" and array == "AU":
        windows = []
        for start, end in ((0, 18), (20, 40)):
            left = strongest(reference[(reference[:, 0] >= start) & (reference[:, 0] <= end)])
            right = strongest(local[(local[:, 0] >= start) & (local[:, 0] <= end)])
            windows.append(
                dict(
                    window_s=[start, end],
                    archive=left[:4].tolist(),
                    fresh=right[:4].tolist(),
                    separation_km=round(dist(left, right), 2),
                )
            )
        outcome["palu_burst_windows"] = windows
        palu_migration(reference, local, event, dest / "migration.png")
    atomic(dest / "comparison.json", (json.dumps(outcome, indent=2) + "\n").encode())
    with (dest / "matched-frames.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "source_time_s",
                "archive_lat",
                "archive_lon",
                "fresh_lat",
                "fresh_lon",
                "archive_relative_power",
                "fresh_relative_power",
                "separation_km",
            ]
        )
        for a, b, km in zip(ref, now, distance):
            w.writerow(
                [
                    a[0],
                    a[1],
                    a[2],
                    b[1],
                    b[2],
                    round(a[3], 6),
                    round(b[3], 6),
                    round(km, 2),
                ]
            )
    draw(reference, local, event, array, dest / "earthscope-comparison.png")
    return outcome


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "metadata", "reference", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = compare(a.run, a.metadata, a.reference, a.output)
    print(json.dumps(result, indent=2))
