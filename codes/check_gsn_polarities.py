"""Compare measured first-P signs against the published GCMT radiation pattern.

MCCC measures polarity relative to a reference trace. Use one overall sign for
each array and trial. Compare signs away from the theoretical nodal planes at
the hypocentral iasp91 P takeoff angles. The centroid mechanism is independent
of the alignment and can differ from the mechanism at rupture initiation.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from obspy.taup import TauPyModel
from bp_stack import dist_az
from plot_paired_imaging import footer, save


def radiation(tensor, az, takeoff):
    """P radiation nᵀMn for downward takeoff in the GCMT up, south, east basis."""
    az, inc = np.broadcast_arrays(np.deg2rad(az), np.deg2rad(takeoff))
    direction = np.stack(
        (-np.cos(inc), -np.sin(inc) * np.cos(az), np.sin(inc) * np.sin(az)), axis=-1
    )
    return np.einsum("...i,ij,...j->...", direction, tensor, direction)


def diagram(ax, tensor):
    coords = np.linspace(-1, 1, 181)
    x, y = np.meshgrid(coords, coords)
    radial = np.hypot(x, y)
    takeoff = 2 * np.rad2deg(np.arcsin(np.minimum(radial, 1) / np.sqrt(2)))
    power = np.ma.masked_where(
        radial > 1, radiation(tensor, np.rad2deg(np.arctan2(x, y)), takeoff)
    )
    ax.contourf(x, y, power, levels=[-1.001, 0, 1.001], colors=["#e4edf0", "#eadbc8"])
    ax.contour(x, y, power, levels=[0], colors=["#777777"], linewidths=0.65)
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color=".35", lw=0.65))
    ax.text(0, 1.035, "N", ha="center", fontsize=7)
    ax.set(xlim=(-1.03, 1.03), ylim=(-1.03, 1.13), aspect="equal")
    ax.axis("off")


def make(checks, out):
    root = Path(__file__).resolve().parents[1]
    with (root / "catalog/events.csv").open() as f:
        events = list(csv.DictReader(f))
    with (root / "validation/multi-cmt/global_cmt.tsv").open() as f:
        tensors = {r["event_id"]: r for r in csv.DictReader(f, delimiter="\t")}
    tau = TauPyModel(model="iasp91")
    fig, axes = plt.subplots(2, 3, figsize=(8.7, 6.2))
    fig.subplots_adjust(
        left=0.04, right=0.975, top=0.846, bottom=0.236, hspace=0.29, wspace=0.15
    )
    results = []
    details = []
    for col, (source, label) in enumerate(
        (("Maule", "Maule"), ("Tohoku", "Tohoku"), ("Wharton_Basin", "Wharton Basin"))
    ):
        ev = next(r for r in events if source in r["event_name"])
        cmt = tensors[ev["id"]]
        rr, tt, pp, rt, rp, tp = [
            float(cmt[k]) for k in ("Mrr", "Mtt", "Mpp", "Mrt", "Mrp", "Mtp")
        ]
        matrix = np.array([[rr, rt, rp], [rt, tt, tp], [rp, tp, pp]])
        matrix /= max(abs(np.linalg.eigvalsh(matrix)))
        with (checks / source / "accepted.tsv").open() as stream:
            roster = list(csv.DictReader(stream, delimiter="\t"))
        angles = {}
        for j, seconds in enumerate((2, 5)):
            ax = axes[j, col]
            diagram(ax, matrix)
            rows = [
                r
                for r in roster
                if r["policy"] == f"flip allowed, {seconds} s"
                and r["window"] == "from -5 s"
            ]
            azs = []
            incs = []
            for row in rows:
                if row["station"] not in angles:
                    az = dist_az(
                        float(ev["lat"]),
                        float(ev["lon"]),
                        float(row["latitude"]),
                        float(row["longitude"]),
                    )[1]
                    ray = tau.get_travel_times(
                        float(ev["depth_km"]),
                        float(row["distance_deg"]),
                        phase_list=["P"],
                    )[0]
                    angles[row["station"]] = (az, ray.takeoff_angle)
                az, inc = angles[row["station"]]
                azs.append(az)
                incs.append(inc)
            azs = np.asarray(azs)
            incs = np.asarray(incs)
            expected = radiation(matrix, azs, incs)
            off_node = abs(expected) >= 0.2
            relative = np.array([int(r["polarity"]) for r in rows])
            # The stack's reference sign is arbitrary. Resolve it only once per trial.
            agreement = relative[off_node] * np.sign(expected[off_node])
            sign = -1 if agreement.sum() < 0 else 1
            signed = sign * relative
            matches = signed == np.sign(expected)
            radius = np.sqrt(2) * np.sin(np.deg2rad(incs) / 2)
            xx = radius * np.sin(np.deg2rad(azs))
            yy = radius * np.cos(np.deg2rad(azs))
            for value, marker in ((1, "o"), (-1, "^")):
                use = signed == value
                ax.scatter(
                    xx[use & off_node],
                    yy[use & off_node],
                    s=23,
                    marker=marker,
                    facecolor="white",
                    edgecolor="#171b20",
                    lw=0.85,
                )
                ax.scatter(
                    xx[use & ~off_node],
                    yy[use & ~off_node],
                    s=17,
                    marker=marker,
                    facecolor="none",
                    edgecolor=".6",
                    lw=0.65,
                )
            n = int(off_node.sum())
            good = int((off_node & matches).sum())
            ax.set_title(
                (f"{ev['utc'][:10]}  M{ev['mag']} {label}\n" if j == 0 else "")
                + f"±{seconds} s lag · N={len(rows)} · {good}/{n} signs agree",
                size=8.7,
                pad=2,
            )
            results.append(
                (
                    label,
                    cmt["gcmt_id"],
                    seconds,
                    len(rows),
                    sum(relative < 0),
                    n,
                    good,
                    sum(off_node & (expected > 0)),
                    sum(off_node & (expected < 0)),
                    sign,
                )
            )
            for k, r in enumerate(rows):
                details.append(
                    (
                        label,
                        seconds,
                        r["station"],
                        round(azs[k], 2),
                        round(incs[k], 2),
                        r["polarity"],
                        f"{expected[k]:.3f}",
                        int(off_node[k]),
                        int(matches[k]),
                    )
                )
    figure_heading(fig, "First-P polarity at global IU and II stations", fontsize=14, y=0.967)
    keys = [
        Line2D(
            [],
            [],
            ls="",
            marker=m,
            markerfacecolor="white",
            markeredgecolor="#222",
            ms=5.5,
            label=t,
        )
        for m, t in (("o", "Positive P"), ("^", "Negative P"))
    ]
    from matplotlib.patches import Patch

    keys.extend(
        (
            Patch(fc="#eadbc8", label="GCMT positive"),
            Patch(fc="#e4edf0", label="GCMT negative"),
        )
    )
    fig.legend(
        handles=keys,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.155),
        ncol=4,
        frameon=False,
        fontsize=8,
    )
    footer(
        fig,
        "Equal-area lower focal hemisphere at the catalog hypocenter. One overall sign per row and event sets the MCCC reference polarity. Pale symbols have predicted P amplitude below 20% of the maximum in absolute value and are excluded from the count. The shading is the published GCMT centroid mechanism.",
    )
    out.mkdir(parents=True, exist_ok=True)
    save(fig, out, "Maule_Tohoku_Wharton_GSN_P_polarity")
    for fname, header, data in [
        (
            "GSN_polarity_focal_sphere.tsv",
            (
                "event",
                "GCMT",
                "lag_s",
                "accepted",
                "reversed",
                "away_from_nodes",
                "agree",
                "predicted_positive",
                "predicted_negative",
                "reference_sign",
            ),
            results,
        ),
        (
            "GSN_station_polarities.tsv",
            (
                "event",
                "lag_s",
                "station",
                "azimuth_deg",
                "takeoff_deg",
                "MCCC_relative_sign",
                "normalized_GCMT_amplitude",
                "away_from_nodes",
                "agrees",
            ),
            details,
        ),
    ]:
        with (out / fname).open("w") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checks", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    make(args.checks, args.out)
