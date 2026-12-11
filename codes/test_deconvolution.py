"""Two sources at the same time: one dot image cannot show both, the deconvolution can."""
import numpy as np
from scipy.signal import butter, sosfiltfilt

import bp_stack
import deconvolution


def test_two_sources_at_once():
    rng = np.random.default_rng(2)
    event = dict(lat=0.0, lon=0.0, depth=20.0, mag=7.5)
    lat, lon = rng.uniform(30, 60, 60), rng.uniform(-25, 35, 60)
    table = bp_stack.tt_table(event["depth"])
    truth = [(0.0, 0.0, 5.0), (80.0, 40.0, 20.0), (-60.0, 70.0, 20.0)]
    time = np.arange(-60, 160, deconvolution.DT)
    band = butter(3, (0.25, 1.0), "bandpass", fs=1 / deconvolution.DT, output="sos")
    traces = 0.02 * sosfiltfilt(band, rng.normal(size=(len(lat), len(time))), axis=1)
    for east, north, when in truth:
        delay = bp_stack.time_shifts(np.array([north / 111.195]), np.array([east / 111.195]), lat, lon, 0.0, 0.0, *table)[0][0]
        wave = sosfiltfilt(band, np.pad(rng.normal(size=20) * np.hanning(20), 60))
        wave /= abs(wave).max()
        at = np.arange(len(wave)) * deconvolution.DT - len(wave) * deconvolution.DT / 2
        for i, d in enumerate(delay):
            traces[i] += np.interp(time, at + when + d, wave, left=0, right=0)
    result = deconvolution.sources(event, traces.astype("f4"), time, np.zeros(len(lat)), np.ones(len(lat)), lat, lon,
                                   (-1.5, 1.5, -1.5, 1.5), table)
    kept = result["dots"][result["keep"]]
    assert 5 < result["radius"] < 40
    for east, north, when in truth:
        near = np.hypot(kept[:, 0] - east, kept[:, 1] - north) < 15
        assert (near & (abs(kept[:, 2] - when) <= 2)).any()
    far = np.min([np.hypot(kept[:, 0] - e, kept[:, 1] - n) for e, n, _ in truth], axis=0)
    assert (far < 25).all()
    assert (kept[:, 4] > 0.8).all()
