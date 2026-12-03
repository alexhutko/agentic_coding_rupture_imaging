"""Source location and covariance checks for MUSIC on a small, asymmetric array."""

import unittest
import numpy as np
from music import spectral_windows, source_maps


class MusicTests(unittest.TestCase):
    def test_delayed_time_series_locate_the_injected_source(self):
        # The second trial source predicts a different P lag at each station.
        rate = 40
        t = np.arange(400) / rate
        lag = np.array([-0.8, -0.4, -0.1, 0.3, 0.55, 0.6, 1.15])
        grid = np.array([np.zeros_like(lag), lag, -lag, 2 * lag])
        traces = np.cos(2 * np.pi * 0.5 * (t[None, :] - lag[:, None]))
        frequencies, x = spectral_windows(traces, rate, (0.49, 0.51))
        music, beam = source_maps([x], frequencies, grid)
        for field in (music, beam):
            self.assertEqual(np.argmax(field[0]), 1)
        with self.assertRaisesRegex(ValueError, "rank"):
            source_maps([x], frequencies, grid, rank=2)

    def test_two_independent_sources_against_full_covariance(self):
        rng = np.random.default_rng(19)
        stations, tapers = 12, 5
        delays = rng.uniform(-2, 2, (20, stations))
        frequencies = [0.4, 0.8]
        spectra = []
        for freq in frequencies:
            waves = np.exp(-2j * np.pi * freq * delays[[4, 11]].T)
            independent = rng.normal(size=(2, tapers)) + 1j * rng.normal(
                size=(2, tapers)
            )
            noise = 0.07 * (
                rng.normal(size=(stations, tapers))
                + 1j * rng.normal(size=(stations, tapers))
            )
            spectra.append(waves @ independent + noise)
        music, beam = source_maps([np.asarray(spectra)], frequencies, delays, rank=2)
        expected_music = np.zeros(len(delays))
        expected_beam = np.zeros(len(delays))
        for freq, x in zip(frequencies, spectra):
            covariance = x @ x.conj().T / tapers
            _, eigenvectors = np.linalg.eigh(covariance)
            noise_vectors = eigenvectors[:, :-2]
            for i, times in enumerate(delays):
                a = np.exp(-2j * np.pi * freq * times)
                expected_music[i] += (
                    stations / np.linalg.norm(noise_vectors.conj().T @ a) ** 2
                )
                expected_beam[i] += np.vdot(a, covariance @ a).real / stations
        np.testing.assert_allclose(music[0], expected_music, rtol=3e-11)
        np.testing.assert_allclose(beam[0], expected_beam, rtol=3e-13)
        self.assertEqual(set(np.argsort(music[0])[-2:]), {4, 11})
        delays[0, 0] = np.nan
        for field in source_maps([np.asarray(spectra)], frequencies, delays, rank=2):
            self.assertTrue(np.isnan(field[0, 0]))
