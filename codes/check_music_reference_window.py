#!/usr/bin/env python3
"""Measure apparent source motion for a stationary P pulse on the Tohoku North American array.

For each window center, search a 2 km transect along the array azimuth. One
conventional beam reads samples at the absolute P travel time for each trial
source. The other conventional beam and MUSIC use precisely the same segment
of each trace for every source. All three use the same array, equal station
weights, frequency bins and Tukey taper. Distance is positive toward the array.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from bp_stack import dist_az, time_shifts
from music import source_maps, spectral_windows
from run_MUSIC import reference_event

STATIONS = (
    Path(__file__).resolve().parents[1] / "validation/music-arrays/Tohoku/"
    "Tohoku_MUSIC_NA_az040_stations.tsv"
)


def pulse(time):
    """0.7 Hz P wave with a Gaussian envelope peaking at 30 s and width sigma = 4 s."""
    seconds = time - 30.0
    return np.exp(-0.5 * (seconds / 4.0) ** 2) * np.cos(2 * np.pi * 0.7 * seconds)


def compare(output):
    with STATIONS.open() as records:
        rows = list(csv.DictReader(records, delimiter="\t"))
    slat = np.array([float(r["latitude"]) for r in rows])
    slon = np.array([float(r["longitude"]) for r in rows])
    event, travel = reference_event("Tohoku")
    _, bearings = dist_az(event["lat"], event["lon"], slat, slon)
    az = np.angle(np.mean(np.exp(1j * np.radians(bearings))))

    # Great-circle grid through the hypocenter, toward and away from the array.
    along = np.arange(-160.0, 162.0, 2.0)
    arc = along / 6371.0
    lat0, lon0 = np.radians([event["lat"], event["lon"]])
    lat = np.arcsin(np.sin(lat0) * np.cos(arc) + np.cos(lat0) * np.sin(arc) * np.cos(az))
    lon = lon0 + np.arctan2(
        np.sin(az) * np.sin(arc) * np.cos(lat0), np.cos(arc) - np.sin(lat0) * np.sin(lat)
    )
    delay = time_shifts(
        np.degrees(lat), np.degrees(lon), slat, slon, event["lat"], event["lon"], *travel
    )[0].astype(float)
    if not np.isfinite(delay).all():
        raise ValueError("The transect needs a direct-P travel time at every station")

    with output.open("w") as measurements:
        table = csv.writer(measurements, delimiter="\t", lineterminator="\n")
        table.writerow(
            [
                "window_center_s",
                "stations",
                "array_azimuth_deg",
                "absolute_window_beam_peak_km",
                "reference_window_beam_peak_km",
                "reference_window_MUSIC_peak_km",
                "absolute_beam_max_over_power_at_true_source",
            ]
        )
        for center in range(24, 37, 2):
            # The mean of the 100 sample times is the requested center.
            t = center + (np.arange(100) - 49.5) / 10.0
            traces = np.broadcast_to(pulse(t), (len(rows), len(t)))
            freq, x = spectral_windows(traces, 10.0, (0.5, 1.0))
            music, fixed = source_maps([x], freq, delay)

            # Sampling each trace at t + grid delay changes the portion of the
            # pulse in the absolute window. Windowing and Fourier transforming
            # the station mean is equivalent to averaging their tapered spectra.
            stacks = np.array(
                [pulse(t[:, None] + station_delays).mean(axis=1) for station_delays in delay]
            )
            _, spectra = spectral_windows(stacks, 10.0, (0.5, 1.0))
            absolute = len(rows) * (abs(spectra[:, :, 0]) ** 2).sum(axis=0)
            at_source = absolute[np.flatnonzero(along == 0)[0]]
            table.writerow(
                [
                    center,
                    len(rows),
                    f"{np.degrees(az):.3f}",
                    along[np.argmax(absolute)],
                    along[np.argmax(fixed[0])],
                    along[np.argmax(music[0])],
                    f"{absolute.max() / at_source:.5f}",
                ]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output measurements as tab-separated text")
    compare(parser.parse_args().output)
