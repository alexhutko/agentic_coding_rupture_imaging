"""Time identical scans on one or more CPUs; hash all grid values including missing cells.

Run each worker count in a separately limited job. The P times are calculated
once per run. Three warm scans reuse those times and the same immutable records.
One additional wall clock measures the first full calculation after import.
"""

import argparse
import hashlib
import time
from pathlib import Path

import numpy as np

from .backprojection import (
    differential_p_times,
    first_p_table,
    scan,
    source_coordinates,
)
from .image_event import write_table
from .reference_events import CASES


def benchmark(case, folder, workers, destination):
    _, (west, east, south, north, spacing, last) = CASES[case]
    with np.load(folder / "aligned.npz") as f:
        data = {k: f[k] for k in f.files}
    lat, lon = float(data["event_lat"]), float(data["event_lon"])
    gx, gy = np.meshgrid(
        np.arange(west, east + spacing, spacing), np.arange(south, north + spacing, spacing)
    )
    src = source_coordinates(lat, lon, gx.ravel(), gy.ravel())
    times = np.arange(-5, last + 0.01, 0.5)
    windows = (5.0, 10.0) if case == "palu" else (2.0, 4.0)
    table = first_p_table(float(data["depth"]), Path("../data/restart/travel-times"))
    t0 = time.monotonic()
    delays = differential_p_times(
        *src, lat, lon, data["latitude"], data["longitude"], table, workers
    )
    delay_s = time.monotonic() - t0
    scan(data["traces"], data["time"], delays[:1], times[:3], windows, workers)
    rows = []
    for repeat in range(1, 4):
        t = time.monotonic()
        cpu = time.process_time()
        power = scan(data["traces"], data["time"], delays, times, windows, workers)
        cpu = time.process_time() - cpu
        elapsed = time.monotonic() - t
        digest = hashlib.sha256(memoryview(power).cast("B")).hexdigest()
        rows.append(
            (
                case,
                str(data["array"]),
                workers,
                len(data["stations"]),
                gx.size,
                len(times),
                repeat,
                round(elapsed, 6),
                round(cpu, 6),
                round(delay_s, 6),
                round(time.monotonic() - t0, 6) if repeat == 1 else "",
                digest,
            )
        )
    write_table(
        destination,
        (
            "event",
            "array",
            "workers",
            "stations",
            "grid_points",
            "source_times",
            "repeat",
            "scan_wall_s",
            "scan_cpu_s",
            "compute_delays_wall_s",
            "first_delays_compile_scan_hash_s",
            "cube_sha256",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("aligned_folder", type=Path)
    p.add_argument("--workers", type=int, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    benchmark(a.case, a.aligned_folder, a.workers, a.output)
