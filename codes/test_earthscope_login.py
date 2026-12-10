"""An EarthScope login goes only to EarthScope's waveform service, and is never required."""

import base64
import json
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import requests

import earthscope_login as login
import federated
from download_queue import DownloadRun, RequestQueue

WAVEFORMS = "https://service.earthscope.org/fdsnws/dataselect/1/query"


def make_token(lifetime):
    body = base64.urlsafe_b64encode(json.dumps({"exp": time.time() + lifetime}).encode())
    return "head." + body.decode().rstrip("=") + ".sign"


class Login(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        login._token, login._until = None, 0.0
        self.addCleanup(setattr, login, "_until", 0.0)

    def program(self, text, code=0):
        """A stand-in for EarthScope's `es` program that counts its calls."""
        path = self.folder / "es"
        path.write_text(f"#!/bin/sh\necho call >> {self.folder}/calls\necho '{text}'\nexit {code}\n")
        path.chmod(0o755)
        return patch.object(login, "_program", return_value=str(path))

    def calls(self):
        return len((self.folder / "calls").read_text().splitlines())

    def test_token_goes_only_to_the_earthscope_waveform_service(self):
        token = make_token(3600)
        with self.program(token):
            self.assertEqual(login.headers(WAVEFORMS), {"Authorization": "Bearer " + token})
            for other in (
                "http://service.earthscope.org/fdsnws/dataselect/1/query",
                "https://service.earthscope.org/fdsnws/station/1/query",
                "https://service.scedc.caltech.edu/fdsnws/dataselect/1/query",
                "https://service.earthscope.org.example.com/fdsnws/dataselect/1/query",
                "https://user@service.earthscope.org:444/fdsnws/dataselect/1/query",
            ):
                self.assertEqual(login.headers(other), {}, other)
            login.headers(WAVEFORMS)
        self.assertEqual(self.calls(), 1)

    def test_an_expiring_token_is_renewed(self):
        with self.program(make_token(login.RENEW + 0.6)):
            self.assertTrue(login.access_token())
            time.sleep(0.8)
            login.access_token()
        self.assertEqual(self.calls(), 2)

    def test_downloads_continue_without_a_login(self):
        with patch.object(login, "_program", return_value=None):
            self.assertEqual(login.headers(WAVEFORMS), {})
        login._until = 0.0
        with self.program("Not logged in", code=1):
            self.assertEqual(login.headers(WAVEFORMS), {})
            self.assertEqual(login.headers(WAVEFORMS), {})
        self.assertEqual(self.calls(), 1)

    def test_a_refused_token_is_dropped_without_closing_the_center(self):
        seen = []

        class Service(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                seen.append(self.headers.get("Authorization"))
                self.send_response(401 if seen[-1] else 200)
                self.end_headers()
                if not seen[-1]:
                    self.wfile.write(b"sample")

        server = ThreadingHTTPServer(("127.0.0.1", 0), Service)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/"
        queue = RequestQueue(self.folder / "state", self.folder / "requests")
        run = DownloadRun("test", queue)
        failures = []
        run.error = failures.append
        token = make_token(3600)

        def header(address):
            value = login.access_token()
            return {"Authorization": "Bearer " + value} if value else {}

        with self.program(token), patch.object(login, "headers", header):
            with self.assertRaises(requests.HTTPError):
                federated.exchange(url, run=run, kind="waveform", count=1)
            reply = federated.exchange(url, run=run, kind="waveform", count=1)
        self.assertEqual(reply.content, b"sample")
        self.assertEqual(seen, ["Bearer " + token, None])
        self.assertEqual(failures, [])
        records = "".join(p.read_text(errors="ignore") for p in self.folder.rglob("*")
                          if p.is_file() and p.name != "es")
        self.assertNotIn(token, records)


if __name__ == "__main__":
    unittest.main()
