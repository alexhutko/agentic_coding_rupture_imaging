"""Compare Taiwan's point-source response using the accepted Bengkulu stations in each band."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

import bp_params
import bp_stack
from figure_titles import heading


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def plot(repo):
    dest = repo / "validation/regional-arrays/TW"
    main = next((repo / "catalog_comparisons/2007").glob("*Bengkulu*/full/TW*"))
    with (repo / "catalog/events.csv").open() as f:
        event = next(
            r for r in csv.DictReader(f) if r["event_name"] == main.parents[1].name
        )
    lat0, lon0, depth = (float(event[k]) for k in ("lat", "lon", "depth_km"))
    travel = bp_stack.tt_table(depth)
    locations = np.arange(-406.0, 407.0, 4.0)
    x, y = np.meshgrid(locations, locations)
    # Match the east/north axes of the full comparison. Four-kilometre spacing
    # samples the continuous response for plotting; the original images use 2 km.
    lat = lat0 + y.ravel() / 111.195
    lon = lon0 + x.ravel() / (111.195 * np.cos(np.radians(lat0)))
    fig, axes = plt.subplots(1, 3, figsize=(9.8, 4.55), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.77, bottom=0.31, wspace=0.13)
    heading(
        fig,
        "2007-09-12 M8.4 Bengkulu · Taiwan\nPoint-source response in three passbands",
        fontsize=13,
        y=0.974,
    )
    for ax, folder, band in zip(
        axes,
        (main, dest / "Bengkulu_1.5Hz", dest / "Bengkulu_2Hz"),
        ((0.25, 1.0), (0.5, 1.5), (0.5, 2.0)),
        strict=True,
    ):
        stations = [
            v
            for v in rows(next(folder.glob("*_stations.tsv")))
            if v["trial"] == "common"
        ]
        slat, slon, weight = np.array(
            [
                (float(s["latitude"]), float(s["longitude"]), float(s["weight"]))
                for s in stations
            ]
        ).T
        settings = {
            q["quantity"]: q["value"] for q in rows(next(folder.glob("*_settings.tsv")))
        }
        dt = float(settings["waveform_dt_s"])
        delays = bp_stack.time_shifts(lat, lon, slat, slon, lat0, lon0, *travel)[0]
        valid = np.isfinite(delays).all(axis=1)
        field = bp_stack.point_source_footprint(
            delays,
            np.zeros(len(weight)),
            valid,
            weight,
            dt,
            bp_params.beam_interval(band[1], 1 / dt),
            band,
            float(settings["point_source_triangle_width_s"]),
            3,
        )
        power = field.reshape(x.shape) / field.max()
        im = ax.contourf(x, y, power, levels=np.linspace(0, 1, 16), cmap="RdBu_r")
        ax.contour(x, y, power, levels=[0.5], colors="#151515", linewidths=1.0)
        ax.plot(0, 0, marker="+", color="white", mew=1.25, ms=8)
        ax.set(
            aspect="equal",
            xlabel="East (km)",
            xticks=[-300, 0, 300],
            yticks=[-300, 0, 300],
        )
        ax.set_title(f"{band[0]:g}–{band[1]:g} Hz · N = {len(stations)}", fontsize=10)
        ax.tick_params(labelsize=8)
    axes[0].set_ylabel("North (km)")
    cb = fig.colorbar(
        im,
        cax=fig.add_axes([0.334, 0.13, 0.35, 0.023]),
        orientation="horizontal",
        ticks=[0, 0.5, 1],
    )
    cb.ax.tick_params(labelsize=8, pad=1)
    cb.set_label("Relative point-source beam power", fontsize=8, labelpad=0)
    fig.text(
        0.07,
        0.022,
        "Black contours enclose half the maximum power. Each band uses its accepted station coordinates and weights.",
        fontsize=8,
    )
    for ext in ("pdf", "png"):
        fig.savefig(dest / ("Bengkulu_Taiwan_point_source_passbands." + ext), dpi=185)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", type=Path, default=Path(__file__).resolve().parents[1]
    )
    plot(parser.parse_args().repo)
