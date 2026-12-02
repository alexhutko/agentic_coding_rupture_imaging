"""Backproject direct P waves onto a horizontal grid at hypocentral depth.

Start with one filtered seismogram per station, aligned so the hypocentral P
arrives at zero. For a trial source 20 km closer to a station, the predicted
P comes earlier. Read an *earlier* sample of that station's seismogram when
testing the trial source. Repeat for all stations, then sum the signed square
roots of the samples. Agreement in sign and phase makes the sum large.

The output is one relative beam-power map at each source time. Each grid
point has an independent calculation, so different CPU cores can evaluate
different source positions without changing the order of the station sum.
"""

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads
from obspy.taup import TauPyModel
from pyproj import Geod

GEOD = Geod(ellps="WGS84")
KM_PER_DEGREE = math.pi * 6371.0 / 180.0


def first_p_table(depth, folder):
    """Tabulate the first iasp91 P at a fixed depth. Angles are in degrees, times in seconds."""
    from .fdsn import exclusive

    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f"iasp91-P-{depth:.6f}-v1.npz"
    with exclusive(path.with_suffix(".lock")):
        if not path.exists():
            model = TauPyModel(model="iasp91")
            angles = np.arange(15, 100.01, 0.2)
            seconds = []
            for angle in angles:
                arrivals = model.get_travel_times(depth, angle, phase_list=["P"])
                seconds.append(arrivals[0].time if arrivals else np.nan)
            np.savez(path, degrees=angles, seconds=seconds)
    with np.load(path) as table:
        return table["degrees"], table["seconds"]


def source_coordinates(latitude, longitude, east_km, north_km):
    """Place trials on WGS84 using epicentral azimuth and distance in kilometres."""
    east, north = np.broadcast_arrays(east_km, north_km)
    lon, lat, _ = GEOD.fwd(
        np.full(east.shape, longitude),
        np.full(east.shape, latitude),
        np.degrees(np.arctan2(east, north)),
        1000 * np.hypot(east, north),
    )
    return lat, lon


def differential_p_times(
    source_lat, source_lon, event_lat, event_lon, stations_lat, stations_lon, table, workers=1
):
    """Return T(trial, station) minus T(hypocenter, station), in seconds.

    Like EarthScope, convert WGS84 geodesic lengths to spherical degrees
    before consulting iasp91. Interpolate between tabulated first arrivals.
    An unavailable direct P remains missing. Every receiver spans every
    trial in a single row before the matrix is transposed for the scan.
    """
    angles, seconds = table

    def arrivals(lat, lon, receiver_lat, receiver_lon):
        _, _, metres = GEOD.inv(
            lon, lat, np.full(np.shape(lat), receiver_lon), np.full(np.shape(lat), receiver_lat)
        )
        return np.interp(
            metres / (1000 * KM_PER_DEGREE), angles, seconds, left=np.nan, right=np.nan
        )

    def for_station(receiver):
        rlat, rlon = receiver
        return arrivals(source_lat, source_lon, rlat, rlon) - arrivals(
            event_lat, event_lon, rlat, rlon
        )

    with ThreadPoolExecutor(max_workers=workers) as pool:
        delays = list(pool.map(for_station, zip(stations_lat, stations_lon)))
    return np.ascontiguousarray(np.asarray(delays).T)


def hann_average(seconds, dt):
    """A symmetric Hann with unit sum keeps a constant power trace constant."""
    half = max(1, round(seconds / (2 * dt)))
    window = np.hanning(2 * half + 1)
    return window / window.sum()


# Numba translates the explicit numerical loops below into machine code.
# prange distributes independent trial positions across the requested CPU
# threads. cache=True saves the compiled code for later events on this host.
@njit(parallel=True, cache=True)
def backproject(
    traces,
    delays,
    first_sample,
    sample_dt,
    source_start,
    source_step,
    frame_count,
    steps_per_frame,
    smoothing,
    root,
):
    """Compute the relative beam-power history at each trial source.

    traces[station, sample] contains weighted velocity on a common P clock.
    delays[trial, station] is the extra P travel time in seconds. For each
    requested source time t read the trace at t + delay by interpolation.
    Sum the signed square roots (or amplitudes, for root=1) across stations.
    Square the sum, average over the two centered Hann windows combined in
    'smoothing', and square that average for the EarthScope root-two power.
    A frame needs a complete smoothing window at every station. Missing
    samples invalidate that trial and time rather than silently changing N.
    """
    ntrial, nstation = delays.shape
    half = len(smoothing) // 2
    nbeam = (frame_count - 1) * steps_per_frame + 1 + 2 * half
    stride = round(source_step / sample_dt)
    power = np.full((ntrial, frame_count), np.nan, dtype=np.float32)
    for trial in prange(ntrial):
        beam = np.zeros(nbeam, dtype=np.float64)
        first_valid, past_valid = 0, nbeam
        for station in range(nstation):
            if not math.isfinite(delays[trial, station]):
                past_valid = 0
                break
            # A fractional shift is constant along the entire trace.
            start = (
                source_start - half * source_step + delays[trial, station] - first_sample
            ) / sample_dt
            integer = math.floor(start)
            fraction = start - integer
            lo = max(0, math.ceil(-integer / stride))
            hi = min(nbeam, (traces.shape[1] - 2 - integer) // stride + 1)
            first_valid, past_valid = max(first_valid, lo), min(past_valid, hi)
            for k in range(lo, hi):
                j = integer + stride * k
                amplitude = (1 - fraction) * traces[station, j] + fraction * traces[station, j + 1]
                if root == 2:
                    amplitude = math.copysign(math.sqrt(abs(amplitude)), amplitude)
                beam[k] += amplitude
        for k in range(first_valid, past_valid):
            beam[k] *= beam[k]
        for frame in range(frame_count):
            left = frame * steps_per_frame
            if left < first_valid or left + len(smoothing) > past_valid:
                continue
            average = 0.0
            for k in range(len(smoothing)):
                average += smoothing[k] * beam[left + k]
            power[trial, frame] = average * average if root == 2 else average
    return power


def scan(traces, sample_times, delays, source_times, windows, workers, root=2, step=0.25):
    """Calculate power on the requested regularly spaced times. Times and windows are seconds."""
    dt = float(sample_times[1] - sample_times[0])
    frame_dt = float(source_times[1] - source_times[0])
    if root not in (1, 2) or workers < 1 or dt <= 0 or step <= 0 or frame_dt <= 0:
        raise ValueError("Positive sample intervals, worker count and root 1 or 2 required")
    if not (
        np.isclose(step / dt, round(step / dt))
        and np.isclose(frame_dt / step, round(frame_dt / step))
        and round(step / dt) >= 1
        and round(frame_dt / step) >= 1
    ):
        raise ValueError("Sampling must be an integer subdivision of each successive time interval")
    if (
        traces.shape != (delays.shape[1], len(sample_times))
        or not np.all(np.isfinite(traces))
        or not np.allclose(np.diff(sample_times), dt)
        or not np.allclose(np.diff(source_times), frame_dt)
    ):
        raise ValueError("The station dimensions and finite, uniformly sampled records must agree")
    smooth = np.convolve(hann_average(windows[0], step), hann_average(windows[1], step))
    set_num_threads(workers)
    return backproject(
        traces,
        delays,
        float(sample_times[0]),
        dt,
        float(source_times[0]),
        step,
        len(source_times),
        round(frame_dt / step),
        smooth,
        root,
    )
