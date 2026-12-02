"""Check geographic and phase-alignment decisions that affect reported rupture positions."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from obspy import UTCDateTime
import bp_align
import bp_data
import bp_metrics
import bp_plots


class ArrayTests(unittest.TestCase):
    def test_two_components_at_one_station(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "federated_channels.tsv").write_text(
                "net\tsta\tloc\tcha\tlat\tlon\tprovider\nXX\tONE\t--\tBHZ\t0\t60\thttps://A\n"
                "XX\tONE\t00\tHHZ\t0\t60\thttps://B\nXX\tNEAR\t--\tHHZ\t0\t10\thttps://A\n"
            )
            all_stations, _ = bp_data.find_stations(ev, 30, 90, True, ("BHZ", "HHZ"), p)
            self.assertEqual(list(all_stations["cha"]), ["HHZ"])
            (p / "waveforms").mkdir()
            (p / "waveforms" / "XX.ONE..BHZ.mseed").touch()
            available, _ = bp_data.find_stations(
                ev, 30, 90, True, ("BHZ", "HHZ"), p, available_only=True
            )
            self.assertEqual(list(available["cha"]), ["BHZ"])

    def test_footprint_controls(self):
        y, x = np.mgrid[-20:21, -20:21]

        def lobe(yc, xc, s=2):
            return np.exp(-((y - yc) ** 2 + (x - xc) ** 2) / (2 * s * s))

        point = lobe(0, 0)
        cases = [
            point,
            0.07 * lobe(4, 7),
            0.04 * point,
            lobe(0, 0) + 0.9 * lobe(0, 11),
            lobe(0, 0, 7),
            lobe(-20, 2),
        ]
        shape = point.shape
        cube = np.stack(cases, axis=-1).reshape((-1, len(cases)))
        arf = np.column_stack([point.ravel()] * len(cases))
        keep, measure = bp_metrics.isolated_power_peaks(cube, arf, shape, 0.05)
        self.assertEqual(list(keep), [True, True, False, False, False, False])
        self.assertEqual(measure[3][-1], "separate half-power lobes")
        stricter, _ = bp_metrics.isolated_power_peaks(cube, arf, shape, 0.1)
        self.assertFalse(stricter[1])

    def test_first_arrival_window_has_a_fixed_amplitude_reference(self):
        # A later, larger pulse must not define the static correction.
        dt = 0.04
        t = np.arange(-40, 100, dt)
        pulse = (
            0.12 * np.exp(-(((t - 4) / 2) ** 2))
            - 0.4 * np.exp(-(((t - 17) / 2.0) ** 2))
            + np.exp(-(((t - 62) / 3) ** 2))
        )
        waves = np.tile(pulse, (5, 1))
        opts = dict(
            xc_win_lo=15.0,
            xc_win_hi=8.0,
            xc_maxlag=5.0,
            ccmin=0.55,
            fmin=0.25,
            fmax=1.0,
        )
        for target, qualifies in ((0.25, True), (0.50, False)):
            _, w = bp_align.coarse_alignment(
                waves,
                waves,
                -40.0,
                dt,
                np.ones(5, bool),
                opts,
                refine=False,
                fraction=target,
                signal_end=80.0,
            )
            self.assertEqual(w["passed"], qualifies)
            self.assertAlmostEqual(w["fraction_achieved"], 0.4, places=3)
            self.assertLessEqual(w["end_s"], 25.0)
            self.assertGreater(w["end_s"], 16.0)

    def test_event_filenames(self):
        self.assertEqual(
            bp_plots.event_filename({"place": "Tohoku, Japan"}, "station_arrays.png"),
            "Tohoku_station_arrays.png",
        )
        self.assertEqual(
            bp_plots.event_filename({"place": "Kaikōura, New Zealand"}, "anim_AU.mp4"),
            "Kaikoura_anim_AU.mp4",
        )


if __name__ == "__main__":
    unittest.main()
