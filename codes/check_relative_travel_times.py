#!/usr/bin/env python3
"""Relocate a synthetic radiator after changing the one-dimensional P model.

Make each station's static correction exact at the hypocenter. At 200 km
along the stated axis, fit horizontal position and a free origin time to
the interstation delays. The origin and the second source define a relative
distance. No mainshock waveform or measured rupture speed enters this test.
"""

import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import bp_stack
from compare_imaging import REFERENCES, write_table
from compare_rupture_tracks import EVENTS, basis


def main(cache, out):
    root = Path(__file__).resolve().parents[1]
    with (root / "catalog/events.csv").open() as f:
        catalog = {r["event_name"]: r for r in csv.DictReader(f)}
    rows = []
    for name, (directory, _, _) in REFERENCES.items():
        ev = catalog[directory]
        lat, lon, depth = map(float, (ev["lat"], ev["lon"], ev["depth_km"]))
        tables = [
            bp_stack.tt_table(depth, model, cache_dir=cache)
            for model in ("iasp91", "ak135")
        ]
        az = EVENTS[name][0]
        for p in sorted((root / "paper/comparisons" / name).glob("*/*_stations.tsv")):
            with p.open() as f:
                stations = [
                    r
                    for r in csv.DictReader(f, delimiter="\t")
                    if r["trial"] == "common"
                ]
            slat, slon = np.array(
                [[float(r["latitude"]), float(r["longitude"])] for r in stations]
            ).T

            def delays(xy, table):
                y = np.array([lat + xy[1] / bp_stack.KM_PER_DEG])
                x = np.array(
                    [lon + xy[0] / (bp_stack.KM_PER_DEG * np.cos(np.radians(lat)))]
                )
                return bp_stack.time_shifts(y, x, slat, slon, lat, lon, *table)[0][
                    0
                ].astype(float)

            origin = np.zeros(2)
            for offset in (-200.0, 200.0):
                xy = basis(az)[0] * offset
                true = delays(xy, tables[0]) - delays(origin, tables[0])
                base = delays(origin, tables[1])
                valid = np.isfinite(true + delays(xy, tables[1]) + base)
                # Keep the same direct-P stations near the optimum.
                for delta in ((5.0, 5.0), (-5.0, -5.0), (5.0, -5.0), (-5.0, 5.0)):
                    valid &= np.isfinite(delays(xy + delta, tables[1]))

                def residual(p):
                    v = (delays(p, tables[1]) - base - true)[valid]
                    return v - v.mean()

                # Numerical derivatives use kilometre-scale perturbations because
                # the imaging solver stores differential travel times as float32.
                def jac(p):
                    return np.column_stack(
                        [
                            (residual(p + delta) - residual(p - delta)) / 0.2
                            for delta in (
                                0.1 * np.array([1.0, 0.0]),
                                0.1 * np.array([0.0, 1.0]),
                            )
                        ]
                    )

                fit = least_squares(residual, xy, jac=jac)
                if not fit.success:
                    raise RuntimeError(fit.message)
                d = fit.x - xy
                rows.append(
                    (
                        name,
                        p.parent.name,
                        az,
                        offset,
                        len(true),
                        int(valid.sum()),
                        *fit.x,
                        np.linalg.norm(d),
                        np.linalg.norm(fit.x) - abs(offset),
                        np.sqrt(np.mean(residual(fit.x) ** 2)),
                    )
                )
    write_table(
        out,
        (
            "earthquake",
            "array",
            "axis_deg",
            "true_distance_signed_km",
            "full_stations",
            "common_direct_P",
            "fitted_east_km",
            "fitted_north_km",
            "location_change_km",
            "length_change_km",
            "rms_station_residual_s",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    main(a.cache, a.out)
