"""Test trace boundaries, fractional delays, and the nearest-sample comparison."""

import unittest

import bp_stack as bp
import numpy as np
from check_fractional_delays import lookup_traces, nearest_beams


class BeamInterpolationTests(unittest.TestCase):
    def test_fraction_and_final_sample_at_multiple_beam_intervals(self):
        data = np.array([[2, -4, 8, -1, 4, 10, 0, -3, 7]], dtype=np.float32)
        # Put the first beam time before, inside or beyond the record.
        delays = np.array([[-3.25], [0.375], [8.0], [8.25], [10.0]])
        for step in (1, 2, 3):
            tau = np.arange(12) * step
            linear, signed = bp.stack_beams(
                data, 0, 1.0, delays, np.zeros(1), np.ones(1), tau, 2
            )
            root = np.sign(data[0]) * np.sqrt(abs(data[0]))
            for g, offset in enumerate(delays[:, 0]):
                indices = tau + offset
                for trace, actual, nonlinear in (
                    (data[0], linear[g], False),
                    (root, signed[g], True),
                ):
                    # The last real value fades to zero over one sampling interval.
                    samples = np.r_[trace, 0.0]
                    expected = np.interp(
                        indices, np.arange(len(samples)), samples, left=0.0, right=0.0
                    )
                    if nonlinear:
                        expected = np.sign(expected) * expected**2
                    np.testing.assert_allclose(actual, expected, rtol=2e-6, atol=2e-7)

    def test_precomputed_fractional_samples_at_ties_and_boundaries(self):
        tr = np.array([[0, -2, 8, 3, 0]], np.float32)
        root = np.sign(tr) * np.sqrt(abs(tr))
        offsets = np.array(
            [[-1.0], [-0.25], [0.0], [0.125], [0.5], [2.75], [3.75], [6.25]]
        )
        for factor in (1, 2, 4):
            for step in (1, 2, 3):
                a, b = (lookup_traces(x, factor, step) for x in (tr, root))
                fields = nearest_beams(
                    a, b, offsets * factor, np.ones(1, np.float32), step * factor, 8
                )
                for trace, field in zip((tr[0], root[0]), fields):
                    for g, delay in enumerate(offsets[:, 0]):
                        times = (
                            np.floor((delay + step * np.arange(8)) * factor + 0.5)
                            / factor
                        )
                        expected = np.interp(
                            times, np.arange(len(trace)), trace, left=0, right=0
                        )
                        np.testing.assert_allclose(
                            field[g], expected, rtol=1e-6, atol=1e-7
                        )

    def test_point_source_matches_station_by_station_sum(self):
        pulse = np.zeros((1, 180), np.float32)
        pulse[0, 40:47] = [0.2, -0.4, 0.6, 1.0, -0.5, 0.2, 0.1]
        # Include repeated delays, distinct delays and a location outside direct P.
        weights = np.array([1.0, 7.0, 2.0, 10.0, 3.0])
        delays = np.array(
            [
                [4.0, -1.0, 2.0, 1.0, 7.0],
                [0.0, 0.0, 0.3, 3.0, -2.0],
                [-40.0, -41.0, 20.0, 40.0, 0.0],
                [np.nan, 0.0, 0.0, 0.0, 0.0],
            ],
            np.float32,
        )

        def scan(trace, point_source):
            return bp.stack(
                trace,
                -40.0,
                1.0,
                delays,
                np.zeros(len(weights)),
                weights,
                -12.0,
                24.0,
                2.0,
                1.0,
                2,
                4.0,
                4.0,
                sampling="nearest",
                point_source=point_source,
            )

        grouped = scan(pulse, True)
        explicit = scan(np.repeat(pulse, len(weights), axis=0), False)
        for key in ("lin", "root"):
            np.testing.assert_allclose(
                grouped[key], explicit[key], rtol=7e-6, atol=1e-8
            )
            self.assertFalse(grouped["direct_p"][-1])
