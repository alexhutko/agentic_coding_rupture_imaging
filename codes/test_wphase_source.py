"""The two-pass W-phase search: periods by magnitude, and a source that moves to the right place."""

import numpy as np

import wphase_source as ws


def test_periods_follow_the_first_magnitude():
    assert ws.second_periods(8.0) == (200, 1000)
    assert ws.second_periods(7.99) == (150, 500)
    assert ws.second_periods(7.2) == (120, 500)
    assert ws.second_periods(6.8) == (100, 250)


class Bowl:
    """A misfit that is smallest 90 km east, 60 km south, 45 s and 30 km deep."""

    def tensors(self, sources):
        east, north, center, depth, half = sources[0]
        far = ((east - 90) ** 2 + (north + 60) ** 2) / 300**2
        return np.ones((1, 5)), 0.1 + far + ((center - 45) / 200) ** 2 + ((depth - 30) / 100) ** 2 + half / 1e4


def test_the_source_moves_to_the_smallest_misfit():
    start = ws.at_position(Bowl(), 0, 0, 12)
    misfit, (east, north, center, depth, half), _ = ws.move(Bowl(), start, [12, 20, 30, 40])
    assert np.hypot(east - 90, north + 60) <= 15
    assert abs(center - 45) <= 5
    assert depth == 30
    assert center >= half  # the source may not start before the origin time
    assert misfit < start[0]
