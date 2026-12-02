"""Check geographic and phase-alignment decisions that affect reported rupture positions."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from obspy import UTCDateTime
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
