"""Serial, cached FDSN input for the EarthScope reference run.

The imaging program sees ordinary ObsPy streams and instrument responses.
Store successful HTTP replies verbatim. A repeat can run offline against the
same bytes. Federated discovery replies give channel epochs and provider routes.
"""

import fcntl
import hashlib
import json
import os
import tempfile
import time
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from obspy import Stream, UTCDateTime, read, read_inventory

FED = "https://service.earthscope.org/irisws/fedcatalog/1/query"
EIDA = "https://www.orfeus-eu.org/eidaws/routing/1/query"
CONTROL = "IU MAJO 00 BHZ 2025-06-01T00:00:00 2025-06-01T00:01:00"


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


@contextmanager
def exclusive(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def exchange(url, params=None, payload=None):
    """Pace each physical request, including each redirect. No implicit retries."""
    for _ in range(6):
        time.sleep(0.05)
        response = requests.request(
            "GET" if payload is None else "POST",
            url,
            params=params,
            data=payload,
            timeout=(7, 35),
            allow_redirects=False,
            headers={"Content-Type": "text/plain"} if payload is not None else {},
        )
        if not response.is_redirect:
            return response
        url = urljoin(response.url, response.headers["Location"])
        params = None
        if response.status_code == 303:
            payload = None
    raise RuntimeError("Redirect limit exceeded")


def empty(response, kind):
    if response.status_code == 204:
        return True
    if response.status_code not in (200, 404):
        return False
    body = response.content.strip()
    if not body or body[:500].lower().startswith((b"no data", b"error 404: no data")):
        return True
    if response.status_code == 200 and kind == "station":
        from xml.etree import ElementTree

        return ElementTree.fromstring(body).find(".//{*}Channel") is None
    if response.status_code == 200 and kind == "routes":
        return all(
            not line.strip() or line.lstrip().startswith(("#", "http")) or "=" in line.split()[0]
            for line in response.text.splitlines()
        )
    return False


class ConfirmedCooldown(RuntimeError):
    """A one-minute waveform known to exist was empty at this provider."""

    def __init__(self, provider, deadline):
        self.deadline = deadline
        super().__init__(f"Confirmed empty control at {provider}; retry after 330 s")


class Cache:
    def __init__(self, root, offline=False, snapshot=None):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self.inputs = {}
        self.snapshot = snapshot
        self.missing = set()
        self.probes = []
        self.suspended = set()

    def fetch(self, url, *, params=None, body=None, kind, optional=False):
        """Allow one retry after a confirmed waveform outage, releasing the shared request lock while idle."""
        signature = json.dumps([url, params, body], sort_keys=True).encode()
        key = hashlib.sha256(signature).hexdigest()
        provider = urlsplit(url).hostname
        try:
            if provider in self.suspended and not self.offline:
                raise requests.RequestException(f"Provider suspended for this run: {provider}")
            for attempt in (1, 2):
                try:
                    return self._fetch_once(key, url, params, body, kind, optional)
                except ConfirmedCooldown as exc:
                    if attempt == 2:
                        self.suspended.add(provider)
                        raise requests.RequestException(str(exc)) from exc
                    time.sleep(max(0, exc.deadline - time.time()))
        except Exception as exc:
            # Some upstream waveform batch failures are recoverable. Preserve
            # their outcomes so a fixed-input replay can repeat that decision.
            self.inputs.setdefault(key, dict(url=url, kind=kind, error=str(exc)))
            raise

    def _fetch_once(self, key, url, params, body, kind, optional):
        payload = None if body is None else body.encode()
        path = self.root / (key + ".bin")
        provider = urlsplit(url).hostname
        with exclusive(self.root / "request.lock"):
            prior = self.snapshot.get(key) if self.snapshot is not None else None
            if self.snapshot is not None and prior is None:
                self.missing.add(key)
                raise FileNotFoundError("Input absent from the selected replay manifest: " + key)
            if prior and "error" in prior:
                self.inputs[key] = prior
                raise requests.RequestException(prior["error"])
            if prior and prior["bytes"] == 0:
                self.inputs[key] = prior
                return b""
            if path.exists():
                data = path.read_bytes()
            else:
                if self.offline:
                    self.missing.add(key)
                    raise FileNotFoundError(f"Missing cached {kind} from {provider}: {key}")
                control_file = self.root / ("control-" + provider + ".json")
                cooldown = self.root / ("cooldown-" + provider)
                if cooldown.exists() and (deadline := float(cooldown.read_text())) > time.time():
                    raise ConfirmedCooldown(provider, deadline)
                try:
                    response = exchange(url, params, payload)
                except requests.RequestException as exc:
                    self.inputs[key] = dict(url=url, kind=kind, error=str(exc))
                    raise
                missing = empty(response, kind)
                if (missing and not optional) or response.status_code == 429:
                    control = (
                        json.loads(control_file.read_text()) if control_file.exists() else None
                    )
                    if provider == "service.earthscope.org":
                        control = [
                            "https://service.earthscope.org/fdsnws/dataselect/1/query",
                            CONTROL,
                        ]
                    if control:
                        probe = exchange(control[0], payload=(control[1] + "\n").encode())
                        report = {
                            "provider": provider,
                            "waveform_http": probe.status_code,
                            "control": control[1],
                        }
                        self.probes.append(report)
                        if empty(probe, "waveform"):
                            # Availability is an independent diagnostic. Only the
                            # known-data waveform probe above authorizes cooldown.
                            deadline = time.time() + 330
                            atomic(cooldown, str(deadline).encode())
                            if provider == "service.earthscope.org":
                                n, s, l, c, start, end = control[1].split()
                                try:
                                    available = exchange(
                                        "https://service.earthscope.org/fdsnws/availability/1/query",
                                        params=dict(
                                            net=n,
                                            sta=s,
                                            loc=l,
                                            cha=c,
                                            starttime=start,
                                            endtime=end,
                                            format="text",
                                        ),
                                    )
                                    report.update(
                                        availability_http=available.status_code,
                                        availability_rows=sum(
                                            1
                                            for line in available.text.splitlines()
                                            if line.strip() and not line.startswith("#")
                                        ),
                                    )
                                except requests.RequestException as exc:
                                    report["availability_error"] = str(exc)
                            raise ConfirmedCooldown(provider, deadline)
                        probe.raise_for_status()
                        traces = read(BytesIO(probe.content), format="MSEED", headonly=True)
                        n, s, l, c, start, end = control[1].split()
                        selected = traces.select(
                            network=n, station=s, location="" if l == "--" else l, channel=c
                        )
                        if not any(
                            t.stats.starttime <= UTCDateTime(start) + 1
                            and t.stats.endtime >= UTCDateTime(end) - 1
                            for t in selected
                        ):
                            raise RuntimeError(f"Indeterminate control waveform at {provider}")
                    if response.status_code == 429:
                        self.suspended.add(provider)
                        raise requests.RequestException(
                            f"Rate-limited by {provider}; data acquisition stopped"
                        )
                if not missing:
                    try:
                        response.raise_for_status()
                    except requests.HTTPError as exc:
                        self.inputs[key] = dict(url=url, kind=kind, error=str(exc))
                        raise
                data = b"" if missing else response.content
                if data and kind == "station":
                    read_inventory(BytesIO(data), format="STATIONXML")
                if data and kind == "waveform":
                    headers = read(BytesIO(data), format="MSEED", headonly=True)
                    for tr in headers:
                        if control_file.exists():
                            break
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
                            atomic(control_file, json.dumps([url, row]).encode())
                            break
                # An empty data response can be transient. Keep it out of the reusable cache.
                if data:
                    atomic(path, data)
            digest = hashlib.sha256(data).hexdigest()
            if prior and prior["sha256"] != digest:
                self.missing.add(key)
                raise ValueError("Cached response differs from its recorded checksum: " + key)
            self.inputs[key] = dict(url=url, kind=kind, sha256=digest, bytes=len(data))
            return data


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
        rows = csv.DictReader((line for line in source if not line.startswith("#")), delimiter="\t")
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

    def catalog(self, start, end, lat, lon, rmin, rmax, net="*", **unused):
        """Search all azimuths for vertical channels, then let upstream choose the array."""
        params = dict(
            starttime=str(start),
            endtime=str(end),
            net=net,
            cha="BHZ,HHZ",
            lat=lat,
            lon=lon,
            minradius=30,
            maxradius=90,
            format="text",
            level="channel",
            includeoverlaps="false",
            includerestricted="false",
        )
        catalog = self.cache.fetch(FED, params=params, kind="routes").decode()
        try:
            eida = self.cache.fetch(
                EIDA,
                params=dict(
                    starttime=str(start),
                    endtime=str(end),
                    network=net,
                    channel="BHZ,HHZ",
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
        # EarthScope's text response supplies coordinates. Its request response
        # supplies the provider service URLs for the same selection.
        routes = self.cache.fetch(
            FED, params={**params, "format": "request"}, kind="routes"
        ).decode()
        dc = None
        for line in routes.splitlines():
            if line.startswith("DATACENTER="):
                dc = line.split("=", 1)[1].split(",")[0]
            elif dc and line.startswith("DATASELECTSERVICE="):
                self.providers[dc] = (
                    line.split("=", 1)[1].strip().replace("http://", "https://").rstrip("/")
                )
        return catalog

    def service(self, start, end, net, sta, loc, chan, dc, **unused):
        if dc in self.providers:
            return self.providers[dc]
        from fnmatch import fnmatchcase

        key = (net, sta, loc or "--", chan)
        for host, pattern in self.eida_routes:
            if all(fnmatchcase(v, p) for v, p in zip(key, pattern)):
                return host + "/fdsnws/dataselect/1"
        self.failures.append(f"{dc}: no waveform service routed for {net}.{sta}.{loc}.{chan}")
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
                all(fnmatchcase(v, p) for v, p in zip(key, pattern)) for key in remaining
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
                        all(fnmatchcase(v, p) for v, p in zip(key, pattern)) for pattern in patterns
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
                    for tr in read(BytesIO(raw), format="MSEED"):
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
                            tr.stats.response = inventory.get_response(tr.id, tr.stats.starttime)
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
                "No waveform and response for " + ", ".join(".".join(k) for k in remaining)
            )
        return streams

    def get_stations(self, network, station, location, channel, **unused):
        return self.federation.inventories[".".join([network, station, location, channel])]
