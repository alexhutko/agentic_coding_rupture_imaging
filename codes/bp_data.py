"""Read vertical broadband seismograms for teleseismic P-wave backprojection.

Search the federation at the origin time, select active BHZ and HHZ epochs
in the direct-P annulus, and group stations by source-to-station azimuth.
Remove the instrument response and filter each gap-free P record. Choose well-spaced
stations after the SNR and aligned P-wave correlation checks.
"""

from pathlib import Path
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from collections import deque
from threading import Event
from download_queue import MIN_RESPONSE_ROWS, RESPONSE_ROWS, DownloadStopped, PROJECT, center_name
import csv
from fnmatch import fnmatchcase
from io import BytesIO
import re
from federated import Cache, Federation, atomic, exclusive, read_mseed, write_mseed
import glob
import os
import time
import warnings

import numpy as np

import bp_params
import bp_stack

T_BEFORE_P = 150.0  # download starts this many s before predicted P
T_AFTER_END = 60.0  # and ends this many s after P + (BP end time)
T_AXIS_START = -140.0  # processed traces start this many s relative to P
T_AXIS_AFTER_END = 55.0  # and end this many s after P + (BP end time)
T_GAP_BEFORE = 60.0  # no gap is allowed from this many s before P ...
T_GAP_AFTER_END = 30.0  # ... to this many s after P + (BP end time)
CHUNK = 200  # stations per bulk request (the FDSN limit used here)


# ----------------------------------------------------------------------
# Station search
# ----------------------------------------------------------------------
def location_rank(loc):
    """Preference among location codes: '' first, then 00, 10, others."""
    if loc == "":
        return 0
    if loc == "00":
        return 1
    if loc == "10":
        return 2
    return 3


def archive_cache(event):
    """All workers share pacing, known-data probes and successful HTTP replies."""
    return Cache(PROJECT / "data/restart/fdsn", event=event)


def find_stations(
    ev,
    dmin,
    dmax,
    clients,
    chans,
    cache_dir,
    available_only=False,
    all_routes=False,
    cache=None,
):
    """Read the federated inventory for the whole direct-P annulus at origin time.

    Select one vertical component per NET.STA. Prefer HHZ to BHZ, then
    the primary location code. Record every offered alternative and route.
    Each provider listed in the federation supplies its own observations.
    """
    if not (30 <= dmin <= dmax <= 90):
        raise ValueError(
            "Direct-P station distances must lie between 30 and 90 degrees"
        )
    directory = Path(cache_dir)
    directory.mkdir(parents=True, exist_ok=True)
    table = directory / "federated_channels.tsv"
    if clients and not table.exists():
        federation = Federation(cache or archive_cache(ev.get("id", "earthquake")))
        catalog = federation.catalog(
            ev["time"], ev["time"] + 60, ev["lat"], ev["lon"], 30, 90
        )
        lines = ["net\tsta\tloc\tcha\tlat\tlon\tprovider"]
        center = ""
        for line in catalog.splitlines():
            if line.startswith("#DATACENTER="):
                center = line.split("=", 1)[1].split(",")[0]
            elif line and not line.startswith("#") and "|" in line:
                net, sta, loc, cha, lat, lon = line.split("|")[:6]
                endpoint = federation.service(None, None, net, sta, loc, cha, center)
                if endpoint and cha in ("HHZ", "BHZ"):
                    host = endpoint.rstrip("/").split("/fdsnws/")[0]
                    lines.append(
                        "\t".join((net, sta, loc or "--", cha, lat, lon, host))
                    )
        if len(lines) == 1 and catalog.strip() and "DATACENTER=" in catalog:
            raise RuntimeError(
                "No waveform provider could be identified in the federated reply"
            )
        atomic(table, ("\n".join(lines) + "\n").encode())
        atomic(
            directory / "routing_notes.txt",
            ("\n".join(federation.failures) + "\n").encode(),
        )
    best = {}
    if clients:
        # After a completed search use the channel with continuous P coverage
        # and a matching response at each station. A fixed-input snapshot may
        # instead contain just the inventory and the original downloaded files.
        verified = directory / "selected_channels.tsv"
        routes = directory / "alternative_routes.tsv"
        sources = [verified] if available_only and verified.exists() else [table]
        if all_routes and routes.is_file():
            sources.append(routes)
        for source in sources:
            with source.open() as src:
                for row in csv.DictReader(src, delimiter="\t"):
                    row["loc"] = "" if row["loc"] == "--" else row["loc"]
                    key = row["net"], row["sta"]
                    sid = ".".join((*key, row["loc"], row["cha"]))
                    if row["cha"] not in chans:
                        continue
                    if (
                        available_only
                        and not (directory / "waveforms" / (sid + ".mseed")).is_file()
                    ):
                        continue
                    rank = (
                        ("HHZ", "BHZ").index(row["cha"]),
                        location_rank(row["loc"]),
                        row["loc"],
                        center_name(row["provider"]) != "earthscope",
                        row["provider"],
                    )
                    if all_routes:
                        key += (sid, row["provider"])
                    if key not in best or rank < best[key][0]:
                        best[key] = rank, row
    rows = [best[k][1] for k in sorted(best)]
    sta = {
        k: np.asarray(
            [r[k] for r in rows], dtype=float if k in ("lat", "lon") else object
        )
        for k in ("net", "sta", "loc", "cha", "lat", "lon", "provider")
    }
    sta["client"] = sta.pop("provider")
    sta = add_dist_az(sta, ev)
    return subset(
        sta, np.flatnonzero((sta["dist"] >= dmin) & (sta["dist"] <= dmax))
    ), []


def add_dist_az(sta, ev):
    """Add epicentral distance (deg) and azimuth from the epicenter (deg) to the table."""
    if len(sta["lat"]) > 0:
        sta["dist"], sta["az"] = bp_stack.dist_az(
            ev["lat"], ev["lon"], sta["lat"], sta["lon"]
        )
    else:
        sta["dist"], sta["az"] = np.zeros(0), np.zeros(0)
    return sta


def subset(sta, idx):
    """Return a new station table holding only the rows idx."""
    return {key: sta[key][idx] for key in sta}


def station_id(sta, i):
    """NET.STA.LOC.CHA of row i."""
    return "%s.%s.%s.%s" % (sta["net"][i], sta["sta"][i], sta["loc"][i], sta["cha"][i])


# ----------------------------------------------------------------------
# Thinning and virtual arrays
# ----------------------------------------------------------------------
def az_difference(az, center):
    """Absolute difference between azimuths (deg), 0 to 180."""
    return np.abs((np.asarray(az) - center + 180.0) % 360.0 - 180.0)


def region_name(lats, lons):
    """Name of the nearest region center (bp_params.REGION_CENTERS) to the mean station position."""
    # Mean position on the sphere: average the unit vectors.
    la = np.radians(lats)
    lo = np.radians(lons)
    x, y, z = (
        np.mean(np.cos(la) * np.cos(lo)),
        np.mean(np.cos(la) * np.sin(lo)),
        np.mean(np.sin(la)),
    )
    lat_c = np.degrees(np.arctan2(z, np.hypot(x, y)))
    lon_c = np.degrees(np.arctan2(y, x))
    best_name, best_dist = "", 1.0e9
    for name in bp_params.REGION_CENTERS:
        d, az = bp_stack.dist_az(
            lat_c,
            lon_c,
            bp_params.REGION_CENTERS[name][0],
            bp_params.REGION_CENTERS[name][1],
        )
        if d < best_dist:
            best_name, best_dist = name, float(d)
    return best_name


def choose_arrays(sta, available, az_halfwidth, n_arrays, min_n):
    """
    Automatic virtual arrays: the azimuth windows (as seen from the
    epicenter) that hold the most stations with archived observations.

    Inputs:  sta           station table (needs az)
             available       boolean array with archived observations
             az_halfwidth  half-width of a window (deg)
             n_arrays      largest number of arrays to form
             min_n         a window with fewer stations is not an array
    Output:  list of dictionaries: name, az_center, idx (station rows)

    Method: for window centers 0, 5, ..., 355 deg count the stations not
    yet assigned; the fullest window becomes an array; repeat.
    A station belongs to at most one array.
    """
    free = available.copy()
    arrays = []
    for k in range(n_arrays):
        best_count, best_center = 0, None
        for center in range(0, 360, 5):
            count = int(
                np.sum(free & (az_difference(sta["az"], center) <= az_halfwidth))
            )
            if count > best_count:
                best_count, best_center = count, center
        if best_center is None or best_count < min_n:
            break
        idx = np.where(free & (az_difference(sta["az"], best_center) <= az_halfwidth))[
            0
        ]
        free[idx] = False
        name = "%s_az%03d" % (
            region_name(sta["lat"][idx], sta["lon"][idx]),
            best_center,
        )
        arrays.append({"name": name, "az_center": float(best_center), "idx": idx})
    return arrays


def azimuth_array(sta, available, center, half_width, min_n):
    """Select stations within a source-to-station azimuth interval, including across north."""
    idx = np.flatnonzero(available & (az_difference(sta["az"], center) <= half_width))
    if len(idx) < min_n:
        return []
    region = region_name(sta["lat"][idx], sta["lon"][idx])
    bearing = f"{center:03.0f}" if center == int(center) else f"{center:g}"
    return [dict(name=f"{region}_az{bearing}", az_center=center, idx=idx)]


def alaska_array(sta, available, min_n, high_corner):
    """Choose Alaska and adjacent stations from the event's direct-P annulus.

    Alaska and the lower 48 states can occupy the same azimuth window from
    Japan. Use station coordinates and the archived vertical components from
    every network inside 1,500 km of 63°N, 150°W. Measure the source azimuth
    on the selected stations before using a passband above 1 Hz.
    """
    distance, _ = bp_stack.dist_az(63., -150., sta["lat"], sta["lon"])
    idx = np.flatnonzero(available & (np.radians(distance) * 6371. <= 1500.))
    if len(idx) < min_n:
        return []
    azimuths = sta["az"][idx]
    center = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(azimuths))))) % 360
    if high_corner > 1 and np.max(az_difference(azimuths, center)) > 15:
        raise ValueError("The Alaska stations extend beyond ±15° in source azimuth for a band above 1 Hz.")
    return [dict(name="Alaska", az_center=float(center), idx=idx)]


# Candidate footprints (south, north, west, east). Select by coordinates, across all
# networks. Taiwan is included as its own aperture and in the wider East Asian search.
REGIONAL_FOOTPRINTS = {
    "JK": ((33, 43, 124, 131), (30, 46.5, 129, 147), (24, 30, 122.5, 131)),
    "TW": ((21.4, 25.7, 119.2, 122.4),),
    "CAR": ((8, 27, -89, -58),),
    "SEA": ((-11, 24, 92, 128),),
    "WA": ((20, 46, 26, 70),),
    "SA": ((-58, 14, -83, -32),),
    "EA": ((18, 63, 95, 157),),
    "AU": ((-48, -9, 111, 158),),
}


def geographic_arrays(sta, available, names, halfwidth, min_n):
    """Try the regional apertures even when a denser continent shares their azimuth.

    A broad footprint can supply more than one non-overlapping azimuth window.
    Retain only direct P records. Waveform selection and the array-response test
    follow separately for each proposed array.
    """
    result = []
    for name in names:
        inside = np.zeros(len(available), dtype=bool)
        for south, north, west, east in REGIONAL_FOOTPRINTS[name]:
            inside |= ((sta["lat"] >= south) & (sta["lat"] <= north)
                       & (sta["lon"] >= west) & (sta["lon"] <= east))
        valid = available & inside & (sta["dist"] >= 30) & (sta["dist"] <= 90)
        for group in choose_arrays(sta, valid, halfwidth, 72, min_n):
            idx = group["idx"]
            bearing = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(sta["az"][idx]))))) % 360
            result.append(dict(name=f"{name}_az{round(bearing) % 360:03d}", az_center=bearing, idx=idx))
    return result


def distinct_array_names(jobs):
    """Keep distinct station apertures that have the same rounded source azimuth.

    At Nicobar a 28-station azimuth window and the 24 stations inside Australia
    both received the name AU_az130. Each needs its own station list and image.
    The first array keeps its established name. Repeated copies of the same
    regional station set produce only one image.
    """
    apertures = set()
    names = set()
    selected = []
    for job in jobs:
        stations = (job["name"], job["kind"], frozenset(job["idx"]))
        if stations in apertures:
            continue
        apertures.add(stations)
        name = job["name"]
        if name in names:
            region, bearing = name.rsplit("_az", 1)
            number = 2
            while f"{region}_aperture{number}_az{bearing}" in names:
                number += 1
            name = f"{region}_aperture{number}_az{bearing}"
            job = dict(job, name=name)
        names.add(name)
        selected.append(job)
    return selected


def fixed_arrays(sta, available, ev, names, az_halfwidth, min_n):
    """
    Arrays as in the EarthScope archive: stations within az_halfwidth of
    the azimuth from the epicenter to a fixed continental center
    (bp_params.FIXED_ARRAY_CENTERS; names from NA, EU, AU).
    """
    arrays = []
    for name in names:
        lat_c, lon_c = bp_params.FIXED_ARRAY_CENTERS[name]
        d, az_c = bp_stack.dist_az(ev["lat"], ev["lon"], lat_c, lon_c)
        idx = np.where(available & (az_difference(sta["az"], az_c) <= az_halfwidth))[0]
        if len(idx) >= min_n:
            arrays.append({"name": name, "az_center": float(az_c), "idx": idx})
        else:
            print("  array %s: only %d stations, not formed" % (name, len(idx)))
    return arrays


def alternative_routes(ev, directory, cache=None):
    """Keep additional EIDA dataselect routes for the identified channel epochs."""
    table = directory / "alternative_routes.tsv"
    if table.exists():
        return
    federation = Federation(cache or archive_cache(ev.get("id", "earthquake")))
    federation.european_routes(ev["time"], ev["time"] + 60)
    federation.cache.routing_errors.extend(federation.failures)
    by_network = {}
    for address, pattern in federation.eida_routes:
        by_network.setdefault(
            pattern[0] if not any(c in pattern[0] for c in "*?[") else "*", []
        ).append((address, pattern))
    with (directory / "federated_channels.tsv").open() as f:
        src = csv.DictReader(f, delimiter="\t")
        names = src.fieldnames
        lines = ["\t".join(names)]
        for row in src:
            key = tuple(row[k] for k in ("net", "sta", "loc", "cha"))
            for address, pattern in by_network.get(key[0], []) + by_network.get(
                "*", []
            ):
                if address != row["provider"] and all(
                    fnmatchcase(k, pat) for k, pat in zip(key, pattern)
                ):
                    lines.append(
                        "\t".join(row[k] if k != "provider" else address for k in names)
                    )
    if not federation.failures:
        atomic(table, ("\n".join(dict.fromkeys(lines)) + "\n").encode())


def read_index(cache_dir):
    """Read attempted routes and the source of each cached record.

    Older ledgers include seeded MiniSEED whose endpoints were recorded
    without checking for interior gaps. Only a marked successful download
    can stand in for a new inspection of continuous P coverage.
    """
    from obspy import UTCDateTime

    index, sources, checked = {}, {}, {}
    path = Path(cache_dir) / "waveforms/index.txt"
    if path.exists():
        for line in path.read_text().splitlines():
            fields = line.split()
            if len(fields) < 5:
                continue
            sid, begin, end, result, route = fields[:5]
            index[sid, route] = (begin, end, result)
            if result == "ok":
                sources[sid] = route
                if fields[5:] == ["continuous-P"]:
                    checked[sid] = (UTCDateTime(begin), UTCDateTime(end))
                else:
                    checked.pop(sid, None)
    return index, sources, checked


def covered(stream, start, end):
    """Does at least one continuous segment cover the required noise and P coda?"""
    boundary = None
    last_rate = None
    for tr in sorted(stream, key=lambda tr: tr.stats.starttime):
        h = tr.stats
        if h.npts < 2 or h.sampling_rate <= 0:
            continue
        if (
            boundary is None
            or h.sampling_rate != last_rate
            or h.starttime > boundary + 1.01 / h.sampling_rate
        ):
            first, boundary = h.starttime, h.endtime
        else:
            boundary = max(boundary, h.endtime)
        last_rate = h.sampling_rate
        if first <= start and boundary >= end:
            return True
    return False


def cached_p(directory, sid, start, end):
    """Check the actual MiniSEED epochs in an older cache before preferring HHZ."""

    file = directory / "waveforms" / (sid + ".mseed")
    xml = directory / "stations" / (sid + ".xml")
    if not file.is_file() or not xml.is_file() or not xml.stat().st_size:
        return False
    try:
        return covered(read_mseed(str(file), headonly=True), start, end)
    except (ValueError, OSError, TypeError):
        return False


RESPONSE_ERROR = "ERROR response: "


def waveform_timeout(log):
    """Did a seismogram request time out? Response requests keep their own sizes."""
    return any("Timeout" in line and RESPONSE_ERROR not in line for line in log)


def channel_id(row):
    return "%s.%s.%s.%s" % tuple(row[:4])


def request_body(rows):
    return "".join(
        " ".join((net, code, loc or "--", cha, str(t1), str(t2))) + "\n"
        for net, code, loc, cha, t1, t2 in rows
    )


def fetch_responses(client_name, rows, cache):
    """Instrument responses for the stations whose seismograms arrived.

    Requests start at the size this center has answered before (RESPONSE_ROWS,
    otherwise CHUNK stations). A request that times out, or that the center
    finds too large, is split in halves down to MIN_RESPONSE_ROWS, and later
    response requests to that center keep the smaller size. At most three
    requests run at once, the limit at any center. The seismograms are kept: a
    station loses its record only if its own response request fails.

    Returns (list of inventories, {channel ID: exception} for those left without one).
    """
    from obspy import read_inventory

    center = center_name(client_name)
    run = getattr(cache, "run", None)
    sizes = getattr(run, "response_sizes", None) if run is not None else None
    if sizes is None:
        sizes = {}
        if run is not None:
            run.response_sizes = sizes
    inventories, failed = [], {}

    def ask(piece):
        xml = cache.fetch(
            client_name + "/fdsnws/station/1/query",
            body="level=response\n" + request_body(piece),
            kind="station",
        )
        return read_inventory(BytesIO(xml)) if xml else None

    pending = deque([list(rows)])
    running = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        while pending or running:
            while pending and len(running) < 3:
                piece = pending.popleft()
                size = max(1, sizes.get(center, RESPONSE_ROWS.get(center, CHUNK)))
                if len(piece) > size:
                    pending.appendleft(piece[size:])
                    piece = piece[:size]
                running[pool.submit(ask, piece)] = piece
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                piece = running.pop(future)
                try:
                    inventory = future.result()
                    if inventory is not None:
                        inventories.append(inventory)
                except Exception as err:
                    text = str(err)
                    if len(piece) > MIN_RESPONSE_ROWS and any(
                        k in text for k in ("Timeout", "413 ", "504 ")
                    ):
                        half = max(MIN_RESPONSE_ROWS, len(piece) // 2)
                        sizes[center] = min(sizes.get(center, CHUNK), half)
                        pending.appendleft(piece)
                    else:
                        failed.update((channel_id(row), err) for row in piece)
    return inventories, failed


def fetch_once(client_name, bulk, cache_dir, cache):
    """
    One bulk request for up to CHUNK stations: waveforms, then the responses
    of the stations whose P record is complete.
    bulk is a list of (net, sta, loc, cha, start, end).
    Returns (index_lines, log_lines).  Runs in a worker thread.
    """
    from obspy import Stream

    cache = cache or archive_cache(Path(cache_dir).name)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    index_lines, log_lines, status = [], [], {}
    try:
        if len(bulk) > 200:
            raise ValueError("At most 200 channel windows per request")
        data = cache.fetch(
            client_name + "/fdsnws/dataselect/1/query", body=request_body(bulk), kind="waveform"
        )
        damaged = set()
        with warnings.catch_warnings(record=True) as messages:
            warnings.simplefilter("always")
            stream = read_mseed(BytesIO(data)) if data else Stream()
        for message in messages:
            text = str(message.message)
            if (
                "integrity check" in text.lower()
                or "decompression error" in text.lower()
            ):
                match = re.search(r"(\w+)_(\w+)_([A-Za-z0-9]*)_(\w+)_\w:", text)
                if match:
                    damaged.add(".".join(match.groups()))
                else:
                    raise ValueError(
                        "MiniSEED integrity error without channel identification"
                    )
        complete = []
        for net, code, loc, cha, t1, t2 in bulk:
            sid = "%s.%s.%s.%s" % (net, code, loc, cha)
            if sid in damaged:
                status[sid] = ("nodata", "MiniSEED failed integrity checks")
                continue
            if len(stream) > 0:
                part = stream.select(
                    network=net, station=code, location=loc, channel=cha
                )
            else:
                part = []
            if not covered(
                part,
                t1 + T_BEFORE_P - T_GAP_BEFORE,
                t2 - T_AFTER_END + T_GAP_AFTER_END,
            ):
                status[sid] = ("nodata", "no continuous P record")
                continue
            complete.append(((net, code, loc, cha, t1, t2), part))
        inventories, failed = (
            fetch_responses(client_name, [row for row, _ in complete], cache) if complete else ([], {})
        )
        for row, part in complete:
            net, code, loc, cha, t1, t2 = row
            sid = channel_id(row)
            if sid in failed:
                # The seismogram was requested and arrived, so a response that
                # was never sent is still an unfinished request.
                err = failed[sid]
                kind = stop_outcome(err)
                status[sid] = (
                    "cutoff" if kind == "timelimit" else "error" if kind == "closed" else kind,
                    RESPONSE_ERROR + str(err).strip().split("\n")[0],
                )
                continue
            select = dict(network=net, station=code, location=loc, channel=cha,
                          time=t1 + T_BEFORE_P)
            inv = next((found for source in inventories
                        if len(found := source.select(**select))), None)
            try:
                if inv is None:
                    raise ValueError("no matching inventory")
                response = inv.get_response(sid, t1 + T_BEFORE_P)
                if not response.response_stages:
                    raise ValueError("empty response")
            except Exception:
                status[sid] = ("nodata", "no response at P")
                continue
            wave, response = BytesIO(), BytesIO()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                write_mseed(part, wave)
                inv.write(response, format="STATIONXML")
            atomic(Path(cache_dir) / "stations" / (sid + ".xml"), response.getvalue())
            atomic(Path(cache_dir) / "waveforms" / (sid + ".mseed"), wave.getvalue())
            status[sid] = ("ok", "%d bytes" % len(wave.getbuffer()))
    except Exception as err:
        text = "ERROR " + str(err).strip().split("\n")[0]
        outcome = stop_outcome(err)
        for net, code, loc, cha, t1, t2 in bulk:
            sid = "%s.%s.%s.%s" % (net, code, loc, cha)
            if sid not in status:
                status[sid] = (outcome, text)
    for net, code, loc, cha, t1, t2 in bulk:
        sid = "%s.%s.%s.%s" % (net, code, loc, cha)
        log_lines.append(
            "%s %s %s %s %s %s %s %s %s\n"
            % (
                stamp,
                client_name,
                net,
                code,
                loc if loc else "--",
                cha,
                t1,
                t2,
                status[sid][1],
            )
        )
        index_lines.append(
            f"{sid} {t1} {t2} {status[sid][0]} {client_name}"
            + (" continuous-P" if status[sid][0] == "ok" else "")
            + "\n"
        )
    return index_lines, log_lines


def stop_outcome(err):
    """Name the per-station outcome of a request that did not return data.

    error      sent, and the data center failed (HTTP error, timeout, bad reply)
    stopped    not sent: this center was closed for the earthquake (three
               errors, HTTP 429, a cooldown or a configuration problem)
    timelimit  not sent: the earthquake's download time ran out
    cutoff     sent, then cancelled when the download time ran out
    """
    from download_queue import ConfigurationError

    if isinstance(err, ConfigurationError):
        return "stopped"
    if isinstance(err, DownloadStopped):
        text = str(err)
        timed = any(k in text for k in ("budget", "no data from any center", "wall-clock"))
        if timed:
            return "cutoff" if getattr(err, "sent", False) else "timelimit"
        if getattr(err, "sent", False):
            return "error"
        # closed: this center stopped after three failed requests in this pass.
        return "closed" if "three request errors" in text else "stopped"
    return "error"


# Per-station outcomes that end a channel's search at that center.
FINAL = {"ok", "nodata"}


def fetch_chunk(client_name, bulk, cache_dir, cache=None):
    """Retry only stations whose request failed at the data center, once, in
    smaller batches. A clean "no data" reply is final and is never re-requested.
    """
    cache = cache or archive_cache(Path(cache_dir).name)
    index, log = fetch_once(client_name, bulk, cache_dir, cache)
    # A center that answers 413 accepts smaller requests: split until it does.
    too_large = [i for i, line in enumerate(index)
                 if line.split()[3] == "error" and i < len(log) and " 413 " in log[i]
                 and RESPONSE_ERROR not in log[i]]
    if too_large and len(too_large) == len(bulk) and len(bulk) > 10:
        half = len(bulk) // 2
        first, first_log = fetch_chunk(client_name, bulk[:half], cache_dir, cache)
        second, second_log = fetch_chunk(client_name, bulk[half:], cache_dir, cache)
        return first + second, log + first_log + second_log
    missing = [i for i, line in enumerate(index) if line.split()[3] == "error"]
    # A large request that timed out as a whole says nothing about its stations:
    # the center was still assembling the records. Return them as "resize" so
    # the next round sends them again in the smaller requests that
    # download_batches now uses for this center.
    if (len(missing) == len(bulk) > MIN_CHUNK
            and waveform_timeout(log)):
        for i in missing:
            fields = index[i].split(" ")
            fields[3] = "resize"
            index[i] = " ".join(fields)
        return index, log
    if not missing or any("429" in line and "ERROR" in line for line in log):
        return index, log
    # A normal empty reply becomes final after its second request. A stopped
    # provider stays outstanding, so the receipt distinguishes it from no data.
    if hasattr(cache, "run"):
        try:
            cache.run.check(center_name(client_name))
            cache.run.queue.check_block(center_name(client_name), cache.run)
            if center_name(client_name) in cache.unavailable:
                return index, log
        except DownloadStopped:
            return index, log
    size = max(1, len(bulk) // 2)
    for j in range(0, len(missing), size):
        which = missing[j : j + size]
        retry, details = fetch_once(
            client_name, [bulk[k] for k in which], cache_dir, cache
        )
        log.extend(details)
        for k, line in zip(which, retry, strict=True):
            index[k] = line
    return index, log


def request_tiers(sta, indices, spacing_km=10.0):
    """Order stations so that each pass first covers every part of the network.

    Tier 0: the IU and II stations used by the global array.
    Tier 1: one station in each 10 km cell, the spacing kept after selection.
    Tier 2: the remaining stations in dense clusters.
    Within a tier, take turns among ten-degree geographic cells so that no
    single dense network fills the first requests.
    """
    from collections import defaultdict

    tier = {}
    occupied = set()
    for i in indices:
        lat, lon = float(sta["lat"][i]), float(sta["lon"][i])
        if sta["net"][i] in ("IU", "II"):
            tier[i] = 0
            continue
        step = spacing_km / 111.2
        cell = (int(np.floor(lat / step)),
                int(np.floor(lon * max(0.05, np.cos(np.radians(lat))) / step)))
        tier[i] = 2 if cell in occupied else 1
        occupied.add(cell)
    ordered = []
    for level in (0, 1, 2):
        regions = defaultdict(deque)
        for i in indices:
            if tier[i] == level:
                cell = (int((sta["lat"][i] + 90) // 10), int((sta["lon"][i] + 180) // 10))
                regions[cell].append(i)
        queues = deque(regions.values())
        while queues:
            region = queues.popleft()
            ordered.append(region.popleft())
            if region:
                queues.append(region)
    return {i: rank for rank, i in enumerate(ordered)}


MIN_CHUNK = 25


def download_batches(groups, directory, cache):
    """Dispatch provider batches in round-robin order; at most three workers per center.

    Requests start at CHUNK (200) stations. When a request to a center times
    out, later requests to that center in this pass hold half as many stations,
    down to MIN_CHUNK. The on-disk queue enforces actual admissions across every
    event. Balancing the local thread pool lets another center run while a busy
    one is waiting.
    """
    hosts = sorted(groups, key=lambda h: (center_name(h) != "earthscope", h))
    pending = {h: deque(groups[h]) for h in hosts}
    run = getattr(cache, "run", None)
    sizes = getattr(run, "batch_sizes", None) if run is not None else None
    if sizes is None:
        sizes = {}
        if run is not None:
            run.batch_sizes = sizes
    if run is not None and hasattr(run, "stall_scale"):
        from download_queue import REFERENCE_ROWS

        run.stall_scale = max(1.0, CHUNK / REFERENCE_ROWS)
    running = {}
    capacity = {h: 0 for h in hosts}
    with ThreadPoolExecutor(max_workers=6) as pool:

        def submit(h):
            size = sizes.get(center_name(h), CHUNK)
            batch = [pending[h].popleft() for _ in range(min(size, len(pending[h])))]
            fut = pool.submit(
                fetch_chunk, h, [r for _, _, r in batch], directory, cache
            )
            running[fut] = (h, batch)
            capacity[h] += 1
            return fut

        if hosts and center_name(hosts[0]) == "earthscope" and hasattr(cache, "run"):
            cache.run._first_earthscope = Event()
            first = submit(hosts[0])
            while not first.done() and not cache.run._first_earthscope.wait(0.1):
                try:
                    cache.run.check("earthscope")
                except DownloadStopped:
                    break
            cache.run._first_earthscope = None
        while running or any(pending.values()):
            for _ in range(3):
                for h in hosts:
                    if len(running) < 6 and capacity[h] < 3 and pending[h]:
                        submit(h)
            if not running:
                break
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for fut in done:
                h, batch = running.pop(fut)
                capacity[h] -= 1
                results, log = fut.result()
                if len(batch) > MIN_CHUNK and waveform_timeout(log):
                    center = center_name(h)
                    sizes[center] = max(MIN_CHUNK, min(sizes.get(center, CHUNK), len(batch) // 2))
                yield h, batch, results, log


# A pass that stopped on its time limit is followed by another pass, until a
# pass adds fewer than MIN_PASS_GAIN of the candidate stations or MAX_PASSES.
MAX_PASSES = 6
MIN_PASS_GAIN = 0.01
UNSENT = ("not_requested_center_closed", "not_requested_time_budget", "cut_off_at_time_limit")
TIME_STOPS = ("event acquisition budget reached", "no data from any center", "pass wall-clock limit")


def acquire_in_passes(ev, dmin, dmax, channels, directory, table, t_end, new_cache,
                      *, max_passes=MAX_PASSES, min_gain=MIN_PASS_GAIN, log=print):
    """Download in passes until every route is tried or a pass adds little.

    Each pass waits for one of the host's download turns, then gets its own
    280 s of network time. Stations already on disk are not requested again,
    and a clean "no data" reply is never repeated. Between passes the turn is
    released, so other earthquakes waiting for a turn can download.

    new_cache() returns a fresh federated Cache (with its own DownloadRun) for
    each pass. Returns (summary fields, list of per-pass rows).
    """
    directory = Path(directory)
    caches, rows = [], []
    sent = set()
    unsent = 0
    for number in range(1, max_passes + 1):
        cache = new_cache()
        # Keep each center's reduced request sizes from the previous pass.
        for name in ("batch_sizes", "response_sizes"):
            if caches and getattr(caches[-1].run, name, None):
                setattr(cache.run, name, dict(getattr(caches[-1].run, name)))
        caches.append(cache)
        try:
            with cache.run.queue.download_turn(cache.run):
                counts, rounds = acquire_observations(
                    ev, dmin, dmax, channels, directory, table, t_end, cache, sent=sent
                )
        finally:
            cache.write_receipts(directory, passes=caches)
        rows.append(dict(acquisition_pass=number, rounds=rounds, **counts))
        stop = counts.get("download_stop", "")
        log(f"{ev.get('id', directory.name)} pass {number}: {counts['received']} new stations, "
            f"{counts['usable_stations']} in hand of {counts['wanted']}; {stop}", flush=True)
        timed = stop.startswith(TIME_STOPS) and (
            counts["not_requested_time_budget"] + counts["cut_off_at_time_limit"])
        # Stations never sent because their center closed after three failures
        # also get another pass; a center's failure count starts again each pass.
        closed = counts["not_requested_center_closed"]
        if not timed and not closed:
            break
        # Stop when a pass neither brought in enough stations nor reached enough
        # of those never asked for. Asking counts: a center that closed early can
        # work through its stations over several passes.
        waiting = sum(counts[k] for k in UNSENT)
        progress = max(counts["received"], unsent - waiting)
        unsent = waiting
        if number > 1 and progress < min_gain * counts["wanted"]:
            break
    final = rows[-1]
    summary = {k: final[k] for k in ("wanted", "usable_stations", "no_data", "provider_error",
                                     "not_requested_center_closed",
                                     "cut_off_at_time_limit", "not_requested_time_budget",
                                     "unresolved_stations", "download_stop",
                                     "earthscope_preflight")}
    summary.update(
        passes=len(rows),
        in_cache=rows[0]["in_cache"],
        received=sum(r["received"] for r in rows),
        requested=len(sent),
        rounds=sum(r["rounds"] for r in rows),
        download_elapsed_s=round(sum(r["download_elapsed_s"] for r in rows), 1),
        event_elapsed_s=round(sum(r["event_elapsed_s"] for r in rows), 1),
        turn_wait_s=round(sum(r["turn_wait_s"] for r in rows), 1),
        slot_wait_s=round(sum(r["slot_wait_s"] for r in rows), 1),
        http_request_starts=sum(r["http_request_starts"] for r in rows),
        http_bytes_received=sum(r["http_bytes_received"] for r in rows),
        provider_errors=" | ".join(f"pass {r['acquisition_pass']}: {r['provider_errors']}"
                                   for r in rows if r["provider_errors"] != "none") or "none",
        configuration_errors=" | ".join(dict.fromkeys(
            r["configuration_errors"] for r in rows if r["configuration_errors"] != "none")) or "none",
    )
    if summary["unresolved_stations"] == 0:
        summary["coverage"] = "search complete"
    elif summary["not_requested_time_budget"] + summary["cut_off_at_time_limit"]:
        summary["coverage"] = "time budget reached"
    else:
        summary["coverage"] = "provider failures outstanding"
    fields = ["acquisition_pass", "rounds", *OUTCOMES, "requested", "usable_stations",
              "download_elapsed_s", "event_elapsed_s", "turn_wait_s", "slot_wait_s",
              "http_request_starts", "http_bytes_received", "download_stop",
              "provider_errors", "configuration_errors"]
    text = "\t".join(fields) + "\n" + "".join(
        "\t".join(str(r.get(k, "")) for k in fields) + "\n" for r in rows)
    atomic(directory / "acquisition_passes.tsv", text.encode())
    return summary, rows


# Station outcomes written to station_outcomes.tsv and summed in acquisition.tsv.
OUTCOMES = (
    "received",
    "in_cache",
    "no_data",
    "provider_error",
    "not_requested_center_closed",
    "cut_off_at_time_limit",
    "not_requested_time_budget",
)


def acquire_observations(ev, dmin, dmax, channels, directory, table, t_end, cache=None, *,
                         cache_only=False, sent=None):
    """One download pass: obtain one usable vertical P record per station, preferring HHZ.

    Routes for a station are tried in order: HHZ before BHZ, the primary
    location code first, then EarthScope, a center that recently returned the
    station, and the other centers from fastest to slowest.

    * A clean "no data" reply is final for that channel at that center, in this
      pass and later ones. Another center that lists the channel is still asked
      once: EarthScope lists some European stations whose seismograms only the
      home center has (40 of 40 tested on December 10, 2026).
    * After a failed request the next route for that channel may be tried.
      A later pass tries failed routes again.
    * Records already on disk are reused without a request.

    Returns the station counts for this pass and the number of request rounds.
    station_outcomes.tsv records each candidate station's outcome. With
    cache_only=True, rebuild the selection from files on disk without requests.
    """
    from obspy import UTCDateTime
    from station_directory import Directory

    directory = Path(directory)
    for sub in ("waveforms", "stations"):
        (directory / sub).mkdir(exist_ok=True, parents=True)
    # Recover an interrupted acquisition from the committed waveform/response
    # pairs without reopening any channel or provider request allowance.
    if cache_only:
        if not (directory / "federated_channels.tsv").is_file():
            raise FileNotFoundError("An offline selection needs the event inventory")
    else:
        cache = cache or archive_cache(ev.get("id", directory.name))
        alternative_routes(ev, directory, cache)
    sta, _ = find_stations(
        ev, dmin, dmax, True, channels, directory, all_routes=True, cache=cache
    )
    routes = Directory()
    pred = np.interp(sta["dist"], *table)
    options, usable, selected = {}, {}, {}
    for i in range(len(pred)):
        options.setdefault((sta["net"][i], sta["sta"][i]), []).append(i)
    for (net, code), choices in options.items():
        choices.sort(
            key=lambda i: (
                ("HHZ", "BHZ").index(sta["cha"][i]),
                location_rank(sta["loc"][i]),
                sta["loc"][i],
                routes.route_rank(net, code, sta["client"][i]),
                sta["client"][i],
            )
        )
    # A datacenter redirect or alias is one route.
    for site, choices in options.items():
        unique = {}
        for i in choices:
            unique.setdefault((station_id(sta, i), center_name(sta["client"][i])), i)
        options[site] = list(unique.values())
    order = request_tiers(sta, [choices[0] for choices in options.values()])
    first = {site: choices[0] for site, choices in options.items()}
    past, sources, verified_windows = read_index(directory)

    def window(i):
        arrival = ev["time"] + float(pred[i])
        return arrival - T_BEFORE_P, arrival + t_end + T_AFTER_END

    def covers(entry, t1, t2):
        return UTCDateTime(entry[0]) <= t1 + 1 and UTCDateTime(entry[1]) >= t2 - 1

    # Channels that a data center answered with "no data", by center, with the windows asked.
    from collections import defaultdict

    no_data_windows = defaultdict(list)
    for (sid, route), entry in past.items():
        if entry[2] == "nodata":
            no_data_windows[sid, center_name(route)].append(entry)
    no_data = set()
    outcome = {}
    last = {}
    sent_now = set()
    attempted = set()
    rounds = 0
    timed_out = False
    while not timed_out:
        groups = {}
        for station, choices in options.items():
            if station in selected:
                continue
            # A usable record already on disk on any channel ends the station's search.
            for i in choices:
                sid = station_id(sta, i)
                if sid not in usable:
                    t1, t2 = window(i)
                    known = verified_windows.get(sid)
                    retained = (known and known[0] <= t1 and known[1] >= t2) and all(
                        p.is_file() and p.stat().st_size
                        for p in (
                            directory / "waveforms" / (sid + ".mseed"),
                            directory / "stations" / (sid + ".xml"),
                        )
                    )
                    usable[sid] = bool(retained) or cached_p(
                        directory,
                        sid,
                        t1 + T_BEFORE_P - T_GAP_BEFORE,
                        t2 - T_AFTER_END + T_GAP_AFTER_END,
                    )
                if usable[sid]:
                    selected[station] = i
                    outcome[station] = "in_cache"
                    break
            if station in selected:
                continue
            for i in choices:
                sid, host = station_id(sta, i), sta["client"][i]
                t1, t2 = window(i)
                asked = (sid, center_name(host))
                if asked in no_data or any(covers(e, t1, t2) for e in no_data_windows.get(asked, ())):
                    no_data.add(asked)
                    continue
                if asked in attempted:
                    continue
                if sid not in usable:
                    # A successful FDSN index entry records coverage and response already
                    # checked before the two files were committed. Older unindexed
                    # inputs still need their MiniSEED epochs inspected.
                    known = verified_windows.get(sid)
                    retained = (known and known[0] <= t1 and known[1] >= t2) and all(
                        p.is_file() and p.stat().st_size
                        for p in (
                            directory / "waveforms" / (sid + ".mseed"),
                            directory / "stations" / (sid + ".xml"),
                        )
                    )
                    usable[sid] = retained or cached_p(
                        directory,
                        sid,
                        t1 + T_BEFORE_P - T_GAP_BEFORE,
                        t2 - T_AFTER_END + T_GAP_AFTER_END,
                    )
                if usable[sid]:
                    selected[station] = i
                    outcome[station] = "in_cache"
                    break
                if cache_only:
                    break
                attempted.add((sid, center_name(host)))
                groups.setdefault(host, []).append(
                    (station, i, (sta["net"][i], sta["sta"][i], sta["loc"][i], sta["cha"][i], t1, t2))
                )
                break
        if not groups:
            break
        rounds += 1
        # Stations never sent in an earlier pass go before stations whose data
        # center failed before, so repeated failures cannot use up a pass.
        earlier = sent or set()
        for host in groups:
            groups[host].sort(key=lambda entry: (entry[0] in earlier, order.get(first[entry[0]], 0)))
        lines = []
        if hasattr(cache, "run"):
            for host in list(groups):
                try:
                    cache.run.check(center_name(host))
                    if cache.preflight not in (None, "verified"):
                        raise DownloadStopped(cache.preflight)
                    cache.run.queue.check_block(center_name(host), cache.run)
                except DownloadStopped as stop:
                    kind = stop_outcome(stop)
                    for station, i, row in groups.pop(host):
                        lines.append((station, i, kind, host))
        for host, batch, results, log in download_batches(groups, directory, cache):
            with exclusive(directory / "index.lock"):
                with (directory / "waveforms/index.txt").open("a") as out:
                    out.writelines(results)
                with (directory / "request_log.txt").open("a") as out:
                    out.writelines(log)
            for (station, i, _), line in zip(batch, results, strict=True):
                sid, t1, t2, result, route = line.split()[:5]
                past[sid, route] = (t1, t2, result)
                lines.append((station, i, result, route))
                if result == "resize":
                    # Sent again next round, in a smaller request.
                    attempted.discard((sid, center_name(host)))
                    sent_now.add(station)
                if result == "ok":
                    usable[sid] = True
                    sources[sid] = route
        for station, i, result, route in lines:
            sid = station_id(sta, i)
            last[station] = result
            if result in ("ok", "nodata", "error", "cutoff"):
                sent_now.add(station)
            if result == "ok":
                selected[station] = i
                outcome[station] = "received"
            elif result == "nodata":
                no_data.add((sid, center_name(route)))
            elif result in ("timelimit", "cutoff"):
                timed_out = True
    # Classify every candidate station for this pass.
    for station, choices in options.items():
        if station in outcome:
            continue
        open_routes = [
            i for i in choices
            if (station_id(sta, i), center_name(sta["client"][i])) not in no_data
        ]
        if not open_routes:
            outcome[station] = "no_data"
        elif timed_out and (
            last.get(station) in (None, "timelimit")
            or any((station_id(sta, i), center_name(sta["client"][i])) not in attempted
                   for i in open_routes)
        ):
            outcome[station] = (
                "cut_off_at_time_limit" if last.get(station) == "cutoff"
                else "not_requested_time_budget"
            )
        elif last.get(station) == "cutoff":
            outcome[station] = "cut_off_at_time_limit"
        elif last.get(station) == "closed":
            outcome[station] = "not_requested_center_closed"
        else:
            outcome[station] = "provider_error"
    lines = ["net\tsta\tloc\tcha\tlat\tlon\tprovider\twaveform_source"]
    for station, i in sorted(selected.items()):
        lines.append(
            "\t".join(
                map(
                    str,
                    (
                        sta["net"][i],
                        sta["sta"][i],
                        sta["loc"][i] or "--",
                        sta["cha"][i],
                        sta["lat"][i],
                        sta["lon"][i],
                        sta["client"][i],
                        sources.get(station_id(sta, i), "unrecorded local cache"),
                    ),
                )
            )
        )
    atomic(directory / "selected_channels.tsv", ("\n".join(lines) + "\n").encode())
    rows = ["net\tsta\tlat\tlon\tdistance_deg\tazimuth_deg\toutcome\tlast_request"]
    for station in sorted(options):
        i = first[station]
        rows.append("\t".join(map(str, (
            *station, sta["lat"][i], sta["lon"][i], round(float(sta["dist"][i]), 2),
            round(float(sta["az"][i]), 2), outcome[station], last.get(station, "-"),
        ))))
    atomic(directory / "station_outcomes.tsv", ("\n".join(rows) + "\n").encode())
    if sent is not None:
        sent.update(sent_now)
    counts = dict(wanted=len(options), requested=len(sent_now))
    for name in OUTCOMES:
        counts[name] = sum(v == name for v in outcome.values())
    counts["unresolved_stations"] = sum(
        v in ("provider_error", "not_requested_center_closed", "cut_off_at_time_limit",
              "not_requested_time_budget")
        for v in outcome.values()
    )
    counts["usable_stations"] = len(selected)
    if cache is not None:
        counts.update(cache.run.receipt())
        counts["earthscope_preflight"] = cache.preflight or "all inputs local"
    return counts, rounds


# ----------------------------------------------------------------------
# Local files
# ----------------------------------------------------------------------
def read_local(local_dir, cache_dir):
    """
    Take extra data from a local directory.

    Every file ObsPy can read as waveforms is read; only vertical channels
    (code ending in Z) are used.  Station coordinates come from StationXML
    files in the same directory, else from SAC headers (stla, stlo).  A
    trace without coordinates is skipped with a message.  The traces are
    copied as miniSEED into data_cache/<id>/local/ so that the rest of the
    processing is the same as for downloaded data.  If no response is
    found for a trace it is used as it is (counts or whatever the file
    holds) and that is flagged in the summary.

    Output: station table with client = 'LOCAL' (one channel per station),
            or None if nothing usable was found.
    """
    import obspy

    out_dir = os.path.join(cache_dir, "local")
    os.makedirs(out_dir, exist_ok=True)
    streams = {}
    coords = {}
    inventory = None
    for fname in sorted(glob.glob(os.path.join(local_dir, "*"))):
        if os.path.isdir(fname):
            continue
        try:
            st = obspy.read(fname)  # Local archives may contain SAC as well as MiniSEED.
        except Exception:
            try:
                inv = obspy.read_inventory(fname)
                inventory = inv if inventory is None else inventory + inv
            except Exception:
                print("  local file not readable, skipped: %s" % fname)
            continue
        for tr in st:
            if tr.stats.channel not in ("BHZ", "HHZ"):
                continue
            streams.setdefault(tr.id, obspy.Stream()).append(tr)
            if (
                hasattr(tr.stats, "sac")
                and "stla" in tr.stats.sac
                and "stlo" in tr.stats.sac
            ):
                coords[tr.id] = (float(tr.stats.sac.stla), float(tr.stats.sac.stlo))

    rows = {}
    for sid in sorted(
        streams,
        key=lambda s: (
            s.split(".")[0:2],
            s.split(".")[3] != "HHZ",
            location_rank(s.split(".")[2]),
            s,
        ),
    ):
        st = streams[sid]
        net, code, loc, cha = sid.split(".")
        has_response = False
        if inventory is not None:
            try:
                c = inventory.get_coordinates(sid, st[0].stats.starttime)
                coords[sid] = (c["latitude"], c["longitude"])
                inv = inventory.select(
                    network=net, station=code, location=loc, channel=cha
                )
                inv.write(os.path.join(out_dir, sid + ".xml"), format="STATIONXML")
                has_response = True
            except Exception:
                pass
        if sid not in coords:
            print("  local trace %s has no coordinates, skipped" % sid)
            continue
        if net + "." + code in rows:
            continue  # one channel per station
        for tr in st:
            tr.data = np.require(tr.data, dtype=np.float32)
            if hasattr(tr.stats, "mseed"):
                del tr.stats.mseed
        write_mseed(st, os.path.join(out_dir, sid + ".mseed"))
        rows[net + "." + code] = (net, code, loc, cha, coords[sid][0], coords[sid][1])
        if not has_response:
            print("  local trace %s has no instrument response, used as is" % sid)
    if len(rows) == 0:
        return None
    keys = sorted(rows)
    sta = {}
    sta["net"] = np.array([rows[k][0] for k in keys], dtype=object)
    sta["sta"] = np.array([rows[k][1] for k in keys], dtype=object)
    sta["loc"] = np.array([rows[k][2] for k in keys], dtype=object)
    sta["cha"] = np.array([rows[k][3] for k in keys], dtype=object)
    sta["lat"] = np.array([rows[k][4] for k in keys], dtype=float)
    sta["lon"] = np.array([rows[k][5] for k in keys], dtype=float)
    sta["client"] = np.array(["LOCAL"] * len(keys), dtype=object)
    return sta


def merge_tables(sta_local, sta_fdsn):
    """Join the station lists, preferring HHZ and then the primary location."""
    both = {k: np.concatenate([sta_local[k], sta_fdsn[k]]) for k in sta_local}
    selected = {}
    for i in range(len(both["net"])):
        site = both["net"][i], both["sta"][i]
        rank = (
            both["cha"][i] != "HHZ",
            location_rank(both["loc"][i]),
            both["client"][i] != "LOCAL",
        )
        if site not in selected or rank < selected[site][0]:
            selected[site] = rank, i
    return subset(both, [row[1] for row in selected.values()])


# ----------------------------------------------------------------------
# Pre-processing
# ----------------------------------------------------------------------
def snr_ratio(x, t0, dt):
    """
    Signal-to-noise ratio of one trace (time axis t = t0 + j*dt, t = 0 at
    predicted P): largest absolute amplitude in [P-5, P+35] divided by the
    largest in [P-50, P-10] (EarthScope windows).
    """
    s1 = int(round((bp_params.SNR_SIGNAL_WIN[0] - t0) / dt))
    s2 = int(round((bp_params.SNR_SIGNAL_WIN[1] - t0) / dt))
    q1 = int(round((bp_params.SNR_NOISE_WIN[0] - t0) / dt))
    q2 = int(round((bp_params.SNR_NOISE_WIN[1] - t0) / dt))
    noise = np.abs(x[q1:q2]).max()
    if noise <= 0.0:
        return 0.0
    return float(np.abs(x[s1:s2]).max() / noise)


def preprocess(
    sta,
    idx,
    ev,
    cache_dir,
    t_end,
    fmin,
    fmax,
    snr_min,
    first_band=None,
    *,
    correct_response=True,
    sample_rate=None,
):
    """
    Read the cached waveforms of the stations idx and turn them into
    filtered traces on a common time axis.

    Inputs:  sta, idx   station table and the rows of this array
             ev         event dictionary
             cache_dir  data_cache/<id>
             t_end      end of the BP time span (s after origin)
             fmin, fmax BP band of this array (Hz)
             snr_min    signal-to-noise threshold
             correct_response  convert counts to ground velocity using StationXML.
                        False keeps counts for the instrument-response comparison.
    Outputs: tr_lo, tr_bp, tr_bb  arrays [len(idx), n_samp] (float32): the
                        low band (0.05-0.25 Hz), the BP band, and a broad
                        band (0.02-2 Hz) for display.  Rows of rejected
                        stations are zero.
             t0, dt     time axis: t = t0 + j*dt, t = 0 at predicted P
             keep[len(idx)], reason[len(idx)], snr[len(idx)]
             n_no_response  number of traces carried to resampling in counts

    Steps per station:
      1. Reject if there is no file, or a gap, NaN or Inf, or a flat trace
         between P - 60 s and P + t_end + 30 s.
      2. Remove mean and trend, taper the ends (5%, at most 10 s), remove
         the instrument response to ground velocity (pre-filter 0.018/0.02
         Hz to 0.4/0.45 of the sampling rate).
      3. Apply an antialias filter before downsampling, then interpolate on
         the common time axis.
      4. Band-pass into the three bands (zero phase).
      5. Signal-to-noise ratio in the BP band: largest amplitude in
         [P-5, P+35] over largest amplitude in [P-50, P-10].  Reject below snr_min.
    """
    import obspy

    first_band = first_band or bp_params.BAND_LOW
    sample_rate = bp_params.SAMPLE_RATE if sample_rate is None else sample_rate
    dt = 1.0 / sample_rate
    t0 = T_AXIS_START
    n_samp = int(round((t_end + T_AXIS_AFTER_END - t0) / dt)) + 1
    n = len(idx)
    tr_lo = np.zeros((n, n_samp), dtype=np.float32)
    tr_bp = np.zeros((n, n_samp), dtype=np.float32)
    tr_bb = np.zeros((n, n_samp), dtype=np.float32)
    keep = np.zeros(n, dtype=bool)
    reason = np.array([""] * n, dtype=object)
    snr = np.zeros(n)
    n_no_response = 0

    for k in range(n):
        i = idx[k]
        sid = station_id(sta, i)
        sub = "local" if sta["client"][i] == "LOCAL" else "waveforms"
        wfile = os.path.join(cache_dir, sub, sid + ".mseed")
        if not os.path.exists(wfile):
            reason[k] = "no data"
            continue
        t_p = ev["time"] + float(sta["tt_p"][i])
        need1 = t_p - T_GAP_BEFORE
        need2 = t_p + t_end + T_GAP_AFTER_END
        try:
            st = read_mseed(wfile)
            # Join segments; a gap leaves a masked stretch, which split()
            # turns back into separate gap-free pieces.
            st.merge(method=0)
            pieces = st.split()
        except Exception:
            reason[k] = "unreadable file"
            continue
        trace = None
        for piece in pieces:
            if piece.stats.starttime <= need1 and piece.stats.endtime >= need2:
                trace = piece
        if trace is None:
            covered = (
                min([p.stats.starttime for p in pieces]) <= need1
                and max([p.stats.endtime for p in pieces]) >= need2
            )
            reason[k] = "gap" if covered else "no P coverage"
            continue
        data = np.asarray(trace.data, dtype=np.float64)
        if not np.all(np.isfinite(data)):
            reason[k] = "bad values"
            continue
        if data.std() == 0.0:
            reason[k] = "flat trace"
            continue
        trace.data = data

        # --- 2. instrument response
        fs = trace.stats.sampling_rate
        trace.detrend("demean")
        trace.detrend("linear")
        trace.taper(0.05, max_length=10.0)
        if correct_response:
            xfile = os.path.join(
                cache_dir, "local" if sub == "local" else "stations", sid + ".xml"
            )
            try:
                inv = obspy.read_inventory(xfile)
                trace.remove_response(
                    inventory=inv,
                    output="VEL",
                    water_level=None,
                    taper=False,
                    pre_filt=(0.018, 0.02, 0.4 * fs, 0.45 * fs),
                )
            except Exception:
                reason[k] = "response removal failed"
                continue
        else:
            n_no_response += 1

        # --- 3. common time axis in seconds relative to predicted P
        try:
            if fs > sample_rate * 1.01:
                trace.filter(
                    "lowpass",
                    freq=0.4 * sample_rate,
                    corners=4,
                    zerophase=True,
                )
            axis_start = t_p + t0
            j1 = max(0, int(np.ceil((trace.stats.starttime - axis_start) / dt)))
            j2 = min(n_samp - 1, int(np.floor((trace.stats.endtime - axis_start) / dt)))
            trace.interpolate(
                sample_rate,
                starttime=axis_start + j1 * dt,
                npts=j2 - j1 + 1,
                method="lanczos",
                a=12,
            )
        except Exception:
            reason[k] = "resampling failed"
            continue
        x = np.zeros(n_samp)
        x[j1 : j2 + 1] = trace.data
        if not np.all(np.isfinite(x)):
            reason[k] = "bad values"
            continue

        # --- 4. the three bands
        x_bp = bp_stack.bandpass(x, dt, fmin, fmax)
        tr_bp[k] = x_bp
        tr_lo[k] = bp_stack.bandpass(x, dt, first_band[0], first_band[1])
        tr_bb[k] = bp_stack.bandpass(
            x, dt, bp_params.BAND_BROAD[0], bp_params.BAND_BROAD[1]
        )

        # --- 5. signal-to-noise ratio in the BP band
        snr[k] = snr_ratio(x_bp, t0, dt)
        if snr[k] < snr_min:
            reason[k] = "SNR below %.1f" % snr_min
            continue
        keep[k] = True
    return tr_lo, tr_bp, tr_bb, t0, dt, keep, reason, snr, n_no_response


def spaced_stations(lat, lon, station, keep, stack_cc, snr, spacing_km):
    """Keep the best-correlated P record within the chosen station spacing.

    Visit the quality-passed stations in order of decreasing correlation with
    the aligned P stack. Break ties by signal-to-noise ratio, then station ID.
    Retain a station if no previously retained station is within spacing_km.
    Every discarded station therefore has a retained neighbor within that
    distance. A spacing of zero preserves the complete quality-passed array.
    """
    from scipy.spatial import cKDTree

    if not np.isfinite(spacing_km) or not 0 <= spacing_km <= np.pi * 6371.0:
        raise ValueError("Station spacing must be a finite great-circle distance in km")
    accepted = np.flatnonzero(keep)
    if spacing_km == 0 or len(accepted) < 2:
        return keep.copy()
    phi = np.radians(bp_stack.geocentric_lat(lat[accepted]))
    lam = np.radians(lon[accepted])
    xyz = np.column_stack(
        (np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi))
    )
    tree = cKDTree(xyz)
    chord = 2 * np.sin(spacing_km / (2 * 6371.0))
    order = np.lexsort((station[accepted], -snr[accepted], -stack_cc[accepted]))
    retained = np.zeros_like(keep)
    covered = np.zeros(len(accepted), dtype=bool)
    for j in order:
        if not covered[j]:
            retained[accepted[j]] = True
            covered[tree.query_ball_point(xyz[j], chord)] = True
    return retained
