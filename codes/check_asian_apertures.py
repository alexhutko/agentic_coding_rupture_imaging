#!/usr/bin/env python3
"""Point-source resolution of Asian station sets that recorded catalog earthquakes."""

import argparse
import csv
from pathlib import Path
import numpy as np
from scipy import ndimage

import bp_stack
from radiation_lobes import lobe, grid_axes
from compare_imaging import write_table

SETS = (
    ("usp000h2g9", "JP_az315", "YP", "Northeast China"),
    ("us20002bnf", "AS_az325", "JP", "Japan Meteorological Agency"),
    ("us20002bnf", "AS_az325", "*", "East Asia, all accepted stations"),
    ("us20002bnf", "AK_az040", "*", "Alaska and North America"),
    ("usp000d9h1", "AS_az260", "XF", "Hi-CLIMB, Himalaya and Tibet"),
    ("usp000db93", "all", "TW", "Taiwan BATS"),
)


def main(root, cache, out):
    rows = []
    with (root / "catalog/events.csv").open() as f:
        events = {r["id"]: r for r in csv.DictReader(f)}
    for eid, array, network, label in SETS:
        ev = events[eid]
        directory = ev["event_name"]
        source = dict(lat=float(ev["lat"]), lon=float(ev["lon"]))
        p = root / "catalog_results" / directory[:4] / directory / "stations.tsv"
        with p.open() as f:
            stations = {
                (r["network"], r["station"]): (
                    float(r["latitude"]),
                    float(r["longitude"]),
                )
                for r in csv.DictReader(f, delimiter="\t")
                if (network == "*" or r["network"] == network)
                and (array == "all" or r["array"] == array)
            }
        lat, lon = np.array(list(stations.values())).T
        d, az = bp_stack.dist_az(source["lat"], source["lon"], lat, lon)
        aperture = max(
            bp_stack.dist_az(a, b, lat, lon)[0].max() for a, b in zip(lat, lon)
        )
        g = bp_stack.make_grid(
            source["lat"],
            source["lon"],
            0,
            2 / bp_stack.KM_PER_DEG,
            (-350, 350, -350, 350),
        )
        xy = grid_axes(g, source)
        table = bp_stack.tt_table(float(ev["depth_km"]), "iasp91", cache_dir=cache)
        arf = np.zeros(len(g[0]))
        valid = np.zeros(len(arf), bool)
        for a in range(0, len(arf), 1024):
            sel = slice(a, a + 1024)
            delay = bp_stack.time_shifts(
                g[0][sel], g[1][sel], lat, lon, source["lat"], source["lon"], *table
            )[0]
            good = np.isfinite(delay).all(axis=1)
            valid[sel] = good
            for freq in (0.3, 0.5, 0.7, 0.9):
                arf[sel] += np.where(
                    good, abs(np.exp(-2j * np.pi * freq * delay).mean(axis=1)) ** 2, 0.0
                )
        shape = (len(g[2]), len(g[3]))
        valid = valid.reshape(shape)
        inside = ndimage.binary_erosion(valid, structure=np.ones((3, 3)))
        (meas, mask) = lobe(arf.reshape(shape), valid, inside, xy, 0.5)
        iy, ix = np.nonzero(mask)
        theta = np.angle(np.mean(np.exp(1j * np.radians(az))))
        along = xy[0][ix] * np.sin(theta) + xy[1][iy] * np.cos(theta)
        cross = xy[0][ix] * np.cos(theta) - xy[1][iy] * np.sin(theta)
        rows.append(
            (
                directory,
                array,
                network,
                label,
                len(lat),
                round(aperture * bp_stack.KM_PER_DEG),
                round(d.min(), 1),
                round(d.max(), 1),
                round(np.ptp(along)),
                round(np.ptp(cross)),
                meas[-1],
            )
        )
    write_table(
        out,
        (
            "event",
            "array",
            "network",
            "station_set",
            "N",
            "aperture_km",
            "min_deg",
            "max_deg",
            "half_power_along_array_km",
            "half_power_across_array_km",
            "boundary",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    main(Path(__file__).resolve().parents[1], args.cache, args.out)
