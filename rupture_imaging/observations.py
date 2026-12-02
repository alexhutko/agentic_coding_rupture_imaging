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
from mpl_toolkits.basemap import Basemap
import numpy as np
from obspy.geodetics import locations2degrees, gps2dist_azimuth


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
    geo = plt.figure(figsize=(7, 5.1), layout="constrained")
    ax = geo.add_subplot()
    # Center on the spherical midpoint of the epicenter and the accepted receivers.
    loc = np.radians([(lat, lon), *((r["lat"], r["lon"]) for _, _, r, _, _, _ in rows)])
    a, b = loc.T
    x, y, z = np.mean(
        np.column_stack((np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a))), axis=0
    )
    midlat = np.degrees(np.arctan2(z, np.hypot(x, y)))
    midlon = np.degrees(np.arctan2(y, x))
    # An azimuthal equidistant map can show far-side receivers in a global array.
    globe = Basemap(projection="aeqd", lat_0=midlat, lon_0=midlon, resolution="c", ax=ax)
    gx, gy = globe(loc[:, 1] * 180 / np.pi, loc[:, 0] * 180 / np.pi)
    margin = max(300000, 0.09 * max(np.ptp(gx), np.ptp(gy)))
    globe.drawcoastlines(linewidth=0.55, color=".30")
    ax.scatter(
        gx[1:],
        gy[1:],
        marker="^",
        s=35,
        color="#33738c",
        edgecolor="white",
        linewidth=0.45,
        label="Accepted station",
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
    ax.set(
        xlim=(min(gx) - margin, max(gx) + margin),
        ylim=(min(gy) - margin, max(gy) + margin),
        title=title,
    )
    ax.legend(loc="best", frameon=True, fontsize=9)
    geo.savefig(destination / "stations.png", dpi=150)
    plt.close(geo)
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(11, max(6, len(rows) * 0.17 + 1.35)),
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
    for ax, label in zip(axes, ("Relative to predicted P", "After EarthScope MCCC alignment")):
        ax.axvline(0, color="#b34b2a", lw=0.7, zorder=0)
        ax.set(xlim=(-5, 30), ylim=(-0.7, len(rows) - 0.3), xlabel="Time (s)", title=label)
    axes[0].set_yticks(range(len(rows)), [row[1] for row in rows], fontsize=6.6)
    axes[0].set_ylabel("NSLC, increasing epicentral distance")
    fig.savefig(destination / "waveforms.png", dpi=150)
    plt.close(fig)
