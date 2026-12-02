"""Report the next strongest separate local maximum in each observed power map.

A single source makes a broad lobe. To avoid counting its immediate shoulder
as a second radiator, look for an eight-neighbor local maximum at least one
measured source-image width away from the primary maximum. Retain edge maxima
and report their boundary flag. These are competing images; the same array
can generate a secondary lobe from one physical source.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter
from .image_event import write_table


def competing_peaks(run, destination):
    cube = np.load(run / "power.npy", mmap_mode="r")
    with np.load(run / "coordinates.npz") as f:
        x, y, t = f["east"], f["north"], f["time"]
    with (run / "moving-source.tsv").open() as f:
        control = next(csv.DictReader(f, delimiter="\t"))
    widths = [
        float(control[k])
        for k in ("east_west_half_power_width_km", "north_south_half_power_width_km")
        if control[k] != "open"
    ]
    if not widths:
        raise ValueError("Point-source width extends beyond the test area")
    distance = max(widths)
    xx, yy = np.meshgrid(x, y)
    rows = []
    for k, s in enumerate(t):
        p = np.ascontiguousarray(cube[:, :, k])
        p[~np.isfinite(p)] = -np.inf
        main = np.unravel_index(np.argmax(p), p.shape)
        if not np.isfinite(p[main]) or p[main] <= 0:
            rows.append((s, *[""] * 8, round(distance, 3)))
            continue
        sep = np.hypot(xx - xx[main], yy - yy[main])
        # Extending the field by minus infinity includes extrema on the map
        # boundary, so the caller can see when a lobe is only partly imaged.
        local = p == maximum_filter(p, size=3, mode="constant", cval=-np.inf)
        candidates = np.where(local & (sep >= distance), p, -np.inf)
        other = np.unravel_index(np.argmax(candidates), p.shape)
        if not np.isfinite(candidates[other]):
            rows.append((s, xx[main], yy[main], *[""] * 6, round(distance, 3)))
            continue
        edge = other[0] in (0, len(y) - 1) or other[1] in (0, len(x) - 1)
        ratio = float(p[other] / p[main])
        rows.append(
            (
                s,
                xx[main],
                yy[main],
                xx[other],
                yy[other],
                round(sep[other], 3),
                round(ratio, 7),
                int(edge),
                int(ratio >= 0.95),
                round(distance, 3),
            )
        )
    write_table(
        destination,
        (
            "source_time_s",
            "primary_east_km",
            "primary_north_km",
            "other_east_km",
            "other_north_km",
            "separation_km",
            "other_over_primary_power",
            "other_on_map_edge",
            "other_at_least_95pct",
            "minimum_separation_km",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    competing_peaks(a.run, a.output)
