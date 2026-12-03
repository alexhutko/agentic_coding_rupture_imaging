#!/usr/bin/env python3
"""Withhold each published apparent aftershock location and predict its correction.

The observations here are published apparent BP locations. Model their relative
arrival times on the supplied European mainshock geometry. Fit a slowness table
to the remaining events. Locate the held-out observation using that table, then
compare with its independent catalog epicenter. The experiment does not use
aftershock waveforms or the published corrected locations.
"""

import argparse

import numpy as np
from scipy.optimize import least_squares

import bp_stack
from check_music_reference import distance
from compare_imaging import write_table
from fit_sebp import fit, read
from pathlib import Path
from sebp import correct


def run(locations, stations, depth, out, cache):
    events = read(locations)
    roster = read(stations)
    slat, slon = np.array([[float(s["latitude"]), float(s["longitude"])] for s in roster]).T
    table = bp_stack.tt_table(depth, cache_dir=cache)
    rows = []

    def travel(y, x):
        d = bp_stack.dist_az(y, x, slat, slon)[0]
        return np.interp(d, *table, left=np.nan, right=np.nan)

    for j, r in enumerate(events):
        train = events[:j] + events[j + 1 :]
        center, coeff, G, _ = fit(train, roster, depth, None, cache=cache)
        ya, xa, yc, xc = (
            float(r[k]) for k in ("apparent_lat", "apparent_lon", "catalog_lat", "catalog_lon")
        )
        observed = travel(ya, xa)

        def location(xy):
            return ya + xy[1] / 111.195, xa + xy[0] / (111.195 * np.cos(np.radians(ya)))

        def residual(xy, calibrated=True):
            y, x = location(xy)
            t = travel(y, x).reshape(1, -1)
            if calibrated:
                correct(t, np.array([y]), np.array([x]), center, coeff)
            delta = t[0] - observed
            return delta - delta.mean()

        result = least_squares(
            residual, [0, 0], bounds=(-120.0, 120.0), xtol=1e-10, gtol=1e-12, ftol=1e-12
        )
        if not result.success:
            raise ValueError("The withheld-event location did not converge")
        y, x = location(result.x)
        offset = [(xc - xa) * 111.195 * np.cos(np.radians(ya)), (yc - ya) * 111.195]
        rms = lambda x: np.sqrt(np.mean(x * x))
        rows.append(
            (
                r["event"],
                len(train),
                len(roster),
                depth,
                y,
                x,
                111.195 * distance(yc, xc, ya, xa),
                111.195 * distance(yc, xc, y, x),
                rms(residual(offset, False)),
                rms(residual(offset)),
                np.linalg.cond(G[:, 1:]),
                int(max(abs(result.x)) >= 119.99),
            )
        )
    write_table(
        out,
        (
            "withheld_event",
            "training_events",
            "stations",
            "assumed_depth_km",
            "predicted_lat",
            "predicted_lon",
            "uncorrected_offset_km",
            "withheld_corrected_offset_km",
            "uncorrected_differential_rms_s",
            "corrected_differential_rms_s",
            "horizontal_condition_number",
            "search_boundary",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("locations", "stations", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--depth-km", required=True, type=float)
    p.add_argument("--cache", type=Path)
    a = p.parse_args()
    run(a.locations, a.stations, a.depth_km, a.out, a.cache)
