"""Independent scalar checks on the sample chosen by the earthquake beamformer."""

import unittest

import numpy as np

from rupture_imaging.backprojection import GEOD, hann_average, scan, source_coordinates


class DelayAndSumTests(unittest.TestCase):
    def test_fractional_sample_sign_station_sum_power_and_complete_windows(self):
        rng = np.random.default_rng(673)
        clock = np.arange(-5, 11.01, 0.05)
        traces = rng.normal(size=(4, len(clock))).astype(np.float32)
        delays = np.array(
            [[0.32, -0.24, 0.67, 1.11], [-0.55, 0.07, 0.68, 0.39], [np.nan, 0.0, 0.0, 0.0]]
        )
        time = np.arange(-3, 9.01, 0.5)
        kernel = np.convolve(hann_average(1, 0.25), hann_average(2, 0.25))
        offsets = (np.arange(len(kernel)) - len(kernel) // 2) * 0.25
        for root in (1, 2):
            actual = scan(traces, clock, delays, time, (1, 2), 1, root=root)
            for trial, delay in enumerate(delays):
                for k, t in enumerate(time):
                    samples = np.array(
                        [
                            np.interp(
                                t + offsets + shift, clock, station, left=np.nan, right=np.nan
                            )
                            for station, shift in zip(traces, delay)
                        ]
                    )
                    if root == 2:
                        samples = np.sign(samples) * np.sqrt(abs(samples))
                    expected = np.sum(kernel * np.sum(samples, axis=0) ** 2)
                    if root == 2:
                        expected **= 2
                    np.testing.assert_allclose(actual[trial, k], expected, rtol=2e-6, atol=3e-6)

    def test_kilometer_coordinates_across_dateline(self):
        lat, lon = source_coordinates(12.0, 179.98, np.array([0.0, 40.0]), np.array([0.0, 0.0]))
        az, _, distance = GEOD.inv(179.98, 12.0, lon[1], lat[1])
        self.assertAlmostEqual(distance / 1000, 40)
        self.assertAlmostEqual(az, 90)
        self.assertLess(lon[1], -179)

    def test_irregular_sampling_is_rejected(self):
        with self.assertRaises(ValueError):
            scan(
                np.ones((2, 20)),
                np.arange(20) * 0.17,
                np.zeros((1, 2)),
                np.arange(3) * 0.5,
                (2, 4),
                1,
            )
