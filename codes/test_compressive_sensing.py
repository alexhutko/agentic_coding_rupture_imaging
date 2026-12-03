"""Check complex source phase, regularization and held-out station prediction."""

import unittest

import numpy as np
from compressive_sensing import invert, select, shrink


class ComplexSparseSources(unittest.TestCase):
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
