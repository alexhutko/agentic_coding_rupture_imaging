"""User-visible choices that affect the station roster and paired source images."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import bp_data
import bp_stack
from compare_imaging import METHODS
from run_rupture_imaging import calibration_stations, catalog_event, main
import sebp


class ImagingCommand(unittest.TestCase):
    def test_fast_never_calibrates_and_full_searches_all_arrays(self):
        with TemporaryDirectory() as folder, patch("run_rupture_imaging.subprocess.run") as run:
            run.return_value.returncode = 0
            for preset in ("fast", "full"):
                run.reset_mock()
                main(["--method", "compare", "--event", "Gorkha", "--preset", preset, "--work", folder])
                commands = [call.args[0] for call in run.call_args_list]
                prep, scan = commands[0], commands[-1]
                self.assertEqual(any(any("calibrate_aftershocks.py" in x for x in cmd) for cmd in commands),
                                 preset == "full")
                for command in (prep, scan):
                    self.assertEqual("--auto-sebp-dir" in command, preset == "full")
                    self.assertNotIn("--sebp-table", command)
                self.assertIn("all", scan)
                self.assertNotIn("-nolf", prep)
            with self.assertRaises(SystemExit):
                main(["--method", "bp", "--event", "Gorkha", "--preset", "fast", "--corrections", "slowness"])

    def test_checked_corrections_are_specific_to_band_array_and_station(self):
        with TemporaryDirectory() as empty:
            for (event, array), study in sebp.EUROPEAN_TRANSFERS.items():
                data = Path(__file__).resolve().parents[1] / "validation/sebp"
                with (data / (study + "_Europe_stations.tsv")).open() as stream:
                    ids = [row["station"] for row in csv.DictReader(stream, delimiter="\t")]
                self.assertTrue(sebp.tested_table(event, array, ids, (.25, 1.), empty)[0])
                self.assertIsNone(sebp.tested_table(event, array, ids, (.05, .25), empty)[0])
                self.assertIsNone(sebp.tested_table(event, "another", ids, (.25, 1.), empty)[0])
                self.assertIsNone(sebp.tested_table(event, array, ids + ["ZZ.EXTRA..HHZ"], (.25, 1.), empty)[0])

    def test_catalog_names_and_ambiguous_places(self):
        self.assertEqual(catalog_event("Gorkha")["id"], "us20002926")
        self.assertEqual(catalog_event("pALu")["id"], "us1000h3p4")
        # The named Illapel reference is the M8.3 mainshock. A M7 aftershock shares its place name.
        self.assertEqual(catalog_event("Illapel")["id"], "us20003k7a")
        self.assertEqual(catalog_event("us20003k7w")["id"], "us20003k7w")
        with self.assertRaisesRegex(ValueError, "earthquakes match"):
            catalog_event("Japan")

    def test_azimuth_crosses_north_and_requires_data(self):
        stations = dict(
            az=np.array([350, 10, 15, 180, 355]),
            lat=np.full(5, 46),
            lon=np.full(5, 125),
        )
        (array,) = bp_data.azimuth_array(
            stations, np.array([True, True, True, True, False]), 0, 10, 2
        )
        self.assertEqual(array["name"], "NEC_az000")
        np.testing.assert_array_equal(array["idx"], [0, 1])

    def test_manual_origin_and_azimuth_reach_both_methods(self):
        with (
            TemporaryDirectory() as folder,
            patch("run_rupture_imaging.subprocess.run") as run,
        ):
            run.return_value.returncode = 0
            main(
                [
                    "--method",
                    "compare",
                    "-time",
                    "2011-03-11T05:46:24Z",
                    "-lat",
                    "38.1",
                    "-lon",
                    "142.9",
                    "-depth",
                    "29",
                    "-mag",
                    "9.1",
                    "-azimuth",
                    "40",
                    "--work",
                    folder,
                    "--offline",
                ]
            )
            first, calibration, second = [call.args[0] for call in run.call_args_list]
            self.assertTrue(calibration[1].endswith("calibrate_aftershocks.py"))
            self.assertIn("--auto-sebp-dir", second)
            self.assertEqual(second[second.index("--spacing-km")+1], "2")
            self.assertEqual(second[second.index("--trace-policy")+1], "bp")
            self.assertEqual(first[first.index("-azimuth") + 1], "40.0")
            self.assertIn("-align-only", first)
            self.assertIn("-prepared", first)
            self.assertEqual(
                first[first.index("--trace-policy") + 1],
                second[second.index("--trace-policy") + 1],
            )
            self.assertEqual(tuple(METHODS), ("third_root_BP", "MUSIC"))

    def test_calibration_is_for_one_event_and_array(self):
        with TemporaryDirectory() as folder:
            table = Path(folder) / "picks.tsv"
            with table.open("w") as f:
                csv.writer(f, delimiter="\t").writerows(
                    [
                        ("event_id", "array", "station"),
                        ("event", "EU_az315", "AB.S1..HHZ"),
                        ("event", "AU_az100", "AB.S2..BHZ"),
                    ]
                )
            self.assertEqual(
                calibration_stations(table, "event", None, 315),
                ("EU_az315", ["AB.S1..HHZ"]),
            )
            with self.assertRaisesRegex(ValueError, "Choose one calibrated array"):
                calibration_stations(table, "different", None, 315)

    def test_signed_only_stack_and_point_source(self):
        rng = np.random.default_rng(14)
        traces = rng.normal(size=(3, 1000)).astype("f4")
        delays = np.array([[0.0, 0.0, 0.0], [0.01, 0.23, -0.70], [0.03, -0.2, 0.31]])
        weights = np.array([1.0, 2.0, 4.0])
        for sampling in ("nearest", "interpolated"):
            for point_source in [False, True] if sampling == "nearest" else [False]:
                wave = traces[:1] if point_source else traces
                args = (
                    wave,
                    -4.0,
                    0.02,
                    delays,
                    np.zeros(3),
                    weights,
                    0.0,
                    6.0,
                    0.26,
                    1.0,
                    2,
                    2.0,
                    0.0,
                )
                both = bp_stack.stack(
                    *args, sampling=sampling, point_source=point_source
                )
                signed = bp_stack.stack(
                    *args, sampling=sampling, point_source=point_source, root_only=True
                )
                self.assertEqual(set(signed), {"root", "tau", "direct_p"})
                np.testing.assert_allclose(
                    signed["root"], both["root"], rtol=2e-6, atol=1e-7
                )
        power = bp_stack.point_source_footprint(
            delays, np.zeros(3), np.ones(3, bool), weights, 0.02, 0.26, (0.25, 1.0), 1.0, nroot=3
        )
        self.assertEqual(int(power.argmax()), 0)
        translated = bp_stack.point_source_footprint(
            delays + 5,
            np.zeros(3),
            np.ones(3, bool),
            weights,
            0.02,
            0.26,
            (0.25, 1.0),
            1.0, nroot=3,
        )
        np.testing.assert_allclose(power, translated, rtol=1e-6)


if __name__ == "__main__":
    unittest.main()
