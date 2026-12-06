"""
bp_stack.py - source grid, travel times, delay-and-sum stacking, beam power,
and the synthetic traces for the array response function (ARF).

What backprojection does (the whole method in five lines)
    1. Lay a horizontal grid of trial source points around the hypocenter.
    2. For each grid point g and station i compute how much later (or
       earlier) a P wave from g arrives than one from the hypocenter:
           dT(g,i) = tt(g -> i) - tt(hypocenter -> i)
    3. Shift every seismogram by dT and sum over stations: the "beam".
       P energy that really came from g adds up; energy from elsewhere
       does not.
    4. Square the beam and average over a short time window: "beam power".
    5. Repeat for every grid point and every source time tau.

Time convention
    Every trace is stored on a time axis with t = 0 at the predicted P
    arrival from the hypocenter (t = t0 + j*dt for sample j).  After the
    alignment shift is applied, t = 0 is where P energy radiated at the
    origin time from the hypocenter arrives.  So energy radiated at source
    time tau from grid point g is found at  t = tau + dT(g,i).

Inputs / outputs: see each function.
Assumptions: all grid points are at the hypocentral depth; a 1-D Earth
model (TauP) gives the travel times; depth phases are not modeled.
"""

from collections import ChainMap
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from scipy import signal

KM_PER_DEG = 111.19  # km per degree of arc on a 6371 km sphere
FLATTENING = 1.0 / 298.257223563  # WGS84 flattening of the Earth
GRID_BLOCK = 2000  # grid points handled in one array operation


# ----------------------------------------------------------------------
# Small signal tools
# ----------------------------------------------------------------------
def bandpass(x, dt, fmin, fmax, poles=4):
    """
    Zero-phase Butterworth band-pass filter along the last axis.

    Inputs:  x     array, time along the last axis
             dt    sample interval (s)
             fmin, fmax  corner frequencies (Hz)
             poles number of poles of one pass (the filter is run forward
                   and backward, so there is no phase shift)
    Output:  filtered array, same shape
    """
    sos = signal.butter(
        poles, [fmin, fmax], btype="bandpass", fs=1.0 / dt, output="sos"
    )
    return signal.sosfiltfilt(sos, x, axis=-1)


def hann_weights(length_s, dt):
    """
    Hann (cosine bell) weights for a running mean of about length_s seconds.
    The weights sum to 1.  The two zero end points of the textbook Hann
    window are left out, so every weight counts.  Returns [1.0] if the
    window is shorter than two samples (no smoothing).
    """
    n = int(round(length_s / dt)) + 1
    if n < 3:
        return np.array([1.0])
    if n % 2 == 0:
        n = n + 1  # odd length: the window is centered
    h = np.hanning(n + 2)[1:-1]
    return h / h.sum()


# ----------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------
def geocentric_lat(lat_deg):
    """
    Convert geographic latitude (what maps and catalogs use) to geocentric
    latitude. Use geocentric latitude to calculate epicentral distance in degrees.
    """
    return np.degrees(np.arctan((1.0 - FLATTENING) ** 2 * np.tan(np.radians(lat_deg))))


def dist_az(lat1, lon1, lat2, lon2):
    """
    Great-circle distance (deg) and azimuth (deg clockwise from north) from
    point 1 to point 2.  Inputs are geographic degrees and may be arrays
    (NumPy broadcasting applies).  Uses geocentric latitudes on a sphere.
    """
    p1 = np.radians(geocentric_lat(lat1))
    p2 = np.radians(geocentric_lat(lat2))
    dlon = np.radians(np.asarray(lon2) - np.asarray(lon1))
    # Haversine formula: accurate also for very short distances.
    a = np.sin((p2 - p1) / 2.0) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlon / 2.0) ** 2
    dist = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    az = np.arctan2(
        np.sin(dlon) * np.cos(p2),
        np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dlon),
    )
    return np.degrees(dist), np.degrees(az) % 360.0


def point_at(lat0, lon0, dist_deg, az_deg):
    """
    The inverse of dist_az: geographic latitude and longitude of the point
    at distance dist_deg and azimuth az_deg from (lat0, lon0).
    """
    p0 = np.radians(geocentric_lat(lat0))
    d = np.radians(dist_deg)
    az = np.radians(az_deg)
    p = np.arcsin(
        np.clip(np.sin(p0) * np.cos(d) + np.cos(p0) * np.sin(d) * np.cos(az), -1.0, 1.0)
    )
    dlon = np.arctan2(
        np.sin(az) * np.sin(d) * np.cos(p0), np.cos(d) - np.sin(p0) * np.sin(p)
    )
    lat = np.degrees(
        np.arctan(np.tan(p) / (1.0 - FLATTENING) ** 2)
    )  # back to geographic
    lon = lon0 + np.degrees(dlon)
    return lat, lon


def local_km(lat0, lon0, lat, lon):
    """
    Position of points (lat, lon) in km east (x) and north (y) of the
    reference point (lat0, lon0).  Good to a fraction of a percent over a
    few hundred km, which is enough for rupture length and speed.
    """
    d, az = dist_az(lat0, lon0, lat, lon)
    x = d * KM_PER_DEG * np.sin(np.radians(az))
    y = d * KM_PER_DEG * np.cos(np.radians(az))
    return x, y


def make_grid(ev_lat, ev_lon, half_width, step, bounds_km=None):
    """
    Grid of trial source points centered on the epicenter.

    Inputs:  ev_lat, ev_lon  epicenter (deg)
             half_width      half-width in degrees of latitude
             step            spacing in degrees of latitude
    Outputs: glat[n_g], glon[n_g]  coordinates of all grid points; point
                             number g = i_lat*n_lon + i_lon
             lat_vec[n_lat], lon_vec[n_lon]  the two axes

    The longitude step is step/cos(latitude) so that cells are square in km
    (as in the EarthScope code).  Longitudes are not wrapped at +-180, so
    they stay continuous for a grid that crosses the date line.
    """
    if abs(ev_lat) > 80.0:
        raise SystemExit(
            "STOP: epicenters poleward of 80 deg are not supported "
            "(the longitude spacing of the grid breaks down)."
        )
    extent = half_width * 111.195
    west, east, south, north = bounds_km or (-extent, extent, -extent, extent)
    dx = step * 111.195
    lat_vec = ev_lat + step * np.arange(np.floor(south / dx), np.ceil(north / dx) + 1)
    lon_step = step / np.cos(np.radians(ev_lat))
    lon_vec = ev_lon + lon_step * np.arange(np.floor(west / dx), np.ceil(east / dx) + 1)
    n_lat = len(lat_vec)
    n_lon = len(lon_vec)
    glat = np.repeat(lat_vec, n_lon)
    glon = np.tile(lon_vec, n_lat)
    return glat, glon, lat_vec, lon_vec


# ----------------------------------------------------------------------
# Travel times
# ----------------------------------------------------------------------
def tt_table(depth, model_name="iasp91", cache_dir=None):
    """Tabulate direct P at the hypocentral depth, every 0.25°.

    Stations span 30°–90° from the epicenter. The wider distance interval
    covers paths from trial sources away from the hypocenter. Where the
    model predicts no direct P, leave the travel time undefined. The array
    has no image at a trial source without direct P to every station.
    """
    import os
    from io import StringIO
    from pathlib import Path
    from federated import atomic

    if cache_dir is not None:
        fname = os.path.join(
            cache_dir, "tt_direct_P_%s_depth%.4fkm.txt" % (model_name, depth)
        )
        if os.path.exists(fname):
            table = np.loadtxt(fname)
            return table[:, 0], table[:, 1]
    from obspy.taup import TauPyModel

    model = TauPyModel(model=model_name)
    tab_dist = np.arange(12.0, 100.0 + 0.125, 0.25)
    tab_time = np.zeros(len(tab_dist))
    for j in range(len(tab_dist)):
        arrivals = model.get_travel_times(
            source_depth_in_km=depth,
            distance_in_degree=tab_dist[j],
            phase_list=["P"],
        )
        tab_time[j] = min((a.time for a in arrivals), default=np.nan)
    if cache_dir is not None:
        os.makedirs(cache_dir, exist_ok=True)
        output = StringIO()
        np.savetxt(
            output,
            np.column_stack([tab_dist, tab_time]),
            fmt=["%.2f", "%.17g"],
            header="distance(deg) first P time(s); model %s, depth %.2f km"
            % (model_name, depth),
        )
        atomic(Path(fname), output.getvalue().encode())
    return tab_dist, tab_time


def time_shifts(glat, glon, sta_lat, sta_lon, ev_lat, ev_lon, tab_dist, tab_time):
    """
    Differential travel times dT(g,i) = tt(grid point g, station i)
                                      - tt(hypocenter,   station i).

    dT is zero for the grid point on the epicenter.  Only these differences
    are used, so errors of the Earth model largely cancel.

    Outputs: dT[n_g, n_sta] (s, float32),
             dmin, dmax: smallest and largest grid-to-station distance (deg),
             so the caller can warn if they fall outside the table.
    """
    d_hypo, _ = dist_az(ev_lat, ev_lon, sta_lat, sta_lon)
    tt_hypo = np.interp(d_hypo, tab_dist, tab_time)
    delays = np.empty((len(glat), len(sta_lat)), dtype=np.float32)
    near, far = np.inf, 0.0
    for first in range(0, len(glat), 512):
        block = slice(first, first + 512)
        dist, _ = dist_az(
            glat[block, None], glon[block, None], sta_lat[None, :], sta_lon[None, :]
        )
        near, far = min(near, float(dist.min())), max(far, float(dist.max()))
        delays[block] = (
            np.interp(dist, tab_dist, tab_time, left=np.nan, right=np.nan) - tt_hypo
        )
    return delays, near, far


# ----------------------------------------------------------------------
# Station weights and trace normalization
# ----------------------------------------------------------------------
def station_weights(sta_lat, sta_lon, radius_km):
    """
    Weight of each station = 1 / (1 + number of OTHER stations within
    radius_km).  A tight cluster of n stations then counts about as much
    as one isolated station.  (EarthScope idea; their version gave a
    station with one neighbor the same weight as one with none.)
    """
    sta_lat, sta_lon = np.asarray(sta_lat), np.asarray(sta_lon)
    d, az = dist_az(
        sta_lat[:, None], sta_lon[:, None], sta_lat[None, :], sta_lon[None, :]
    )
    n_others = (d * KM_PER_DEG <= radius_km).sum(axis=1) - 1  # minus itself
    return 1.0 / (1.0 + n_others)


def weight_fractions(weight):
    """Fraction of total station weight, invariant to the units of user-supplied weights."""
    w = np.asarray(weight, dtype=float)
    if not np.isfinite(w).all() or np.any(w < 0) or not np.any(w > 0):
        raise ValueError("Station weights must be finite and have a positive total")
    if w.max() > np.finfo(float).max / len(w):
        w = w / w.max()
    return w / w.sum()


def normalize_traces(tr, t0, dt, shift, win_start, win_end, *, return_divisors=False):
    """
    Divide each trace by its largest absolute amplitude between win_start
    and win_end seconds after its aligned P time, so that every station
    has the same say in the stack regardless of site amplification.

    Inputs:  tr[n_sta, n_samp], t0, dt   traces and their time axis
             shift[n_sta]   alignment shift (s); aligned P is at t = shift
    Output:  normalized copy of tr (float32)
    """
    out = np.zeros(tr.shape, dtype=np.float32)
    divisors = np.zeros(len(tr))
    n_samp = tr.shape[1]
    for i in range(tr.shape[0]):
        j1 = int(round((win_start + shift[i] - t0) / dt))
        j2 = int(round((win_end + shift[i] - t0) / dt))
        j1 = max(0, j1)
        j2 = min(n_samp, j2)
        amp = np.abs(tr[i, j1:j2]).max()
        divisors[i] = amp
        if amp > 0.0:
            out[i] = tr[i] / amp
    return (out, divisors) if return_divisors else out


def normalization_window(
    tr,
    t0,
    dt,
    shift,
    win_start,
    t_max,
    t_smooth,
    peak_level=0.5,
    change=0.10,
    max_unstable=0.05,
):
    """
    Choose where the trace normalization window ends, from the data.

    Idea: every trace should be scaled by its amplitude of the first large
    arrival that all stations have in common, not by whatever is largest
    during the whole rupture.  That arrival is found in a stack of the
    aligned P waves.  The window must not end on the rising flank of a later
    arrival: there the largest amplitude of some traces, and with it their
    scale factor, would change a lot for a small change of the window length.

    Steps
      1. Cut every trace from win_start to t_max (s after its aligned P) and
         take absolute values.  Scale each by its largest value so that no
         station dominates, average over the stations, and smooth with a
         Hann window of t_smooth seconds: the "P-wave stack".
      2. Early large peak: the first local maximum of that stack after P
         that reaches peak_level (half) of the largest value of the stack.
      3. For every possible window end T after that peak (steps of 0.5 s):
         a trace counts as "unstable" if its largest amplitude in the window
         grows by more than `change` (10%) when the end moves from
         T - t_smooth/2 to T + t_smooth/2.
      4. Take the earliest T at which no more than max_unstable (5%) of the
         traces are unstable.  If there is no such T, take the T with the
         fewest unstable traces.

    peak_level, change and max_unstable are empirical tolerances.

    Inputs:  tr[n_sta, n_samp], t0, dt   traces and their time axis
             shift[n_sta]   alignment shift (s); aligned P is at t = shift
             win_start      start of the window (s after P, e.g. -5)
             t_max          latest allowed window end (s after P)
             t_smooth       smoothing length (s); the beam power window
    Outputs: win_end (s after aligned P), and a dictionary with
             t_peak        time of the early large peak (s after P)
             frac_unstable fraction of unstable traces at win_end
             t, stack      the P-wave stack, for plotting
             t_cand, frac  window ends tried and their unstable fraction
    """
    n_sta, n_samp = tr.shape
    half = 0.5 * t_smooth
    # Samples of the common window; it must fit into every shifted trace.
    j_start = np.rint((win_start + shift - t0) / dt).astype(int)
    n_w = int(round((t_max + half - win_start) / dt)) + 1
    n_w = min(n_w, n_samp - int(j_start.max()))
    t = win_start + dt * np.arange(n_w)
    a = np.zeros((n_sta, n_w))
    for i in range(n_sta):
        a[i] = np.abs(tr[i, j_start[i] : j_start[i] + n_w])
    # Largest amplitude so far, for every window end.
    run_max = np.maximum.accumulate(a, axis=1)
    run_max = np.maximum(run_max, 1.0e-30)

    # 1. P-wave stack.
    stack = (a / run_max[:, -1:]).mean(axis=0)
    h = hann_weights(t_smooth, dt)
    stack = np.convolve(stack, h, mode="same")

    # 2. First local maximum after P that reaches peak_level of the largest.
    j0 = int(round((0.0 - win_start) / dt))
    j_last = int(round((t_max - win_start) / dt))
    j_last = min(j_last, n_w - 1 - int(round(half / dt)))
    s = stack[j0 : j_last + 1]
    level = peak_level * s.max()
    j_peak = j0 + int(np.argmax(s))
    for j in range(1, len(s) - 1):
        if s[j] >= level and s[j] >= s[j - 1] and s[j] > s[j + 1]:
            j_peak = j0 + j
            break
    t_peak = t[j_peak]

    # 3. Unstable fraction for every candidate window end.
    n_half = int(round(half / dt))
    step = max(1, int(round(0.5 / dt)))
    j_cand = np.arange(j_peak + n_half, j_last + 1, step)
    if len(j_cand) == 0:
        j_cand = np.array([j_last])
    growth = run_max[:, j_cand + n_half] / run_max[:, j_cand - n_half]
    frac = (growth > 1.0 + change).mean(axis=0)

    # 4. Earliest stable end, else the most stable one.
    ok = np.where(frac <= max_unstable)[0]
    k = ok[0] if len(ok) > 0 else int(np.argmin(frac))
    info = {
        "t_peak": float(t_peak),
        "frac_unstable": float(frac[k]),
        "t": t,
        "stack": stack / stack.max(),
        "t_cand": t[j_cand],
        "frac": frac,
    }
    return float(t[j_cand[k]]), info


# ----------------------------------------------------------------------
# Stacking
# ----------------------------------------------------------------------
def beam_axis(t_start, t_end, dt_beam, t_win, t_avg):
    """
    Time axis (s) on which the beam is computed.  It is longer than the
    requested span by half of the two smoothing windows at each end, so
    that the smoothed result is complete between t_start and t_end.
    """
    pad = 0.5 * (t_win + t_avg) + dt_beam
    n_pad = int(np.ceil(pad / dt_beam))
    n = int(round((t_end - t_start) / dt_beam)) + 1
    return t_start + dt_beam * np.arange(-n_pad, n + n_pad)


from numba import njit, prange


@njit(inline="always")
def add_station_times(linear, signed, trace, root_trace, offset, weight, step):
    """Add one station to successive times at one trial source.

    The fractional delay is fixed for this station and source. Here step is
    the number of trace samples per beam sample. A 50 Hz record and
    0.26 s stack sampling interval give step = 13. Trim the work to times for which the
    two neighboring trace samples exist. Interpolate between them to obtain one
    amplitude per station and time slice. Beginning each view at its first valid
    sample allows the compiler to update adjacent time slices together.
    """
    start = int(np.floor(offset))
    fraction = np.float32(offset - start)
    w0 = weight * (1 - fraction)
    w1 = weight * fraction
    first = max(0, (-start + step - 1) // step)
    end = min(len(linear), (len(trace) - 2 - start) // step + 1)
    if first >= end:
        return
    first_sample = start + first * step
    data = trace[first_sample:]
    root = root_trace[first_sample:]
    linear = linear[first:end]
    signed = signed[first:end]
    for i in range(end - first):
        j = i * step
        linear[i] += w0 * data[j] + w1 * data[j + 1]
        signed[i] += w0 * root[j] + w1 * root[j + 1]


@njit(parallel=True, cache=True)
def add_shifted_seismograms(traces, roots, offsets, weights, step, n_time):
    """Sum stations in their original order at each independent source location.

    Numba compiles the time loop for the common one- and two-sample strides.
    With a known stride the CPU can load several adjacent times in one vector
    instruction. Other integer strides use the same interpolation formula.
    prange distributes source grid points among the CPU threads assigned here.
    """
    n_grid, n_station = offsets.shape
    linear = np.zeros((n_grid, n_time), np.float32)
    signed = np.zeros((n_grid, n_time), np.float32)
    for g in prange(n_grid):
        for station in range(n_station):
            if step == 2:
                add_station_times(linear[g], signed[g], traces[station], roots[station],
                                  offsets[g, station], weights[station], 2)
            elif step == 1:
                add_station_times(linear[g], signed[g], traces[station], roots[station],
                                  offsets[g, station], weights[station], 1)
            else:
                add_station_times(linear[g], signed[g], traces[station], roots[station],
                                  offsets[g, station], weights[station], step)
    return linear, signed


def trace_phases(traces, step):
    """Group samples by their position within one stack sampling interval for sequential reads."""
    padded = np.pad(traces, ((0, 0), (0, -traces.shape[1] % step)))
    phases = padded.reshape(len(traces), -1, step).transpose(0, 2, 1)
    return np.ascontiguousarray(phases)


@njit(parallel=True, cache=True)
def nearest_beams(traces, roots, offsets, weights, step, n_time, root_only=False):
    """Sum one observed amplitude per station at each trial location and time slice.

    Round the MCCC-corrected arrival time to the closest trace sample. Exact
    half-sample ties take the later sample. At 50 Hz, successive 0.26 s
    regional beams read every thirteenth sample. Those samples are contiguous
    in memory. Different trial source locations run on separate CPU threads.
    """
    linear = np.zeros((len(offsets), 0 if root_only else n_time), np.float32)
    signed = np.zeros((len(offsets), n_time), np.float32)
    n_samples = traces.shape[2] * step
    for g in prange(len(offsets)):
        for s in range(traces.shape[0]):
            start = int(np.floor(offsets[g, s] + 0.5))
            first = max(0, (-start + step - 1) // step)
            end = min(n_time, (n_samples - 1 - start) // step + 1)
            if first >= end:
                continue
            sample = start + first * step
            phase = sample % step
            j = sample // step
            data = traces[s, phase, j:]
            root = roots[s, phase, j:]
            lin = linear[g, first:end]
            sig = signed[g, first:end]
            weight = np.float64(weights[s])
            if not root_only:
                for k in range(end - first):
                    lin[k] += weight * data[k]
            for k in range(end - first):
                sig[k] += weight * root[k]
    return linear, signed


@njit(parallel=True, cache=True)
def point_source_beams(pulse, root_pulse, offsets, weights, step, n_time, first, last, root_only=False):
    """Form a nearest-sample array response from one filtered point-source pulse.

    At a trial source, stations with the same rounded P delay read exactly
    the same synthetic sample at every time slice. Sum their original station
    weights, then add one shifted pulse with that total weight. Keep both the
    linear pulse and its signed root. Leading and trailing zeros contribute
    no power. Each grid point has its own distribution of station delays.
    """
    linear = np.zeros((len(offsets), 0 if root_only else n_time), np.float32)
    signed = np.zeros((len(offsets), n_time), np.float32)
    for g in prange(len(offsets)):
        starts = np.floor(offsets[g] + 0.5).astype(np.int64)
        earliest = starts.min()
        total_weight = np.zeros(starts.max() - earliest + 1, np.float64)
        for station in range(len(starts)):
            total_weight[starts[station] - earliest] += weights[station]
        for delay_bin in range(len(total_weight)):
            weight = total_weight[delay_bin]
            if weight == 0.:
                continue
            start = earliest + delay_bin
            begin = max(0, (first - start + step - 1) // step)
            end = min(n_time, (last - start) // step + 1)
            if begin >= end:
                continue
            sample = start + begin * step
            phase, j = sample % step, sample // step
            data, root = pulse[phase, j:], root_pulse[phase, j:]
            lin, sig = linear[g, begin:end], signed[g, begin:end]
            if not root_only:
                for k in range(end - begin):
                    lin[k] += weight * data[k]
            for k in range(end - begin):
                sig[k] += weight * root[k]
    return linear, signed


def prepare_stack_traces(tr, dt, weight, tau, nroot, sampling="interpolated"):
    """Take signed Nth roots of the normalized amplitudes before applying station weights.

    A station's coefficient in the root sum is w/sum(w), just as in the linear
    sum. Restoring the Nth power is nonlinear. A lone station with normalized
    weight p and amplitude x contributes p*x linearly and p**N*x in isolation.
    """
    stride = (tau[1] - tau[0]) / dt
    if not np.isclose(stride, round(stride)) or stride < 0.9999:
        raise ValueError("Choose a stack sampling interval equal to an integer number of trace samples")
    # One trailing zero preserves an exact observation at the final sample.
    data = np.pad(np.ascontiguousarray(tr, dtype=np.float32), ((0, 0), (0, 1)))
    roots = np.ascontiguousarray(np.sign(data) * abs(data) ** (1.0 / nroot), dtype=np.float32)
    weights = np.asarray(weight_fractions(weight), dtype=np.float32)
    step = int(round(stride))
    if sampling == "nearest":
        return trace_phases(data, step), trace_phases(roots, step), weights, step
    if sampling != "interpolated":
        raise ValueError("Choose nearest or interpolated trace samples")
    return data, roots, weights, step


@njit(parallel=True, cache=True)
def interpolate_signed_roots(roots, offsets, weights, step, n_time):
    """Sum only the signed roots at the fractional delay of each station."""
    out = np.zeros((len(offsets), n_time), np.float32)
    for g in prange(len(offsets)):
        for station in range(len(roots)):
            offset = offsets[g, station]
            start = int(np.floor(offset))
            fraction = np.float32(offset - start)
            weights0 = weights[station] * (1 - fraction)
            weights1 = weights[station] * fraction
            first = max(0, (-start + step - 1) // step)
            end = min(n_time, (roots.shape[1] - 2 - start) // step + 1)
            for i in range(first, end):
                j = start + i * step
                out[g, i] += weights0 * roots[station, j] + weights1 * roots[station, j + 1]
    return out


def beams_on_grid(prepared, t0, dt, dT, shift, tau, nroot, sampling="interpolated", pulse_extent=None, root_only=False):
    """Read each trace at source time + MCCC correction + differential P time.

    Add the normalized amplitudes for the linear beam. For the Nth-root beam
    sum the signed roots and then restore the Nth power and the original sign.
    """
    data, roots, weights, step = prepared
    offsets = (dT.astype(np.float64) + shift + tau[0] - t0) / dt
    if pulse_extent is not None:
        linear, signed = point_source_beams(data[0], roots[0], offsets, weights, step, len(tau), *pulse_extent, root_only)
    elif sampling == "nearest":
        linear, signed = nearest_beams(data, roots, offsets, weights, step, len(tau), root_only)
    elif root_only:
        signed = interpolate_signed_roots(roots, offsets, weights, step, len(tau))
    else:
        linear, signed = add_shifted_seismograms(data, roots, offsets, weights, step, len(tau))
    restored = np.sign(signed) * abs(signed) ** nroot
    return (restored,) if root_only else (linear, restored)


def stack_beams(tr, t0, dt, dT, shift, weight, tau, nroot):
    """Return the linear and signed Nth-root beams at each source time and grid point."""
    prepared = prepare_stack_traces(tr, dt, weight, tau, nroot)
    return beams_on_grid(prepared, t0, dt, dT, shift, tau, nroot)


def beam_power(beam, tau, t_start, t_end, dt_out, t_win, t_avg, *, beam_interval=None):
    """
    Turn beams into beam power and sample it every dt_out seconds.

    Steps:  1. square the beam (once; the EarthScope code squares twice);
            2. running Hann-weighted mean over t_win seconds: beam power;
            3. running Hann-weighted mean over t_avg seconds ("frame
               averaging", skipped if t_avg = 0);
            4. keep the samples at t_start, t_start+dt_out, ..., t_end.

    Inputs:  beam[n_g, n_tau], tau[n_tau] (from beam_axis)
    Outputs: tau_out[n_out], power[n_g, n_out] after step 3,
             power_raw[n_g, n_out] after step 2 only
    """
    # A short replay uses the exact interval from the complete event, so a
    # half-integer Hann window rounds to the same number of samples.
    dt_beam = tau[1] - tau[0] if beam_interval is None else beam_interval
    p = beam * beam
    h_win = hann_weights(t_win, dt_beam).astype(np.float32)
    p = signal.fftconvolve(p, h_win[None, :], mode="same", axes=1).clip(min=0)
    if t_avg > 0.0:
        h_avg = hann_weights(t_avg, dt_beam).astype(np.float32)
        p_avg = signal.fftconvolve(p, h_avg[None, :], mode="same", axes=1).clip(min=0)
    else:
        p_avg = p
    n_out = int(round((t_end - t_start) / dt_out)) + 1
    tau_out = t_start + dt_out * np.arange(n_out)
    # A labelled output second can fall between time slices. Interpolate the
    # smoothed power so every array reports at the same origin-relative times.
    sample = (tau_out - tau[0]) / dt_beam
    left = np.clip(np.floor(sample).astype(int), 0, len(tau) - 1)
    right = np.minimum(left + 1, len(tau) - 1)
    frac = (sample - left).astype(np.float32)

    def at_source_times(field):
        return field[:, left] + frac * (field[:, right] - field[:, left])

    return tau_out, at_source_times(p_avg), at_source_times(p)


def stack(
    tr,
    t0,
    dt,
    dT,
    shift,
    weight,
    t_start,
    t_end,
    dt_beam,
    dt_out,
    nroot,
    t_win,
    t_avg,
    save_unsmoothed=False,
    sampling="interpolated",
    point_source=False,
    root_only=False,
):
    """
    Complete stacking for one array: beams, then beam power, for both the
    linear and the Nth-root stack.

    Output: dictionary with
        tau[n_out]               output source times (s)
        lin[n_g, n_out]          frame-averaged beam power, linear stack
        root[n_g, n_out]         frame-averaged beam power, Nth-root stack
        lin_raw, root_raw        the same before frame averaging
    The values are raw (not normalized); divide by the maximum for display.
    """
    tau = beam_axis(t_start, t_end, dt_beam, t_win, t_avg)
    n_out = int(round((t_end - t_start) / dt_out)) + 1
    # Allocate only the reported times for the entire grid. Each block of
    # full-rate beams is discarded once its power has been averaged in time.
    keys = ("root",) if root_only else ("lin", "root")
    out = {k: np.empty((len(dT), n_out), np.float32) for k in keys}
    if save_unsmoothed:
        for key in keys:
            out[key + "_raw"] = np.empty((len(dT), n_out), np.float32)
    # A point outside the direct-P branch for any station cannot be compared
    # with the same array. Keep a coverage mask and zero power there.
    valid = np.isfinite(dT).all(axis=1)
    out["direct_p"] = valid
    pulse_extent = None
    if point_source:
        if sampling != "nearest" or len(tr) != 1 or len(weight) != dT.shape[1]:
            raise ValueError("A point-source scan needs one pulse and one observed weight per station")
        nonzero = np.flatnonzero(tr[0])
        pulse_extent = (int(nonzero[0]), int(nonzero[-1])) if len(nonzero) else (0, -1)
    prepared = prepare_stack_traces(tr, dt, weight, tau, nroot, sampling)
    for first in range(0, len(dT), 256):
        block = slice(first, first + 256)
        delays = dT[block]
        if not valid[block].all():
            delays = delays.copy()
            delays[~valid[block]] = 0
        beams = beams_on_grid(prepared, t0, dt, delays, shift, tau, nroot, sampling, pulse_extent, root_only)
        for key, beam in zip(keys, beams, strict=True):
            beam[~valid[block]] = 0
            out["tau"], out[key][block], raw = beam_power(
                beam, tau, t_start, t_end, dt_out, t_win, t_avg
            )
            if save_unsmoothed:
                out[key + "_raw"][block] = raw
    return out


# ----------------------------------------------------------------------
# Array response function (ARF)
# ----------------------------------------------------------------------
def arf_traces(n_sta, n_samp, t0, dt, tri_width, fmin, fmax):
    """
    Synthetic traces for the array response function: what the array would
    record from a point source at the hypocenter at the origin time.

    Every station gets the same pulse, a triangle of unit height and base
    width tri_width seconds centered on t = 0 (a single-sample spike if
    tri_width = 0), filtered with the same band-pass as the data.  The
    traces are then stacked exactly like data (same stations, weights,
    grid and windows), with zero alignment shifts.  The image that comes
    out shows the smearing caused by the array geometry alone.

    Output: traces[n_sta, n_samp] (float32)
    """
    t = t0 + dt * np.arange(n_samp)
    if tri_width > 0.0:
        pulse = np.maximum(0.0, 1.0 - np.abs(t) / (0.5 * tri_width))
    else:
        pulse = np.zeros(n_samp)
        pulse[int(round(-t0 / dt))] = 1.0
    pulse = bandpass(pulse, dt, fmin, fmax)
    return np.tile(pulse.astype(np.float32), (n_sta, 1))


def point_source_footprint(delays, origin_delays, valid, weights, dt, beam_step, band, triangle_width, nroot):
    """Image a common band-limited hypocentral pulse with the observed weights.

    Integrate the squared signed Nth-root beam over the complete pulse at
    each trial location. Removing the common delay at each grid point only
    translates that pulse in time. This compares spatial resolution with the
    source time free. Store one integrated power per point.
    """
    half_length = int(np.ceil(max(8 / band[0], triangle_width) / dt))
    t0 = -half_length * dt
    pulse = arf_traces(1, 2 * half_length + 1, t0, dt, triangle_width, *band)
    tau = np.array([0., beam_step])
    prepared = prepare_stack_traces(pulse, dt, weights, tau, nroot, "nearest")
    extent = (0, pulse.shape[1] - 1)
    response = np.zeros(len(delays))
    for start in range(0, len(delays), 256):
        idx = np.flatnonzero(valid[start:start+256]) + start
        if not len(idx):
            continue
        relative = delays[idx].astype(float) - origin_delays
        relative -= relative.mean(axis=1, keepdims=True)
        half_steps = int(np.ceil((abs(t0) + np.max(abs(relative))) / beam_step))
        tau = np.arange(-half_steps, half_steps + 1) * beam_step
        (beam,) = beams_on_grid(prepared, t0, dt, relative, 0., tau, nroot,
                                "nearest", extent, root_only=True)
        response[idx] = np.sum(beam * beam, axis=1, dtype=float) * beam_step
    return response


def add_relative_power(total, key, field):
    """Add one equally weighted array to a regional sum without a full grid-sized copy."""
    if key not in total:
        total[key] = np.zeros_like(field)
    maximum = field.max()
    if maximum > 0:
        for i in range(0, len(field), 4096):
            total[key][i : i + 4096] += field[i : i + 4096] / maximum


def normalize_regional_sum(field, coverage):
    """Normalize the sum over trial sources having direct P at every contributing array."""
    field[~coverage] = 0.0
    maximum = field.max()
    if maximum > 0:
        field /= maximum


@contextmanager
def array_products(directory, name, power=None):
    """Read one array. Rebuild full power grids in RAM only for an explicit replay.

    A plotting file contains station traces, travel times, peak histories and
    selected maps. For a movie use power="root". Use "arf_root" to recover
    missing point-source snapshots, or "both" for both stack orders.
    Historical cube files already contain the full grids.
    """
    import json

    if power not in (None, "root", "arf_root", "both"):
        raise ValueError(
            "Choose root, arf_root, both, or omit power to read only the stored products"
        )
    directory = Path(directory)
    path = directory / ("plot_" + name + ".npz")
    if not path.is_file():
        with np.load(directory / ("cube_" + name + ".npz")) as archive:
            yield archive
        return
    with np.load(path) as archive:
        lat, lon = archive["lat_vec"], archive["lon_vec"]
        grid = {"glat": np.repeat(lat, len(lon)), "glon": np.tile(lon, len(lat))}
        if power is not None:
            state = json.loads((directory / "render-state.json").read_text())
            ev, par = state["ev"], state["par"]
            if par.get("root_only") and power == "both":
                power = "root"
            if name == "COMBINED":
                keys = {"arf_root": ("arf_root",), "root": ("root", "arf_root"),
                        "both": ("lin", "root", "arf_lin", "arf_root")}[power]
                for member in state["combined"]["members"]:
                    with array_products(directory, member, power=power) as regional:
                        for k in keys:
                            add_relative_power(grid, k, regional[k])
                coverage = archive["direct_p"]
                for k in keys:
                    normalize_regional_sum(grid[k], coverage)
                yield ChainMap(grid, archive)
                return
            res = next(row for row in state["arrays"] if row["name"] == name)
            tr = archive["beam_traces"]
            t0, dt = float(archive["beam_t0"]), float(archive["tr_dt"])
            delay = time_shifts(
                grid["glat"],
                grid["glon"],
                archive["used_lat"],
                archive["used_lon"],
                ev["lat"],
                ev["lon"],
                archive["tt_dist"],
                archive["tt_seconds"],
            )[0]
            shift, weight = archive["used_shift"], archive["beam_weight"]
            nearest = par["sampling"] == "nearest"
            pulse = arf_traces(
                1 if nearest else len(shift),
                tr.shape[1],
                t0,
                dt,
                par["tri_width"],
                res["fmin"],
                res["fmax"],
            )
            synthetic_shift = np.zeros_like(shift)
            if "calibration_coefficients" in archive:
                from sebp import apply_coefficients

                synthetic_shift = -apply_coefficients(
                    delay,
                    grid["glat"],
                    grid["glon"],
                    ev,
                    archive["calibration_center"],
                    archive["calibration_coefficients"],
                )
            inputs = [("arf_", pulse, synthetic_shift)]
            if power != "arf_root":
                inputs.insert(0, ("", tr, shift))
            for prefix, samples, statics in inputs:
                scan = stack(
                    samples,
                    t0,
                    dt,
                    delay,
                    statics,
                    weight,
                    par["t_start"],
                    par["t_end"],
                    res["dt_beam"],
                    1.0,
                    par["nroot"],
                    res["t_win"],
                    par["t_avg"],
                    sampling=par["sampling"],
                    point_source=bool(prefix) and nearest,
                    root_only=power != "both",
                )
                grid[prefix + "root"] = scan["root"]
                if power == "both":
                    grid[prefix + "lin"] = scan["lin"]
                del scan
        yield ChainMap(grid, archive)
