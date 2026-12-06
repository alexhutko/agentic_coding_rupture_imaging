"""Check geographic and phase-alignment decisions that affect reported rupture positions."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import requests

import numpy as np
from obspy import UTCDateTime
import bp_align
import bp_data
import bp_metrics
import bp_plots


class ArrayTests(unittest.TestCase):
    def test_different_apertures_with_the_same_bearing_get_separate_files(self):
        regional = {"name": "AU_az130", "kind": "regional", "idx": [1, 2, 3]}
        subset = dict(regional, idx=[2, 3])
        duplicate = dict(subset, idx=[3, 2])
        groups = bp_data.distinct_array_names([regional, subset, duplicate])
        self.assertEqual([g["name"] for g in groups], ["AU_az130", "AU_aperture2_az130"])
        self.assertIn("aperture 2", bp_plots.array_name(groups[1]["name"]))
        self.assertEqual([g["idx"] for g in groups], [[1, 2, 3], [2, 3]])

    def test_japan_and_korea_share_an_aperture_only_for_available_direct_p(self):
        sta = {
            "lat": np.array([36., 38., 35., 36., 26., 10.]),
            "lon": np.array([128., 141., 140., 128., 128., 140.]),
            "az": np.array([358., 2., 359., 3., 1., 2.]),
            "dist": np.array([50., 60., 29.9, 90.1, 65., 52.]),
        }
        returned = np.array([True, True, True, True, False, True])
        array, = bp_data.geographic_arrays(sta, returned, ["JK"], 10, 2)
        self.assertEqual(array["name"], "JK_az000")
        self.assertEqual(array["idx"].tolist(), [0, 1])

    def test_alaska_uses_station_coordinates_across_networks(self):
        # All four have similar source azimuth. Only the two available
        # stations in Alaska and the Yukon belong to this comparison.
        sta = dict(lat=np.array([63., 62., 44., 64.]), lon=np.array([-150., -140., -118., -151.]),
                   az=np.array([37., 42., 42., 38.]), net=np.array(["AK", "CN", "US", "AK"]))
        array, = bp_data.alaska_array(sta, np.array([True, True, True, False]), 2, 1.5)
        self.assertEqual(array["idx"].tolist(), [0, 1])
        self.assertAlmostEqual(array["az_center"], 39.5)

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

    def test_provider_fallback_before_choosing_bhz(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            heading = "net\tsta\tloc\tcha\tlat\tlon\tprovider\n"
            (folder / "federated_channels.tsv").write_text(
                heading
                + "XX\tONE\t--\tBHZ\t0\t60\thttps://B\nXX\tONE\t--\tHHZ\t0\t60\thttps://A\n"
            )
            (folder / "alternative_routes.tsv").write_text(
                heading + "XX\tONE\t--\tHHZ\t0\t60\thttps://B\n"
            )
            tried = []

            def fake(host, rows, unused, cache):
                n, station, loc, channel, a, b = rows[0]
                tried.append((channel, host))
                state = "error" if host == "https://A" else "ok"
                return [f"{n}.{station}.{loc}.{channel} {a} {b} {state} {host}\n"], [
                    "attempt\n"
                ]

            with (
                patch.object(bp_data, "fetch_chunk", fake),
                patch.object(bp_data, "archive_cache", return_value=None),
            ):
                counts, _ = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ", "BHZ"), folder, ([30, 90], [365, 780]), 120
                )
            self.assertEqual(tried, [("HHZ", "https://A"), ("HHZ", "https://B")])
            self.assertEqual(counts["unresolved_stations"], 0)
            self.assertIn("HHZ", (folder / "selected_channels.tsv").read_text())

    def test_split_only_a_recoverable_bulk_failure(self):
        rows = [
            ("XX", f"S{i}", "", "HHZ", UTCDateTime(0), UTCDateTime(300))
            for i in range(4)
        ]
        for code, expected in [(413, 3), (429, 1)]:
            calls = []

            class Service:
                def fetch(self, url, *, body, kind):
                    n = body.count("\n")
                    calls.append(n)
                    if n > 2:
                        response = requests.Response()
                        response.status_code = code
                        raise requests.HTTPError(f"HTTP {code}", response=response)
                    return b""

            with TemporaryDirectory() as tmp:
                lines, _ = bp_data.fetch_chunk(
                    "https://test.invalid", rows, tmp, Service()
                )
            self.assertEqual(len(lines), 4)
            self.assertEqual(len(calls), expected)

    def test_legacy_cached_records_still_need_a_coverage_check(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "waveforms").mkdir()
            (d / "waveforms/index.txt").write_text(
                "X.A..BHZ 2010-01-01 2010-01-02 ok https://first\n"
                "X.B..BHZ 2010-01-01 2010-01-02 ok https://second continuous-P\n"
                "X.B..BHZ 2010-01-01 2010-01-02 nodata https://third\n"
            )
            _, origin, checked = bp_data.read_index(d)
            self.assertNotIn("X.A..BHZ", checked)
            self.assertIn("X.B..BHZ", checked)
            self.assertEqual(origin["X.B..BHZ"], "https://second")

    def test_only_missing_channels_enter_the_smaller_retry(self):
        rows = [("XX", f"S{i}", "", "HHZ", 0, 1) for i in range(6)]
        calls = []

        def fetch(host, batch, folder, cache):
            calls.append([r[1] for r in batch])
            return [
                f"{n}.{sta}..{cha} 0 1 {'ok' if sta in ('S0', 'S4') else 'nodata'} {host}"
                for n, sta, loc, cha, _, _ in batch
            ], []

        with patch.object(bp_data, "fetch_once", fetch):
            out, _ = bp_data.fetch_chunk("https://center", rows, ".", object())
        self.assertEqual(
            calls, [["S0", "S1", "S2", "S3", "S4", "S5"], ["S1", "S2", "S3"], ["S5"]]
        )
        self.assertEqual(len(out), 6)

    def test_direct_p_shadow_cannot_generate_a_peak(self):
        import bp_stack

        d = np.r_[30.0, 80.0, 90.0]
        tt = np.r_[350.0, 700.0, np.nan]
        dt, _, _ = bp_stack.time_shifts(
            np.array([0.0, 0.0]),
            np.array([0.0, -31.0]),
            np.array([0.0]),
            np.array([60.0]),
            0.0,
            0.0,
            d,
            tt,
        )
        self.assertEqual(dt[0, 0], 0.0)
        self.assertFalse(np.isfinite(dt[1, 0]))
        p = bp_stack.stack(
            np.ones((1, 300)),
            -10.0,
            0.1,
            dt,
            np.zeros(1),
            np.ones(1),
            0.0,
            3.0,
            0.1,
            1.0,
            2,
            1.0,
            1.0,
        )
        np.testing.assert_array_equal(p["direct_p"], [True, False])
        self.assertFalse(p["root"][1].any())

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

    def test_one_second_labels_interpolate_half_beam_samples(self):
        import bp_stack

        t = np.arange(-5.04, 10.0, 0.08)
        # Squaring the beam yields an exactly linear power history.
        observed = np.sqrt(8.0 + t)[None, :]
        out, power, raw = bp_stack.beam_power(observed, t, 0.0, 5.0, 1.0, 0.08, 0.0)
        np.testing.assert_allclose(power[0], 8.0 + out, atol=2e-6)
        np.testing.assert_allclose(raw, power)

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
