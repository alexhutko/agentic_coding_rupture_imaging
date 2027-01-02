"""Federated, cached input with shared request limits across concurrent earthquakes.

The imaging program sees ordinary ObsPy streams and instrument responses.
Store successful HTTP replies verbatim. A repeat can run offline against the
same bytes. Federated discovery replies give channel epochs and provider routes.
"""

from collections import defaultdict
from threading import Lock
import earthscope_login
from download_queue import (
    ConfigurationError,
    DownloadRun,
    DownloadStopped,
    center_name,
    certified_url,
    utc,
    CONNECT_TIMEOUT,
    READ_TIMEOUT,
    REFERENCE_ROWS,
    MIN_RESPONSE_ROWS,
    ROUTE_READ_TIMEOUT,
)
import fcntl
import gzip
import hashlib
import json
import os
import re
import tempfile
import time
from contextlib import contextmanager
from io import BytesIO, StringIO
import csv
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
import numpy as np
from obspy import Stream, UTCDateTime, read, read_inventory

FED = "https://service.earthscope.org/irisws/fedcatalog/1/query"
EIDA = "https://www.orfeus-eu.org/eidaws/routing/1/query"
EARTHSCOPE_WAVEFORM = "https://service.earthscope.org/fdsnws/dataselect/1/query"
PREFLIGHT_BACKOFF = 20.0
RECOVERY_BACKOFF = 60.0
CONTROL = "IU MAJO 00 BHZ 2025-06-01T00:00:00 2025-06-01T00:01:00"


# ObsPy installs process-wide libmseed logging callbacks for each native call.
# A concurrent header read, decode or write can replace a callback still in use.
# Only MiniSEED I/O needs serialization. HTTP transfers run concurrently.
_mseed_io = Lock()


def read_mseed(source, **options):
    """Decode a local MiniSEED file or downloaded buffer under the I/O lock."""
    with _mseed_io:
        return read(source, format="MSEED", **options)


def write_mseed(stream, destination):
    """Write a station stream without racing another libmseed call in this process."""
    with _mseed_io:
        stream.write(destination, format="MSEED")


def atomic(path, data):
    """Publish the complete public seismic record or receipt with mode 0644."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.flush()
            os.fchmod(tmp.fileno(), 0o644)
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def read_reply(path):
    """One stored reply of a data center, or None if it is not on disk.

    Station responses and lists are text and are kept packed (NAME.bin.gz, about 7% of the size).
    Seismograms are already compressed by the data center and are kept as they came (NAME.bin).
    """
    for name, unpack in ((path, bytes), (path.with_name(path.name + ".gz"), gzip.decompress)):
        try:
            return unpack(name.read_bytes())
        except FileNotFoundError:
            continue
    return None


def store_reply(path, data):
    """Keep one reply on disk: text packed, seismograms as they came."""
    record = data[:6].isdigit()   # a miniSEED record starts with a six-digit sequence number
    if record:
        atomic(path, data)
    else:
        atomic(path.with_name(path.name + ".gz"), gzip.compress(data, 6, mtime=0))


@contextmanager
def exclusive(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def retry_seconds(header, minimum=330.0):
    """Honor either Retry-After spelling. A new event waits at least 330 s on a 429."""
    from email.utils import parsedate_to_datetime

    try:
        return max(minimum, float(header))
    except (ValueError, TypeError):
        try:
            return max(minimum, parsedate_to_datetime(header).timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            return minimum


async def transfer(url, params, payload, kind, run, count):
    """Bound DNS/connection and idle reads (including the first byte); routes also total time."""
    import asyncio
    import aiohttp
    from requests.structures import CaseInsensitiveDict

    center = center_name(url)
    routing = kind == "routes"
    factor = getattr(run, "timeout_factor", 1)
    size = max(1.0, count / REFERENCE_ROWS) if kind in ("waveform", "station") else 1.0
    read_limit = factor * (ROUTE_READ_TIMEOUT if routing else READ_TIMEOUT * size)
    connect = factor * CONNECT_TIMEOUT
    # Station lists from the federators keep a total limit. A waveform or
    # response request has none: while data keep arriving it continues, and the
    # pass's network time (checked below every 0.25 s) bounds it.
    duration = connect + read_limit if routing else None
    timeout = aiohttp.ClientTimeout(
        connect=connect,
        sock_connect=connect,
        sock_read=read_limit,
        total=duration,
        ceil_threshold=float("inf"),
    )

    # Ask for the login before waiting for a slot, outside the download time.
    # With the login, EarthScope waveform requests go to its address for accounts.
    address, login = url, {}
    if payload is not None:
        address, login = await asyncio.to_thread(earthscope_login.signed, url)
    queued = time.monotonic()
    record = dict(
        center=center, service=kind, channels=count, status="no headers", bytes=0
    )

    tracing = aiohttp.TraceConfig()
    began = None

    async def on_start(session, context, params):
        nonlocal began
        async with run.queue.pace(run, center, kind, "dispatch"):
            began = time.monotonic()
            record.update(started_utc=utc(time.time()), wait_s=round(began - queued, 3))
            run.admitted(center, kind)

    async def on_headers(session, context, params):
        if "headers_utc" in record:
            raise DownloadStopped(f"{center}: suppressed an automatic HTTP retry")
        async with run.queue.pace(run, center, kind, "headers"):
            record["headers_utc"] = utc(time.time())
            record["request_headers_s"] = round(time.monotonic()-began,3)

    tracing.on_request_start.append(on_start)
    tracing.on_request_headers_sent.append(on_headers)

    async def read_reply():
        async with aiohttp.ClientSession(
            timeout=timeout, trust_env=True, trace_configs=[tracing]
        ) as session:
            headers = {"Content-Type": "text/plain"} if payload is not None else {}
            headers.update(login)
            async with session.request(
                "POST" if payload is not None else "GET",
                address,
                params=params,
                data=payload,
                headers=headers,
                allow_redirects=False,
            ) as incoming:
                arrived = time.monotonic()
                record["response_headers_s"] = round(arrived-began, 3)
                last_chunk = arrived
                longest_idle = 0.0
                reply = requests.Response()
                record["status"] = reply.status_code = incoming.status
                # Controls and redirects keep the open address; the login is added again to each request.
                reply.url = url if login else str(incoming.url)
                reply.transfer_timing = record
                reply.used_login = bool(login)
                reply.headers = CaseInsensitiveDict(incoming.headers)
                reply.reason = incoming.reason
                if incoming.status == 429:
                    run.queue.block(
                        center,
                        "HTTP 429",
                        retry_seconds(incoming.headers.get("Retry-After")),
                        run.campaign,
                    )
                    raise DownloadStopped(f"{center}: HTTP 429")
                if 300 <= incoming.status < 400:
                    reply._content = b""
                    return reply
                buf = BytesIO()
                async for chunk in incoming.content.iter_any():
                    now = time.monotonic()
                    longest_idle = max(longest_idle, now-last_chunk)
                    last_chunk = now
                    record["max_payload_idle_s"] = round(longest_idle,3)
                    record["bytes"] += len(chunk)
                    if 200 <= incoming.status < 300 and kind not in (
                        "control",
                        "availability",
                    ):
                        run.received(len(chunk))
                    buf.write(chunk)
                reply._content = buf.getvalue()
                return reply

    with run.queue.slot(run, center, kind, count):
        # Network time for this earthquake runs only while a request is in flight.
        run.request_started()
        request = asyncio.create_task(read_reply())
        try:
            while not request.done():
                await asyncio.wait({request}, timeout=0.25)
                if not request.done():
                    run.check(center, active=True)
                    # A 429 in a different event stops in-flight requests as well.
                    run.queue.check_block(center, run, kind)
            reply = request.result()
            record["outcome"] = "received"
            return reply
        except Exception as exc:
            record["outcome"] = str(exc) or type(exc).__name__
            if isinstance(exc, DownloadStopped):
                exc.sent = began is not None
            raise
        finally:
            if not request.done():
                request.cancel()
            await asyncio.gather(request, return_exceptions=True)
            run.request_finished()
            if began is not None:
                record.update(
                    finished_utc=utc(time.time()),
                    elapsed_s=round(time.monotonic() - began, 3),
                )
                run.finished_request(record)


def plain_times(payload):
    """Write POST times without the trailing Z, as in the FDSN specification.

    All times are UTC either way. AusPass answers "no data" to every time that
    ends in Z, so until December 9, 2026 it never returned a record here.
    """
    if payload is None:
        return None
    return re.sub(rb"(T\d\d:\d\d:\d\d(?:\.\d+)?)Z(?=\s|$)", rb"\1", payload)


def splits(kind, count):
    """Is a request of this size split and sent again after a timeout?"""
    return count > (MIN_RESPONSE_ROWS if kind == "station" else REFERENCE_ROWS)


def exchange(url, params=None, payload=None, *, run, kind, count=0):
    """Every redirect acquires another shared slot. Never retry inside the HTTP library."""
    import asyncio
    import aiohttp

    payload = plain_times(payload)
    for _ in range(6):
        url = certified_url(url)
        center = center_name(url)
        try:
            response = asyncio.run(transfer(url, params, payload, kind, run, count))
        except DownloadStopped:
            raise
        except aiohttp.ClientConnectorCertificateError as exc:
            # The address does not match the center's certificate. Skip that
            # center for this run without counting a data-center failure.
            reason = f"certificate does not cover {urlsplit(url).hostname}"
            run.misconfigured(center, reason)
            raise ConfigurationError(f"{center}: {reason}") from exc
        except (aiohttp.ClientError, TimeoutError, OSError) as exc:
            # A large request that times out is split and sent again in smaller
            # requests. Only timeouts of ordinary-size requests count as failures.
            if not (isinstance(exc, TimeoutError) and splits(kind, count)):
                run.error(center)
            raise requests.RequestException(
                f"{center}: {type(exc).__name__} {exc}"
            ) from exc
        if not response.is_redirect:
            if response.status_code >= 400 and not empty(response, kind):
                # 413: the request is larger than this center accepts. It is
                # split and sent again; it is not a failure of the data center.
                # 504 on a large request: the center's own gateway gave up
                # while it assembled the records (EarthScope stops at 60 s).
                # As after a local timeout, the stations go again in smaller requests.
                oversize_gateway = response.status_code == 504 and splits(kind, count)
                # 401: EarthScope refused an old or wrong login. Ask again with a new
                # one; after two refusals in a row, without one. The center did not fail.
                if response.status_code == 401 and getattr(response, "used_login", False):
                    earthscope_login.rejected()
                    continue
                if response.status_code != 413 and not oversize_gateway:
                    run.error(center)
                response.raise_for_status()
            if getattr(response, "used_login", False):
                earthscope_login.accepted()
            return response
        url = urljoin(response.url, response.headers["Location"])
        params = None
        if response.status_code == 303:
            payload = None
    run.error(center)
    raise requests.RequestException("Redirect limit exceeded")


def empty(response, kind):
    if response.status_code == 204:
        return True
    if response.status_code not in (200, 404):
        return False
    body = response.content
    if not body or body[:500].strip().lower().startswith(
        (b"no data", b"error 404: no data")
    ):
        return True
    if response.status_code == 200 and kind == "station":
        from xml.etree import ElementTree

        return ElementTree.fromstring(body).find(".//{*}Channel") is None
    if response.status_code == 200 and kind == "routes":
        return all(
            not line.strip()
            or line.lstrip().startswith(("#", "http"))
            or "=" in line.split()[0]
            for line in response.text.splitlines()
        )
    return False


class Cache:
    def __init__(self, root, offline=False, snapshot=None, *, event=None, run=None):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self.inputs = {}
        self.snapshot = snapshot
        self.missing = set()
        self.probes = []
        self.run = run if run is not None else DownloadRun(event or "public-archive")
        self.preflight = None
        self.preflight_lock = Lock()
        self.routing_errors = []
        self.unavailable = {}
        self.probe_locks = defaultdict(Lock)
        self.last_probe = {}

    def probe(self, provider, control, *, preflight=False):
        """Require full, contiguous coverage of the known minute from this actual center."""
        when = time.monotonic()
        with self.probe_locks[provider]:
            # Concurrent empty results need one live control, not a burst of copies.
            if self.last_probe.get(provider, 0) >= when and not preflight:
                return
            url, row = control
            report = dict(
                utc=utc(time.time()),
                provider=provider,
                control=row,
                purpose="event preflight" if preflight else "unexpected empty reply",
            )
            self.probes.append(report)
            try:
                r = exchange(
                    url,
                    payload=(row + "\n").encode(),
                    run=self.run,
                    kind="control",
                    count=1,
                )
                report["waveform_http"] = r.status_code
                if empty(r, "waveform"):
                    # Availability is supplementary. Only an empty, known waveform minute
                    # establishes a cooldown. Never send a diagnostic after HTTP 429.
                    self.run.queue.block(provider, "empty known waveform minute", 330)
                    if provider == "earthscope":
                        n, s, l, c, b, e = row.split()
                        try:
                            availability = exchange(
                                "https://service.earthscope.org/fdsnws/availability/1/query",
                                params=dict(
                                    net=n,
                                    sta=s,
                                    loc=l,
                                    cha=c,
                                    starttime=b,
                                    endtime=e,
                                    format="text",
                                ),
                                run=self.run,
                                kind="availability",
                                count=1,
                            )
                            report["availability_http"] = availability.status_code
                            report["availability_rows"] = sum(
                                1
                                for line in availability.text.splitlines()
                                if line.strip() and not line.startswith("#")
                            )
                        except requests.RequestException as exc:
                            report["availability_error"] = str(exc)
                    raise DownloadStopped(f"{provider}: empty known waveform minute")
                n, s, l, c, begin, end = row.split()
                try:
                    st = read_mseed(BytesIO(r.content)).select(
                        network=n, station=s, location="" if l == "--" else l, channel=c
                    )
                except Exception as exc:
                    raise ValueError("known waveform minute is unreadable") from exc
                spans = sorted(
                    (t.stats.starttime, t.stats.endtime, t.stats.delta)
                    for t in st
                    if t.stats.npts > 1
                )
                boundary = UTCDateTime(begin)
                for a, b, dt in spans:
                    if a > boundary + 1.01 * dt:
                        break
                    boundary = max(boundary, b)
                if (
                    not spans
                    or not all(np.isfinite(t.data).all() for t in st)
                    or boundary < UTCDateTime(end) - 1.01 * spans[-1][2]
                ):
                    raise ValueError("missing or discontinuous control channel")
                self.last_probe[provider] = time.monotonic()
                report["result"] = "verified"
            except Exception as exc:
                if isinstance(exc, requests.HTTPError) and exc.response is not None:
                    report["waveform_http"] = exc.response.status_code
                report["result"] = str(exc)
                raise

    def verify_earthscope(self):
        """First live exchange for each earthquake. Never serve this minute from cache."""
        with self.preflight_lock:
            if self.preflight == "verified":
                return
            if self.preflight is not None:
                raise DownloadStopped(self.unavailable["earthscope"])
            for attempt in (1, 2):
                try:
                    with self.run.queue.preflight_turn(self.run):
                        self.run.begin()
                        try:
                            self.probe(
                                "earthscope",
                                (EARTHSCOPE_WAVEFORM, CONTROL),
                                preflight=True,
                            )
                        except (requests.RequestException, ValueError, OSError) as exc:
                            if isinstance(exc, DownloadStopped):
                                raise
                            self.run.queue.control_result(False)
                            response = getattr(exc, "response", None)
                            header = (
                                response.headers.get("Retry-After")
                                if response is not None
                                else None
                            )
                            delay = retry_seconds(header, PREFLIGHT_BACKOFF)
                            self.run.queue.block(
                                "earthscope-preflight", "preflight inconclusive", delay
                            )
                            # A singleton can retry once on a transient network/server error.
                            # Decode failures, explicit no-data and 429 never enter this retry.
                            transient = isinstance(exc, requests.RequestException) and (
                                response is None
                                or response.status_code in (500, 502, 503, 504)
                            )
                            if attempt == 1 and transient:
                                continue
                            raise
                        self.run.queue.control_result(True)
                        self.preflight = "verified"
                        return
                except (requests.RequestException, ValueError, OSError) as exc:
                    self.preflight = str(exc)
                    self.unavailable["earthscope"] = "EarthScope preflight: " + str(exc)
                    raise DownloadStopped(self.unavailable["earthscope"]) from exc

    def write_receipts(self, directory, passes=None):
        """List actual exchanges and diagnostic waveform minutes for this earthquake.

        With ``passes`` (this cache and the earlier passes' caches, in order),
        the tables combine every pass and number each row by its pass.
        """
        caches = list(passes) if passes else [self]
        probes, history = [], []
        for number, cache in enumerate(caches, 1):
            probes += [dict(row, acquisition_pass=number) for row in cache.probes]
            history += [dict(row, acquisition_pass=number) for row in cache.run.history]
        tables = [
            (
                "download_checks.tsv",
                "acquisition_pass utc purpose provider control waveform_http result availability_http availability_rows availability_error",
                probes,
            ),
            (
                "download_requests.tsv",
                "acquisition_pass started_utc headers_utc finished_utc center service channels status bytes wait_s elapsed_s request_headers_s response_headers_s max_payload_idle_s outcome",
                sorted(history, key=lambda row: (row["acquisition_pass"], row["started_utc"])),
            ),
        ]
        for name, fields, rows in tables:
            buf = StringIO()
            writer = csv.DictWriter(
                buf,
                fieldnames=fields.split(),
                delimiter="\t",
                restval="-",
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(rows)
            atomic(Path(directory) / name, buf.getvalue().encode())

    def fetch(self, url, *, params=None, body=None, kind, optional=False):
        signature = json.dumps([url, params, body], sort_keys=True).encode()
        key = hashlib.sha256(signature).hexdigest()
        path = self.root / (key + ".bin")
        provider = center_name(url)
        prior = self.snapshot.get(key) if self.snapshot is not None else None
        try:
            if self.snapshot is not None and prior is None:
                self.missing.add(key)
                raise FileNotFoundError(
                    "Input absent from the selected replay manifest: " + key
                )
            if prior and "error" in prior:
                raise requests.RequestException(prior["error"])
            if prior and prior["bytes"] == 0:
                self.inputs[key] = prior
                return b""
            data = read_reply(path)
            if data is None and self.offline:
                self.missing.add(key)
                raise FileNotFoundError(f"Missing cached {kind} from {provider}: {key}")
            if data is None:
                self.verify_earthscope()
                if provider in self.unavailable:
                    raise DownloadStopped(self.unavailable[provider])
                # Only identical uncached requests serialize. The lock file is permanent;
                # unlinking a held file could admit a second writer to the same key.
                with self.key_lock(key):
                    data = read_reply(path)
                    if data is None:
                        data = self.download(
                            url, params, body, kind, optional, provider
                        )
                        if data:
                            store_reply(path, data)
            digest = hashlib.sha256(data).hexdigest()
            if prior and prior["sha256"] != digest:
                self.missing.add(key)
                raise ValueError(
                    "Cached response differs from its recorded checksum: " + key
                )
            self.inputs[key] = dict(url=url, kind=kind, sha256=digest, bytes=len(data))
            return data
        except Exception as exc:
            self.inputs.setdefault(key, dict(url=url, kind=kind, error=str(exc)))
            raise

    @contextmanager
    def key_lock(self, key):
        folder = self.root / "request-keys"
        folder.mkdir(exist_ok=True, parents=True)
        with (folder / key).open("a") as handle:
            while True:
                self.run.check()
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    time.sleep(0.1)
            yield

    def download(self, url, params, body, kind, optional, provider):
        payload = None if body is None else body.encode()
        count = sum(len(line.split()) == 6 for line in body.splitlines()) if body else 0
        if kind in ("waveform", "station") and count > 200:
            raise ValueError("More than 200 channel/time rows in bulk POST")
        r = exchange(url, params, payload, run=self.run, kind=kind, count=count)
        actual = center_name(r.url)
        control_file = self.root / ("control-" + urlsplit(r.url).hostname + ".json")
        try:
            missing = empty(r, kind)
        except (ValueError, SyntaxError) as exc:
            self.run.error(actual)
            raise ValueError(f"{actual}: malformed {kind} response") from exc
        if missing:
            if not optional:
                control = (
                    (EARTHSCOPE_WAVEFORM, CONTROL)
                    if actual == "earthscope"
                    else (
                        json.loads(control_file.read_text())
                        if control_file.exists()
                        else None
                    )
                )
                if control:
                    self.probe(actual, control)
            return b""
        data = r.content
        try:
            if kind == "station":
                read_inventory(BytesIO(data), format="STATIONXML")
            if kind == "waveform":
                headers = read_mseed(BytesIO(data), headonly=True)
                if not control_file.exists():
                    for tr in headers:
                        if tr.stats.endtime - tr.stats.starttime >= 62:
                            start = tr.stats.starttime + 1
                            row = " ".join(
                                [
                                    tr.stats.network,
                                    tr.stats.station,
                                    tr.stats.location or "--",
                                    tr.stats.channel,
                                    str(start),
                                    str(start + 60),
                                ]
                            )
                            atomic(control_file, json.dumps([r.url, row]).encode())
                            break
        except Exception:
            self.run.error(actual)
            raise
        return data


def wait_for_catalog_service(root, queue, campaign):
    """Hold unstarted earthquakes after three inconclusive EarthScope controls.

    One host-wide health check can reopen catalog admission. It uses its own
    bounded network clock. Every earthquake still makes its own fresh preflight.
    """
    while queue.control_failures() >= 3:
        if queue.retired(campaign, "earthscope"):
            return False
        if remaining := queue.waiting_time("earthscope"):
            time.sleep(min(remaining, 2.0))
            continue
        run = DownloadRun("EarthScope service check", queue)
        run.campaign = campaign or run.campaign
        with queue.preflight_turn(run):
            if queue.retired(campaign, "earthscope"):
                return False
            if queue.control_failures() < 3 or queue.waiting_time("earthscope"):
                continue
            probe = Cache(root, run=run)
            try:
                probe.probe(
                    "earthscope", (EARTHSCOPE_WAVEFORM, CONTROL), preflight=True
                )
            except (requests.RequestException, ValueError, OSError) as exc:
                if queue.retired(campaign, "earthscope"):
                    return False
                response = getattr(exc, "response", None)
                header = (
                    response.headers.get("Retry-After")
                    if response is not None
                    else None
                )
                queue.block(
                    "earthscope-preflight",
                    "waiting for EarthScope service recovery",
                    retry_seconds(header, RECOVERY_BACKOFF),
                )
                print(
                    utc(time.time()), "EarthScope service check:", str(exc), flush=True
                )
            else:
                queue.control_result(True)
                print(
                    utc(time.time()),
                    "EarthScope known minute verified; catalog admission reopened",
                    flush=True,
                )
    return not queue.retired(campaign, "earthscope")


def channel_key(row):
    return tuple(row[:2]) + ((row[2] or "--"), row[3])


def read_fixed_inputs(path):
    """Read the public tab-separated HTTP ledger or a private run manifest.

    Only the provider, reply digest, byte count, service kind and recorded
    errors control replay. The public station and event fields are descriptive.
    """
    if path.suffix == ".json":
        return json.loads(path.read_text())["inputs"]
    import csv

    result = {}
    with path.open() as source:
        rows = csv.DictReader(
            (line for line in source if not line.startswith("#")), delimiter="\t"
        )
        for row in rows:
            key = row["field"].split(".")
            if len(key) == 3 and key[0] == "inputs":
                value = int(row["value"]) if key[2] == "bytes" else row["value"]
                result.setdefault(key[1], {})[key[2]] = value
    if not result:
        raise ValueError("No input receipts in requested replay ledger")
    return result


class Federation:
    def __init__(self, cache):
        self.cache = cache
        self.providers = {}
        self.eida_routes = []
        self.inventories = {}
        self.failures = []

    def catalog(self, start, end, lat, lon, rmin, rmax, net="*", channels="BHZ,HHZ", **unused):
        """Request the specified channel epochs at all azimuths in the distance range."""
        params = dict(
            starttime=str(start),
            endtime=str(end),
            net=net,
            cha=channels,
            lat=lat,
            lon=lon,
            minradius=rmin,
            maxradius=rmax,
            format="text",
            level="channel",
            includeoverlaps="false",
            includerestricted="false",
        )
        try:
            catalog = self.cache.fetch(FED, params=params, kind="routes").decode()
        except requests.RequestException as exc:
            self.failures.append(f"EarthScope channel epochs: {exc}")
            catalog = ""
        try:
            routes = self.cache.fetch(
                FED, params={**params, "format": "request"}, kind="routes"
            ).decode()
        except requests.RequestException as exc:
            self.failures.append(f"EarthScope waveform routes: {exc}")
            routes = ""
        self.european_routes(start, end, net, channels)
        # EarthScope's text response supplies coordinates. Its request response
        # supplies the provider service URLs for the same selection.
        dc = None
        for line in routes.splitlines():
            if line.startswith("DATACENTER="):
                dc = line.split("=", 1)[1].split(",")[0]
            elif dc and line.startswith("DATASELECTSERVICE="):
                self.providers[dc] = (
                    line.split("=", 1)[1]
                    .strip()
                    .replace("http://", "https://")
                    .rstrip("/")
                )
        if not catalog and self.eida_routes:
            from concurrent.futures import ThreadPoolExecutor

            # EIDA provides network routes. Ask each advertised data center for
            # the channel coordinates in the same direct-P annulus and epoch.
            def coordinates(host):
                key = center_name(host)
                try:
                    reply = self.cache.fetch(
                        host + "/fdsnws/station/1/query",
                        kind="station-channels",
                        params={
                            k: v
                            for k, v in params.items()
                            if k not in ("includeoverlaps",)
                        },
                        optional=True,
                    ).decode()
                    rows = [
                        line
                        for line in reply.splitlines()
                        if "|" in line
                        and not line.startswith("#")
                        and len(line.split("|")) >= 6
                    ]
                    return key, host, rows
                except requests.RequestException as exc:
                    self.failures.append(f"{key} station coordinates: {exc}")
                    return key, host, []

            hosts = sorted({host for host, _ in self.eida_routes})
            with ThreadPoolExecutor(max_workers=6) as pool:
                for key, host, rows in pool.map(coordinates, hosts):
                    if rows:
                        self.providers[key] = host + "/fdsnws/dataselect/1"
                        catalog += "\n".join(["#DATACENTER=" + key, *rows]) + "\n"
        self.cache.routing_errors.extend(self.failures)
        if not catalog.strip() and self.failures:
            raise requests.RequestException("; ".join(self.failures))
        return catalog

    def european_routes(self, start, end, net="*", channels="BHZ,HHZ"):
        try:
            eida = self.cache.fetch(
                EIDA,
                params=dict(
                    starttime=str(start),
                    endtime=str(end),
                    network=net,
                    channel=channels,
                    format="post",
                    service="dataselect",
                ),
                kind="routes",
                optional=True,
            ).decode()
        except requests.RequestException as exc:
            self.failures.append(f"EIDA routing: {exc}")
            eida = ""
        endpoint = None
        for line in eida.splitlines():
            if line.startswith(("http://", "https://")):
                endpoint = line.replace("http://", "https://").split("/fdsnws/")[0]
            elif endpoint and len(line.split()) == 6:
                self.eida_routes.append((endpoint, tuple(line.split()[:4])))

    def service(self, start, end, net, sta, loc, chan, dc, **unused):
        if dc in self.providers:
            return self.providers[dc]
        from fnmatch import fnmatchcase

        key = (net, sta, loc or "--", chan)
        for host, pattern in self.eida_routes:
            if all(fnmatchcase(v, p) for v, p in zip(key, pattern)):
                return host + "/fdsnws/dataselect/1"
        self.failures.append(
            f"{dc}: no waveform service routed for {net}.{sta}.{loc}.{chan}"
        )
        return None

    def client(self, address):
        return BulkProvider(self, address)


class BulkProvider:
    def __init__(self, federation, base):
        self.federation = federation
        self.base = base.rstrip("/")

    def get_waveforms_bulk(self, rows, attach_response=True):
        """Fetch at most 200 explicit NSLC time windows and their epoch-matched responses."""
        from fnmatch import fnmatchcase

        rows = [tuple(map(str, r)) for r in rows]
        streams = Stream()
        remaining = {channel_key(r): r for r in rows}
        endpoints = [self.base]
        for host, pattern in self.federation.eida_routes:
            if host not in endpoints and any(
                all(fnmatchcase(v, p) for v, p in zip(key, pattern))
                for key in remaining
            ):
                endpoints.append(host)
        for host in endpoints:
            if host == self.base:
                offered = list(remaining.values())
            else:
                patterns = [p for h, p in self.federation.eida_routes if h == host]
                offered = [
                    r
                    for key, r in remaining.items()
                    if any(
                        all(fnmatchcase(v, p) for v, p in zip(key, pattern))
                        for pattern in patterns
                    )
                ]
            for i in range(0, len(offered), 200):
                batch = offered[i : i + 200]
                body = "".join(" ".join(r) + "\n" for r in batch)
                try:
                    xml = self.federation.cache.fetch(
                        host + "/fdsnws/station/1/query",
                        body="level=response\n" + body,
                        kind="station",
                    )
                    if not xml:
                        continue
                    inventory = read_inventory(BytesIO(xml), format="STATIONXML")
                    raw = self.federation.cache.fetch(
                        host + "/fdsnws/dataselect/1/query", body=body, kind="waveform"
                    )
                    if not raw:
                        continue
                    for tr in read_mseed(BytesIO(raw)):
                        if tr.stats.npts < 2:
                            self.federation.failures.append(
                                f"{tr.id}: empty or single-sample waveform record"
                            )
                            continue
                        key = (
                            tr.stats.network,
                            tr.stats.station,
                            tr.stats.location or "--",
                            tr.stats.channel,
                        )
                        if key not in {channel_key(r) for r in batch}:
                            continue
                        try:
                            tr.stats.response = inventory.get_response(
                                tr.id, tr.stats.starttime
                            )
                        except Exception as exc:
                            self.federation.failures.append(f"{tr.id} response: {exc}")
                            continue
                        self.federation.inventories[tr.id] = inventory.select(
                            network=key[0],
                            station=key[1],
                            location=tr.stats.location,
                            channel=key[3],
                            time=tr.stats.starttime,
                        )
                        streams += tr
                        remaining.pop(key, None)
                except requests.RequestException as exc:
                    self.federation.failures.append(f"{host}: {exc}")
        if remaining:
            self.federation.failures.append(
                "No waveform and response for "
                + ", ".join(".".join(k) for k in remaining)
            )
        return streams

    def get_stations(self, network, station, location, channel, **unused):
        return self.federation.inventories[
            ".".join([network, station, location, channel])
        ]
