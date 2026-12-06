"""Compare observed and calculated W-phase displacement station by station."""

from figure_titles import heading as figure_heading

import csv
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from station_colors import STATION_CMAP
import numpy as np
from obspy.taup import TauPyModel
from scipy.optimize import brentq

from bp_params import event_place
from cmt_inversion import Fit, Greens, read_records, moment
from cmt_records import prepare
from station_maps import StationMap
from wphase_magnitude import PERIODS
from usgs_wphase_catalog import catalog_value, catalog_credit


def distance_limits(depth):
    """Largest usable distance at each deadline for this hypocentral depth in PREM."""
    model = TauPyModel("prem")

    def ready(delta):
        p = model.get_travel_times(depth, delta, phase_list=["P", "Pdiff"])[0].time
        return p + 15 * delta + 100

    # The 20-minute contour is beyond 30° at all catalog depths. At 10° a deep
    # source can have only upgoing p, outside the direct-P branch used here.
    return {
        m: 90.0
        if ready(90.0) <= 60 * m
        else brentq(lambda d: ready(d) - 60 * m, 30, 90, xtol=0.005)
        for m in (20, 30, 45)
    }


def gallery(event, raw_dirs, green, rows, out):
    """Replay the latest qualifying solution, or show the latest attempted coverage."""
    rows = sorted(rows, key=lambda r: int(r["minutes"]))
    row = next((r for r in reversed(rows) if r["status"] == "fit"), rows[-1])
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    name = event["event_name"]
    catalog_mw, catalog_url = catalog_value(name)
    m = int(row["minutes"])
    obs = model = pred = vr = None
    with tempfile.TemporaryDirectory() as scratch:
        src = Path(scratch) / "observed.npz"
        try:
            prepare(
                event,
                raw_dirs,
                src,
                record_end_s=m * 60,
                response_periods=PERIODS,
                minimum_stations=1,
            )
            obs = read_records(
                src, event, PERIODS, "W", minimum_distance=20, minimum_stations=1
            )
        except ValueError as exc:
            if not str(exc).startswith("Only "):
                raise
    if row.get("Mw"):
        if obs is None or len(obs.ids) != int(row["stations"]):
            raise ValueError("Station count changed for " + name)
        model = Fit(event, obs, Greens(green, PERIODS), np.arange(len(obs.ids)))
        source = (
            0,
            0,
            float(row["center_s"]),
            float(row["green_depth_km"]),
            float(row["half_duration_s"]),
        )
        mt, _ = model.tensors([source])
        pred = model.column(source) @ mt.ravel()
        mw = (2 / 3) * (np.log10(float(moment(mt[0]))) - 9.1)
        err = model.y - pred
        if (
            abs(mw - float(row["Mw"])) > 0.5 * 10 ** -len(row["Mw"].partition(".")[2]) + 1e-8
            or abs(1 - err @ err / model.norm - float(row["variance_reduction"]))
            > 0.00051
        ):
            raise ValueError(
                "Replayed tensor differs from archived Mw or variance reduction for "
                + name
            )
        vr = 1 - np.bincount(model.s, weights=err**2) / np.bincount(
            model.s, weights=model.y**2
        )
    counts = 0 if obs is None else len(obs.ids)
    title = f"{event['utc'][:10]}   M{float(event['mag']):.1f} {event_place(event['utc'], name.split('_', 4)[4].removesuffix('_' + event['id']).replace('_', ' '))}"
    fig = plt.figure(figsize=(9.3, 6.5 if vr is not None else 4.6))
    figure_heading(fig, title + "   ·   W-phase station fits", fontsize=13, y=0.966)
    info = f"+{m} min   ·   N={counts} stations"
    if vr is not None:
        info += f"   ·   Calculated Mw {float(row['Mw']):.2f}   ·   Azimuthal gap {float(row['azimuth_gap_deg']):.0f}°"
    else:
        info += "   ·   Insufficient records for an inversion"
    fig.text(0.5, 0.907, info, ha="center", fontsize=9.5)
    ax = fig.add_axes(
        [0.045, 0.465, 0.91, 0.405] if vr is not None else [0.045, 0.24, 0.91, 0.60]
    )
    lat = float(event["lat"])
    lon = float(event["lon"])
    # The same spherical epicentral distances used for the travel times define the contours.
    from pyproj import Geod

    sphere = Geod(a=6371000, b=6371000)
    geo = StationMap(ax, [], [], world=True)
    angles = np.arange(361)
    radius = distance_limits(float(event["depth_km"]))
    ringcolor = ("#7862a3", "#337e91", "#a36a38")
    for (minutes, delta), col in zip(radius.items(), ringcolor):
        lons, lats, _ = sphere.fwd(
            np.full(361, lon),
            np.full(361, lat),
            angles,
            np.full(361, np.deg2rad(delta) * 6371000),
        )
        geo.line(lons, lats, lw=0.95, ls="--", color=col, zorder=2)
    ax.plot(
        *geo.xy(lon, lat), "*", ms=9, mec="white", mew=0.45, color="black", zorder=5
    )
    norm = Normalize(
        vmin=min([0] + ([float(vr.min())] if vr is not None else [])), vmax=1
    )
    if counts:
        opts = (
            dict(c=vr, cmap=STATION_CMAP, norm=norm)
            if vr is not None
            else dict(color="#3f7584")
        )
        geo.stations(
            obs.sites[:, 1],
            obs.sites[:, 0],
            s=21,
            marker="^",
            edgecolor="white",
            lw=0.35,
            zorder=4,
            **opts,
        )
    from matplotlib.lines import Line2D

    labels = [
        f"+{a} min ({d:.0f}°" + (", limit)" if d == 90 else ")")
        for a, d in radius.items()
    ]
    fig.legend(
        [Line2D([], [], ls="--", color=c) for c in ringcolor],
        labels,
        loc="center",
        bbox_to_anchor=(0.5, 0.449 if vr is not None else 0.22),
        ncol=3,
        fontsize=8,
        frameon=False,
    )
    if vr is not None:
        cb = fig.colorbar(
            ScalarMappable(norm=norm, cmap=STATION_CMAP),
            cax=fig.add_axes([0.775, 0.59, 0.013, 0.21]),
        )
        cb.set_label("Station variance reduction", fontsize=8)
        cb.ax.tick_params(labelsize=7)
        order = np.argsort(vr, kind="stable")
        selected = order[[0, len(order) // 2, -1]]
        grid = fig.add_gridspec(
            1, 3, left=0.06, right=0.97, bottom=0.144, top=0.365, wspace=0.18
        )
        for i, (index, quality) in enumerate(
            zip(selected, ("Lowest", "Median", "Highest"))
        ):
            ax = fig.add_subplot(grid[0, i])
            ids = model.s == index
            data = model.y[ids] / model.w[ids]
            synthetic = pred[ids] / model.w[ids]
            scale = max(abs(data).max(), abs(synthetic).max(), 1e-30)
            for j, component in enumerate(("Z", "N", "E")):
                samples = model.c[ids] == j
                t = model.t[ids][samples] - obs.p[index]
                level = 2 - j
                ax.plot(
                    t, level + 0.46 * data[samples] / scale, color="#1a2128", lw=0.8
                )
                ax.plot(
                    t,
                    level + 0.46 * synthetic[samples] / scale,
                    color="#be522e",
                    lw=0.85,
                    ls="--",
                )
            ax.set(
                ylim=(-0.52, 2.52),
                yticks=[2, 1, 0],
                yticklabels=["Z", "N", "E"],
                xlabel="Time from P (s)",
            )
            ax.set_title(
                f"{quality} fit   ·   {obs.ids[index]}\nVR={vr[index]:.2f}   ·   {obs.delta[index]:.1f}°",
                fontsize=8,
            )
            ax.tick_params(labelsize=7)
        fig.text(
            0.5,
            0.035,
            "All three stations were accepted. Black curves show recorded displacement and orange curves show the synthetic fit.\n"
            "Both were filtered to periods of 100–500 s (0.002–0.010 Hz). Each station has one scale for all three components.",
            ha="center",
            fontsize=8,
        )
    else:
        fig.text(
            0.5,
            0.06,
            "Triangles show stations that passed the waveform checks. A magnitude requires at least eight stations.",
            ha="center",
            fontsize=8,
        )
    figure = name + "_W_phase_station_fits"
    for ext in ("png", "pdf"):
        fig.savefig(out / (figure + "." + ext), dpi=165, facecolor="white")
    plt.close(fig)
    table = "| Data through | Stations | Azimuthal gap | Calculated Mw | USGS catalog Mww | Result |\n|---|---:|---:|---:|---:|---|\n"
    for r in rows:
        displayed_mw = f"{float(r['Mw']):.2f}" if r.get("Mw") else "—"
        table += f"| +{r['minutes']} min | {r.get('stations') or 0} | {r.get('azimuth_gap_deg') or '—'} | {displayed_mw} | {catalog_mw} | {r['status']} |\n"
    page = f"# {title} · W phase\n\n{table}\n![Observed and synthetic displacement and station coverage]({figure}.png)\n\n"
    page += f"The map shows the +{m} min station set. The contours enclose the distances with a complete W-phase record at each deadline. Only stations between 20° and 90° enter the inversion."
    if vr is not None:
        page += f" All three example stations were accepted. They show the lowest, median and highest three-component variance reduction. Observed and synthetic displacements are filtered to periods of 100–500 s (0.002–0.010 Hz). A value below zero means the residual has more energy than the observation."
        if row["status"] != "fit":
            page += (
                " This event failed the overall fit or azimuthal coverage requirement."
            )
    page += f"\n\n[Full-size figure]({figure}.pdf)\n"
    if catalog_url:
        page += f"\n[USGS catalog magnitudes]({catalog_url}). A dash means ComCat lists no W-phase magnitude for this earthquake.\n" if catalog_mw == "—" else f"\n{catalog_credit(name)}[USGS catalog entry for Mww]({catalog_url})\n"
    page += "\n[W-phase method and catalog results](../../../wphase.md) · [Recording networks](../../recording_networks.tsv)\n"
    (out / "README.md").write_text(page)
    with (out / "station_fits.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "station",
                "latitude",
                "longitude",
                "distance_deg",
                "azimuth_deg",
                "SNR",
                "variance_reduction",
            )
        )
        if obs is not None:
            for i, s in enumerate(obs.ids):
                w.writerow(
                    (
                        s,
                        *np.round(obs.sites[i], 4),
                        round(obs.delta[i], 2),
                        round(obs.az[i], 2),
                        round(obs.snr[i], 2),
                        round(vr[i], 4) if vr is not None else "unavailable",
                    )
                )
    return out


def from_archive(project, event, out):
    name = event["event_name"]
    folders = [
        project / "data/multicmt/records" / name / "FDSN",
        project / "data/multicmt/independent" / name / "FDSN",
        project / "data/longperiod" / name,
        project / "data/wphase" / name,
    ]
    with (project / "results/wphase" / name / "magnitudes.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return gallery(event, folders, project / "data/multicmt/greens", rows, out)
