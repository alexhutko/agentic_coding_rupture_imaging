"""Station influence in the actual time and frequency-domain stacks, and the SEBP correction."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

import bp_stack
from imaging_options import scales, weights_for
from music import source_maps
from sebp import COLUMNS, apply_table


class StationInfluenceTests(unittest.TestCase):
    def test_signed_root_keeps_geometrical_weights(self):
        np.testing.assert_equal(bp_stack.weight_fractions([1e308, 1e308]), [0.5, 0.5])
        weights = np.array([1.0, 3.0])
        dt = 0.02
        t = np.arange(8) * 0.04 + 0.1
        for sampling in ("nearest", "interpolated"):
            for a, b, expected in ((-4.0, 0.0, (-1.0, -0.25)), (4.0, 4.0, (4.0, 4.0))):
                tr = np.stack([np.full(40, a), np.full(40, b)])
                prepared = bp_stack.prepare_stack_traces(tr, dt, weights, t, 2, sampling)
                lin, root = bp_stack.beams_on_grid(
                    prepared, 0, dt, np.zeros((1, 2)), np.zeros(2), t, 2, sampling
                )
                np.testing.assert_allclose(lin, expected[0])
                np.testing.assert_allclose(root, expected[1])

    def test_weighted_music_against_noise_eigenvectors(self):
        rng = np.random.default_rng(2025)
        n = 7
        freq = np.array([0.3, 0.7])
        delays = rng.uniform(-2, 2, (15, n))
        w = np.arange(1, n + 1, dtype=float) ** 2
        for tapers, rank in ((1, 1), (4, 2)):
            x = rng.normal(size=(2, len(freq), n, tapers)) + 1j * rng.normal(
                size=(2, len(freq), n, tapers)
            )
            maps = source_maps(x, freq, delays, rank, w)
            reference = np.zeros((2, len(x), len(delays)))
            d = np.sqrt(n * w / sum(w))
            for j, spec in enumerate(x):
                for f, data in zip(freq, spec, strict=True):
                    y = d[:, None] * data
                    cov = y @ y.conj().T / tapers
                    _, v = np.linalg.eigh(cov)
                    noise = v[:, :-rank]
                    for i, t in enumerate(delays):
                        a = d * np.exp(-2j * np.pi * f * t)
                        reference[0, j, i] += n / np.linalg.norm(noise.conj().T @ a) ** 2
                        reference[1, j, i] += np.vdot(a, cov @ a).real / n
            np.testing.assert_allclose(maps, reference, rtol=2e-12)
            np.testing.assert_allclose(
                source_maps(x, freq, delays, rank, w * 100), maps, rtol=2e-12
            )
            np.testing.assert_allclose(
                source_maps(x, freq, delays, rank, np.ones(n)), source_maps(x, freq, delays, rank)
            )
        for bad in ([1] * 6, [0] * 7, [np.nan] * 7):
            with self.assertRaises(ValueError):
                source_maps(x, freq, delays, rank, bad)

    def test_amplitude_divisors_and_station_ids(self):
        rows = np.array([[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]], dtype=float)
        off = np.array([0, 1])
        np.testing.assert_equal(scales(rows, 0, 1, off, 0, 3, "peak"), [2, 8])
        np.testing.assert_allclose(scales(rows, 0, 1, off, 0, 3, "std"), np.std(rows[0, :3]))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "weights.tsv"
            p.write_text("station\tweight\nA\t0.5\nB\t2\n")
            np.testing.assert_equal(weights_for(["B", "A"], [], [], "file", filename=p), [2, 0.5])
            with self.assertRaisesRegex(ValueError, "Missing"):
                weights_for(["C"], [], [], "file", filename=p)

    def test_calibration_sign_identity_and_physical_point_source(self):
        y = np.array([34.5, 34.6, 34.7])
        x = np.array([98.5, 98.7, 98.4])
        ids = ["X.B..HHZ", "X.A..BHZ", "X.C..BHZ"]
        base = np.array([[0, 0, 0], [1, -0.5, 0.6], [-0.5, 1, -0.4]], float)
        ev = {"id": "Maduo", "lat": y[0], "lon": x[0]}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "c.tsv"

            def put(coeff):
                with path.open("w") as f:
                    f.write("\t".join(COLUMNS) + "\n")
                    for sid, c in reversed(list(zip(ids, coeff, strict=True))):
                        f.write("\t".join(map(str, ["Maduo", "AU", sid, 34.5, 98.5, *c])) + "\n")

            put(np.zeros((3, 3)))
            grid = base.copy()
            shift = apply_table(grid, y, x, ev, "AU", ids, path)
            np.testing.assert_array_equal(grid, base)
            np.testing.assert_array_equal(shift, [0, 0, 0])
            coeff = np.array([[0.2, 0.01, 0.02], [-0.1, -0.02, 0.01], [0.4, 0.03, -0.01]])
            put(coeff)
            grid = base.copy()
            shift = apply_table(grid, y, x, ev, "AU", ids, path)
            np.testing.assert_allclose(grid.mean(axis=1), base.mean(axis=1), atol=1e-15)
            np.testing.assert_allclose(shift, -coeff[:, 0] + coeff[:, 0].mean())
            pulse = np.exp(-2j * np.pi * 0.7 * shift)[None, :, None]
            m, b = source_maps([pulse], [0.7], grid, station_weights=[0.25, 2, 3])
            self.assertEqual(m[0].argmax(), 0)
            self.assertEqual(b[0].argmax(), 0)
            with self.assertRaisesRegex(ValueError, "misses"):
                apply_table(grid, y, x, ev, "EU", ids, path)
