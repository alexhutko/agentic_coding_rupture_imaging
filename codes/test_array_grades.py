"""Clutter lowers the BP grade, and a very cluttered map is not published."""

import numpy as np

import bp_metrics


STATIONS = dict(n_used=100, mean_cc_lo=0.9, az_spread=40.0, dist_spread=40.0, pass2="used", n_no_response=0)
EVENT = dict(mag=8.0, mag_source="given")


def grade(clutter, **stations):
    m = dict(noise=0.01, n_many_peaks=1, edge_burst=False, dur10_reliable=True, clutter=clutter)
    return bp_metrics.quality(m, dict(STATIONS, **stations), EVENT)


def test_limits():
    assert grade(0.20)[0] == "A"
    assert grade(0.21)[0] == "B"
    assert grade(0.40)[0] == "B"
    assert grade(0.41)[0] == "D"
    assert grade(0.25, n_used=15)[0] == "C"
    assert "cluttered map (25%" in grade(0.25)[1][0]


def test_clutter_is_the_bright_share_of_the_map():
    power = np.zeros((100, 3))
    power[0] = 1.0  # one bright point
    power[1:30] = 0.25  # 29 points above 20% of the maximum
    power[30:] = 0.1
    assert bp_metrics.map_clutter(power) == 0.30
    covered = np.arange(100) < 50
    assert bp_metrics.map_clutter(power, covered) == 0.60
