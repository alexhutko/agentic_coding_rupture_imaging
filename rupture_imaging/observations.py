"""Record the specific waveforms presented to EarthScope's stacker.

At native trace trimming, keep a reference to the input for each returned
trace. At the stack call this pairs each final, filtered trace with the same
samples before the empirical timing correction. No time shift is estimated
here and the arrays supplied to the solver are never modified.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap, _geoslib
import numpy as np
from obspy.geodetics import locations2degrees, gps2dist_azimuth

from .figures import save_figure


def station_map(roster, event, network, path):
    """Plot actual receivers and epicentral-distance arcs from the accepted NSLC file."""
    with roster.open() as handle:
        rows = list(csv.DictReader(handle))
    lat, lon = float(event["Latitude"]), float(event["Longitude"])
    name = "Palu, Indonesia" if event.get("ForeignId") == "10953070" else event["Region"]
    title = f"{name}  ·  {event['Time'][:10]}  ·  {network}  ·  N stations = {len(rows)}"
    geo, ax = plt.subplots(figsize=(5.6, 5.1), layout="constrained")
    # In this spherical, epicenter-centered projection, distance from the map
    # origin is proportional to the angular distance used for station selection.
    globe = Basemap(projection="aeqd", lat_0=lat, lon_0=lon, resolution="l", ax=ax)
    gx, gy = globe(
        [lon] + [float(r["longitude_deg"]) for r in rows],
        [lat] + [float(r["latitude_deg"]) for r in rows],
    )
    margin = max(300000, 0.10 * max(np.ptp(gx), np.ptp(gy)))
    xlim = min(gx) - margin, max(gx) + margin
    ylim = min(gy) - margin, max(gy) + margin
    # The azimuthal globe is larger than the receiver viewport. Intersect
    # coastlines with that viewport before exporting. This keeps polar
    # coastlines out of the title and legend even in print engines that
    # interpret Basemap's nested SVG clip paths differently from Matplotlib.
    xmin, xmax = xlim
    ymin, ymax = ylim
    box = _geoslib.Polygon(
        np.array([(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax), (xmin, ymin)])
    )

    def clipped_segments(lines):
        return [
            part.get_coords()
            for line in lines
            if len(line) > 1
            for part in _geoslib.LineString(line).intersection(box)
            if part.geom_type() == b"LineString"
        ]

    coast = globe.drawcoastlines(linewidth=0.55, color=".30")
    coast.set_segments(clipped_segments(coast.get_segments()))
    bearings = np.radians(np.arange(361))
    for distance in (30, 60, 90):
        radius = globe.rmajor * np.deg2rad(distance)
        x = gx[0] + radius * np.sin(bearings)
        y = gy[0] + radius * np.cos(bearings)
        for arc in clipped_segments([np.column_stack((x, y))]):
            ax.plot(*arc.T, ls="--", lw=0.65, color=".62", zorder=0)
        # Label a visible arc inside this regional crop, usually towards its left margin.
        visible = np.flatnonzero(
            (x > xlim[0] + 0.07 * np.ptp(xlim))
            & (x < xlim[1] - 0.07 * np.ptp(xlim))
            & (y > ylim[0] + 0.05 * np.ptp(ylim))
            & (y < ylim[1] - 0.05 * np.ptp(ylim))
        )
        if len(visible):
            k = visible[np.argmin(x[visible])]
            ax.text(
                x[k],
                y[k],
                f"{distance}°",
                fontsize=8,
                color=".28",
                ha="center",
                va="center",
                bbox=dict(facecolor="white", edgecolor="none", pad=1),
            )
    for channel, marker, color in [("BHZ", "^", "#185775"), ("HHZ", "o", "#c76917")]:
        subset = [i + 1 for i, r in enumerate(rows) if r["nslc"].endswith("." + channel)]
        ax.scatter(
            np.asarray(gx)[subset],
            np.asarray(gy)[subset],
            marker=marker,
            s=31,
            color=color,
            edgecolor="white",
            linewidth=0.5,
            label=f"{channel} ({len(subset)})",
        )
    ax.scatter(
        gx[0],
        gy[0],
        marker="*",
        s=125,
        color="#a84021",
        edgecolor="black",
        linewidth=0.5,
        label="Epicenter",
    )
    ax.set(xlim=xlim, ylim=ylim, title=title)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.015),
        ncol=3,
        frameon=False,
        fontsize=9,
    )
    save_figure(geo, path)
    plt.close(geo)


def save_receivers(output, traces, origin, event, network, originals):
    destination = Path(output) / "figures"
    destination.mkdir(exist_ok=True)
    name = "Palu, Indonesia" if event.get("ForeignId") == "10953070" else event["Region"]
    title = f"{name}  ·  {event['Time'][:10]}  ·  {network}  ·  N stations = {len(traces)}"
    lat, lon = float(event["Latitude"]), float(event["Longitude"])
    rows = []
    for record in traces.values():
        after = record["tr_filter"]
        before = originals[id(after)]
        delta = locations2degrees(lat, lon, record["lat"], record["lon"])
        _, az, _ = gps2dist_azimuth(lat, lon, record["lat"], record["lon"])
        # The native trim rebases the corrected trace clock at origin-P_offset.
        # Before trimming the trace has absolute UTC sample times.
        measured = (after.times(reftime=origin), after.data)
        predicted = (before.times(reftime=origin + record["phase_delay"]), before.data)
        rows.append((delta, after.id, record, az, predicted, measured))
    rows.sort(key=lambda row: (row[0], row[1]))
    with (destination / "accepted-stations.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(
            [
                "nslc",
                "latitude_deg",
                "longitude_deg",
                "distance_deg",
                "source_to_receiver_azimuth_deg",
                "predicted_P_travel_s",
                "mccc_delay_s",
                "stack_weight",
                "provider",
            ]
        )
        for delta, nslc, r, az, _, _ in rows:
            writer.writerow(
                [
                    nslc,
                    r["lat"],
                    r["lon"],
                    round(delta, 5),
                    round(az, 5),
                    r["phase_delay"],
                    r["mccc_delay"],
                    r["weight"],
                    r["dc"],
                ]
            )
    station_map(
        destination / "accepted-stations.csv",
        event,
        network,
        destination / "stations.png",
    )
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(7.1, max(5.5, len(rows) * 0.154 + 1.15)),
        sharey=True,
        sharex=True,
        layout="constrained",
    )
    fig.suptitle(title)
    for k, (_, nslc, _, _, before, after) in enumerate(rows):
        segments = []
        for t, samples in (before, after):
            selection = (t >= -5) & (t <= 30)
            segments.append((t[selection], samples[selection]))
        scale = max(float(np.max(np.abs(a), initial=0)) for _, a in segments) or 1.0
        for ax, (t, v) in zip(axes, segments):
            ax.plot(t, k + 0.42 * v / scale, lw=0.5, color="#20323b")
    for ax, label in zip(axes, ("(a) Predicted P alignment", "(b) After MCCC alignment")):
        ax.axvline(0, color="#b34b2a", lw=0.7, zorder=0)
        ax.set(
            xlim=(-5, 30),
            ylim=(-0.7, len(rows) - 0.3),
            xlabel="Time relative to P (s)",
            title=label,
        )
    axes[0].set_yticks(range(len(rows)), [row[1] for row in rows], fontsize=7.3)
    axes[0].set_ylabel("Channel by increasing epicentral distance")
    axes[0].set_xticks([-5, 0, 5, 10, 15, 20, 25, 30])
    save_figure(fig, destination / "waveforms.png")
    plt.close(fig)
