"""Describe a large rupture with one to five sources, and grade the result.

The sources share one mechanism. Each may also turn a little away from it, as a
fault bends, if that predicts stations better that were left out of the fit.
The records hold the W phase and the first surface waves, up to 90 minutes after
the origin time.

The search is done three times: with all stations, and with each of two halves.
Neighbors in azimuth go to different halves. Another source is kept only if

1. each half predicts the other half clearly better with it,
2. both halves put all sources in the same places, and
3. every source has at least 5% of the moment.

The grade starts at A and loses letters for a poor prediction of the other half,
for sources that move, for few stations, for a gap in azimuth, and for sources
that partly cancel each other. Grade D is left out.

The idea of following a rupture with a few sources is from Tsai et al. (2005). The
periods follow Duputel et al. (2012). The limits are the investigator's of
December 10, 2026. Tests: guides/multi-cmt.md.

Distances are km east and north of the hypocenter, times are seconds after the
origin time. A source is (east, north, center time, depth, half duration).
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import nnls

import wphase_source as ws
from cmt_inversion import Fit, Greens, MOMENT_METRIC, moment, read_records, solve_order

LEAST_MAGNITUDE = 7.5  # below it, the W phase with one source says as much
MINUTES = 90  # records used, after the origin time
LEAST_STATIONS = 10
GAIN = 0.02  # an additional source must raise the fit at left-out stations by this much
LEAST_SHARE = 0.05  # of the moment, for every source
DAMPING = 5e-5
SHALLOW = 25.0  # km. Long waves hardly feel two parts of a shallow mechanism
SHALLOW_DAMPING = 5e-3
TURNING = 0.02  # how strongly a mechanism is held near the shared one
MANY_SOURCES_FROM = 8.4  # up to five sources from here, three below
LETTERS = "ABCD"


class OneMechanism(Fit):
    """All sources have the same mechanism and positive moments."""

    damping = DAMPING

    def tensors(self, sources, damping=None):
        damping = self.damping if damping is None else damping
        sources = list(sources)
        k = len(sources)
        if k == 1:
            return super().tensors(sources, damping)
        design = self.design(sources)
        gram = design.T @ design
        rhs = design.T @ self.y
        blocks = gram.reshape(k, 5, k, 5)
        b = rhs.reshape(k, 5)
        penalty = damping * np.trace(gram) / len(gram) * MOMENT_METRIC
        # The prediction is linear in the mechanism for known moments, and in the
        # moments for a known mechanism. Solve the two in turn.
        tensor = np.linalg.solve(blocks.sum(axis=(0, 2)) + penalty, b.sum(0))
        for _ in range(8):
            a = np.einsum("i,kilj,j->kl", tensor, blocks, tensor)
            a += 1e-9 * np.trace(a) * np.eye(k)
            lower = np.linalg.cholesky(a)
            size = nnls(lower.T, np.linalg.solve(lower, b @ tensor))[0]
            if size.sum() <= 0:
                size = np.ones(k)
            tensor = np.linalg.solve(np.einsum("k,kilj,l->ij", size, blocks, size) + penalty, size @ b)
        x = size[:, None] * tensor[None, :]
        v = x.ravel()
        cost = self.norm - 2 * v @ rhs + v @ gram @ v + sum(float(q @ penalty @ q) for q in x)
        return x, cost / self.norm


class TurnedMechanisms(OneMechanism):
    """Each source stays near the shared mechanism, but may turn a little."""

    def tensors(self, sources, damping=None):
        sources = list(sources)
        k = len(sources)
        shared, cost = super().tensors(sources, damping)
        if k == 1:
            return shared, cost
        design = self.design(sources)
        gram = design.T @ design
        rhs = design.T @ self.y
        hold = np.kron(np.eye(k), MOMENT_METRIC) * TURNING * np.trace(gram) / len(gram)
        x = np.linalg.solve(gram + hold, rhs + hold @ shared.ravel())
        away = x - shared.ravel()
        cost = self.norm - 2 * x @ rhs + x @ gram @ x + away @ hold @ away
        return x.reshape(k, 5), cost / self.norm


KINDS = {"shared": OneMechanism, "turned": TurnedMechanisms}


@dataclass
class Solution:
    """One number of sources and one kind of mechanism, from one set of stations."""

    sources: np.ndarray
    tensors: np.ndarray
    fit: float  # share of the observed energy that is explained, at the stations used
    left_out: float  # the same at the other half of the stations

    @property
    def shares(self):
        m = moment(self.tensors)
        return m / m.sum()

    @property
    def cancel(self):
        """Sum of the moments over the moment of the sum. It is 1 for equal mechanisms."""
        return float(moment(self.tensors).sum() / moment(self.tensors.sum(axis=0)))


@dataclass
class Model:
    """The same number of sources from all stations and from each half."""

    name: str
    all: Solution
    halves: tuple

    @property
    def count(self):
        return len(self.all.sources)

    @property
    def left_out(self):
        return float(np.mean([h.left_out for h in self.halves]))

    @property
    def moves(self):
        """km between the positions from the two halves, for each source."""
        a, b = (h.sources for h in self.halves)
        return np.hypot(*(a[:, :2] - b[:, :2]).T)

    @property
    def moved(self):
        """Largest move of a source that has at least 5% of the moment."""
        counts = np.mean([h.shares for h in self.halves], axis=0) > LEAST_SHARE
        return float(self.moves[counts].max()) if counts.any() else np.inf

    @property
    def cancel(self):
        return max(s.cancel for s in (self.all, *self.halves))


def allowed_move(mw):
    """km. A longer rupture is seen with longer waves, so its sources are less certain."""
    return 200.0 if mw >= 8.95 else 100.0 if mw >= 7.95 else 50.0


def halves(azimuths):
    """0 or 1 for each station, alternating around the earthquake."""
    half = np.empty(len(azimuths), int)
    half[np.argsort(azimuths)] = np.arange(len(azimuths)) % 2
    return half


def extent(mw):
    """Longest duration (s) and largest distance (km) that the search allows."""
    duration = 600.0 if mw >= 8.85 else float(np.clip(80 * 10 ** (0.45 * (mw - 7.6)), 65, 600))
    return duration, min(3 * duration, 1600.0)


def search(event, records, green, depth, mw, half, most, full=True):
    """All solutions from the stations of one half (0 or 1), or from all of them (-1)."""
    group = halves(records.az)
    inside = np.arange(len(group)) if half < 0 else np.flatnonzero(group == half)
    check = None if half < 0 else Fit(event, records, green, np.flatnonzero(group != half))
    duration, radius = extent(mw)
    pulse = float(max(10, round(min(duration, 380.0) * 0.16 / 4) * 4))
    short = max(8.0, round(pulse * 0.67 / 4) * 4)
    found, one = {}, None
    for kind, method in KINDS.items():
        fit = method(event, records, green, inside)
        fit.damping = SHALLOW_DAMPING if float(event["depth_km"]) <= SHALLOW else DAMPING
        previous = one
        for k in range(1 if kind == "shared" else 2, most + 1):
            if k == 1:
                sources = one = solve_order(fit, 1, depth, duration, radius, pulse, full, None)
            else:
                sources = solve_order(fit, k, one, duration, radius, short, full, previous)
            previous = sources
            tensors = np.asarray(fit.tensors(sources)[0]).reshape(-1, 5)
            found[f"{kind}_{k}"] = Solution(
                np.asarray(sources), tensors, 1 - fit.misfit(sources, tensors),
                np.nan if check is None else 1 - check.misfit(sources, tensors))
    return found


def choose(models, limit):
    """Name of the model with the number of sources that the tests support.

    First for one shared mechanism. Mechanisms that turn must predict the left-out
    stations better than the shared one, with the same gain as another source.
    """
    def passes(name):
        m = models.get(name)
        return m is not None and m.moved <= limit and m.all.shares.min() >= LEAST_SHARE

    best = "shared_1"
    most = max(m.count for m in models.values())
    for k in range(2, most + 1):
        name = f"shared_{k}"
        if passes(name) and models[name].left_out >= models[best].left_out + GAIN:
            best = name
    for k in range(2, most + 1):
        name = f"turned_{k}"
        if passes(name):
            same = models[f"shared_{k}"].left_out if f"shared_{k}" in models else 0.0
            if models[name].left_out >= max(models[best].left_out, same) + GAIN:
                best = name
    return best


def grade(model, stations, gap, limit):
    """A to D, and the reasons for lost letters."""
    reasons, lost = [], 0

    def lose(letters, text):
        nonlocal lost
        if letters:
            lost += letters
            reasons.append(text)

    fit = model.left_out
    lose((fit < 0.7) + (fit < 0.5), f"only {100 * fit:.0f}% fit at left-out stations")
    what = "the source moves" if model.count == 1 else "a source moves"
    lose((model.moved > limit / 2) + (model.moved > limit), f"{what} {model.moved:.0f} km with other stations")
    lose(int(stations < 25), f"{stations} stations")
    lose(int(gap > 90), f"no stations in {gap:.0f}° of azimuth")
    lose(int(model.cancel > 1.3), "sources partly cancel")
    return LETTERS[min(3, lost)], reasons


def largest_gap(azimuths):
    a = np.sort(azimuths)
    return float(np.diff(np.r_[a, a[0] + 360]).max())


def load(event, record_file, green_dir, mw):
    """Records and Green functions in the periods that follow from a first magnitude."""
    periods = ws.second_periods(mw)
    records = read_records(record_file, event, periods, "surface", minimum_distance=20,
                           minimum_stations=LEAST_STATIONS)
    return records, Greens(green_dir, periods)


def one_search(event, record_file, green_dir, mw, settings, half):
    """Run in its own process, so it reads the records again."""
    return search(event, *load(event, record_file, green_dir, mw), half=half, **settings)


def solve(event, record_file, green_dir, most=None, full=True, cpus=1):
    """Find the sources. Returns the records, Green functions, all models, the name of the best, and facts."""
    mw = ws.first_pass(event, record_file, green_dir)[1]
    records, green = load(event, record_file, green_dir, mw)
    depth = ws.green_depth(green_dir, float(event["depth_km"]))
    settings = dict(depth=depth, mw=mw, most=most or (5 if mw >= MANY_SOURCES_FROM else 3), full=full)
    if cpus > 1:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(min(cpus, 3)) as pool:
            jobs = [pool.submit(one_search, event, record_file, green_dir, mw, settings, half) for half in (-1, 0, 1)]
            found = [job.result() for job in jobs]
    else:
        found = [search(event, records, green, half=half, **settings) for half in (-1, 0, 1)]
    models = {name: Model(name, found[0][name], (found[1][name], found[2][name])) for name in found[0]}
    limit = allowed_move(float(event["mag"]))
    best = choose(models, limit)
    gap = largest_gap(records.az)
    letter, reasons = grade(models[best], len(records.ids), gap, limit)
    facts = dict(periods=green.periods, first_mw=mw, depth=depth, limit=limit, gap=gap, grade=letter,
                 reasons=reasons, most=settings["most"])
    return records, green, models, best, facts
