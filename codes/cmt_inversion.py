"""Fit centroid positions, times and deviatoric moment tensors to absolute displacement.

For fixed centroids the seismogram is linear in five independent tensor
components. Solve those coefficients together; then change the centroid
locations and times and repeat. Keep whole stations out of the search for
tests of model order and prediction. Source coordinates are geographic,
tensors use the Global CMT up, south, east convention and moments are in N m.
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit
from scipy import signal
from scipy.linalg import solve
from scipy.optimize import minimize

from cmt_greens import UNIT_MOMENT

KM = 111.195
# (Mrr,Mtt,Mrt,Mrp,Mtp) with Mpp = -Mrr-Mtt.
MOMENT_METRIC = (
    np.array(
        [
            [2, 1, 0, 0, 0],
            [1, 2, 0, 0, 0],
            [0, 0, 2, 0, 0],
            [0, 0, 0, 2, 0],
            [0, 0, 0, 0, 2],
        ],
        dtype=float,
    )
    / 2
)


def moment(x):
    """Scalar moment from the Frobenius norm of a symmetric traceless tensor."""
    return np.sqrt(np.einsum("...i,ij,...j->...", x, MOMENT_METRIC, x)) * UNIT_MOMENT


def six(x):
    rr, tt, rt, rp, tp = np.asarray(x).T
    return np.array([rr, tt, -rr - tt, rt, rp, tp]).T


def geocentric(latitude):
    return np.arctan((1 - 1 / 298.257223563) ** 2 * np.tan(np.radians(latitude)))


def geometry(lat, lon, sites):
    """Great-circle distance, azimuth and backazimuth on the PREM sphere."""
    a = geocentric(lat)
    b = geocentric(sites[:, 0])
    dl = np.radians(sites[:, 1] - lon)
    sa, ca, sb, cb, sd, cd = (
        np.sin(a),
        np.cos(a),
        np.sin(b),
        np.cos(b),
        np.sin(dl),
        np.cos(dl),
    )
    delta = np.degrees(np.arccos(np.clip(sa * sb + ca * cb * cd, -1, 1)))
    az = np.arctan2(sd * cb, ca * sb - sa * cb * cd)
    baz = np.arctan2(-sd * ca, cb * sa - sb * ca * cd)
    return delta, az, baz


def paths(az):
    """Rotate the source tensor into radial, along-path and clockwise transverse axes."""
    c, s = np.cos(az), np.sin(az)
    m = np.zeros((len(c), 5, 5))
    m[:, 0, 0] = 1
    m[:, 1, 0] = -s * s
    m[:, 1, 1] = c * c - s * s
    m[:, 1, 4] = -2 * c * s
    m[:, 2, 2] = -c
    m[:, 2, 3] = s
    m[:, 3, 2] = s
    m[:, 3, 3] = c
    m[:, 4, 0] = -c * s
    m[:, 4, 1] = -2 * c * s
    m[:, 4, 4] = s * s - c * c
    return m


def bandpass(x, dt, periods):
    """Apply the same zero-phase, fourth-order Butterworth filter to data and synthetics."""
    sos = signal.butter(
        4, [1 / periods[1], 1 / periods[0]], btype="band", fs=1 / dt, output="sos"
    )
    return signal.sosfiltfilt(sos, x, axis=-1)


class Greens:
    def __init__(self, folder, periods, long_orbit=False):
        self.folder = Path(folder)
        self.periods = periods
        self.long = long_orbit

    @lru_cache(maxsize=3)
    def read(self, depth):
        suffix = "_9h" if self.long else ""
        file = self.folder / f"PREM_{depth:g}km{suffix}.npz"
        with np.load(file) as data:
            d, t, green = data["distance"], data["time"], data["green"]
        dt = t[1] - t[0]
        # Filter with padding before the source and after the requested record.
        extra = int(np.ceil(self.periods[1] / dt))
        pad = np.pad(green, ((0, 0), (0, 0), (0, 0), (extra, extra)))
        green = bandpass(pad, dt, self.periods)[..., extra:-extra].astype("f4")
        return d, t, green

    @lru_cache(maxsize=9)
    def pulse(self, depth, half):
        """Convolve each Green function with a unit-area triangular moment-rate pulse."""
        d, t, g = self.read(depth)
        dt = t[1] - t[0]
        delay = np.arange(-np.ceil(half / dt), np.ceil(half / dt) + 1) * dt
        triangle = np.maximum(0, 1 - abs(delay) / half)
        triangle /= triangle.sum()
        sm = signal.oaconvolve(
            g, triangle.astype("f4").reshape(1, 1, 1, -1), mode="same", axes=-1
        )
        return d, t, np.ascontiguousarray(sm)


@njit(cache=True)
def sample_green(bank, dist_index, time_index, matrix, baz, station, component):
    """Read each requested time and distance, interpolate ZRT and rotate the prediction to ZNE."""
    out = np.empty((len(station), 5))
    for i in range(len(station)):
        s = station[i]
        c = component[i]
        d = int(np.floor(dist_index[s]))
        fd = dist_index[s] - d
        v = time_index[i]
        t = int(np.floor(v))
        ft = v - t
        if d < 0 or d + 1 >= bank.shape[0] or t < 0 or t + 1 >= bank.shape[-1]:
            out[i, :] = 0.0
            continue
        for j in range(5):
            out[i, j] = 0.0
        for k in range(5):
            if c == 0:
                if k >= 3:
                    continue
                b = 0
                factor = 1.0
            elif k < 3:
                b = 1
                factor = -np.cos(baz[s]) if c == 1 else -np.sin(baz[s])
            else:
                b = 2
                factor = np.sin(baz[s]) if c == 1 else -np.cos(baz[s])
            y0 = (1 - fd) * bank[d, k, b, t] + fd * bank[d + 1, k, b, t]
            y1 = (1 - fd) * bank[d, k, b, t + 1] + fd * bank[d + 1, k, b, t + 1]
            y = factor * ((1 - ft) * y0 + ft * y1)
            for j in range(5):
                out[i, j] += y * matrix[s, k, j]
    return out


@dataclass
class Records:
    ids: np.ndarray
    sites: np.ndarray
    p: np.ndarray
    time: np.ndarray
    zne: np.ndarray
    delta: np.ndarray
    az: np.ndarray
    rms: np.ndarray
    snr: np.ndarray
    fold: np.ndarray
    ends: np.ndarray


def read_records(file, event, periods, mode, minimum_distance=0, minimum_stations=8):
    """Require band-limited signal above pre-P noise; keep station gains and component ratios."""
    with np.load(file) as f:
        names, sites, p, t, raw = [
            f[k] for k in ("station", "coordinates", "p_time", "time", "displacement")
        ]
    delta, az, _ = geometry(float(event["lat"]), float(event["lon"]), sites)
    ys = []
    ends = []
    sn = []
    levels = []
    keep = []
    for i, tr in enumerate(raw):
        good = np.isfinite(tr).all(axis=0)
        if not np.any(good) or delta[i] < minimum_distance or (mode != "orbits" and delta[i] > 90):
            continue
        times = t[good]
        stop = (
            32400
            if mode == "orbits"
            else (
                min(4400, delta[i] * KM / 3.2 + 260)
                if mode == "surface"
                else p[i] + 15 * delta[i]
            )
        )
        if times[0] > p[i] - 180 or times[-1] < stop + 100:
            continue
        filtered = bandpass(tr[:, good], t[1] - t[0], periods)
        a = (times >= p[i]) & (times <= stop)
        noise = (times >= max(times[0] + 90, p[i] - 1000)) & (times <= p[i] - 160)
        if noise.sum() < 20:
            continue
        rms = np.sqrt((filtered[:, a] ** 2).mean())
        noise_rms = np.sqrt((filtered[:, noise] ** 2).mean())
        if rms <= 0 or not np.isfinite(rms) or rms < 2 * noise_rms:
            continue
        data = np.full(tr.shape, np.nan)
        data[:, good] = filtered
        ys.append(data)
        ends.append(stop)
        sn.append(rms / max(1e-20, noise_rms))
        levels.append(rms)
        keep.append(i)
    # A damaged channel can produce steps orders of magnitude above the event.
    # Use only observations for this screen, before assigning station groups.
    take = np.flatnonzero(
        (levels > np.median(levels) / 15) & (levels < np.median(levels) * 8)
    )
    # Some instruments are distributed under two network codes. Keep one
    # physical site (within 2 km) before assigning any station to a fold.
    distinct = []
    for j in sorted(take, key=lambda j: (-sn[j], names[keep[j]])):
        if (
            distinct
            and np.min(geometry(*sites[keep[j]], sites[np.array(keep)[distinct]])[0])
            * KM
            < 2
        ):
            continue
        distinct.append(j)
    take = np.array(sorted(distinct), dtype=int)
    idx = np.array(keep, dtype=int)[take]
    if len(idx) < minimum_stations:
        raise ValueError(f"Only {len(idx)} stations passed coverage and noise checks")
    order = np.argsort(az[idx])
    fold = np.empty(len(idx), int)
    fold[order] = np.arange(len(idx)) % 5
    return Records(
        names[idx],
        sites[idx],
        p[idx],
        t,
        np.array(ys)[take],
        delta[idx],
        np.degrees(az[idx]) % 360,
        np.array(levels)[take],
        np.array(sn)[take],
        fold,
        np.array(ends)[take],
    )


class Fit:
    def __init__(self, event, records, green, stations, step=12):
        self.event = event
        self.data = records
        self.green = green
        self.lat = float(event["lat"])
        self.lon = float(event["lon"])
        sta = []
        comp = []
        times = []
        y = []
        w = []
        dt = records.time[1] - records.time[0]
        noise = records.rms / records.snr
        noise_floor = np.median(noise[stations])
        for s in stations:
            take = np.flatnonzero(
                (records.time >= records.p[s]) & (records.time <= records.ends[s])
            )[:: max(1, round(step / dt))]
            # A single bounded weight per station keeps all three components on the same physical scale.
            weight = 1 / (np.clip(noise[s] / noise_floor, 1, 3) * np.sqrt(len(take)))
            for c in range(3):
                sta.extend([s] * len(take))
                comp.extend([c] * len(take))
                times.extend(records.time[take])
                y.extend(records.zne[s, c, take])
                w.extend([weight] * len(take))
        self.s = np.asarray(sta)
        self.c = np.asarray(comp)
        self.t = np.asarray(times)
        self.w = np.asarray(w)
        self.y = np.asarray(y) * self.w
        self.norm = self.y @ self.y

    def coordinates(self, east, north):
        lat = self.lat + north / KM
        return lat, self.lon + east / (KM * np.cos(np.radians((self.lat + lat) / 2)))

    def offsets(self, lat, lon):
        return (lon - self.lon) * KM * np.cos(np.radians((self.lat + lat) / 2)), (
            lat - self.lat
        ) * KM

    def column(self, source):
        east, north, center, depth, half = source
        lat, lon = self.coordinates(east, north)
        distance, az, baz = geometry(lat, lon, self.data.sites)
        d, t, g = self.green.pulse(depth, half)
        return (
            sample_green(
                g,
                (distance - d[0]) / (d[1] - d[0]),
                (self.t - center - t[0]) / (t[1] - t[0]),
                paths(az),
                baz,
                self.s,
                self.c,
            )
            * self.w[:, None]
        )

    def design(self, sources):
        return np.column_stack([self.column(src) for src in sources])

    def tensors(self, sources, damping=0.00005):
        design = self.design(sources)
        gram = design.T @ design
        # Weak rotationally invariant damping in physical moment units. Avoid near-cancelling shallow dip-slip tensors.
        scale = damping * np.trace(gram) / len(gram)
        penalized = gram + scale * np.kron(np.eye(len(sources)), MOMENT_METRIC)
        rhs = design.T @ self.y
        x = solve(penalized, rhs, assume_a="pos")
        residual = self.y - design @ x
        return x.reshape(-1, 5), (
            residual @ residual
            + scale * (x @ np.kron(np.eye(len(sources)), MOMENT_METRIC) @ x)
        ) / self.norm

    def misfit(self, sources, x):
        pred = self.design(sources) @ np.ravel(x)
        res = self.y - pred
        return float(res @ res / self.norm)


def optimize(fit, seed, duration, radius, maxiter):
    """Refine centroid locations and times; solve all moment tensors afresh at each trial."""
    seed = np.asarray(seed, dtype=float)
    # Nondimensional coordinates balance kilometres and seconds in the search.
    scales = np.array([radius, radius, duration])

    def unpack(v):
        s = seed.copy()
        s[:, :3] = v.reshape(-1, 3) * scales
        return s

    def value(v):
        s = unpack(v)
        excess = np.maximum(0, np.hypot(s[:, 0], s[:, 1]) - radius) / radius
        return fit.tensors(s)[1] + np.sum(excess**2)

    start = (seed[:, :3] / scales).ravel()
    bounds = [b for s in seed for b in ((-1, 1), (-1, 1), (s[4] / duration, 1))]
    solution = minimize(
        value,
        np.clip(start, *np.asarray(bounds).T),
        method="L-BFGS-B",
        bounds=bounds,
        options=dict(maxiter=maxiter, maxls=10, eps=2e-4, ftol=2e-6),
    )
    s = unpack(solution.x)
    return s[np.argsort(s[:, 2])]


def seeds(order, first, duration, radius, half):
    """Try eight rupture directions before moving individual centroids independently."""
    center = first[0]
    scale = min(radius * 0.68, max(30, duration * 1.15))
    for az in np.arange(0, 360, 45):
        u = np.linspace(-0.5, 0.5, order)
        yield np.array(
            [
                [
                    center[0] + scale * p * np.sin(np.radians(az)),
                    center[1] + scale * p * np.cos(np.radians(az)),
                    np.clip(
                        center[2] + p * duration * 0.52,
                        duration * 0.04,
                        duration * 0.92,
                    ),
                    center[3],
                    half,
                ]
                for p in u
            ]
        )


def solve_order(fit, order, first, duration, radius, half, full, previous=None):
    if order == 1:
        # Long waves repeat: a search from one start time can settle half a cycle
        # late, with the mechanism reversed. Try the whole range of times first.
        times = np.arange(half, max(duration * 0.75, half + 1), max(4.0, duration / 60))
        starts = [np.array([[0.0, 0.0, t, first, half]]) for t in times]
        best = sorted(starts, key=lambda s: fit.tensors(s)[1])[:3]
        return min((optimize(fit, s, duration, radius, 32) for s in best), key=lambda s: fit.tensors(s)[1])
    candidates = list(seeds(order, first, duration, radius, half))
    # An extended rupture may start at the hypocenter and finish far on one
    # side of the single centroid. A symmetric set alone misses such paths.
    for az in np.arange(0, 360, 45):
        u = np.linspace(0.08, 0.80, order)
        candidates.append(
            np.column_stack(
                (
                    u * radius * np.sin(np.radians(az)),
                    u * radius * np.cos(np.radians(az)),
                    u * duration,
                    np.full(order, first[0, 3]),
                    np.full(order, half),
                )
            )
        )
    if previous is not None:
        # Retain the shorter model and add a weaker, later source along any
        # azimuth. Fitting all tensors together lets its moment approach zero.
        for az in np.arange(0, 360, 45):
            last = previous[-1]
            add = [
                last[0] + radius * 0.25 * np.sin(np.radians(az)),
                last[1] + radius * 0.25 * np.cos(np.radians(az)),
                min(duration * 0.92, last[2] + duration * 0.2),
                last[3],
                half,
            ]
            candidates.append(np.vstack((previous, add)))
    candidates.sort(key=lambda s: fit.tensors(s)[1])
    refined = [
        optimize(fit, s, duration, radius, 35 if full else 12)
        for s in candidates[: (3 if full else 1)]
    ]
    return min(refined, key=lambda s: fit.tensors(s)[1])
