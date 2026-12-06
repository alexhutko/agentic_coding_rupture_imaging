"""Compare calibrated and ordinary mainshock locations with independent earthquake errors."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

import bp_stack
from figure_titles import heading
from sebp import EUROPEAN_TRANSFERS


def read(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def withheld_file(table, calibration, event, array):
    """Match the actual coefficient file to its independent location test."""
    table = Path(table)
    if table.name == "sebp.tsv":
        return table.with_name("withheld.tsv")
    study = EUROPEAN_TRANSFERS.get((event, array))
    if study:
        return table.parent / (study + "_Europe_withheld.tsv")
    return Path(calibration) / event / array / "withheld.tsv"


def draw(
    out,
    event,
    array,
    title,
    region,
    nstations,
    ordinary,
    corrected,
    checks,
    ordinary_trial="ordinary",
):
    """Plot distances to the mainshock hypocenter and errors of the withheld earthquakes."""
    rows = read(checks)
    if not rows:
        raise ValueError("No independent calibration locations")
    fig = plt.figure(figsize=(8.1, 5.8))
    grid = fig.add_gridspec(2, 2, width_ratios=[1.52, 1])
    b = fig.add_subplot(grid[:, 1])
    fig.subplots_adjust(
        left=0.092, right=0.97, top=0.821, bottom=0.17, hspace=0.38, wspace=0.35
    )
    heading(
        fig,
        title
        + "\n"
        + region
        + f" (N = {nstations}) · Test of the station travel-time correction",
        fontsize=13,
        y=0.975,
    )
    for i, (key, method) in enumerate(
        (("third_root_BP", "Third-root BP"), ("MUSIC", "MUSIC"))
    ):
        a = fig.add_subplot(grid[i, 0])
        for path, trial, label, color, mark in (
            (ordinary, ordinary_trial, "Ordinary P times", "#333333", "o"),
            (corrected, "common", "Calibrated P times", "#0076a2", "^"),
        ):
            v = [
                q
                for q in read(path)
                if q["trial"] == trial
                and q["method"] == key
                and float(q["source_time_s"]) >= 0
                and int(q["isolated"])
                and not int(q["edge"])
                and float(q["relative_height"]) >= 0.05
            ]
            t = np.array([float(q["source_time_s"]) for q in v])
            d = (
                bp_stack.dist_az(
                    event["lat"],
                    event["lon"],
                    np.array([float(q["latitude"]) for q in v]),
                    np.array([float(q["longitude"]) for q in v]),
                )[0]
                * bp_stack.KM_PER_DEG
            )
            a.scatter(
                t,
                d,
                s=15,
                marker=mark,
                facecolor="none",
                edgecolor=color,
                lw=0.85,
                label=label,
            )
        a.set_ylabel("Epicentral distance (km)")
        a.set_title(f"{method} · mainshock rupture peaks", fontsize=10)
        if i == 0:
            a.legend(frameon=False, fontsize=8, loc="upper left")
        a.set_ylim(bottom=0)
        if i == 1:
            a.set_xlabel("Time after origin (s)")
        a.tick_params(labelsize=8)
    before = np.array([float(q["uncorrected_offset_km"]) for q in rows])
    after = np.array([float(q["withheld_corrected_offset_km"]) for q in rows])
    for x, y in zip(before, after, strict=True):
        b.plot([0, 1], [x, y], color=".66", lw=0.8, zorder=0)
    b.scatter(np.zeros(len(rows)), before, s=17, facecolor="white", edgecolor="#333333")
    b.scatter(
        np.ones(len(rows)),
        after,
        marker="^",
        s=22,
        facecolor="white",
        edgecolor="#0076a2",
    )
    b.set(
        xticks=[0, 1],
        xticklabels=["Ordinary", "Calibrated"],
        xlim=(-0.38, 1.38),
        ylim=(0, max(before.max(), after.max(), 1.0) * 1.13),
        ylabel="Location error (km)",
    )
    b.set_title(f"{len(rows)} independent earthquakes", fontsize=10)
    b.tick_params(labelsize=8)
    fig.text(
        0.092,
        0.048,
        "Each line at right joins locations of the same earthquake withheld from the fit. The change in epicentral error\nmeasures calibration quality. Both mainshock panels use the same stations before and after changing P times.",
        fontsize=8,
    )
    out = Path(out)
    for ext in ("png", "pdf"):
        fig.savefig(out.parent / (out.name + "." + ext), dpi=180)
    plt.close(fig)
