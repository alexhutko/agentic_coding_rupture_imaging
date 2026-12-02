"""Test how many stations a given array needs to preserve its measured source history.

Use nested subsets that span the receiver footprint. The farthest unselected
station is added at each step, beginning near the array center. Each retained
station inherits the weights of omitted neighbors. Keep the full-array onset
corrections fixed to test the geometry/stacking decision in isolation.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from .backprojection import (
    differential_p_times,
    first_p_table,
    scan,
    source_coordinates,
)
from .image_event import measured_peaks, write_table


def test_counts(aligned, run, workers, out):
    with np.load(aligned / "aligned.npz") as f:
        d = dict(f)
    with np.load(run / "coordinates.npz") as f:
        c = dict(f)
    x, y, t = c["east"], c["north"], c["time"]
    gx, gy = np.meshgrid(x, y)
    lat, lon = float(d["event_lat"]), float(d["event_lon"])
    coords = source_coordinates(lat, lon, gx.ravel(), gy.ravel())
    delays = differential_p_times(
        *coords,
        lat,
        lon,
        d["latitude"],
        d["longitude"],
        first_p_table(float(d["depth"]), "../data/restart/travel-times"),
        workers,
    )
    plat, plon = np.radians(d["latitude"]), np.radians(d["longitude"])
    # Chord distance has the same ordering as surface distance on a sphere.
    xyz = np.column_stack((np.cos(plat) * np.cos(plon), np.cos(plat) * np.sin(plon), np.sin(plat)))
    dist = cdist(xyz, xyz)
    full = np.load(run / "power.npy", mmap_mode="r").reshape(gx.size, len(t))
    fi, fp, valid = measured_peaks(full)
    fp = fp / np.nanmax(fp)
    meaningful = (valid == gx.size) & (fp >= 0.15) & (t >= 0)
    n = len(xyz)
    selected = [int(np.argmin(dist.sum(axis=1)))]
    nearest = dist[:, selected[0]].copy()
    for _ in range(1, n):
        nearest[selected] = -1
        j = int(np.argmax(nearest))
        selected.append(j)
        nearest = np.minimum(nearest, dist[:, j])
    # A tied pair of co-located stations keeps its own weight when both enter.
    rows = []
    for count in sorted({v for v in (25, 50, 75, 100, 150, 200, 300, 450, n) if v <= n}):
        subset = np.sort(selected[:count])
        if count == n:
            ci, cp = fi, fp
        else:
            closest = np.argmin(dist[:, subset], axis=1)
            closest[subset] = np.arange(count)
            weights = np.bincount(closest, weights=d["weight"], minlength=count)
            traces = np.ascontiguousarray(
                d["traces"][subset] * (weights / d["weight"][subset])[:, None], dtype=np.float32
            )
            cube = scan(
                traces, d["time"], np.ascontiguousarray(delays[:, subset]), t, c["windows"], workers
            )
            ci, cp, _ = measured_peaks(cube)
            cp = cp / np.nanmax(cp)
        separation = np.hypot(gx.ravel()[ci] - gx.ravel()[fi], gy.ravel()[ci] - gy.ravel()[fi])[
            meaningful
        ]
        peak = int(np.nanargmax(cp))
        ok = (t >= 0) & np.isfinite(cp) & np.isfinite(fp)
        rows.append(
            (
                count,
                int(meaningful.sum()),
                round(np.corrcoef(cp[ok], fp[ok])[0, 1], 5),
                t[peak],
                gx.ravel()[ci[peak]],
                gy.ravel()[ci[peak]],
                *np.round(np.percentile(separation, [50, 90, 100]), 2),
            )
        )
    write_table(
        out,
        (
            "stations",
            "full_array_source_times_above_15pct",
            "power_history_correlation",
            "strongest_time_s",
            "strongest_east_km",
            "strongest_north_km",
            "median_peak_shift_km",
            "p90_peak_shift_km",
            "max_peak_shift_km",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("aligned", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("--workers", type=int, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    test_counts(a.aligned, a.run, a.workers, a.output)
