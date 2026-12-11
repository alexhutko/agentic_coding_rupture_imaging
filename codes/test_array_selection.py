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

    def test_only_failed_channels_enter_the_smaller_retry(self):
        # S0 and S4 return data, S1 and S3 answer "no data", the others fail.
        # A clean "no data" reply is final; only failed requests are retried.
        rows = [("XX", f"S{i}", "", "HHZ", 0, 1) for i in range(6)]
        calls = []
        state = {"S0": "ok", "S4": "ok", "S1": "nodata", "S3": "nodata"}

        def fetch(host, batch, folder, cache):
            calls.append([r[1] for r in batch])
            return [
                f"{n}.{sta}..{cha} 0 1 {state.get(sta, 'error')} {host}"
                for n, sta, loc, cha, _, _ in batch
            ], []

        with patch.object(bp_data, "fetch_once", fetch):
            out, _ = bp_data.fetch_chunk("https://center", rows, ".", object())
        self.assertEqual(
            calls, [["S0", "S1", "S2", "S3", "S4", "S5"], ["S2", "S5"]]
        )
        self.assertEqual(len(out), 6)

    def test_request_too_large_is_split_until_accepted(self):
        rows = [("XX", f"S{i}", "", "HHZ", 0, 1) for i in range(200)]
        sizes = []

        def fetch(host, batch, folder, cache):
            sizes.append(len(batch))
            state = "error" if len(batch) > 60 else "ok"
            reason = "ERROR 413 Client Error: Content Too Large" if state == "error" else "ok"
            return ([f"{n}.{s}..{c} 0 1 {state} {host}" for n, s, l, c, _, _ in batch],
                    [f"t {host} {n} {s} -- {c} 0 1 {reason}\n" for n, s, l, c, _, _ in batch])

        with patch.object(bp_data, "fetch_once", fetch):
            out, _ = bp_data.fetch_chunk("https://center", rows, ".", object())
        self.assertEqual(sizes, [200, 100, 50, 50, 100, 50, 50])
        self.assertTrue(all(line.split()[3] == "ok" for line in out))

    def test_request_size_halves_after_a_timeout(self):
        entries = [(("XX", f"S{i}"), i, ("XX", f"S{i}", "", "HHZ", 0, 1)) for i in range(1000)]
        sizes = []

        def fetch(host, rows, folder, cache):
            sizes.append(len(rows))
            note = "ERROR earthscope: SocketTimeoutError Timeout" if len(rows) == 200 else "ok"
            return ([f"XX.{r[1]}..HHZ 0 1 {'error' if note != 'ok' else 'ok'} {host}\n" for r in rows],
                    [f"t {host} XX {r[1]} -- HHZ 0 1 {note}\n" for r in rows])

        with patch.object(bp_data, "fetch_chunk", fetch):
            list(bp_data.download_batches({"https://service.earthscope.org": entries}, ".", None))
        # The workers may log in any order, so count the large requests.
        self.assertEqual(sizes.count(200), 3)
        self.assertTrue(all(n <= 100 for n in sizes if n != 200))
        self.assertEqual(sum(sizes), 1000)

    def test_large_request_timeout_is_resent_smaller_not_failed(self):
        calls = []

        def once(host, rows, folder, cache):
            calls.append(len(rows))
            return ([f"XX.{r[1]}..HHZ 0 1 error {host}\n" for r in rows],
                    [f"t {host} XX {r[1]} -- HHZ 0 1 ERROR earthscope: SocketTimeoutError Timeout\n"
                     for r in rows])

        rows = [("XX", f"S{i}", "", "HHZ", 0, 1) for i in range(200)]
        with patch.object(bp_data, "fetch_once", once):
            index, _ = bp_data.fetch_chunk("https://service.earthscope.org", rows, ".", object())
            self.assertEqual(calls, [200])
            self.assertTrue(all(line.split()[3] == "resize" for line in index))
            calls.clear()
            index, _ = bp_data.fetch_chunk("https://service.earthscope.org", rows[:25], ".", object())
            self.assertEqual(calls, [25, 12, 12, 1])
            self.assertTrue(all(line.split()[3] == "error" for line in index))

    def test_closed_center_is_not_a_time_limit(self):
        from download_queue import DownloadStopped

        closed = DownloadStopped("earthscope: three request errors in this event")
        self.assertEqual(bp_data.stop_outcome(closed), "closed")
        budget = DownloadStopped("event acquisition budget reached")
        self.assertEqual(bp_data.stop_outcome(budget), "timelimit")
        budget.sent = True
        self.assertEqual(bp_data.stop_outcome(budget), "cutoff")

    def _one_station(self, folder, routes, alternatives=""):
        heading = "net\tsta\tloc\tcha\tlat\tlon\tprovider\n"
        (folder / "federated_channels.tsv").write_text(heading + routes)
        (folder / "alternative_routes.tsv").write_text(heading + alternatives)

    def test_no_data_is_final_at_one_center_and_the_others_are_still_asked(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self._one_station(
                folder,
                "XX\tONE\t--\tHHZ\t0\t60\thttps://A\nXX\tONE\t--\tBHZ\t0\t60\thttps://A\n",
                "XX\tONE\t--\tHHZ\t0\t60\thttps://B\n",
            )
            tried = []

            def fake(host, rows, unused, cache):
                n, station, loc, channel, a, b = rows[0]
                tried.append((channel, host))
                state = "nodata" if channel == "HHZ" else "ok"
                return [f"{n}.{station}.{loc}.{channel} {a} {b} {state} {host}\n"], ["x\n"]

            with (
                patch.object(bp_data, "fetch_chunk", fake),
                patch.object(bp_data, "archive_cache", return_value=None),
            ):
                counts, _ = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ", "BHZ"), folder, ([30, 90], [365, 780]), 120
                )
                self.assertEqual(tried, [("HHZ", "https://A"), ("HHZ", "https://B"), ("BHZ", "https://A")])
                self.assertEqual((counts["received"], counts["requested"]), (1, 1))
                # A later pass asks neither center for the HHZ channel again.
                tried.clear()
                counts, _ = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ", "BHZ"), folder, ([30, 90], [365, 780]), 120
                )
                self.assertNotIn(("HHZ", "https://B"), tried)
                self.assertNotIn(("HHZ", "https://A"), tried)

    def test_resized_stations_are_requested_again_in_the_same_pass(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self._one_station(folder, "XX\tONE\t--\tHHZ\t0\t60\thttps://A\n")
            replies = ["resize", "ok"]

            def fake(host, rows, unused, cache):
                state = replies.pop(0)
                return [f"{n}.{s}.{l}.{c} {a} {b} {state} {host}\n"
                        for n, s, l, c, a, b in rows], []

            with (
                patch.object(bp_data, "fetch_chunk", fake),
                patch.object(bp_data, "archive_cache", return_value=None),
            ):
                counts, rounds = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ",), folder, ([30, 90], [365, 780]), 120
                )
            self.assertEqual((counts["received"], counts["provider_error"], rounds), (1, 0, 2))

    def test_later_pass_sends_never_requested_stations_first(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self._one_station(
                folder, "IU\tONE\t--\tHHZ\t0\t60\thttps://A\nXX\tTWO\t--\tHHZ\t10\t60\thttps://A\n"
            )
            order = []

            def fake(host, rows, unused, cache):
                order.extend(s for _, s, *_ in rows)
                return [f"{n}.{s}.{l}.{c} {a} {b} error {host}\n" for n, s, l, c, a, b in rows], []

            with (
                patch.object(bp_data, "fetch_chunk", fake),
                patch.object(bp_data, "archive_cache", return_value=None),
            ):
                bp_data.acquire_observations(ev, 30, 90, ("HHZ",), folder,
                                             ([30, 90], [365, 780]), 120, sent={("IU", "ONE")})
            self.assertEqual(order, ["TWO", "ONE"])  # IU would otherwise go first

    def test_time_limit_is_reported_separately_and_resumed(self):
        ev = dict(lat=0.0, lon=0.0, time=UTCDateTime("2010-01-01"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self._one_station(
                folder,
                "XX\tONE\t--\tHHZ\t0\t60\thttps://A\nXX\tTWO\t--\tHHZ\t0\t61\thttps://A\n"
                "XX\tTRE\t--\tHHZ\t0\t62\thttps://A\n",
            )
            first = {"ONE": "ok", "TWO": "nodata", "TRE": "timelimit"}
            asked = []
            plan = [first, {"TRE": "ok"}]

            def fake(host, rows, unused, cache):
                states = plan[0]
                asked.extend(s for _, s, *_ in rows)
                return [f"{n}.{s}.{l}.{c} {a} {b} {states.get(s, 'ok')} {host}\n"
                        for n, s, l, c, a, b in rows], []

            with (
                patch.object(bp_data, "fetch_chunk", fake),
                patch.object(bp_data, "archive_cache", return_value=None),
            ):
                counts, _ = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ",), folder, ([30, 90], [365, 780]), 120
                )
                self.assertEqual(counts["received"], 1)
                self.assertEqual(counts["no_data"], 1)
                self.assertEqual(counts["not_requested_time_budget"], 1)
                self.assertEqual(counts["provider_error"], 0)
                self.assertEqual(counts["requested"], 2)  # never-sent requests are not counted
                outcomes = (folder / "station_outcomes.tsv").read_text()
                self.assertIn("not_requested_time_budget", outcomes)
                # Resume: only the station that was never requested is asked for.
                plan.pop(0)
                asked.clear()
                counts, _ = bp_data.acquire_observations(
                    ev, 30, 90, ("HHZ",), folder, ([30, 90], [365, 780]), 120
                )
                self.assertNotIn("TWO", asked)
                self.assertIn("TRE", asked)
                self.assertEqual(counts["not_requested_time_budget"], 0)

    def test_requests_cover_every_region_before_dense_clusters(self):
        sta = dict(
            net=np.array(["TX", "TX", "TX", "IU", "AU"]),
            lat=np.array([31.0, 31.001, 31.002, 10.0, -30.0]),
            lon=np.array([-100.0, -100.0, -100.0, 20.0, 140.0]),
        )
        order = bp_data.request_tiers(sta, [0, 1, 2, 3, 4])
        ranked = sorted(order, key=order.get)
        self.assertEqual(ranked[0], 3)  # GSN first
        self.assertEqual(set(ranked[1:3]), {0, 4})  # one per 10 km cell next
        self.assertEqual(set(ranked[3:]), {1, 2})  # then the dense cluster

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
