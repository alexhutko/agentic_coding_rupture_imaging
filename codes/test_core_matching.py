"""Evenly spread stations decide what the first P looks like."""

import numpy as np
from scipy import signal

import bp_align


def records(n, wave, rng, dt=0.1):
    t = np.arange(-30, 60, dt)
    noise = signal.sosfiltfilt(signal.butter(3, (0.05, 0.25), "bandpass", fs=1 / dt, output="sos"),
                               rng.normal(size=(n, len(t))), axis=1)
    delay = rng.uniform(-0.6, 0.6, n)
    return t, delay, np.array([np.interp(t - d, t, wave(t)) for d in delay]) + 0.08 * noise / noise.std()


def test_core_is_evenly_spread_and_takes_the_clearest():
    lat = np.r_[np.full(30, 35.0), [40.0, 45.0, 50.0]]
    lon = np.r_[-118 + 0.05 * np.arange(30), [-100.0, -90.0, -80.0]]
    snr = np.r_[np.arange(30), [5.0, 5.0, 5.0]]
    core, km = bp_align.core_stations(lat, lon, snr, np.ones(33, bool), 100.0, least=4)
    assert km == 100.0
    assert core[29] and core[30:].all()
    assert core[:30].sum() == 2  # 136 km of dense network: two stations


def test_a_dense_network_does_not_outvote_the_others():
    rng = np.random.default_rng(3)
    good = lambda t: np.exp(-((t - 3) / 2.5) ** 2) * np.sin(2 * np.pi * 0.12 * (t - 1))
    local = lambda t: np.exp(-((t - 5) / 4.0) ** 2) * np.sin(2 * np.pi * 0.35 * t)
    t, _, dense = records(40, local, rng)
    _, delay, spread = records(14, good, rng)
    trace = np.r_[dense, spread]
    core = np.r_[np.arange(40) == 0, np.ones(14, bool)]
    par = dict(xc_win_lo=12.0, xc_win_hi=6.0, xc_maxlag=3.0, ccmin=0.55, core_cc=0.6, fmin=0.25, fmax=1.0)
    out = bp_align.align_to_core(trace, trace, t[0], 0.1, np.ones(54, bool), par, core, refine=False)
    assert out["keep"][40:].sum() >= 13
    assert out["keep"][:40].sum() <= 2
    found = out["shift"][40:][out["keep"][40:]]
    assert np.std(found - delay[out["keep"][40:]]) < 0.15
