"""Read vertical broadband seismograms for teleseismic P-wave backprojection.

Search the federation at the origin time, select active BHZ and HHZ epochs
in the direct-P annulus, and group stations by source-to-station azimuth.
Remove the instrument response and filter each gap-free P record. Thin dense
patches only after the SNR and first-arrival correlation checks.
"""

from pathlib import Path
import csv
from operations.federated import Cache, Federation, atomic, exclusive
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
CHUNK = 80  # stations per bulk request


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


def archive_cache():
    """All workers share pacing, known-data probes and successful HTTP replies."""
    return Cache(Path(__file__).resolve().parent.parent / "data/restart/fdsn")


def find_stations(ev, dmin, dmax, clients, chans, cache_dir, available_only=False):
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
        federation = Federation(archive_cache())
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
        received = read_index(cache_dir)
        with table.open() as src:
            for row in csv.DictReader(src, delimiter="\t"):
                row["loc"] = "" if row["loc"] == "--" else row["loc"]
                key = row["net"], row["sta"]
                sid = ".".join((*key, row["loc"], row["cha"]))
                if (
                    available_only
                    and not (directory / "waveforms" / (sid + ".mseed")).exists()
                ):
                    continue
                if (
                    row["cha"] not in chans
                    or received.get(sid, ("", "", ""))[2] == "nodata"
                ):
                    continue
                rank = (
                    ("HHZ", "BHZ").index(row["cha"]),
                    location_rank(row["loc"]),
                    row["loc"],
                    row["provider"],
                )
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


def read_index(cache_dir):
    """
    Read waveforms/index.txt: what has been requested before.
    Returns {NET.STA.LOC.CHA: (start, end, status)} with times as text and
    status 'ok' (file present) or 'nodata' (the data center had nothing).
    """
    index = {}
    fname = os.path.join(cache_dir, "waveforms", "index.txt")
    if os.path.exists(fname):
        for line in open(fname):
            c = line.split()
            if len(c) >= 4:
                index[c[0]] = (c[1], c[2], c[3])
    return index


def fetch_chunk(client_name, bulk, cache_dir):
    """
    One bulk request for up to CHUNK stations: waveforms, then responses.
    bulk is a list of (net, sta, loc, cha, start, end).
    Returns (index_lines, log_lines).  Runs in a worker thread.
    """
    from obspy import read, read_inventory, Stream
    from io import BytesIO

    cache = archive_cache()
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    index_lines, log_lines, status = [], [], {}
    try:
        if len(bulk) > 200:
            raise ValueError("At most 200 channel windows per request")
        body = "".join(
            " ".join((net, code, loc or "--", cha, str(t1), str(t2))) + "\n"
            for net, code, loc, cha, t1, t2 in bulk
        )
        data = cache.fetch(
            client_name + "/fdsnws/dataselect/1/query", body=body, kind="waveform"
        )
        xml = (
            cache.fetch(
                client_name + "/fdsnws/station/1/query",
                body="level=response\n" + body,
                kind="station",
            )
            if data
            else b""
        )
        inventory = read_inventory(BytesIO(xml)) if xml else None
        import re

        damaged = set()
        with warnings.catch_warnings(record=True) as messages:
            warnings.simplefilter("always")
            stream = read(BytesIO(data), format="MSEED") if data else Stream()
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
            if len(part) == 0 or inventory is None:
                status[sid] = ("nodata", "no data")
                continue
            wfile = os.path.join(cache_dir, "waveforms", sid + ".mseed")
            with warnings.catch_warnings():
                # ObsPy warns about mixed encodings and empty segments
                # when it writes miniSEED; the file is still complete.
                warnings.simplefilter("ignore")
                part.write(wfile, format="MSEED")
            if inventory is not None:
                inv = inventory.select(
                    network=net, station=code, location=loc, channel=cha
                )
                if len(inv) > 0:
                    inv.write(
                        os.path.join(cache_dir, "stations", sid + ".xml"),
                        format="STATIONXML",
                    )
            status[sid] = ("ok", "%d bytes" % os.path.getsize(wfile))
    except Exception as err:
        # Timeout, refused connection, server error: nothing is recorded in
        # the index, so these stations are asked for again in the next run.
        text = "ERROR " + str(err).strip().split("\n")[0]
        for net, code, loc, cha, t1, t2 in bulk:
            sid = "%s.%s.%s.%s" % (net, code, loc, cha)
            if sid not in status:
                status[sid] = ("error", text)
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
        if status[sid][0] != "error":
            index_lines.append(
                "%s %s %s %s %s\n" % (sid, t1, t2, status[sid][0], client_name)
            )
    return index_lines, log_lines


def get_waveforms(ev, sta, idx, t_end, cache_dir):
    """
    Make sure the cache holds a waveform file for every station in idx,
    covering predicted P - 150 s to P + t_end + 60 s.

    Inputs:  ev, sta   event and station table (needs tt_p, client)
             idx       rows wanted (union of all arrays)
             t_end     end of the BP time span (s after origin)
             cache_dir data_cache/<id>
    Output:  dictionary with counts: wanted, in_cache, requested, received,
             nodata, errors

    A station whose earlier request covered the window (file present, or
    the data center had no data) is never requested again.  Every request
    is written to request_log.txt so that it can be repeated exactly.
    Stations with client 'LOCAL' come from the local directory and are skipped.
    """
    from obspy import UTCDateTime

    for sub in ["waveforms", "stations"]:
        os.makedirs(os.path.join(cache_dir, sub), exist_ok=True)
    index = read_index(cache_dir)
    counts = {
        "wanted": 0,
        "in_cache": 0,
        "requested": 0,
        "received": 0,
        "nodata": 0,
        "errors": 0,
    }

    todo = {}  # client name -> list of bulk lines
    for i in idx:
        if sta["client"][i] == "LOCAL":
            continue
        counts["wanted"] += 1
        t1 = ev["time"] + float(sta["tt_p"][i]) - T_BEFORE_P
        t2 = ev["time"] + float(sta["tt_p"][i]) + t_end + T_AFTER_END
        sid = station_id(sta, i)
        if sid in index:
            old1, old2, status = index[sid]
            # 1 s tolerance so that tiny changes of the predicted P time do not force a new request
            if (
                UTCDateTime(old1) <= t1 + T_BEFORE_P - 75
                and UTCDateTime(old2) >= t2 - T_AFTER_END + 45
            ):
                counts["in_cache"] += 1
                continue
        todo.setdefault(sta["client"][i], []).append(
            (sta["net"][i], sta["sta"][i], sta["loc"][i], sta["cha"][i], t1, t2)
        )

    jobs = []
    for client_name in todo:
        bulk = todo[client_name]
        for k in range(0, len(bulk), CHUNK):
            jobs.append((client_name, bulk[k : k + CHUNK]))
            counts["requested"] += len(bulk[k : k + CHUNK])
    if len(jobs) == 0:
        return counts

    results = (fetch_chunk(host, rows, cache_dir) for host, rows in jobs)
    with (
        open(os.path.join(cache_dir, "waveforms", "index.txt"), "a") as f_index,
        open(os.path.join(cache_dir, "request_log.txt"), "a") as f_log,
    ):
        for index_lines, log_lines in results:
            with exclusive(Path(cache_dir) / "index.lock"):
                f_index.writelines(index_lines)
                f_index.flush()
            f_log.writelines(log_lines)
            for line in index_lines:
                if line.split()[3] == "ok":
                    counts["received"] += 1
                else:
                    counts["nodata"] += 1
            counts["errors"] += len(log_lines) - len(index_lines)
            f_index.flush()
            f_log.flush()
    return counts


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
            st = obspy.read(fname)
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
        st.write(os.path.join(out_dir, sid + ".mseed"), format="MSEED")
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
    """Join two station tables; a local station replaces an FDSN station of the same NET.STA."""
    local_keys = set(
        [
            sta_local["net"][i] + "." + sta_local["sta"][i]
            for i in range(len(sta_local["net"]))
        ]
    )
    keep = np.array(
        [
            (sta_fdsn["net"][i] + "." + sta_fdsn["sta"][i]) not in local_keys
            for i in range(len(sta_fdsn["net"]))
        ],
        dtype=bool,
    )
    return {
        key: np.concatenate([sta_local[key], sta_fdsn[key][keep]]) for key in sta_local
    }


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


def preprocess(sta, idx, ev, cache_dir, t_end, fmin, fmax, snr_min, first_band=None):
    """
    Read the cached waveforms of the stations idx and turn them into
    filtered traces on a common time axis.

    Inputs:  sta, idx   station table and the rows of this array
             ev         event dictionary
             cache_dir  data_cache/<id>
             t_end      end of the BP time span (s after origin)
             fmin, fmax BP band of this array (Hz)
             snr_min    signal-to-noise threshold
    Outputs: tr_lo, tr_bp, tr_bb  arrays [len(idx), n_samp] (float32): the
                        low band (0.05-0.25 Hz), the BP band, and a broad
                        band (0.02-2 Hz) for display.  Rows of rejected
                        stations are zero.
             t0, dt     time axis: t = t0 + j*dt, t = 0 at predicted P
             keep[len(idx)], reason[len(idx)], snr[len(idx)]
             n_no_response  number of local traces used without response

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
    dt = 1.0 / bp_params.SAMPLE_RATE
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
            st = obspy.read(wfile)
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
        xfile = os.path.join(
            cache_dir, "local" if sub == "local" else "stations", sid + ".xml"
        )
        if os.path.exists(xfile):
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
            reason[k] = "response removal failed"
            continue

        # --- 3. common time axis in seconds relative to predicted P
        try:
            if fs > bp_params.SAMPLE_RATE * 1.01:
                trace.filter(
                    "lowpass",
                    freq=0.4 * bp_params.SAMPLE_RATE,
                    corners=4,
                    zerophase=True,
                )
            axis_start = t_p + t0
            j1 = max(0, int(np.ceil((trace.stats.starttime - axis_start) / dt)))
            j2 = min(n_samp - 1, int(np.floor((trace.stats.endtime - axis_start) / dt)))
            trace.interpolate(
                bp_params.SAMPLE_RATE,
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


def thin_dense_patches(sta, keep, cc, snr):
    """Thin only clusters of coherent, high-SNR stations with close neighbors.

    The fourth-nearest-station distance sets the scale for this array.
    Within a patch containing at least five stations, prefer the largest
    onset correlation and then the largest SNR. Isolated stations survive.
    """
    from scipy.spatial import cKDTree

    ids = np.flatnonzero(keep)
    if len(ids) < 12:
        return keep.copy(), 0.0
    lat = np.radians(sta["lat"][ids])
    lon = np.radians(sta["lon"][ids])
    xyz = 6371.0 * np.column_stack(
        (np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat))
    )
    tree = cKDTree(xyz)
    radius = float(np.clip(0.65 * np.median(tree.query(xyz, k=5)[0][:, -1]), 8, 65))
    neighbors = tree.query_ball_point(xyz, radius)
    order = np.lexsort((ids, -snr[ids], -np.nan_to_num(cc[ids], nan=-1.0)))
    retained = keep.copy()
    for k in order:
        if retained[ids[k]] and len(neighbors[k]) >= 5:
            for j in neighbors[k]:
                if j != k and len(neighbors[j]) >= 5:
                    retained[ids[j]] = False
    return retained, radius
