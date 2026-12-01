"""Serialize public data requests across processes on the project's staging host."""
from datetime import timezone
from email.utils import parsedate_to_datetime
import fcntl
import hashlib
import itertools
import json
import os
from pathlib import Path
import tempfile
import time
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

import requests

REQUEST_PAUSE = 0.05
COOLDOWN = 330
BULK_LIMIT = 200
EARTHSCOPE = "https://service.earthscope.org/fdsnws/"
CONTROL = dict(net="IU", sta="MAJO", loc="00", cha="BHZ",
               starttime="2025-06-01T00:00:00", endtime="2025-06-01T00:01:00")


class RetryLater(Exception):
    """This request remains pending; its data availability is unknown."""


def data_root():
    return Path(os.environ.get("RUPTURE_DATA", Path(__file__).resolve().parents[2] / "data")).resolve()


def retry_seconds(value):
    if not value:
        return 0
    try:
        return max(0, int(value))
    except ValueError:
        try:
            dt = parsedate_to_datetime(value)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return max(0, dt.timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            return 0


def is_empty(response, kind):
    if response.status_code == 204:
        return True
    body = response.content
    if response.status_code == 404:
        return b"no data" in body[:500].lower() or not body.strip()
    if response.status_code != 200:
        return False
    if not body or (len(body) < 8192 and not body.strip()):
        return True
    if len(body) < 8192 and body.lstrip().lower().startswith((b"no data", b"error 404: no data")):
        return True
    if kind == "routes":
        return not any(len(row.split()) == 6 and "T" in row.split()[4]
                       for row in response.text.splitlines() if not row.startswith("#"))
    if kind == "stationxml":
        return ElementTree.fromstring(body).find(".//{*}Channel") is None
    return False


def _wire(session, url, params, body):
    """Handle redirects explicitly so even the redirected HTTP request is paced."""
    for _ in range(8):
        if urlsplit(url).scheme != "https":
            raise ValueError("Use HTTPS for data acquisition")
        time.sleep(REQUEST_PAUSE)
        response = session.request("POST" if body is not None else "GET", url, params=params,
                                   data=body, headers={"Content-Type": "text/plain"} if body else {},
                                   allow_redirects=False, timeout=(10, 150))
        if not response.is_redirect:
            return response
        url = urljoin(response.url, response.headers["Location"])
        params = None
        if response.status_code == 303 or (body is not None and response.status_code in (301, 302)):
            body = None
        response.close()
    raise requests.TooManyRedirects("Provider redirect limit reached")


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(value, stream, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


class Downloader:
    def __init__(self, state_dir=None):
        self.directory = Path(state_dir) if state_dir else data_root() / ".requests"
        self.directory.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()

    def request(self, url, params=None, *, body=None, kind="other", expect_data=True):
        """Return a response or raise RetryLater. Cooldowns survive process restarts."""
        if body is not None and kind in ("stationxml", "waveform"):
            selections = [line for line in body.splitlines() if line.strip() and not line.startswith(b"#")
                          and b"=" not in line.split()[0]]
            if len(selections) > BULK_LIMIT:
                raise ValueError(f"Split metadata and waveform requests into at most {BULK_LIMIT} rows")
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        earthscope = host in ("service.iris.edu", "service.earthscope.org")
        provider = "earthscope" if earthscope else host
        signature = hashlib.sha256((url + str(sorted((params or {}).items()))).encode()
                                   + (body or b"")).hexdigest()
        file = self.directory / "cooldowns.json"
        with (self.directory / "download.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            state = json.loads(file.read_text()) if file.exists() else {}
            previous = state.get(provider, {})
            delay = previous.get("until", 0) - time.time()
            if delay > 0:
                raise RetryLater(f"{provider} cooldown; retry in {delay:.1f} s")

            def pause(resp, cause):
                interval = max(COOLDOWN, min(3600, 2 * previous.get("interval", 0)),
                               retry_seconds(resp.headers.get("Retry-After")))
                state[provider] = {"until": time.time() + interval, "interval": interval,
                                   "signature": signature, "cause": cause}
                save_json(file, state)
                raise RetryLater(f"{provider}: {cause}; shared queue paused for {interval:g} s")

            # After a suspected block, check the same IP once before resuming traffic.
            if previous and earthscope:
                meta = _wire(self.session, EARTHSCOPE+"availability/1/query", CONTROL, None)
                if meta.status_code == 429 or meta.headers.get("Retry-After"):
                    pause(meta, "availability probe throttled")
                probe = _wire(self.session, EARTHSCOPE+"dataselect/1/query", CONTROL, None)
                record = probe.content[:8]
                if not (probe.ok and (record[:6].isdigit() or record[:3] == b"MS\x03")):
                    pause(probe, "known waveform control unavailable")
            response = _wire(self.session, url, params, body)
            empty = is_empty(response, kind)
            if response.status_code == 429 or (response.status_code >= 400 and response.headers.get("Retry-After")):
                pause(response, "provider requested backoff")
            if empty and expect_data and signature != previous.get("signature"):
                pause(response, "unexpected empty response")
            if previous and (response.ok or empty):
                state.pop(provider, None)
                save_json(file, state)
            if empty:
                return response
            response.raise_for_status()
            return response

    def bulk(self, url, selections, *, options=(), kind, expect_data=True):
        """Each POST has at most 200 explicit NSLC/time tuples, plus service options."""
        rows = iter(selections)
        while batch := list(itertools.islice(rows, BULK_LIMIT)):
            lines = []
            for row in batch:
                if len(row) != 6 or any(not isinstance(x, str) or not x or any(c.isspace() for c in x)
                                        for x in row):
                    raise ValueError("Expected six FDSN channel/time fields per row")
                if any(any(c in field for c in "*?,") for field in row[:4]):
                    raise ValueError("Resolve wildcard channel selections before bulk downloads")
                lines.append(" ".join(row))
            payload = "\n".join([*options, *lines]) + "\n"
            yield batch, self.request(url, body=payload.encode(), kind=kind, expect_data=expect_data)
