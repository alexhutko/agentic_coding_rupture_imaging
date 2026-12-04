"""Check complex source phase, regularization and held-out station prediction."""

import unittest

import numpy as np
from compressive_sensing import invert, select, shrink


class ComplexSparseSources(unittest.TestCase):
    def test_weighted_p_windows_recover_a_source_and_ignore_common_weight_scale(self):
        from cs_inversion import source_power

        t0, dt = -12., .05
        t = np.arange(t0, 14., dt)
        pulse = np.cos(2*np.pi*.6*t) * np.exp(-.5*(t/1.1)**2)
        traces = np.tile(pulse, (10, 1))
        delay = np.array([np.linspace(-1.4, 1.4, 10), np.zeros(10), np.linspace(1.1, -1.1, 10)])
        weights = np.linspace(.5, 1.5, 10)
        args = (delay, np.zeros(3), np.ones(3, bool), np.arange(-2., 3.), (.35, .9), 6., 1.)
        first, _, _ = source_power(traces, t0, dt, np.zeros(10), weights, *args)
        scaled, _, _ = source_power(traces, t0, dt, np.zeros(10), 10. * weights, *args)
        self.assertEqual(np.argmax(first.max(axis=0)), 1)
        self.assertGreater(first[:, 1].max(), 0)
        np.testing.assert_allclose(first, scaled, rtol=1.e-5)

    def test_a_zero_source_has_no_position_or_spatial_agreement(self):
        from compare_imaging import compare_pair

        axis = np.arange(7.)
        lon, lat = np.meshgrid(axis, axis)
        image = np.arange(49.)[None, :]
        position = (np.array([48]), np.array([1.]), np.array([True]), np.array([False]))
        empty = (np.array([0]), np.array([0.]), np.array([False]), np.array([True]))
        row, = compare_pair(image, np.zeros_like(image), position, empty,
                            (lat.ravel(), lon.ravel(), axis, axis), [3.], np.ones(49, bool))
        self.assertTrue(np.isnan(row[1:4]).all())
        self.assertEqual(row[-2:], (0, 0))

    def test_orthogonal_steering_has_analytic_solution(self):
        A = np.fft.fft(np.eye(12)) / np.sqrt(12)
        data = A[:, 2] * (2 + 3j) - A[:, 6] * 0.5j
        q, gap = invert(A, data, 0.1)
        expected = shrink(A.conj().T @ data, 0.1 * np.sqrt(13))
        np.testing.assert_allclose(q, expected, atol=1e-10)
        self.assertLess(gap, 1e-9)

    def test_withheld_station_values_cannot_change_the_fit(self):
        rng = np.random.default_rng(42)
        A = np.exp(2j * np.pi * rng.random((60, 20)))
        observed = A[:, 2] + A[:, 10] * 0.8j
        groups = np.arange(60) % 5
        q, lam, error, *_ = select(A, observed, groups, (0.05, 0.15))
        changed = observed.copy()
        changed[groups == 0] *= -1
        other, choice, bad, *_ = select(A, changed, groups, (0.05, 0.15))
        np.testing.assert_array_equal(q, other)
        self.assertEqual(choice, lam)
        self.assertLess(error, 0.1)
        self.assertGreater(bad, 1.0)
