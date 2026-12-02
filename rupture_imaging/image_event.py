"""Calculate a backprojection image for one event and one receiver array.

Run separately for every available array. Input is aligned.npz and its station
ledger from prepare_seismograms. Outputs are a peak table, a grid convergence
test, an independent moving-source test and the local power cube for plotting.
"""

import argparse
import csv
import shutil
import time
from pathlib import Path

import numpy as np
from obspy.taup import TauPyModel
from scipy.signal import butter, sosfiltfilt

from .backprojection import (
    GEOD,
    KM_PER_DEGREE,
    differential_p_times,
    first_p_table,
    scan,
    source_coordinates,
)
from .reference_events import CASES
from .resolution import crossings
from .run_summary import process_usage


def write_table(path, header, rows):
    """Write one header row and decimal numbers that can be read by standard table tools."""
    with path.open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def inject_sources(data, targets):
    """Synthesize two separated P pulses from independently evaluated TauP times.

    Each record carries the measured station weight. The pulses are filtered
    in the observed passband and use the measured array geometry. The test
    has no station noise, unknown structure, or empirical delay error.
    """
    model = TauPyModel("iasp91")
    depth = float(data["depth"])

    def arrivals(lat, lon):
        result = []
        for rlat, rlon in zip(data["latitude"], data["longitude"]):
            metres = GEOD.inv(lon, lat, rlon, rlat)[2]
            phases = model.get_travel_times(
                depth, metres / (1000 * KM_PER_DEGREE), phase_list=["P"]
            )
            result.append(phases[0].time if phases else np.nan)
        return np.array(result)

    lat, lon = float(data["event_lat"]), float(data["event_lon"])
    reference = arrivals(lat, lon)
    t = np.arange(-75, 115.001, 0.05)
    wave = np.zeros((len(reference), len(t)))
    band = data["band"]
    frequency = np.sqrt(np.prod(band))
    for east, north, source_time, strength in targets:
        trial_lat, trial_lon = source_coordinates(lat, lon, float(east), float(north))
        extra = arrivals(trial_lat, trial_lon) - reference
        if not np.isfinite(extra).all():
            raise ValueError("No direct P to an injected source")
        angle = np.pi * frequency * (t[None, :] - source_time - extra[:, None])
        wave += strength * (1 - 2 * angle**2) * np.exp(-(angle**2))
    filter_ = butter(4, band, btype="bandpass", fs=20, output="sos")
    return t, np.ascontiguousarray(
        data["weight"][:, None] * sosfiltfilt(filter_, wave, axis=1), dtype=np.float32
    )


def measured_peaks(power):
    """Return the strongest finite grid point and power for each source time."""
    available = np.isfinite(power).sum(axis=0)
    indices = np.argmax(np.where(np.isfinite(power), power, -np.inf), axis=0)
    values = power[indices, np.arange(power.shape[1])]
    return indices, values, available


def motion_test(data, table, workers, windows, out):
    """Recover known off-grid source positions and times; measure the first pulse at half power."""
    targets = [(-13.3, 9.1, 10.0, 1.0), (23.1, -14.7, 38.0, 0.80)]
    time_in, traces = inject_sources(data, targets)
    axis = np.arange(-80.0, 82.0, 2)
    east, north = np.meshgrid(axis, axis)
    lat, lon = source_coordinates(
        float(data["event_lat"]), float(data["event_lon"]), east.ravel(), north.ravel()
    )
    delays = differential_p_times(
        lat,
        lon,
        float(data["event_lat"]),
        float(data["event_lon"]),
        data["latitude"],
        data["longitude"],
        table,
        workers,
    )
    times = np.arange(-1, 50.1, 0.5)
    cube = scan(traces, time_in, delays, times, windows, workers)
    index, peak, _ = measured_peaks(cube)
    output = []
    for x, y, t, _ in targets:
        choice = np.flatnonzero(abs(times - t) <= 8)
        k = choice[np.argmax(peak[choice])]
        row, col = np.unravel_index(index[k], east.shape)
        field = cube[:, k].reshape(east.shape)

        def width(a, v):
            w = crossings(a, v)
            return "open" if None in w else round(w[1] - w[0], 3)

        output.append(
            (
                x,
                y,
                t,
                east[row, col],
                north[row, col],
                times[k],
                round(np.hypot(east[row, col] - x, north[row, col] - y), 3),
                width(axis, field[row]),
                width(axis, field[:, col]),
                width(times[choice], cube[index[k], choice]),
            )
        )
    write_table(
        out / "moving-source.tsv",
        (
            "true_east_km",
            "true_north_km",
            "true_time_s",
            "recovered_east_km",
            "recovered_north_km",
            "recovered_time_s",
            "position_error_km",
            "east_west_half_power_width_km",
            "north_south_half_power_width_km",
            "fixed_cell_half_power_duration_s",
        ),
        output,
    )
    np.savez_compressed(
        out / "response.npz", east=axis, north=axis, time=times, power=cube.reshape(*east.shape, -1)
    )


def image_event(
    case,
    folder,
    out,
    workers,
    spacing=None,
    windows=None,
    tables=Path("../data/restart/travel-times"),
    control=True,
):
    started = time.monotonic()
    name, (west, east, south, north, default_spacing, last) = CASES[case]
    out.mkdir(parents=True, exist_ok=False)
    with np.load(folder / "aligned.npz") as f:
        data = {k: f[k] for k in f.files}
    lat0, lon0 = float(data["event_lat"]), float(data["event_lon"])
    spacing = spacing or default_spacing
    if spacing <= 0:
        raise ValueError("Grid interval must be positive")
    windows = windows or (
        (5.0, 15.0) if data["band"][0] < 0.1 else (5.0, 10.0) if case == "palu" else (2.0, 4.0)
    )
    x = np.arange(np.floor(west / spacing), np.ceil(east / spacing) + 1) * spacing
    y = np.arange(np.floor(south / spacing), np.ceil(north / spacing) + 1) * spacing
    grid_x, grid_y = np.meshgrid(x, y)
    source_lat, source_lon = source_coordinates(lat0, lon0, grid_x.ravel(), grid_y.ravel())
    times = np.arange(-5, last + 0.01, 0.5)
    table = first_p_table(float(data["depth"]), tables)
    t0 = time.monotonic()
    delays = differential_p_times(
        source_lat, source_lon, lat0, lon0, data["latitude"], data["longitude"], table, workers
    )
    travel_seconds = time.monotonic() - t0
    # Compile the kernel before measuring scan wall time. The total below
    # still includes startup, travel times, controls and writing the output.
    scan(data["traces"], data["time"], delays[:1], times[:3], windows, workers)
    t0 = time.monotonic()
    cpu0 = time.process_time()
    power = scan(data["traces"], data["time"], delays, times, windows, workers)
    cpu = time.process_time() - cpu0
    scan_seconds = time.monotonic() - t0
    index, peak, available = measured_peaks(power)
    if not np.isfinite(peak).any() or np.nanmax(peak) <= 0:
        raise ValueError("No valid common station window for this case")
    peak = peak / np.nanmax(peak)
    points = []
    for k, time_ in enumerate(times):
        if not available[k]:
            points.append((time_, *[""] * 7, 0))
            continue
        iy, ix = np.unravel_index(index[k], grid_x.shape)
        edge = iy in (0, len(y) - 1) or ix in (0, len(x) - 1)
        points.append(
            (
                time_,
                x[ix],
                y[iy],
                round(source_lat[index[k]], 5),
                round(source_lon[index[k]], 5),
                round(float(peak[k]), 7),
                round(np.hypot(x[ix], y[iy]), 2),
                int(edge),
                int(available[k]),
            )
        )
    write_table(
        out / "peaks.tsv",
        (
            "source_time_s",
            "east_km",
            "north_km",
            "latitude_deg",
            "longitude_deg",
            "relative_beam_power",
            "epicentral_distance_km",
            "on_map_edge",
            "finite_trial_count",
        ),
        points,
    )
    cube = power.reshape(len(y), len(x), -1)
    # All these subgrids share the epicenter and the same precomputed samples.
    # Re-evaluating them separately would return the same values.
    convergence = []
    selected = (times >= 0) & (peak >= 0.15) & (available == len(grid_x.ravel()))
    for mult in (2, 4):
        iy = np.flatnonzero(np.isclose(np.remainder(y, spacing * mult), 0))
        ix = np.flatnonzero(np.isclose(np.remainder(x, spacing * mult), 0))
        reduced = cube[iy[:, None], ix].reshape(-1, len(times))
        ci, cv, _ = measured_peaks(reduced)
        cy, cx = np.unravel_index(ci, (len(iy), len(ix)))
        dx = x[ix[cx]] - grid_x.ravel()[index]
        dy = y[iy[cy]] - grid_y.ravel()[index]
        ds = np.hypot(dx, dy)[selected]
        tk = int(np.nanargmax(cv))
        convergence.append(
            (
                spacing,
                spacing * mult,
                len(ds),
                *(np.round(np.percentile(ds, [50, 90, 100]), 2) if len(ds) else [""] * 3),
                times[tk],
                x[ix[cx[tk]]],
                y[iy[cy[tk]]],
            )
        )
    write_table(
        out / "grid-convergence.tsv",
        (
            "fine_km",
            "coarse_km",
            "source_times_above_15pct_full_coverage",
            "median_peak_shift_km",
            "p90_peak_shift_km",
            "max_peak_shift_km",
            "coarse_peak_time_s",
            "coarse_peak_east_km",
            "coarse_peak_north_km",
        ),
        convergence,
    )
    # The private cube keeps all trial locations at every half-second. Human
    # readable station, peak and recovery tables are the public numeric products.
    np.save(out / "power.npy", cube)
    np.savez(
        out / "coordinates.npz",
        east=x,
        north=y,
        time=times,
        event_lat=lat0,
        event_lon=lon0,
        name=name,
        band=data["band"],
        array=data["array"],
        windows=windows,
    )
    del delays, power, cube
    if control:
        motion_test(data, table, workers, windows, out)
    for f in ("stations.tsv", "input.txt", "station-qc.tsv", "excluded-stations.tsv"):
        if (folder / f).is_file():
            shutil.copyfile(folder / f, out / f)
    used = process_usage()
    ip = np.nanargmax(peak)
    write_table(
        out / "run.txt",
        ("measurement", "value"),
        [
            ("event", name),
            ("array", str(data["array"])),
            ("stations", len(data["stations"])),
            ("source grid interval (km)", spacing),
            ("trial source positions", len(source_lat)),
            ("source output interval (s)", 0.5),
            ("beam sample interval (s)", 0.25),
            ("centered Hann widths (s)", ",".join(map(str, windows))),
            ("workers", workers),
            ("P delay calculation wall seconds", round(travel_seconds, 3)),
            ("scan wall seconds", round(scan_seconds, 3)),
            ("scan CPU seconds", round(cpu, 3)),
            ("elapsed including controls and writes (s)", round(time.monotonic() - started, 3)),
            ("peak memory (bytes)", used["peak_memory_bytes"]),
            ("time of maximum power (s)", times[ip]),
            ("east of epicenter at maximum (km)", points[ip][1]),
            ("north of epicenter at maximum (km)", points[ip][2]),
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("aligned_folder", type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--grid-km", type=float)
    p.add_argument("--hann-seconds", type=float, nargs=2)
    p.add_argument("--tables", type=Path, default=Path("../data/restart/travel-times"))
    p.add_argument(
        "--skip-control",
        action="store_true",
        help="timing rerun only; a release needs the injection",
    )
    args = p.parse_args()
    image_event(
        args.case,
        args.aligned_folder,
        args.output,
        args.workers,
        args.grid_km,
        args.hann_seconds,
        args.tables,
        not args.skip_control,
    )
