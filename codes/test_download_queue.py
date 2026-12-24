"""Exercise the actual admission database and HTTP client, with local servers only."""

import multiprocessing
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import requests
import federated
from download_queue import DownloadRun, DownloadStopped, RequestQueue, center_name


def send_one(args):
    folder, url, i = args
    q = RequestQueue(Path(folder) / "state", Path(folder) / "current_download_requests")
    run = DownloadRun(f"quake-{i}", q)
    content = federated.exchange(url, run=run, kind="waveform").content
    return content, run.history[0]


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.reply()

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.reply()

    def reply(self):
        s = self.server
        with s.lock:
            s.times.append((self.path, time.monotonic()))
            s.active += 1
            s.peak = max(s.peak, s.active)
        try:
            if self.path == "/busy":
                time.sleep(0.45)
            if self.path == "/wait":
                time.sleep(1.0)
            status = {
                "/limited": 429,
                "/error": 503,
                "/gateway": 504,
                "/empty": 204,
                "/redirect": 302,
            }.get(self.path, 200)
            self.send_response(status)
            if status == 302:
                self.send_header("Location", "/busy")
            if status == 429:
                self.send_header("Retry-After", "350")
            self.end_headers()
            if self.path == "/drip":
                for _ in range(80):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.03)
            elif status == 200:
                self.wfile.write(b"sample")
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            with s.lock:
                s.active -= 1


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.q = RequestQueue(
            self.folder / "state", self.folder / "current_download_requests"
        )
        self.run_ = DownloadRun("test", self.q)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        self.server.lock = threading.Lock()
        self.server.times = []
        self.server.active = self.server.peak = 0
        self.url = "http://127.0.0.1:" + str(self.server.server_port)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def send(self, path, run=None, kind="waveform", count=0):
        return federated.exchange(self.url + path, run=run or self.run_, kind=kind, count=count)

    def test_concurrent_miniseed_headers_and_samples_are_preserved(self):
        from io import BytesIO
        import numpy as np
        from obspy import Stream, Trace
        from federated import read_mseed, write_mseed

        def round_trip(number):
            wave = np.arange(1600, dtype=np.int32) + number
            buffer = BytesIO()
            write_mseed(Stream([Trace(wave)]), buffer)
            raw = buffer.getvalue()
            self.assertEqual(read_mseed(BytesIO(raw), headonly=True)[0].stats.npts, len(wave))
            np.testing.assert_array_equal(read_mseed(BytesIO(raw))[0].data, wave)

        with ThreadPoolExecutor(max_workers=6) as workers:
            list(workers.map(round_trip, range(18)))

    def test_workers_share_pacing_and_slots(self):
        # Separate event processes use the same file on disk.
        with multiprocessing.get_context("spawn").Pool(4) as pool:
            result = pool.map_async(
                send_one, [(str(self.folder), self.url + "/busy", i) for i in range(8)]
            )
            deadline = time.monotonic() + 25
            states = set()
            while not result.ready() and time.monotonic() < deadline:
                states.update(
                    line.split("\t")[0]
                    for line in self.q.display.read_text().splitlines()[2:]
                )
                time.sleep(0.02)
            responses, receipts = zip(*result.get(2))
            self.assertEqual(list(responses), [b"sample"] * 8)
        self.assertIn("waiting", states)
        self.assertIn("active", states)
        self.assertGreaterEqual(self.server.peak, 2)
        self.assertLessEqual(self.server.peak, 3)
        # Each worker's receipt records dispatch and header transmission.
        # Operating-system scheduling can bunch server-handler entry times.
        for key in ("started_utc", "headers_utc"):
            starts = sorted(datetime.fromisoformat(r[key]).timestamp() for r in receipts)
            self.assertGreaterEqual(min(b - a for a, b in zip(starts, starts[1:])), 0.09999)
        self.assertNotIn("quake-", self.q.display.read_text())

    def test_dispatch_and_transmission_spacing_after_delayed_admissions(self):
        # Multiple threads are released at once *after* obtaining provider slots.
        # Under CPU load, the earlier reservation times alone cannot pace HTTP.
        from contextlib import contextmanager

        barrier = threading.Barrier(3)
        normal_slot = self.q.slot

        @contextmanager
        def delayed(run, center, kind, count):
            with normal_slot(run, center, kind, count):
                barrier.wait(timeout=5)
                yield

        with patch.object(self.q, "slot", delayed), ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda _: self.send("/ok"), range(3)))
        for key in ["started_utc", "headers_utc"]:
            stamps = sorted(
                datetime.fromisoformat(r[key]).timestamp() for r in self.run_.history
            )
            self.assertGreaterEqual(
                min(b - a for a, b in zip(stamps, stamps[1:])), 0.09999
            )
        self.assertEqual(
            center_name("https://ws.resif.fr"),
            center_name("https://seisdata.epos-france.fr"),
        )
        self.assertEqual(
            center_name("https://eida.koeri.boun.edu.tr"),
            center_name("https://eida-service.koeri.boun.edu.tr"),
        )

    def test_429_is_global_and_immediate(self):
        other = DownloadRun("overlapping", self.q)
        with self.assertRaises(DownloadStopped):
            self.send("/limited")
        with self.assertRaises(DownloadStopped):
            self.send("/busy", other)
        with self.assertRaises(DownloadStopped):
            self.send("/busy", DownloadRun("next", self.q))
        self.assertEqual([p for p, _ in self.server.times], ["/limited"])

    def test_retired_provider_persists_for_later_catalog_events(self):
        with patch.dict("os.environ", {"RUPTURE_DOWNLOAD_RUN": "same-catalog"}):
            run = DownloadRun("first", self.q)
            with self.assertRaises(DownloadStopped):
                self.send("/limited", run)
            with self.q.transaction() as db:
                db.execute("UPDATE blocks SET until=0")  # Retry-After has expired
            with self.assertRaisesRegex(DownloadStopped, "retired"):
                self.send("/busy", DownloadRun("queued-later", self.q))
        self.assertEqual(
            self.send("/ok", DownloadRun("independent", self.q)).status_code, 200
        )

    def test_local_work_does_not_consume_event_network_budget(self):
        run = DownloadRun("uncached-depth", self.q, stall=0.04, budget=0.09)
        time.sleep(0.10)
        run.check()
        self.assertEqual(run.receipt()["download_elapsed_s"], 0)
        self.assertEqual(self.send("/ok", run).status_code, 200)
        self.assertEqual(run.receipt()["http_request_starts"], 1)

    def test_empty_or_indeterminate_preflight_suppresses_data(self):
        for result in ["empty", "invalid"]:
            with self.subTest(result=result):
                calls = []

                def reply(url, *args, kind, **kwargs):
                    calls.append(kind)
                    response = requests.Response()
                    response.status_code = 204 if result == "empty" else 200
                    response.url = url
                    response._content = b"" if result == "empty" else b"invalid mseed"
                    return response

                q = RequestQueue(self.folder / result, self.folder / (result + ".txt"))
                c = federated.Cache(
                    self.folder / "cache", event=result, run=DownloadRun(result, q)
                )
                with patch.object(federated, "exchange", reply):
                    for suffix in ["first", "second"]:
                        with self.assertRaises(DownloadStopped):
                            c.fetch(self.url + "/" + suffix, kind="archive")
                self.assertEqual(
                    calls,
                    ["control", "availability"] if result == "empty" else ["control"],
                )
                self.assertEqual(q.waiting_time("earthscope") > 329, result == "empty")
                c.write_receipts(self.folder)
                self.assertIn(
                    "IU MAJO 00 BHZ", (self.folder / "download_checks.tsv").read_text()
                )

    def test_repeated_failed_health_checks_hold_new_earthquakes(self):
        for _ in range(3):
            self.q.control_result(False)
        failure = requests.Response()
        failure.status_code = 503
        with (
            patch.object(federated, "RECOVERY_BACKOFF", 0.01),
            patch.object(
                federated.Cache,
                "probe",
                side_effect=[requests.HTTPError("503", response=failure), None],
            ) as probe,
        ):
            self.assertTrue(
                federated.wait_for_catalog_service(self.folder, self.q, "catalog-A")
            )
            self.assertEqual(probe.call_count, 2)
            self.assertEqual(self.q.control_failures(), 0)
            self.assertTrue(
                federated.wait_for_catalog_service(self.folder, self.q, "catalog-A")
            )
            self.assertEqual(probe.call_count, 2)

    def test_temporary_preflight_outage_retries_only_the_control(self):
        cache = federated.Cache(self.folder / "cache", event="outage", run=self.run_)
        failure = requests.Response()
        failure.status_code = 503
        with (
            patch.object(federated, "PREFLIGHT_BACKOFF", 0.02),
            patch.object(
                cache,
                "probe",
                side_effect=[requests.HTTPError("503", response=failure), None],
            ) as probe,
        ):
            cache.verify_earthscope()
            cache.verify_earthscope()
        self.assertEqual(probe.call_count, 2)
        self.assertEqual(cache.preflight, "verified")
        self.assertEqual(self.q.waiting_time("earthscope"), 0)

    def test_gateway_timeout_on_a_large_request_is_not_a_failure(self):
        # EarthScope's gateway answers 504 after 60 s while it assembles 200
        # records. Those stations go again in smaller requests.
        for _ in range(3):
            with self.assertRaises(requests.HTTPError):
                self.send("/gateway", count=200)
        self.assertEqual(self.run_.errors.get(center_name(self.url), 0), 0)
        with self.assertRaises(requests.HTTPError):
            self.send("/gateway", count=40)
        self.assertEqual(self.run_.errors[center_name(self.url)], 1)

    def test_errors_stop_at_three_and_empty_replies_are_separate(self):
        self.send("/empty")
        for _ in range(3):
            with self.assertRaises(requests.HTTPError):
                self.send("/error")
        with self.assertRaises(DownloadStopped):
            self.send("/busy")
        self.assertEqual(len(self.server.times), 4)
        self.assertEqual(self.run_.errors[center_name(self.url)], 3)

    def test_pause_before_the_first_byte_but_no_cut_off_while_data_arrive(self):
        with patch.object(federated, "READ_TIMEOUT", 0.10):
            with self.assertRaises(requests.RequestException):
                self.send("/wait")
            # 80 bytes over 2.4 s, never pausing 0.1 s: a slow but steady data
            # center (INGV) is not cut off.
            self.assertEqual(self.send("/drip").content, b"x" * 80)
        self.assertGreater(self.run_.bytes, 0)
        self.assertEqual(self.run_.errors[center_name(self.url)], 1)

    def test_event_stall_budget_and_redirect(self):
        self.assertEqual(self.send("/redirect").content, b"sample")
        self.assertEqual(self.run_.starts, 2)
        with self.assertRaisesRegex(DownloadStopped, "no data"):
            self.send("/wait", DownloadRun("quiet", self.q, stall=0.24))
        budget = DownloadRun("busy", self.q, stall=3, budget=0.2, grace=0.15)
        with self.assertRaisesRegex(DownloadStopped, "budget"):
            self.send("/drip", budget)
        with self.assertRaisesRegex(DownloadStopped, "budget"):
            self.send("/busy", budget)

    def test_fresh_preflight_once_per_live_event(self):
        from io import BytesIO
        from obspy import Trace, UTCDateTime
        import numpy as np

        tr = Trace(
            np.arange(1200, dtype=np.int32),
            header=dict(
                network="IU",
                station="MAJO",
                location="00",
                channel="BHZ",
                sampling_rate=20,
                starttime=UTCDateTime("2025-06-01T00:00:00"),
            ),
        )
        raw = BytesIO()
        tr.write(raw, format="MSEED")
        calls = []

        def fake(url, params=None, payload=None, **kw):
            calls.append(kw["kind"])
            reply = requests.Response()
            reply.status_code = 200
            reply.url = url
            reply._content = raw.getvalue() if kw["kind"] == "control" else b"public"
            return reply

        with patch.object(federated, "exchange", fake):
            for event in ("first", "second"):
                c = federated.Cache(
                    self.folder / "cache", event=event, run=DownloadRun(event, self.q)
                )
                c.fetch(self.url + "/a" + event, kind="archive")
                c.fetch(self.url + "/b" + event, kind="archive")
                self.assertEqual(c.preflight, "verified")
            c = federated.Cache(self.folder / "cache", event="cached", run=self.run_)
            c.fetch(self.url + "/afirst", kind="archive")
        self.assertEqual(
            calls, ["control", "archive", "archive", "control", "archive", "archive"]
        )


class NetworkTimeTests(unittest.TestCase):
    """The download clocks count only time with this earthquake's request in flight."""

    setUp = DownloadTests.setUp
    send = DownloadTests.send

    def test_waiting_behind_other_earthquakes_uses_no_network_time(self):
        # Three other earthquakes hold every slot at this center for ~0.45 s.
        others = [DownloadRun(f"other-{i}", self.q) for i in range(3)]
        patient = DownloadRun("patient", self.q, stall=5, budget=0.3, grace=0.1)
        with ThreadPoolExecutor(4) as pool:
            busy = [pool.submit(self.send, "/busy", run) for run in others]
            time.sleep(0.15)
            reply = pool.submit(self.send, "/ok", patient).result(timeout=10)
            for job in busy:
                job.result(timeout=10)
        self.assertEqual(reply.content, b"sample")
        self.assertGreater(patient.slot_wait_s, 0.2)
        self.assertLess(patient.network_time(), 0.3)

    def test_at_most_two_earthquakes_download_at_once(self):
        import download_queue

        active, peak, lock = [0], [0], threading.Lock()

        def quake(i):
            run = DownloadRun(f"turn-{i}", self.q)
            with self.q.download_turn(run):
                with lock:
                    active[0] += 1
                    peak[0] = max(peak[0], active[0])
                time.sleep(0.3)
                with lock:
                    active[0] -= 1
            return run.turn_wait_s

        with patch.object(download_queue, "EVENT_SLOTS", 2), ThreadPoolExecutor(5) as pool:
            waits = list(pool.map(quake, range(5)))
        self.assertEqual(peak[0], 2)
        self.assertGreater(max(waits), 0.25)
        self.assertNotIn("turn-", self.q.display.read_text())

    def test_certificate_host_and_configuration_errors(self):
        from download_queue import certified_url

        self.assertEqual(
            certified_url("https://eida-service.koeri.boun.edu.tr/fdsnws/dataselect/1/query"),
            "https://eida.koeri.boun.edu.tr/fdsnws/dataselect/1/query",
        )
        self.assertEqual(certified_url(self.url + "/ok"), self.url + "/ok")
        self.run_.misconfigured("koeri", "certificate does not cover the host")
        with self.assertRaisesRegex(DownloadStopped, "certificate"):
            self.run_.check("koeri")
        self.assertEqual(self.run_.errors, {})
        self.assertIn("koeri: certificate", self.run_.receipt()["configuration_errors"])

    def test_stored_replies(self):
        """Text is stored packed, seismograms as they came, and both read back exactly without a request."""
        import hashlib
        import json

        url = "http://not-a-data-center.invalid/query"
        replies = {
            "response": b'<?xml version="1.0"?><FDSNStationXML>' + b"<Pole>1.0</Pole>" * 500,
            "seismogram": b"000001D " + bytes(range(256)) * 4,
        }
        cache = federated.Cache(self.folder / "cache", offline=True, event="stored", run=self.run_)
        for body, data in replies.items():
            signature = json.dumps([url, None, body], sort_keys=True).encode()
            path = cache.root / (hashlib.sha256(signature).hexdigest() + ".bin")
            federated.store_reply(path, data)
            packed = path.with_name(path.name + ".gz")
            self.assertEqual((path.exists(), packed.exists()), (body == "seismogram", body == "response"))
            self.assertEqual(cache.fetch(url, body=body, kind="waveform"), data)
            # A text reply that was stored before December 24, 2026 is not packed. It must still be read.
            packed.unlink(missing_ok=True)
            path.write_bytes(data)
            self.assertEqual(cache.fetch(url, body=body, kind="waveform"), data)
        with self.assertRaises(FileNotFoundError):
            cache.fetch(url, body="never asked", kind="waveform")
