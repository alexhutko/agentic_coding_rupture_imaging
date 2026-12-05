"""A known horizontal travel-time bias must be recovered on independent events."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bp_stack
import calibrate_aftershocks as calibration
import numpy as np
import sebp


class AftershockLocations(unittest.TestCase):
    def test_offline_search_uses_saved_aftershocks_when_earlier_catalog_is_missing(self):
        from unittest.mock import Mock

        event = dict(time="2020-01-01T00:00:00Z", lat=35., lon=140., depth=12., mag=7.5)
        header = "id\ttime\tlatitude\tlongitude\tdepth\tmag\tstatus\n"
        saved = header + ("after\t2020-01-03T00:00:00Z\t35\t140\t12\t5.4\treviewed\n"
                          "distant\t2020-01-04T00:00:00Z\t55\t140\t12\t5.5\treviewed\n")
        service = Mock(offline=True)
        service.fetch.side_effect = FileNotFoundError("offline")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "candidate_origins.tsv"
            original.write_text(saved)
            found = calibration.candidates(event, root, service, "both")
            self.assertEqual([(r["id"], r["period"]) for r in found], [("after", "after")])
            self.assertEqual(original.read_text(), saved)
            self.assertEqual(calibration.candidates(event, root, service, "prior"), [])
            original.unlink()
            service.fetch.side_effect = [FileNotFoundError("missing earlier search"),
                                         saved.partition("distant")[0].replace("\t", ",").encode()]
            found = calibration.candidates(event, root, service, "both")
            self.assertEqual([r["id"] for r in found], ["after"])
            self.assertEqual(calibration.read_rows(root / "origin_search_coverage.tsv")[1]["source"], "ComCat search")

    def test_same_earthquake_recorded_for_another_mainshock_is_reused_offline(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            donor, target = root / "before", root / "after"
            for folder in ("all_routes", "stations", "waveforms"):
                (donor / folder).mkdir(parents=True, exist_ok=True)
            sid = "IU.TEST.00.BHZ"
            channels = "net\tsta\tloc\tcha\tlat\tlon\tprovider\nIU\tTEST\t00\tBHZ\t10\t20\tEarthScope\n"
            (donor / "all_routes/federated_channels.tsv").write_text(channels)
            for file in ("waveforms/" + sid + ".mseed", "stations/" + sid + ".xml"):
                (donor / file).write_bytes(b"original")
            with (patch.object(calibration, "Cache") as service,
                  patch.object(calibration.bp_stack, "tt_table", return_value=([30, 90], [300, 790])),
                  patch.object(calibration.bp_data, "acquire_observations") as acquire,
                  patch.object(calibration.bp_data, "find_stations", return_value=({"dist":np.array([55.])}, None))):
                calibration.observations({"id":"aftershock", "depth":20}, target, {sid}, root, root, True, [donor])
            self.assertEqual((target / "federated_channels.tsv").read_text(), channels)
            self.assertEqual((target / ("waveforms/" + sid + ".mseed")).read_bytes(), b"original")
            self.assertEqual((target / ("stations/" + sid + ".xml")).read_bytes(), b"original")
            self.assertTrue(acquire.call_args.kwargs["cache_only"])
            service.return_value.verify_earthscope.assert_not_called()

    def test_prior_search_cannot_admit_a_later_catalog_event(self):
        from unittest.mock import Mock

        rows = ("id,time,latitude,longitude,depth,mag,status,horizontalError\n"
                "early,2019-06-01T00:00:00Z,35,140,12,5.3,reviewed,3\n"
                "later,2020-06-01T00:00:00Z,35,140,12,5.6,reviewed,3\n")
        service = Mock()
        service.fetch.return_value = rows.encode()
        event = dict(time="2020-01-01T00:00:00Z", lat=35., lon=140., depth=12., mag=7.5)
        with TemporaryDirectory() as directory:
            selected = calibration.candidates(event, Path(directory), service, "prior")
            self.assertEqual([r["id"] for r in selected], ["early"])
            self.assertLess(service.fetch.call_args.kwargs["params"]["endtime"], event["time"])
            self.assertEqual(calibration.candidates(event, Path(directory), service, "prior")[0]["id"], "early")
            self.assertEqual(service.fetch.call_count, 1)

    def test_withheld_waveform_times_recover_known_displacement(self):
        distances = np.linspace(0, 100, 501)
        model = distances, 6.5 * distances
        stations = [
            (35.0, -75.0),
            (45.0, -110.0),
            (49.0, -125.0),
            (19.0, -99.0),
            (64.0, -148.0),
            (42.0, -81.0),
            (31.0, -111.0),
            (52.0, -106.0),
            (60.0, -120.0),
            (24.0, -103.0),
        ]
        roster = [
            dict(station=str(i), latitude=y, longitude=x) for i, (y, x) in enumerate(stations)
        ]
        slat, slon = np.array(stations).T
        records = []
        for i, (y, x) in enumerate(
            [
                (11.0, -45.0),
                (11.25, -45.55),
                (10.75, -45.45),
                (11.30, -44.50),
                (10.65, -44.65),
                (10.92, -45.12),
            ]
        ):
            apparent = bp_stack.point_at(y, x, 20 / bp_stack.KM_PER_DEG, 85.0)
            times = np.interp(bp_stack.dist_az(*apparent, slat, slon)[0], *model)
            origin = dict(id=str(i), latitude=y, longitude=x, depth=17.0)
            picks = [{**r, "observed_P_s": t + 13.75} for r, t in zip(roster, times, strict=True)]
            records.append((origin, picks, model))
        with TemporaryDirectory() as tmp, patch("fit_sebp.bp_stack.tt_table", return_value=model):
            root = Path(tmp)
            directory = root / "event" / "array"
            directory.mkdir(parents=True)
            calibration.validate("event", "array", roster, (0.25, 1.0), records, directory, root)
            rows = calibration.read_rows(directory / "withheld.tsv")
            self.assertEqual(len(rows), len(records))
            self.assertTrue(all(abs(float(r["uncorrected_offset_km"]) - 20) < 0.01 for r in rows))
            self.assertLess(max(float(r["withheld_corrected_offset_km"]) for r in rows), 1.0)
            path, _ = sebp.tested_table(
                "event", "array", [r["station"] for r in roster], (0.25, 1.0), root
            )
            self.assertIsNotNone(path)
            rows[0]["search_boundary"] = "1"
            calibration.table(directory / "withheld.tsv", tuple(rows[0]), rows)
            self.assertIsNone(sebp.tested_table("event", "array", ["1"], (0.25, 1.0), root)[0])
            empty = [(origin, [], travel) for origin, _, travel in records]
            calibration.validate("event", "array", roster, (0.25, 1.0), empty, directory, root)
            for product in ("locations.tsv", "withheld.tsv", "sebp.tsv"):
                self.assertFalse((directory / product).exists())


if __name__ == "__main__":
    unittest.main()
