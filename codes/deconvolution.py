"""Take the smearing of the array and of the time window out of a back-projection image.

The strongest source in the image is found. Its waveform is the stack of the P waves that
left that point at that time. Part of this waveform is subtracted from every seismogram,
the image is made again, and the search goes on until nothing strong is left. One source
smears into a stripe that moves across the map for many seconds, and the whole stripe goes
away with its waveform. What was removed, where and when, is the list of sources: a source
time function for every place.

Each source carries its agreement: the mean correlation of the stations with its waveform.
Sources on which the stations agree are confirmed far more often by arrays in other
directions, so the agreement decides which dots are kept.

The idea follows Yao, Shearer and Gerstoft (2012, GJI 190, 1152-1168), who removed the waveforms of
the strongest sources of the 2011 Tohoku earthquake from the seismograms one after another.

Tests with known ruptures and real arrays, and all the dials: guides/deconvolution.md.
"""

import numpy as np
from numba import njit

import bp_stack

KM = 111.195
DT = 0.1  # sampling of the seismograms used here (s)
STEP = 2  # the stack is computed at every second sample
WINDOW_S = 10.0  # length of the window in which power is averaged, as in the BP image
SHARE = 0.2  # part of the waveform that is removed each time
HALF_S = 3.0  # half length of the waveform that is removed (s)
LAG_S = 0.4  # largest extra time shift of one station for one source (s)
SEARCH_AGREEMENT = 0.35  # weaker agreement is passed over during the search
STOP = 0.03  # stop when the strongest source left is below this share of the first one
MOST_STATIONS = 150  # an evenly spread subset of larger arrays
MOST_SOURCES = 600
DOT_STRENGTH = 0.05  # a dot needs this share of the strongest one,
DOT_AGREEMENT = 0.70  # this mean correlation between the stations and the waveform,
DOT_NEARBY = 0.02  # and this share of the total strength within 1.5 smearing radii


@njit(cache=True, fastmath=True)
def stack(traces, weight, offset, cells, first, samples, out):
    """Weighted stack for each cell, at samples first[c] + k * STEP after the cell's own start."""
    stations, length = traces.shape
    for c in range(len(cells)):
        row = out[c]
        row[:] = 0.0
        for i in range(stations):
            a = int(np.floor(offset[cells[c], i] + 0.5)) + first[c]
            w, trace = weight[i], traces[i]
            for k in range(samples):
                m = a + k * STEP
                if 0 <= m < length:
                    row[k] += w * trace[m]


@njit(cache=True, fastmath=True)
def averaged_power(beam, taper, every, out):
    for c in range(beam.shape[0]):
        for q in range(out.shape[1]):
            a, v = q * every, 0.0
            for k in range(len(taper)):
                if a + k < beam.shape[1]:
                    v += taper[k] * beam[c, a + k] ** 2
            out[c, q] = v


def spread_stations(lat, lon, most):
    """Rows of `most` evenly spread stations, and the nearest of them for every station."""
    la, lo = np.radians(lat), np.radians(lon)
    xyz = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    if len(xyz) <= most:
        return np.arange(len(xyz)), np.arange(len(xyz))
    rows = [int(np.argmax(xyz @ xyz.mean(0)))]
    far = 1 - xyz @ xyz[rows[0]]
    while len(rows) < most:
        j = int(np.argmax(far))
        rows.append(j)
        far = np.minimum(far, 1 - xyz @ xyz[j])
    rows = np.array(sorted(rows))
    return rows, np.argmax(xyz @ xyz[rows].T, axis=1)


def taper():
    n = int(round(WINDOW_S / (DT * STEP))) + 1
    h = np.hanning(n + 2)[1:-1]
    return (h / h.sum()).astype("f4")


class Grid:
    """P times from every cell of a square map to every station, relative to the hypocenter."""

    def __init__(self, event, east, north, spacing, lat, lon, table):
        self.east = np.arange(np.ceil(east[0] / spacing), np.floor(east[1] / spacing) + 1) * spacing
        self.north = np.arange(np.ceil(north[0] / spacing), np.floor(north[1] / spacing) + 1) * spacing
        x, y = np.meshgrid(self.east, self.north)
        self.x, self.y, self.shape, self.spacing = x.ravel(), y.ravel(), x.shape, spacing
        cells = event["lat"] + self.y / KM, event["lon"] + self.x / KM / np.cos(np.radians(event["lat"]))
        delay = bp_stack.time_shifts(*cells, lat, lon, event["lat"], event["lon"], *table)[0].astype(float)
        self.valid = np.isfinite(delay).all(axis=1)
        self.delay = np.where(np.isfinite(delay), delay, 0.0)
        self.mean = self.delay.mean(axis=1)


def smearing_radius(event, lat, lon, weight, table, band):
    """Radius (km) of the circle with the area above half of the peak, for one point source."""
    from scipy.ndimage import label
    from scipy.signal import butter, sosfiltfilt

    grid = Grid(event, (-160, 160), (-160, 160), 5.0, lat, lon, table)
    pulse = np.zeros(4001)
    pulse[2000] = 1.0
    pulse = sosfiltfilt(butter(3, band, "bandpass", fs=1 / DT, output="sos"), pulse)
    pulse = np.cbrt(pulse[1900:2101:4] / abs(pulse).max())  # 0.4 s steps, third root as in the BP image
    center = int(np.argmin(np.hypot(grid.x, grid.y)))
    late = grid.delay - grid.mean[:, None]
    late = (late - late[center]) / (4 * DT)
    lags = np.arange(-12, 13)
    h = np.hanning(len(lags) + 2)[1:-1]
    power = np.zeros(len(grid.x))
    for lag, w in zip(lags, h / h.sum(), strict=True):
        at = np.floor(late + 0.5).astype(int) + len(pulse) // 2 + lag
        inside = (at >= 0) & (at < len(pulse))
        beam = (np.where(inside, pulse[np.clip(at, 0, len(pulse) - 1)], 0.0) * weight).sum(axis=1)
        power += w * beam**6
    top = (power >= 0.5 * power[center]).reshape(grid.shape)
    patch = label(top)[0]
    area = (patch == patch.flat[center]).sum() * grid.spacing**2
    return float(np.sqrt(area / np.pi))


def remove_sources(traces, start, shift, weight, grid, times):
    """Find the strongest source, subtract part of its waveform from the seismograms, and repeat.

    traces      aligned P seismograms [station, sample] at 10 Hz; `start` is the time of the first sample
                after the predicted P (s), `shift` the P time correction of each station (s)
    grid, times the map and the source times (s after the origin) that are searched
    Returns rows of east, north (km), time (s), strength, agreement.
    """
    residual = traces.copy()
    stations, length = residual.shape
    offset = (grid.delay + shift[None, :] - start) / DT
    h, every = taper(), int(round(1 / (DT * STEP)))
    samples = int(round((times[-1] - times[0]) / (DT * STEP))) + len(h)

    def image(cells, first, samples, seconds):
        beam = np.zeros((len(cells), samples), "f4")
        stack(residual, weight, offset, cells, first, samples, beam)
        power = np.zeros((len(cells), seconds), "f4")
        averaged_power(beam, h, every, power)
        return power

    cells = np.flatnonzero(grid.valid)
    power = np.zeros((len(grid.x), len(times)), "f4")
    for a in range(0, len(cells), 512):
        some = cells[a:a + 512]
        first = np.full(len(some), int(round((times[0] - WINDOW_S / 2) / DT)))
        power[some] = image(some, first, samples, len(times))
    # Cells where nothing is ever seen are left out. This saves most of the time.
    from scipy.ndimage import binary_dilation

    bright = (power.max(axis=1) > 0.02 * power.max()).reshape(grid.shape)
    cells = np.flatnonzero(grid.valid & binary_dilation(bright, iterations=2).ravel())
    off = np.ones(len(grid.x), bool)
    off[cells] = False
    power[off] = 0.0

    first_peak, found, passed_over = power.max(), [], 0
    half, lag = int(round(HALF_S / DT)), int(round(LAG_S / DT))
    window = np.sqrt(np.hanning(2 * half + 3)[1:-1])
    rows = np.arange(stations)[:, None]
    for _ in range(4 * MOST_SOURCES):
        if len(found) >= MOST_SOURCES:
            break
        j, k = np.unravel_index(int(np.argmax(power)), power.shape)
        strength = power[j, k]
        if strength < STOP * first_peak:
            break
        at = np.floor(offset[j] + times[k] / DT + 0.5).astype(int)[:, None] + np.arange(-half, half + 1)[None, :]
        if at.min() < 0 or at.max() >= length:
            power[j, k] = 0.0
            continue
        # Each station may move a little for this one source.
        guide = (weight @ residual[rows, at]) * window
        fit = np.array([(residual[rows, np.clip(at + q, 0, length - 1)] * guide).sum(axis=1) for q in range(-lag, lag + 1)])
        at = np.clip(at + (fit.argmax(axis=0) - lag)[:, None], 0, length - 1)
        part = residual[rows, at]
        beam = weight @ part
        wave = beam * window
        energy = np.sqrt((part * part * window).sum(axis=1) * (beam * beam * window).sum())
        agreement = float((weight * (part * window * beam).sum(axis=1) / np.maximum(energy, 1e-20)).sum())
        if agreement < SEARCH_AGREEMENT:
            near = np.hypot(grid.x - grid.x[j], grid.y - grid.y[j]) < 0.6 * grid.radius
            power[near, max(0, k - 1):k + 2] = 0.0
            passed_over += 1
            if passed_over >= 25:
                break
            continue
        passed_over = 0
        size = np.clip((part * wave).sum(axis=1) / max(float((wave * wave).sum()), 1e-20), 0.0, 3.0)
        np.subtract.at(residual, (rows, at), (SHARE * size[:, None] * wave[None, :]).astype("f4"))
        # Make the image again, only where the removed waveform takes part.
        when = times[k] + grid.mean[j] - grid.mean[cells]
        w0 = np.floor(when - HALF_S - WINDOW_S / 2 - 1 - times[0]).astype(int)
        seconds = int(np.ceil(2 * HALF_S + WINDOW_S + 3))
        first = np.round((times[0] + w0 - WINDOW_S / 2) / DT).astype(int)
        new = image(cells, first, (seconds - 1) * every + len(h), seconds)
        column = w0[:, None] + np.arange(seconds)[None, :]
        good = (column >= 0) & (column < power.shape[1])
        power[np.repeat(cells, seconds).reshape(good.shape)[good], column[good]] = new[good]
        left = power[j, k]
        found.append((grid.x[j], grid.y[j], times[k], max(strength - left, 0.0), agreement))
        if left >= 0.98 * strength:  # nothing that the stations share is left here
            power[j, max(0, k - 1):k + 2] = 0.0
    return np.array(found).reshape(-1, 5)


def dots(found, grid, times):
    """Merge the removed parts into dots: east, north, time, strength, agreement. Returns all and which to keep."""
    from scipy.ndimage import maximum_filter

    if not len(found):
        return np.zeros((0, 5)), np.zeros(0, bool)
    width = 1.3 * grid.radius / 2.355
    near = np.exp(-0.5 * ((grid.x[:, None] - found[:, 0]) ** 2 + (grid.y[:, None] - found[:, 1]) ** 2) / width**2)
    now = np.exp(-0.5 * ((found[:, 2][:, None] - times[None, :]) / 1.5) ** 2)
    cube = ((near * found[:, 3]) @ now).astype("f4")
    box = cube.reshape((*grid.shape, -1))
    inside = np.zeros(grid.shape, bool)
    inside[1:-1, 1:-1] = True
    peak = (box >= maximum_filter(box, size=(3, 3, 1), mode="constant")) & (box > STOP * cube.max()) & inside[:, :, None]
    y, x, t = np.nonzero(peak)
    j = y * grid.shape[1] + x
    east, north, time, strength = grid.x[j], grid.y[j], times[t], box[y, x, t] / cube.max()
    share = np.exp(-0.5 * ((east[:, None] - found[:, 0]) ** 2 + (north[:, None] - found[:, 1]) ** 2) / width**2
                   - 0.5 * ((time[:, None] - found[:, 2]) / 1.5) ** 2) * found[:, 3]
    agreement = share @ found[:, 4] / np.maximum(share.sum(axis=1), 1e-30)
    close = np.hypot(east[:, None] - east, north[:, None] - north) < 1.5 * grid.radius
    nearby = close @ strength / strength.sum()
    keep = (strength >= DOT_STRENGTH) & (agreement >= DOT_AGREEMENT) & (nearby >= DOT_NEARBY)
    return np.c_[east, north, time, strength, agreement], keep


def duration(mag):
    """Last source time that is searched (s)."""
    return float(np.clip(40 * 10 ** (0.5 * (mag - 7.0)), 45, 600))


def sources(event, traces, time, shift, weight, lat, lon, bounds, table, band=(0.25, 1.0)):
    """All steps for one array.

    event   lat, lon, depth, mag of the hypocenter
    traces  aligned P seismograms at 10 Hz [station, sample]; time: their time axis after the predicted P (s)
    bounds  west, east, south, north of the map (degrees)
    Returns a dictionary: dots (east, north, time, strength, agreement), keep, found, radius, spacing, stations.
    """
    weight = np.asarray(weight, float) / np.sum(weight)
    rows, nearest = spread_stations(lat, lon, MOST_STATIONS)
    weight = np.bincount(nearest, weight, len(rows))
    weight = (weight / weight.sum()).astype("f4")
    traces, shift, lat, lon = traces[rows].astype("f4"), shift[rows], lat[rows], lon[rows]
    radius = smearing_radius(event, lat, lon, weight, table, band)
    spacing = float(np.clip(round(radius / 2.5), 3, 12))
    west, east, south, north = bounds
    across = KM * np.cos(np.radians(event["lat"]))
    grid = Grid(event, ((west - event["lon"]) * across, (east - event["lon"]) * across),
                ((south - event["lat"]) * KM, (north - event["lat"]) * KM), spacing, lat, lon, table)
    grid.radius = radius
    end = min(time[-1] - shift.max() - grid.mean.max() - WINDOW_S / 2 - 1, duration(event["mag"]))
    times = np.arange(-5.0, end + 0.01, 1.0)
    found = remove_sources(traces, float(time[0]), shift, weight, grid, times)
    all_dots, keep = dots(found, grid, times)
    keep &= all_dots[:, 2] >= 0
    return dict(dots=all_dots, keep=keep, found=found, radius=radius, spacing=spacing, stations=len(rows))
