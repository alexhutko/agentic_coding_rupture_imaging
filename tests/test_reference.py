"""Regression checks for frozen inputs, no-data controls, receiver and peak evidence."""

import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from obspy import Stream, Trace, UTCDateTime
import requests

from rupture_imaging.compare import match, load_table
from rupture_imaging.fdsn import Cache, CONTROL, FED
from rupture_imaging.products import save_power


def response(status, content=b""):
    result = requests.Response()
    result.status_code = status
    result._content = content
    result.url = FED
    return result


def waveform():
    tr = Trace(data=np.arange(1221, dtype=np.int32))
    tr.stats.network, tr.stats.station, tr.stats.location, tr.stats.channel = (
        "IU",
        "MAJO",
        "00",
        "BHZ",
    )
    tr.stats.starttime = UTCDateTime("2025-06-01")
    tr.stats.sampling_rate = 20
    raw = io.BytesIO()
    Stream([tr]).write(raw, format="MSEED")
    return raw.getvalue()


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.work = TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name)

    def test_input_identity_and_corruption(self):
        cache = Cache(self.root)
        with patch("rupture_imaging.fdsn.exchange", return_value=response(200, b"product")):
            cache.fetch(FED, kind="product")
        with patch(
            "rupture_imaging.fdsn.exchange",
            side_effect=AssertionError("Replay used the network"),
        ):
            replay = Cache(self.root, True, cache.inputs)
            self.assertEqual(replay.fetch(FED, kind="product"), b"product")
            with self.assertRaises(FileNotFoundError):
                replay.fetch(FED, params={"new": 1}, kind="product")
            (file,) = self.root.glob("*.bin")
            file.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                replay.fetch(FED, kind="product")
            self.assertEqual(len(replay.missing), 2)

    def test_empty_request_with_healthy_control(self):
        cache = Cache(self.root)
        with patch(
            "rupture_imaging.fdsn.exchange",
            side_effect=[response(204), response(200, waveform())],
        ) as send:
            self.assertEqual(cache.fetch(FED, kind="routes"), b"")
            self.assertEqual(send.call_args_list[-1].kwargs["payload"].decode().strip(), CONTROL)
        self.assertFalse(list(self.root.glob("cooldown-*")))
        with patch("rupture_imaging.fdsn.exchange", side_effect=AssertionError):
            self.assertEqual(Cache(self.root, True, cache.inputs).fetch(FED, kind="routes"), b"")

    def test_only_empty_waveform_triggers_cooldown(self):
        cache = Cache(self.root)
        with patch("rupture_imaging.fdsn.exchange", side_effect=[response(204), response(503)]):
            with self.assertRaises(requests.HTTPError):
                cache.fetch(FED, kind="routes")
        self.assertFalse(list(self.root.glob("cooldown-*")))
        with (
            patch("rupture_imaging.fdsn.time.time", side_effect=[100, 100, 431]),
            patch("rupture_imaging.fdsn.time.sleep") as sleep,
            patch(
                "rupture_imaging.fdsn.exchange",
                side_effect=[
                    response(204),
                    response(204),
                    response(200, b"#header\nrecord"),
                    response(200, b"recovered"),
                ],
            ) as send,
        ):
            self.assertEqual(cache.fetch(FED, kind="product"), b"recovered")
            self.assertIn("availability", send.call_args_list[2].args[0])
            sleep.assert_called_once_with(330)
        (item,) = self.root.glob("cooldown-*")
        self.assertEqual(float(item.read_text()), 430)
        self.assertEqual(cache.probes[-1]["availability_rows"], 1)

    def test_corrupt_waveform_is_never_cached(self):
        with patch(
            "rupture_imaging.fdsn.exchange",
            return_value=response(200, b"<html>server error</html>"),
        ):
            with self.assertRaises(Exception):
                Cache(self.root).fetch(FED, kind="waveform")
        self.assertFalse(list(self.root.glob("*.bin")))

    def test_peak_alignment_uses_shared_seconds_and_positive_time_peak(self):
        path = self.root / "peaks.txt"
        path.write_text(
            "Time Lat Lon DataPeak DataMedian\n-1 0 0 10 0\n0 0 0 2 0\n1 1 2 4 0\n3 1 2 3 0\n"
        )
        a = load_table(path)
        b = a.copy()
        b[2, 0] = 2
        ii, jj = match(a, b)
        self.assertEqual(a[ii, 0].tolist(), [0, 3])
        self.assertEqual(b[jj, 0].tolist(), [0, 3])
        self.assertEqual(a[:, 3].tolist(), [2.5, 0.5, 1, 0.75])

    def test_captured_power_preserves_grid_and_time_order(self):
        stack = {
            "1.0_2.0": {"0.0": 3.0, "1.0": 8.0},
            "1.1_2.0": {"0.0": 7.0, "1.0": 8.0},
        }
        (self.root / "data").mkdir()
        save_power(self.root, stack, {})
        with np.load(self.root / "data" / "beam-power.npz", allow_pickle=False) as cube:
            self.assertEqual(cube["locations_deg"].tolist(), [[1.0, 2.0], [1.1, 2.0]])
            self.assertEqual(cube["time_s"].tolist(), [0.0, 1.0])
            self.assertEqual(cube["data_power"].tolist(), [[3.0, 8.0], [7.0, 8.0]])


class ResponseTests(unittest.TestCase):
    def test_half_power_crossings_interpolate_and_detect_clipped_edge(self):
        from rupture_imaging.resolution import crossings

        self.assertEqual(
            crossings(np.arange(5.0), np.array([0.0, 0.25, 1.0, 0.5, 0.0])),
            (1 + 1 / 3, 3.0),
        )
        self.assertEqual(crossings(np.arange(3.0), np.array([0.7, 1.0, 0.0])), (None, 1.5))

    def test_grid_order_does_not_move_the_peak(self):
        from rupture_imaging.resolution import measure

        loc = np.array([[y, x] for y in (-0.1, 0, 0.1) for x in (-0.1, 0, 0.1)])[::-1]
        power = np.exp(-((loc / 0.08) ** 2).sum(axis=1))
        _, _, _, result = measure(loc, power)
        self.assertEqual(result["peak_lat_lon"], [0.0, 0.0])
        self.assertGreater(result["north_south_half_power_width_km"], 11.0)
        self.assertLess(result["east_west_half_power_width_km"], 17.0)
        self.assertIsNone(result["strongest_secondary_spatial_maximum"])

    def test_secondary_spatial_maximum_can_lie_on_grid_edge(self):
        from rupture_imaging.resolution import measure

        geo = np.array([(y, x) for y in range(5) for x in range(5)])
        field = np.zeros((5, 5))
        field[0, 0], field[2, 2], field[2, 3] = 0.32, 1.0, 0.6
        _, _, _, result = measure(geo, field.ravel())
        lobe = result["strongest_secondary_spatial_maximum"]
        self.assertEqual(lobe["peak_lat_lon"], [0, 0])
        self.assertEqual(lobe["relative_power"], 0.32)
        self.assertTrue(lobe["on_grid_edge"])


class PairedMovieTests(unittest.TestCase):
    def test_uses_private_input_cubes_and_preserves_three_frames_per_panel(self):
        import json
        import shutil
        from rupture_imaging.paired_images import render_pair

        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("FFmpeg and ffprobe are required by the reference application")
        with TemporaryDirectory() as temp:
            root = Path(temp)
            geo = np.array(
                [
                    (y, x)
                    for y in (-0.4, -0.3, -0.2, -0.1, 0)
                    for x in (119.6, 119.7, 119.8, 119.9, 120.0)
                ]
            )
            beam = np.exp(-np.sum(((geo - [-0.2, 119.8]) / 0.14) ** 2, axis=1))[:, None] * np.array(
                [[0.3, 1.0, 0.4]]
            )
            file = root / "peak.txt"
            file.write_text(
                "Time Lat Lon DataPeak DataMedian\n-1 -.2 119.8 .3 .1\n0 -.2 119.8 1 .1\n1 -.2 119.8 .4 .1\n"
            )
            paths = []
            for name, n, kind in (
                ("r2", 2, "observed"),
                ("r1", 1, "observed"),
                ("w2", 2, "weighted_point_source"),
                ("w1", 1, "weighted_point_source"),
            ):
                folder = root / name
                paths.append(folder)
                (folder / "data").mkdir(parents=True)
                (folder / "figures").mkdir()
                (folder / "figures/accepted-stations.csv").write_text("nslc\nTEST.R1..BHZ\n")
                shutil.copyfile(file, folder / "data/BP_PeakAmps.txt")
                event = {
                    "Latitude": "-.2",
                    "Longitude": "119.8",
                    "Region": "Fixture",
                    "ForeignId": "fixture",
                }
                (folder / "manifest.json").write_text(
                    json.dumps(
                        dict(
                            status="completed",
                            input_type=kind,
                            array="AU",
                            upstream="fixed",
                            event=event,
                            root=n,
                            power_order="native" if n == 2 else "square_then_average",
                            grid_factor=1,
                            inputs={},
                        )
                    )
                )
                np.savez(
                    folder / "data/beam-power.npz",
                    data_power=beam,
                    locations_deg=geo,
                    time_s=[-1, 0, 1],
                    **({"point_source_power": beam} if n == 2 and kind == "observed" else {}),
                )
            render_pair(*paths, file, root / "paired")
            result = json.loads((root / "paired/paired-images.json").read_text())
            self.assertEqual(result["frames"], 3)
            self.assertEqual(set(result["roots"]), {"root2", "linear"})
            for name in result["roots"]:
                self.assertTrue((root / "paired" / name / "data-and-point-source.mp4").is_file())
                self.assertTrue(result["roots"][name]["point_source_recovery"]["recovered"])
            linear = json.loads((root / "paired/linear/point-source.json").read_text())
            self.assertEqual(linear["power_order"], "square_then_average")
