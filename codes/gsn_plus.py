"""GSN+: one fixed, worldwide list of good long-period stations for the W phase.

The list is in catalog/gsn_plus.tsv. It was chosen once, from the stations that
EarthScope archives, by three tests: data on at least 60% of the days sampled
from 2000 to 2026, low noise at periods of 200-500 s, and at least 4 degrees to
the next station on the list. Every earthquake asks for the same stations, so a new earthquake needs no station search: one request
for the seismograms and one for the instrument responses.
"""

import csv
import hashlib
from io import BytesIO
from pathlib import Path

from obspy import UTCDateTime
from obspy.geodetics import locations2degrees

from download_queue import PROJECT
from federated import EARTHSCOPE_WAVEFORM, Cache, atomic, read_mseed

ROSTER = Path(__file__).resolve().parents[1] / "catalog/gsn_plus.tsv"
STATION = "https://service.earthscope.org/fdsnws/station/1/query"
MAXIMUM_DISTANCE = 90.0
BEFORE = 1200  # seconds before the origin time, to measure the noise


def roster(path=ROSTER):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def in_range(event, stations, low=20.0, high=MAXIMUM_DISTANCE):
    lat, lon = float(event["lat"]), float(event["lon"])
    return [s for s in stations
            if low <= locations2degrees(lat, lon, float(s["latitude"]), float(s["longitude"])) <= high]


def fetch_waveforms(cache, rows):
    """All stations in one request. If EarthScope is too slow for that, ask again in groups of 10 stations. Groups that
    fail are left out, but at least two thirds of them must answer; otherwise the error of the last one is raised."""
    from requests import RequestException

    lines = rows.splitlines(keepends=True)
    try:
        return cache.fetch(EARTHSCOPE_WAVEFORM, body=rows, kind="waveform")
    except RequestException:
        if len(lines) <= 10:
            raise
    groups, came, problem = [lines[i:i + 10] for i in range(0, len(lines), 10)], [], None
    for group in groups:
        try:
            came.append(cache.fetch(EARTHSCOPE_WAVEFORM, body="".join(group), kind="waveform") or b"")
        except RequestException as exc:
            problem = exc
    if 3 * len(came) < 2 * len(groups):
        raise problem
    return b"".join(came)


def download(event, dest, end_s, path=ROSTER):
    """Save the LH seismograms and responses of the listed stations, or return 0 if none came."""
    dest = Path(dest)
    origin = UTCDateTime(event["utc"])
    sites = in_range(event, roster(path))
    # Each row asks for every location code. The inversion uses one per station.
    rows = "".join(f"{s['network']} {s['station']} * LH? {origin - BEFORE} {origin + end_s}\n" for s in sites)
    if not rows:
        return 0
    tag = hashlib.sha256(rows.encode()).hexdigest()[:20]
    cache = Cache(PROJECT / "data/restart/fdsn", event="W-phase " + event["id"])
    dest.mkdir(parents=True, exist_ok=True)
    try:
        raw = fetch_waveforms(cache, rows)
        if not raw:
            return 0
        came = {(t.stats.network, t.stats.station) for t in read_mseed(BytesIO(raw), headonly=True)}
        wanted = "".join(f"{s['network']} {s['station']} * LH? {origin} {origin + 60}\n"
                         for s in sites if (s["network"], s["station"]) in came)
        xml = cache.fetch(STATION, body="level=response\n" + wanted, kind="station")
        atomic(dest / (tag + ".xml"), xml)
        atomic(dest / (tag + ".mseed"), raw)
        return len(came)
    finally:
        cache.write_receipts(dest)


def request_once(event, raw, end_s):
    """Ask for the records through end_s, unless an earlier request reached that far.

    Returns None if nothing was requested, an empty text if records came, or the problem.
    """
    import fcntl
    from requests import RequestException

    raw = Path(raw)
    raw.mkdir(parents=True, exist_ok=True)
    marker = raw / "requested_through_s.txt"
    with (raw / "download.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        if marker.exists() and int(marker.read_text()) >= end_s:
            return None
        try:
            received = download(event, raw, end_s)
        except RequestException as exc:
            return type(exc).__name__ + ": waveform archive unavailable"
        atomic(marker, f"{end_s}\n".encode())
        return "" if received else "No listed station returned records"
