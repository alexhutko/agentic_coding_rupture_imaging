"""Find the source that explains the W phase: time, duration, position and depth.

First pass. The source stays at the hypocenter and the records are filtered to
100-500 s. This gives a first magnitude (Kanamori and Rivera, 2008).

Second pass. The periods follow from the first magnitude (Duputel et al., 2012,
Table 2). From Mw 7.5 the source may also move, because the W phase sees the
middle of the rupture and the hypocenter is only its start. The search begins
at the hypocenter and keeps every step that lowers the misfit. No published
centroid is used, so the same steps work minutes after an earthquake.

From Mw 8.5, two sources are tried as well. The second one is kept only if it
predicts stations that were left out of the fit clearly better.

Distances are km east and north of the hypocenter, times are seconds after the
origin time. A source is (east, north, center time, depth, half duration).
"""

import fcntl
from pathlib import Path

import numpy as np

from cmt_greens import build
from cmt_inversion import Fit, Greens, moment, read_records, solve_order

FIRST_PERIODS = (100, 500)
# Smallest first-pass Mw and the periods of the second pass (Duputel et al., 2012, Table 2).
SECOND_PERIODS = ((8.0, (200, 1000)), (7.5, (150, 500)), (7.0, (120, 500)), (0.0, (100, 250)))
MOVE_FROM = 7.5  # investigator decision, December 10, 2026
TWO_SOURCES_FROM = 8.5  # investigator decision, December 10, 2026
TWO_SOURCE_GAIN = 0.02  # smallest gain in variance reduction at left-out stations
SHALLOWEST = 12.0  # km, as in Duputel et al. (2012). Shallower sources trade depth for moment
FARTHEST = 450.0  # km between the hypocenter and the moved source
STEPS = (120, 60, 30, 15)  # km

HALF_DURATIONS = (4, 12, 24, 48, 80, 128, 200, 280)
CENTERS = (4, 12, 24, 40, 60, 90, 125, 165, 220, 285, 335)


def magnitude(tensors):
    """Mw of the sum of the moment tensors."""
    total = np.asarray(tensors).reshape(-1, 5).sum(axis=0)
    return (2 / 3) * (np.log10(float(moment(total))) - 9.1)


def second_periods(mw):
    return next(periods for least, periods in SECOND_PERIODS if mw >= least)


def green_depth(green_dir, depth):
    """Nearest depth with calculated Green functions. Calculate them if none is close."""
    depth = max(SHALLOWEST, depth)
    step = 5 if depth < 70 else 10
    nearest = max(15, step * round(depth / step)) if depth > SHALLOWEST else SHALLOWEST
    known = [float(p.stem[5:-2]) for p in Path(green_dir).glob("PREM_*km.npz")]
    known = [z for z in known if z >= SHALLOWEST]
    if known and min(abs(z - depth) for z in known) <= max(step / 2, abs(nearest - depth)):
        nearest = min(known, key=lambda z: abs(z - depth))
    with (Path(green_dir) / f"PREM_{nearest:g}km.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        build(Path(green_dir) / "qssp", green_dir, nearest)
    return nearest


def at_position(fit, east, north, depth):
    """Best center time and duration for one position. Returns (misfit, source, tensor)."""
    best = None
    for half in HALF_DURATIONS:
        for center in CENTERS:
            if center < half:
                continue  # A triangular pulse cannot start before the earthquake.
            source = (east, north, center, depth, half)
            tensor, misfit = fit.tensors([source])
            if best is None or misfit < best[0]:
                best = (misfit, source, tensor)
    return best


def first_pass(event, record_file, green_dir):
    """Records at 100-500 s and the magnitude of one source at the hypocenter."""
    records = read_records(record_file, event, FIRST_PERIODS, "W", minimum_distance=20)
    depth = green_depth(green_dir, float(event["depth_km"]))
    fit = Fit(event, records, Greens(green_dir, FIRST_PERIODS), np.arange(len(records.ids)))
    return records, magnitude(at_position(fit, 0, 0, depth)[2])


def move(fit, start, depths):
    """Let the source move sideways, in depth and in time while the misfit keeps falling."""
    best = start
    for depth in depths:
        trial = at_position(fit, 0, 0, depth)
        if trial[0] < best[0]:
            best = trial

    def keep(source):
        nonlocal best
        tensor, misfit = fit.tensors([source])
        if misfit < best[0] - 1e-5:
            best = (misfit, source, tensor)

    for step in STEPS:
        while True:
            before = best
            east, north, center, depth, half = before[1]
            for de in (-step, 0, step):
                for dn in (-step, 0, step):
                    if not (de or dn) or np.hypot(east + de, north + dn) > FARTHEST:
                        continue
                    for later in (-step / 6, 0, step / 6):
                        if center + later >= max(half, CENTERS[0]):
                            keep((east + de, north + dn, center + later, depth, half))
            if best is before:
                break
        for depth in depths:
            east, north, center, _, half = best[1]
            keep((east, north, center, depth, half))
    return best


def search_depths(green_dir, depth):
    """Six depths within 25 km or 30% of the hypocentral depth, whichever is more."""
    reach = max(25.0, 0.3 * depth)
    return sorted({green_depth(green_dir, z) for z in
                   np.linspace(max(SHALLOWEST, depth - reach), min(680.0, depth + reach), 6)})


def two_sources(fit, one, mw):
    """Two sources, each with its own position, time and moment tensor."""
    duration, radius = (600, 900) if mw >= 8.95 else (350, FARTHEST)
    first = np.array([one])
    pair = solve_order(fit, 2, first, duration, radius, 30, True, first)
    return [tuple(source) for source in pair]


def second_source_gain(event, records, green, one, mw):
    """Gain in variance reduction at stations left out of the fit, one third at a time."""
    group = np.empty(len(records.ids), int)
    group[np.argsort(records.az)] = np.arange(len(group)) % 3
    gains = []
    for left_out in range(3):
        fit = Fit(event, records, green, np.flatnonzero(group != left_out))
        check = Fit(event, records, green, np.flatnonzero(group == left_out))
        single = move(fit, at_position(fit, one[0], one[1], one[3]), [one[3]])
        pair = two_sources(fit, single[1], mw)
        gains.append(check.misfit([single[1]], single[2]) - check.misfit(pair, fit.tensors(pair)[0]))
    return float(np.mean(gains))
