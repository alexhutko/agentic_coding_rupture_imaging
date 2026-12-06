#!/usr/bin/env python3
"""Compare the path and speed of high-frequency radiation in a common source frame.

For each earthquake translate each array and estimator once, at a common early
pulse. Extents and slopes use contemporaneous lobe centroids on both images.
The retained centroid and contour tables also show ambiguous or truncated lobes.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.stats import theilslopes, spearmanr
from scipy.spatial.distance import pdist

from compare_imaging import write_table

# The projection for the first two events follows the independently mapped fault.
# North and east are display coordinates for the two multisegment ruptures.
EVENTS = {
    "Wenchuan": (45.0, "N45°E", True),
    "Gorkha": (105.0, "N105°E", True),
    "Tohoku": (0.0, "north", False),
    "Wharton": (90.0, "east", False),
    "Illapel": (320.0, "N40°W", True),
    "Maule": (20.0, "N20°E", False),
}
METHODS = ("third_root_BP", "MUSIC")
COLOR = {"third_root_BP": "#a43d21", "MUSIC": "#14578a"}


def read(folder, suffix):
    (path,) = folder.glob("*_" + suffix + ".tsv")
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def good(r, cut):
    return (
        r["relative_height"] >= cut
        and not r["touches_boundary"]
        and r["rival_fraction"] < 0.8
        and np.isfinite(r["east_km"])
    )


def positions(folder, trial, level):
    sel = [
        r
        for r in read(folder, "lobes")
        if r["trial"] == trial and np.isclose(float(r["contour_fraction"]), level)
    ]
    return {
        method: {
            float(r["source_time_s"]): {
                k: float(v) for k, v in r.items() if k not in ("trial", "method")
            }
            for r in sel
            if r["method"] == method
        }
        for method in METHODS
    }


def basis(az):
    a = np.radians(az)
    return np.array([[np.sin(a), np.cos(a)], [np.cos(a), -np.sin(a)]])


def coordinate(row):
    return np.array([row["east_km"], row["north_km"]])


def anchor(series, cut):
    """Earliest 30 s. Choose the pulse with the largest weakest relative signal.

    All four maps must have a bounded lobe and no comparable, disjoint second
    lobe. The earthquake has one reference time shared by both independent arrays.
    """
    common = set.intersection(*(set(s) for s in series))
    candidates = [
        t for t in sorted(common) if 0 <= t <= 30 and all(good(s[t], cut) for s in series)
    ]
    return (
        max(candidates, key=lambda t: min(s[t]["relative_height"] for s in series))
        if candidates
        else None
    )


def characterize(data, times, pin, proj, arf, allow_speed):
    points = [
        np.array(
            [coordinate(data[m][t]) - coordinate(data[m][pin]) for t in times]
        ).reshape(-1, 2)
        for m in METHODS
    ]
    coords = [a @ proj.T for a in points]
    # Fit the same branch on exactly the same seconds. Keep all positions for the maps.
    fit = (times > 10) & np.all(abs(coords[0] - coords[1]) <= arf[:2], axis=1)
    spans, speeds = [], []
    for xy in coords:
        spans.append(
            np.ptp(np.percentile(xy, [5, 95], axis=0), axis=0)
            if len(xy) >= 3
            else [np.nan] * 2
        )
    quality = "multiple directions; no single speed"
    if allow_speed:
        if fit.sum() < 5 or np.ptp(times[fit]) < 20:
            quality = "too few common branch times"
        elif arf[2] or any(
            np.ptp(np.percentile(xy[fit, 0], [5, 95])) < 1.5 * arf[0] for xy in coords
        ):
            quality = "migration within point-source width"
        elif any(
            len(np.unique(xy[fit, 0])) < 2
            or spearmanr(times[fit], xy[fit, 0]).statistic < 0.7
            for xy in coords
        ):
            quality = "no consistent forward migration"
        else:
            quality = "resolved forward migration"
    for v in coords:
        speeds.append(
            float(theilslopes(v[fit, 0], times[fit]).slope)
            if quality == "resolved forward migration"
            else np.nan
        )
    return points, coords, spans, speeds, fit, quality


def analyze(root, trial, level, cut, common_arrays=False):
    summary, samples = [], []
    plots = {}
    for event, (az, _, allow_speed) in EVENTS.items():
        proj = basis(az)
        folders = sorted(p for p in (root / event).iterdir() if p.is_dir())
        arrays = {f.name: positions(f, trial, level) for f in folders}
        pin = anchor([s for d in arrays.values() for s in d.values()], cut)
        all_times = set.intersection(
            *(
                {t for t, r in s.items() if good(r, cut)}
                for d in arrays.values()
                for s in d.values()
            )
        )
        for f in folders:
            arr = f.name
            data = arrays[arr]
            r = [row for row in read(f, "point_response") if row["trial"] == trial]
            hull = np.array([[float(v["east_km"]), float(v["north_km"])] for v in r])
            widths = np.ptp(hull @ proj.T, axis=0)
            arf = (*widths, int(r[0]["touches_boundary"]))
            times = np.array(
                [
                    t
                    for t in sorted(data[METHODS[0]])
                    if all(good(data[m][t], cut) for m in METHODS)
                ]
            )
            if common_arrays:
                times = np.array(sorted(all_times))
            if pin is None:
                for m in METHODS:
                    summary.append(
                        (
                            event,
                            arr,
                            trial,
                            level,
                            cut,
                            m,
                            len(times),
                            "NA",
                            *arf,
                            *["NA"] * 5,
                            0,
                            "no common early reference",
                        )
                    )
                continue
            xy, coordinates, spans, speeds, fit, why = characterize(
                data, times, pin, proj, arf, allow_speed
            )
            for k, m in enumerate(METHODS):
                v = xy[k]
                diameter = float(np.percentile(pdist(v), 90)) if len(v) >= 3 else np.nan
                summary.append(
                    (
                        event,
                        arr,
                        trial,
                        level,
                        cut,
                        m,
                        len(times),
                        pin,
                        *arf,
                        *spans[k],
                        diameter,
                        speeds[k],
                        np.ptp(times) if len(times) else 0,
                        int(fit.sum()),
                        why,
                    )
                )
                for j, t in enumerate(times):
                    samples.append(
                        (
                            event,
                            arr,
                            trial,
                            level,
                            cut,
                            m,
                            t,
                            pin,
                            *coordinate(data[m][pin]),
                            *v[j],
                            *coordinates[k][j],
                            int(fit[j]),
                        )
                    )
            plots[event, arr] = dict(
                times=times,
                xy=xy,
                projected=coordinates,
                pin=pin,
                data=data,
                arf=arf,
                speeds=speeds,
                why=why,
                folder=f,
            )
    return summary, samples, plots


def draw(root, plots):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator

    from cs_records import CASES
    regional = {
        "EU": "Europe",
        "AK": "Alaska",
        "NA": "North America",
        "AU": "Australia",
        "ANT": "Antarctica",
    }
    mags = {"Wenchuan": "7.9", "Gorkha": "7.8", "Tohoku": "9.1", "Wharton": "8.6", "Illapel": "8.3", "Maule":"8.8"}
    titles = {
        "Wenchuan": "Wenchuan",
        "Gorkha": "Gorkha",
        "Tohoku": "Tohoku",
        "Wharton": "Wharton Basin",
        "Illapel": "Illapel",
        "Maule": "Maule",
    }

    def finish(fig, name):
        fig.savefig(name.with_suffix(".png"), dpi=205, facecolor="white")
        fig.savefig(name.with_suffix(".pdf"), facecolor="white")
        plt.close(fig)

    def track(ax, p, k, mode):
        t = p["times"]
        z = p["xy"][k]
        vals = p["projected"][k][:, 0]
        x, y = (z[:, 0], z[:, 1]) if mode == "map" else (t, vals)
        # A line connects only consecutive reported windows. Longer gaps carry no path information.
        for run in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 1.01) + 1):
            ax.plot(x[run], y[run], color=COLOR[METHODS[k]], lw=1.1, alpha=0.85)
        ax.scatter(
            x,
            y,
            s=12 if k == 0 else 14,
            facecolors=COLOR[METHODS[k]] if k == 0 else "white",
            edgecolors=COLOR[METHODS[k]],
            linewidths=0.85,
            zorder=3,
        )

    handles = [
        Line2D(
            [],
            [],
            color=COLOR[m],
            lw=1.3,
            marker="o",
            ms=4,
            markerfacecolor=COLOR[m] if k == 0 else "white",
            label=("Third-root BP", "MUSIC")[k],
        )
        for k, m in enumerate(METHODS)
    ]
    fig, axes = plt.subplots(len(EVENTS), 2, figsize=(9, 2.2 + 2 * len(EVENTS)))
    fig.subplots_adjust(
        left=0.102, right=0.976, top=0.916, bottom=0.10, hspace=0.67, wspace=0.20
    )
    figure_heading(fig, "Migration of coherent P-wave radiation", y=0.98, fontsize=16)
    fig.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.954),
        frameon=False,
        ncol=2,
    )
    for row, (event, (_, direction, _)) in enumerate(EVENTS.items()):
        participants = [(a, p) for (e, a), p in plots.items() if e == event]
        if len(participants) != 2:
            day = CASES[event][0][:10].replace("_", "-")
            for ax, folder in zip(axes[row], sorted((root / event).glob("*/*_stations.tsv"))):
                array = folder.parent.name
                count = sum(sta["trial"] == "common" for sta in read(folder.parent, "stations"))
                ax.set_title(f"{day} {event} · {regional[array.split('_')[0]]} (N={count})", fontsize=9)
                ax.text(.5,.5,"No early isolated pulse common to both arrays",ha="center",va="center",transform=ax.transAxes,fontsize=8)
                ax.set_axis_off()
            continue
        parts = sorted(participants, key=lambda z: (not z[0].startswith("EU"), z[0]))
        allproj = np.concatenate(
            [vec[:, 0] for _, p in parts for vec in p["projected"]]
        )
        ylim = (min(-15, allproj.min() - 12), max(15, allproj.max() + 12))
        limit = max(max(s[METHODS[0]]) for _, p in parts for s in [p["data"]])
        plate, pax = plt.subplots(2, 2, figsize=(8.3, 7.1))
        plate.subplots_adjust(
            left=0.103, right=0.975, top=0.853, bottom=0.175, hspace=0.47, wspace=0.26
        )
        plate.suptitle(
            f"{CASES[event][0][:10].replace('_','-')}  M{mags[event]} {titles[event]}  ·  Path of high-frequency radiation",
            y=0.985,
            fontsize=14,
        )
        plate.legend(
            handles=handles,
            loc="upper center",
            bbox_to_anchor=(0.5, 0.948),
            frameon=False,
            ncol=2,
        )
        map_ext = np.vstack([z for _, p in parts for z in p["xy"]])
        xmin, ymin = map_ext.min(axis=0)
        xmax, ymax = map_ext.max(axis=0)
        xx = (xmin - 35, xmax + 35)
        yy = (ymin - 35, ymax + 35)
        # Include the middle-time half-height outlines at their actual width.
        show = []
        for a, p in parts:
            tt = p["times"]
            mid = tt[np.argmin(abs(tt - (tt[0] + tt[-1]) / 2))]
            lines = read(p["folder"], "outlines")
            shapes = []
            for m in METHODS:
                vs = [
                    (float(r["east_km"]), float(r["north_km"]))
                    for r in lines
                    if r["method"] == m and float(r["source_time_s"]) == mid
                ]
                v = np.array(vs) - coordinate(p["data"][m][p["pin"]])
                shapes.append(v)
                xx = (min(xx[0], v[:, 0].min() - 10), max(xx[1], v[:, 0].max() + 10))
                yy = (min(yy[0], v[:, 1].min() - 10), max(yy[1], v[:, 1].max() + 10))
            show.append((mid, shapes))
        for col, ((arr, p), (mid, shapes)) in enumerate(zip(parts, show, strict=True)):
            station_rows = read(p["folder"], "stations")
            n = sum(r["trial"] == "common" for r in station_rows)
            region = f"{regional[arr.split('_')[0]]} (N={n})"
            ax = axes[row, col]
            mx, tx = pax[0, col], pax[1, col]
            for k in range(2):
                track(ax, p, k, "time")
                track(tx, p, k, "time")
                track(mx, p, k, "map")
                outline = shapes[k]
                mx.fill(*outline.T, color=COLOR[METHODS[k]], alpha=0.09)
                mx.plot(*outline.T, color=COLOR[METHODS[k]], lw=0.8, alpha=0.85)
            for axis in (ax, tx):
                axis.axhline(0, color=".67", lw=0.6, zorder=0)
                axis.set(xlim=(-10, limit + 2), ylim=ylim)
                axis.yaxis.set_major_locator(MaxNLocator(5))
                axis.set_xlabel("Time after origin (s)", fontsize=8)
            for axis in (ax, mx, tx):
                axis.grid(color="#d9dfe0", lw=0.45, zorder=0)
                axis.tick_params(labelsize=8)
            ax.set_title(
                f"{CASES[event][0][:10].replace('_','-')}  M{mags[event]} {titles[event]}   ·   {region}", fontsize=10, pad=4
            )
            if col == 0:
                ax.set_ylabel(f"Distance {direction} (km)", fontsize=8)
            else:
                ax.tick_params(labelleft=False)
            mx.set(xlim=xx, ylim=yy, aspect="equal", xlabel="East (km)")
            mx.set_title(f"{region}  ·  outlines at {mid:g} s", fontsize=10)
            mx.plot(0, 0, marker="+", color="black", ms=7, mew=1.2, zorder=4)
            mx.xaxis.set_major_locator(MaxNLocator(5))
            mx.yaxis.set_major_locator(MaxNLocator(5))
            if col == 0:
                mx.set_ylabel("North (km)")
                tx.set_ylabel(f"Distance {direction} (km)", fontsize=8)
            tx.set_title(f"{region}  ·  origin at {p['pin']:g} s centroid", fontsize=9)
        plate.text(
            0.095,
            0.036,
            "Centroids of the interior 50% lobes. Each image is translated to its own centroid at the same early pulse (+).\n"
            "Shading outlines the half-height radiation patch at the indicated time. Gaps separate unsupported windows.\n"
            "The lower panels project the tracks onto the indicated direction. Distances are kilometres on the source grid.",
            ha="left",
            fontsize=8,
            linespacing=1.45,
        )
        finish(plate, root / event / (event + "_relative_radiation_paths"))
    fig.text(
        0.10,
        0.026,
        "Distances follow the 50% lobe centroids at times resolved by both methods on each array.\n"
        "Zero is each series’ position at a common early pulse. Lines join consecutive one-second images only.\n"
        "Projected directions appear beside each row. Each earthquake uses the same distance scale on both arrays.",
        fontsize=8.4,
        linespacing=1.45,
    )
    finish(fig, root / "Six_earthquakes_rupture_migration")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    out = args.directory
    summary = []
    coords = []
    for trial, level, cut in [
        ("common", 0.5, 0.05),
        ("common", 0.4, 0.05),
        ("common", 0.6, 0.05),
        ("common", 0.5, 0.1),
        ("common", 0.5, 0.2),
    ] + [
        (t, 0.5, 0.05)
        for t in ("std_equal", "std_density", "peak_equal", "high_CCC")
    ]:
        stats, samples, plots = analyze(out, trial, level, cut)
        summary.extend(stats)
        coords.extend(samples)
        if (trial, level, cut) == ("common", 0.5, 0.05):
            draw(out, plots)
    header = (
        "event",
        "array",
        "trial",
        "contour_fraction",
        "detection_fraction",
        "method",
        "common_times",
        "anchor_s",
        "arf_along_km",
        "arf_cross_km",
        "arf_edge",
        "along_5_95_km",
        "cross_5_95_km",
        "pair_distance_p90_km",
        "migration_km_s",
        "time_span_s",
        "branch_times",
        "interpretation",
    )
    write_table(out / "rupture_tracks.tsv", header, summary)
    both, _, _ = analyze(out, "common", 0.50, 0.05, common_arrays=True)
    write_table(out / "common_array_tracks.tsv", header, both)
    write_table(
        out / "relative_coordinates.tsv",
        (
            "event",
            "array",
            "trial",
            "contour_fraction",
            "detection_fraction",
            "method",
            "source_time_s",
            "anchor_s",
            "anchor_east_km",
            "anchor_north_km",
            "relative_east_km",
            "relative_north_km",
            "along_km",
            "cross_km",
            "within_common_branch",
        ),
        coords,
    )


if __name__ == "__main__":
    main()
