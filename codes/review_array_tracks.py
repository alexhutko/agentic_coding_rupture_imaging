"""Measure radial migration and compare array support for the observed rupture tracks."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path
from collections import Counter
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from scipy.spatial import ConvexHull

from bp_params import event_place
from bp_plots import array_name
from bp_stack import dist_az, KM_PER_DEG
from rupture_velocity import draw
from plot_paired_imaging import footer, save

METHODS = (
    ("third_root_BP", "Third-root BP"),
    ("MUSIC", "MUSIC"),
    ("CS", "Compressive sensing"),
)

def measured_methods(codes):
    """Name the BP root actually recorded in the peak table of this edition."""
    orders = (("second_root_BP", "Second-root BP"), *METHODS)
    return [(method, label) for method, label in orders if method in codes]


def table(folder, suffix):
    with next(Path(folder).glob("*_" + suffix + ".tsv")).open() as stream:
        return [
            row
            for row in csv.DictReader(stream, delimiter="\t")
            if row["trial"] == "common"
        ]


def load_tracks(event, arrays):
    tracks = []
    for name, folder in arrays:
        roster = table(folder, "stations")
        peak = table(folder, "peaks")
        arf = table(folder, "point_response")
        coords = np.array([[float(r["east_km"]), float(r["north_km"])] for r in arf])
        area = (
            ConvexHull(coords).volume
            if len(coords) > 2
            and np.linalg.matrix_rank(coords - coords.mean(axis=0)) == 2
            else np.inf
        )
        clipped = any(r["touches_boundary"] == "1" for r in arf)
        result = {}
        for code, label in measured_methods({r["method"] for r in peak}):
            rr = [r for r in peak if r["method"] == code]
            if not rr:
                continue
            t, h, lat, lon = np.array(
                [
                    [float(r[c]) for r in rr]
                    for c in (
                        "source_time_s",
                        "relative_height",
                        "latitude",
                        "longitude",
                    )
                ]
            )
            radius, az = dist_az(event["lat"], event["lon"], lat, lon)
            km = radius * KM_PER_DEG
            az = np.deg2rad(az)
            signal = (t >= 0) & (h >= 0.05)
            clean = signal & np.array(
                [r["isolated"] == "1" and r["edge"] == "0" for r in rr]
            )
            background = float(np.median(h[t < 0])) if (t < 0).any() else np.nan
            result[code] = dict(
                t=t,
                km=km,
                x=km * np.sin(az),
                y=km * np.cos(az),
                keep=clean,
                h=h,
                signal=signal,
                background=background,
            )
        tracks.append(
            dict(
                name=name,
                ids={r["station"].rsplit(".", 2)[0] for r in roster},
                area=area,
                clipped=clipped,
                methods=result,
            )
        )
    return tracks


def event_velocity(out, event, arrays):
    """Plot distance from the hypocenter at each isolated maximum, grouped by array."""
    tracks = load_tracks(event, arrays)
    names = measured_methods({code for a in tracks for code in a["methods"]})
    fig, axes = plt.subplots(
        len(tracks),
        len(names),
        figsize=(3.25 * len(names), 2.18 * len(tracks) + 1.1),
        squeeze=False,
    )
    fig.subplots_adjust(
        left=0.115,
        right=0.98,
        top=1 - 0.71 / fig.get_figheight(),
        bottom=1.15 / fig.get_figheight(),
        hspace=0.62,
        wspace=0.27,
    )
    observed = [
        data
        for track in tracks
        for data in track["methods"].values()
        if data["keep"].any()
    ]
    xmax = max([10] + [data["t"][data["keep"]].max() * 1.04 for data in observed])
    ymax = max([10] + [data["km"][data["keep"]].max() * 1.15 for data in observed])
    for i, (_, label) in enumerate(names):
        bounding = axes[0, i].get_position()
        fig.text(
            (bounding.x0 + bounding.x1) / 2,
            1 - 0.46 / fig.get_figheight(),
            label,
            ha="center",
            va="center",
            fontsize=10,
        )
    for row, track in enumerate(tracks):
        for i, (code, label) in enumerate(names):
            ax = axes[row, i]
            data = track["methods"].get(code)
            if data is None:
                ax.axis("off")
                continue
            use = data["keep"]
            draw(
                ax,
                data["t"][use],
                data["km"][use],
                Normalize(0, xmax),
                xmax,
                ymax,
                label=i == 0,
            )
            if i == 0:
                ax.text(
                    0.01,
                    1.03,
                    array_name(track["name"]) + f"  N={len(track['ids'])}",
                    transform=ax.transAxes,
                    fontsize=7.5,
                )
    name = event_place(event["time"], event.get("place", event["id"]))
    figure_heading(fig,
        f"{str(event['time'])[:10]}   M{event['mag']:.1f} {name}   ·   Rupture migration",
        y=1 - 0.12 / fig.get_figheight(),
        size=13,
    )
    footer(
        fig,
        "Dots show isolated peaks above 5% of the maximum. Dashed lines fit distance from the epicenter after 10 s. A turning or bilateral rupture can propagate faster than this fitted speed.",
    )
    save(fig, Path(out), event["id"] + "_rupture_velocity")
    return tracks


def weighted_median_position(points, weights):
    """Geometric median in kilometres, with the same weights on east and north."""
    if len(points) == 2 and np.isclose(weights[0], weights[1]):
        return np.mean(points, axis=0)
    x = np.average(points, axis=0, weights=weights)
    for _ in range(200):
        distance = np.maximum(np.linalg.norm(points - x, axis=1), 1.0e-5)
        revised = np.average(points, axis=0, weights=weights / distance)
        if np.linalg.norm(revised - x) < 0.005:
            break
        x = revised
    return x


def combined(tracks, code):
    """Compare equal array votes and weights based on independence, resolution and signal."""
    overlap = Counter(s for a in tracks for s in a["ids"])
    inputs = [a for a in tracks if code in a["methods"]]
    weight = []
    for a in inputs:
        p = a["methods"][code]
        independence = np.mean([1 / overlap[s] for s in a["ids"]])
        clean = p["keep"].sum() / max(1, p["signal"].sum())
        # The point-source radius is a length. Do not give two dense overlapping
        # array selections the influence of two independent observations.
        strength = (
            clean
            * max(0, 1 - p["background"])
            * independence
            / max(np.sqrt(a["area"] / np.pi), 2.0)
        )
        weight.append(0.0 if a["clipped"] else strength)
    all_times = sorted(
        {t for a in inputs for t in a["methods"][code]["t"][a["methods"][code]["keep"]]}
    )
    by_time = []
    for t in all_times:
        pts = []
        ww = []
        for i, a in enumerate(inputs):
            p = a["methods"][code]
            found = np.flatnonzero(p["keep"] & np.isclose(p["t"], t))
            if len(found) and weight[i] > 0:
                k = found[0]
                pts.append((p["x"][k], p["y"][k]))
                ww.append(weight[i])
        if len(pts) < 2:
            continue
        pts = np.asarray(pts)
        ww = np.asarray(ww)
        loc = weighted_median_position(pts, ww)
        equal = weighted_median_position(pts, np.ones_like(ww))
        spread = np.median(np.linalg.norm(pts - loc, axis=1))
        # With two station groups there is no independent leave-one-out consensus.
        shifts = (
            [
                np.linalg.norm(
                    weighted_median_position(
                        np.delete(pts, j, axis=0), np.delete(ww, j)
                    )
                    - loc
                )
                for j in range(len(ww))
            ]
            if len(ww) >= 3
            else []
        )
        by_time.append((t, *equal, *loc, len(ww), spread, max(shifts, default=np.nan)))
    return np.array(by_time).reshape(-1, 8), np.asarray(weight) / max(
        sum(weight), 1e-20
    )
