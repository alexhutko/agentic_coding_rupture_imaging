"""Serialize public data requests across processes on the project's staging host."""
from datetime import timezone
from email.utils import parsedate_to_datetime
import fcntl
import hashlib
import itertools
from io import BytesIO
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


def waveform_control(content, selection=None):
    """Learn a known full-minute target, or verify any returned samples in its requested minute."""
    if not content or (not content[:6].isdigit() and content[:3] != b"MS\x03"):
        return None
    from obspy import read, UTCDateTime
    try:
        stream = read(BytesIO(content), format="MSEED", headonly=selection is None)
    except (ValueError, OSError, TypeError):
        return None
    for trace in stream:
        st = trace.stats
        if st.sampling_rate <= 0 or st.npts == 0:
            continue
        if selection is not None:
            start = UTCDateTime(selection["starttime"])
            expected = (selection["net"], selection["sta"], selection["loc"].replace("--",""), selection["cha"])
            if (st.network, st.station, st.location, st.channel) != expected:
                continue
            if st.starttime >= start + 60 or st.endtime < start:
                continue
        else:
            if st.npts < round(60*st.sampling_rate):
                continue
            start = st.starttime
        return dict(net=st.network, sta=st.station, loc=st.location or "--", cha=st.channel,
                    starttime=str(start), endtime=str(start+60))
    return None


class MissingStage(FileNotFoundError):
    """An offline worker needs another cached artifact from the staging host."""


def offline():
    return os.environ.get("RUPTURE_OFFLINE") == "1"


class Downloader:
    def __init__(self, state_dir=None):
        self.directory = Path(state_dir) if state_dir else data_root() / ".requests"
        if not offline():
            self.directory.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()

    def request(self, url, params=None, *, body=None, kind="other", expect_data=True):
        """Return a response or raise RetryLater. Cooldowns survive process restarts."""
        if offline():
            raise MissingStage("Offline worker needs staged data from " + (urlsplit(url).hostname or "provider"))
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
            controls_file = self.directory / "controls.json"
            controls = json.loads(controls_file.read_text()) if controls_file.exists() else {}
            control = (dict(url=EARTHSCOPE+"dataselect/1/query", params=CONTROL) if earthscope
                       else controls.get(provider))

            def server_wait(resp):
                interval = retry_seconds(resp.headers.get("Retry-After"))
                if resp.status_code >= 400 and interval > 0:
                    state[provider] = {"until": time.time()+interval, "interval": 0,
                                       "cause":"explicit server Retry-After", "verified":True}
                    save_json(file,state)
                    raise RetryLater(f"{provider}: server requested a wait of {interval:g} s")

            def pause_after_empty_control():
                cause = "known one-minute waveform control returned no data"
                interval = max(COOLDOWN, min(3600, 2 * previous.get("interval", 0)))
                state[provider] = {"until": time.time()+interval, "interval": interval,
                                   "signature": signature, "cause": cause, "verified": True}
                save_json(file, state)
                raise RetryLater(f"{provider}: {cause}; next check in {interval:g} s")

            def check_control(probe=None):
                if control is None:
                    return None
                if probe is None:
                    probe = _wire(self.session, control["url"], control["params"], None)
                ok = probe.status_code == 200 and waveform_control(probe.content, control["params"]) is not None
                with (self.directory / "probes.jsonl").open("a") as log:
                    log.write(json.dumps(dict(epoch=time.time(),provider=provider,status=probe.status_code,
                                              bytes=len(probe.content),waveform_ok=ok))+"\n")
                if not ok:
                    server_wait(probe)
                    if is_empty(probe,"waveform"):
                        pause_after_empty_control()
                    probe.raise_for_status()
                    raise RetryLater(f"{provider}: control returned undecodable or incomplete waveform; access is uncertain")
                return probe

            is_control_request = bool(control and body is None and url == control["url"] and params == control["params"])
            if previous:
                # Migrate an old empty-response hold by testing it immediately. Explicit
                # server holds and holds already confirmed by a waveform probe keep their deadline.
                untested = not previous.get("verified") and previous.get("cause") == "unexpected empty response"
                delay = previous.get("until", 0) - time.time()
                if delay > 0 and not untested:
                    raise RetryLater(f"{provider} cooldown; retry in {delay:.1f} s")
                recovered = check_control() if control else None
                state.pop(provider,None)
                save_json(file,state)
                if is_control_request and recovered is not None:
                    return recovered
                if untested and not control:
                    raise RetryLater(f"{provider}: no verified local waveform control; unconfirmed hold cleared")

            response = _wire(self.session, url, params, body)
            empty = is_empty(response, kind)
            server_wait(response)
            if (empty and expect_data) or response.status_code == 429:
                # First test a known waveform from the same host, even if the actual
                # failure was metadata, a bulk POST, or a silent HTTP 200.
                healthy = check_control(response if is_control_request else None)
                if response.status_code == 429:
                    raise RetryLater(f"{provider}: endpoint rate limited; control " +
                                     ("succeeded" if healthy else "unavailable"))
                if not healthy and expect_data:
                    raise RetryLater(f"{provider}: unexpected no data and no verified provider control; retry selection later")
            if empty:
                return response
            response.raise_for_status()
            if kind=="waveform" and provider not in controls and not earthscope:
                sample = waveform_control(response.content)
                if sample:
                    controls[provider]=dict(url=response.url.split("?")[0],params=sample)
                    save_json(controls_file,controls)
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
