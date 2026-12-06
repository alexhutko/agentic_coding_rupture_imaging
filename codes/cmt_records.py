"""Download three-component long-period records and remove the instrument response.

Use one location code per station and read the recorded channel orientations.
Keep absolute displacement in metres. The inversion uses these amplitudes to
estimate seismic moment and relative amplitudes between stations.
"""

import argparse
import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO, StringIO
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, Inventory, read_inventory
from obspy.geodetics import locations2degrees, gps2dist_azimuth
from obspy.signal.rotate import rotate2zne
from scipy.signal import resample_poly
import requests

from federated import Cache, Federation, atomic, read_mseed
from download_queue import PROJECT
from run_rupture_imaging import catalog_event

EARTH = "https://service.earthscope.org"
CHANNELS = "LHZ,LHN,LHE,LH1,LH2"


def station_order(sites, count, distance_targets=(45, 72, 95)):
    """Fill azimuth sectors in turn. Within each, sample three distance ranges."""
    sectors = [[] for _ in range(24)]
    for site in sites:
        sectors[int(site["az"] % 360 / 15)].append(site)
    for sector in sectors:
        sector.sort(key=lambda s: (s["net"], s["sta"]))
        available = sector.copy()
        sector.clear()
        for k in range(len(available)):
            target = distance_targets[k % len(distance_targets)]
            choice = min(available, key=lambda s: abs(s["delta"] - target))
            available.remove(choice)
            sector.append(choice)
    out = []
    while any(sectors) and len(out) < count:
        for sector in sectors:
            if sector and len(out) < count:
                out.append(sector.pop(0))
    return out


def discover(fed, event, count, wphase=False):
    origin = UTCDateTime(event["utc"])
    lat, lon = float(event["lat"]), float(event["lon"])
    raw = fed.catalog(origin, origin + 60, lat, lon, 20, 90 if wphase else 110, channels=CHANNELS)
    by_location = {}
    provider = ""
    for line in raw.splitlines():
        if line.startswith("#DATACENTER="):
            provider = line.split("=", 1)[1].split(",")[0]
        elif "|" in line and not line.startswith("#"):
            net, sta, loc, cha, y, x = line.split("|")[:6]
            if cha not in CHANNELS.split(","):
                continue
            host = fed.service(None, None, net, sta, loc, cha, provider)
            key = net, sta, loc or "--"
            row = by_location.setdefault(
                key,
                dict(
                    net=net,
                    sta=sta,
                    loc=key[2],
                    lat=float(y),
                    lon=float(x),
                    channels=set(),
                    hosts=set(),
                ),
            )
            row["channels"].add(cha)
            if host:
                row["hosts"].add(host.split("/fdsnws/")[0])
    sites = {}
    for (net, sta, loc), row in sorted(
        by_location.items(),
        key=lambda item: (item[0][2] != "00", item[0][2] != "--", item[0]),
    ):
        if (net, sta) in sites or "LHZ" not in row["channels"]:
            continue
        pair = next(
            (p for p in (("LHN", "LHE"), ("LH1", "LH2")) if set(p) <= row["channels"]),
            None,
        )
        if not pair:
            continue
        row["channels"] = ("LHZ", *pair)
        row["az"] = gps2dist_azimuth(lat, lon, row["lat"], row["lon"])[1]
        row["delta"] = locations2degrees(lat, lon, row["lat"], row["lon"])
        sites[net, sta] = row
    return station_order(sites.values(), count, (30, 52, 78) if wphase else (45, 72, 95))


def download(event, dest, long_orbit=False, count=84, skip_first=0, record_end_s=None, available_through=None):
    """Try EarthScope first, then the other providers advertised for missing stations."""
    import hashlib

    dest.mkdir(parents=True, exist_ok=True)
    cache = Cache(PROJECT / "data/restart/fdsn", event="long-period " + event["id"])
    cache.verify_earthscope()
    try:
        sites = discover(Federation(cache), event, count + skip_first, wphase=record_end_s is not None and record_end_s <= 2700)[skip_first:]
        if not sites:
            raise ValueError(
                "No three-component LH stations returned by the federation"
            )
        origin = UTCDateTime(event["utc"])
        end_s = record_end_s or (34000 if long_orbit else 5100)
        end = str(origin + end_s)
        cached = available_through or {}
        def channel_id(site, channel):
            return ".".join((site["net"], site["sta"], site["loc"].replace("--", ""), channel))

        missing = {k: {ch for ch in site["channels"]
                       if cached.get(channel_id(site, ch), -1200) < end_s - 2}
                   for k, site in enumerate(sites)}

        def query(job):
            host, group, attempt = job
            lines = []
            for k in group:
                site = sites[k]
                for ch in sorted(missing[k]):
                    # Request only the missing tail when a rapid estimate is updated.
                    # The overlap also joins records whose one-second clocks differ slightly.
                    begin = max(-1200, cached.get(channel_id(site, ch), -1200) - 2)
                    lines.append((k, ch, " ".join((site["net"], site["sta"], site["loc"],
                                                   ch, str(origin + begin), end))))
            if not lines:
                return {}
            body = "".join(row + "\n" for _, _, row in lines)
            ids = {
                ".".join(
                    (
                        sites[k]["net"],
                        sites[k]["sta"],
                        sites[k]["loc"].replace("--", ""),
                        ch,
                    )
                ): (k, ch)
                for k, ch, _ in lines
            }
            tag = hashlib.sha256((host + body).encode()).hexdigest()[:20]
            try:
                xml = cache.fetch(
                    host + "/fdsnws/station/1/query",
                    body="level=response\n" + body,
                    kind="station",
                )
                if not xml:
                    return {}
                inv = read_inventory(BytesIO(xml))
                atomic(dest / (tag + ".xml"), xml)
                raw = cache.fetch(
                    host + "/fdsnws/dataselect/1/query", body=body, kind="waveform"
                )
                if not raw:
                    return {}
                trids = {tr.id for tr in read_mseed(BytesIO(raw), headonly=True)}
                atomic(dest / (tag + ".mseed"), raw)
                confirmed = defaultdict(set)
                for sid in sorted(trids & ids.keys()):
                    try:
                        inv.get_response(sid, origin)
                    except Exception:
                        continue
                    k, ch = ids[sid]
                    confirmed[k].add(ch)
                return confirmed
            except (requests.RequestException, ValueError, OSError) as exc:
                print(host, attempt, str(exc), flush=True)
                return {}

        hosts = [EARTH, *sorted({h for s in sites for h in s["hosts"] if h != EARTH})]
        for host in hosts:
            for attempt, size in enumerate((5 if long_orbit else 10, 2), 1):
                remaining = [
                    k
                    for k, s in enumerate(sites)
                    if missing[k] and (host == EARTH or host in s["hosts"])
                ]
                jobs = [
                    (host, remaining[i : i + size], attempt)
                    for i in range(0, len(remaining), size)
                ]
                with ThreadPoolExecutor(max_workers=3) as pool:
                    for receipt in pool.map(query, jobs):
                        for k, got in receipt.items():
                            missing[k] -= got
        buf = StringIO()
        writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "network",
                "station",
                "location",
                "latitude",
                "longitude",
                "channels",
                "missing",
            )
        )
        for k, s in enumerate(sites):
            writer.writerow(
                (
                    s["net"],
                    s["sta"],
                    s["loc"],
                    s["lat"],
                    s["lon"],
                    ",".join(s["channels"]),
                    ",".join(sorted(missing[k])),
                )
            )
        atomic(dest / "request_stations.tsv", buf.getvalue().encode())
    finally:
        cache.write_receipts(dest)


def response_differences(channels, frequencies):
    """Compare overlapping StationXML epochs in the inversion band and in orientation."""
    if any(ch.azimuth is None or ch.dip is None for ch in channels):
        raise ValueError("Missing sensor azimuth or dip in StationXML")
    if len(channels) == 1:
        return 0.0, 0.0
    response = [
        ch.response.get_evalresp_response_for_frequencies(frequencies, output="DISP")
        for ch in channels
    ]
    first = response[0]
    gain = max(np.max(abs(a - first) / np.maximum(abs(first), 1e-30)) for a in response)
    reference = channels[0]
    direction = max(
        max(
            abs((ch.azimuth - reference.azimuth + 180) % 360 - 180),
            abs(ch.dip - reference.dip),
        )
        for ch in channels
    )
    return gain, direction


def prepare(event, folders, filename, long_orbit=False, record_end_s=None, response_periods=None, minimum_stations=8):
    """Merge only contiguous samples. Rotate to geographic ZNE using the reported dips and azimuths."""
    from obspy import Stream
    from obspy.taup import TauPyModel

    origin = UTCDateTime(event["utc"])
    inv = Inventory()
    stations = defaultdict(Stream)
    files = {p.resolve() for folder in folders for p in Path(folder).glob("*.mseed")}
    xml = {p.resolve() for folder in folders for p in Path(folder).glob("*.xml")}
    # Several centers can return the same channel. Displacement amplitudes
    # require an unambiguous gain throughout the band used in the inversion.
    from run_multi_cmt import settings

    periods = response_periods if response_periods is not None else settings(event)[1]
    frequencies = 1 / np.array([periods[0], np.sqrt(np.prod(periods)), periods[1]])
    epochs = defaultdict(list)
    for p in sorted(xml):
        metadata = read_inventory(str(p))
        inv += metadata
        for network in metadata:
            for station in network:
                for ch in station:
                    if ch.is_active(time=origin) and ch.response is not None:
                        epochs[
                            (network.code, station.code, ch.location_code, ch.code)
                        ].append(ch)
    for p in sorted(files):
        for tr in read_mseed(str(p)):
            stations[(tr.stats.network, tr.stats.station, tr.stats.location)] += tr
    ids, coords, ptravel, observed = [], [], [], []
    dt = 4.0
    times = np.arange(-1000, record_end_s or (33301 if long_orbit else 4850), dt)
    early, late = (-800, 32900) if long_orbit else (-180, 3100)
    if record_end_s is not None:
        late = min(late, record_end_s - dt)
    taup = TauPyModel("prem")
    used = set()
    excluded = []
    channels = []
    for (net, sta, loc), st in sorted(
        stations.items(), key=lambda s: (s[0][2] != "00", s[0][2] != "", s[0])
    ):
        if (net, sta) in used:
            continue
        sid = ".".join((net, sta, loc))
        try:
            st.merge(method=-1)
            parts = []
            for possible in (("LHZ",), ("LHN", "LH1"), ("LHE", "LH2")):
                part = next(
                    (
                        tr.copy()
                        for ch in possible
                        for tr in st.select(channel=ch)
                        if tr.stats.starttime <= origin + early
                        and tr.stats.endtime >= origin + late
                    ),
                    None,
                )
                if part is None or part.stats.sampling_rate != 1:
                    raise ValueError("gap or incomplete three-component 1 Hz record")
                parts.append(part)
            # The same samples must enter all three orientation combinations.
            start = max(
                max(tr.stats.starttime for tr in parts), origin + times[0] - 180
            )
            end = min(min(tr.stats.endtime for tr in parts), origin + times[-1] + 180)
            # Cut the raw counts before response removal. Zero-phase filtering must never
            # import later surface waves into a real-time W-phase estimate.
            if record_end_s is not None:
                end = min(end, origin + record_end_s)
            fixed = []
            orientations = []
            for tr in parts:
                matches = epochs[tuple(tr.id.split("."))]
                if not matches:
                    raise ValueError(f"No instrument response for {tr.id} at origin")
                gain_difference, direction_difference = response_differences(
                    matches, frequencies
                )
                if gain_difference > 0.05 or direction_difference > 0.1:
                    raise ValueError(
                        f"Conflicting StationXML for {tr.id}, relative response difference {gain_difference:.3g}, orientation difference {direction_difference:.3g} degrees"
                    )
                response = inv.get_response(tr.id, origin)
                orientation = inv.get_orientation(tr.id, origin)
                if any(orientation[k] is None for k in ("azimuth", "dip")):
                    raise ValueError(f"Missing sensor azimuth or dip for {tr.id}")
                tr.trim(start, end)
                tr.stats.response = response
                tr.remove_response(
                    output="DISP",
                    pre_filt=(1 / 4000, 1 / 2200, 0.042, 0.09),
                    water_level=None,
                    taper_fraction=0.04,
                )
                small = resample_poly(tr.data, 1, 4)
                t = np.arange(len(small)) * dt + (tr.stats.starttime - origin)
                fixed.append(np.interp(times, t, small, left=np.nan, right=np.nan))
                orientations.extend([orientation["azimuth"], orientation["dip"]])
            args = [
                v
                for i, d in enumerate(fixed)
                for v in (d, *orientations[2 * i : 2 * i + 2])
            ]
            zne = np.array(rotate2zne(*args))
            if (
                not np.isfinite(zne[:, (times >= 0) & (times < min(3000, late))]).all()
                or not np.nanmax(abs(zne)) > 0
            ):
                raise ValueError("nonfinite or constant seismogram")
            pos = inv.get_coordinates(parts[0].id, origin)
            delta = locations2degrees(
                float(event["lat"]),
                float(event["lon"]),
                pos["latitude"],
                pos["longitude"],
            )
            arrivals = taup.get_travel_times(
                float(event["depth_km"]), delta, phase_list=["P", "Pdiff"]
            )
            if not arrivals:
                raise ValueError("no PREM P arrival")
            ids.append(sid)
            coords.append((pos["latitude"], pos["longitude"]))
            ptravel.append(arrivals[0].time)
            observed.append(zne.astype("float32"))
            used.add((net, sta))
            for k, tr in enumerate(parts):
                channels.append(
                    (
                        tr.id,
                        str(tr.stats.starttime),
                        str(tr.stats.endtime),
                        pos["latitude"],
                        pos["longitude"],
                        orientations[2 * k],
                        orientations[2 * k + 1],
                    )
                )
        except Exception as exc:
            excluded.append((sid, str(exc).splitlines()[0]))
    filename = Path(filename)
    filename.parent.mkdir(parents=True, exist_ok=True)
    if len(ids) < minimum_stations:
        raise ValueError(
            f"Only {len(ids)} usable three-component records: {excluded[:5]}"
        )
    buf = BytesIO()
    np.savez_compressed(
        buf,
        station=ids,
        coordinates=coords,
        p_time=ptravel,
        time=times,
        displacement=observed,
        raw_record_end_s=record_end_s or (34000 if long_orbit else 5100),
    )
    with filename.with_suffix(".channels.tsv").open("w") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "FDSN_channel",
                "start_UTC",
                "end_UTC",
                "latitude",
                "longitude",
                "azimuth_deg",
                "dip_deg",
            )
        )
        w.writerows(channels)
    with filename.with_suffix(".excluded.tsv").open("w") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        w.writerow(("station", "reason"))
        w.writerows(excluded)
    atomic(filename, buf.getvalue())
    print(event["id"], len(ids), "three-component stations", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event")
    parser.add_argument("root", type=Path)
    parser.add_argument("--long-orbit", action="store_true")
    parser.add_argument("--count", type=int, default=84)
    parser.add_argument(
        "--skip-first",
        type=int,
        default=0,
        help="skip the first part of the station list for an independent replication",
    )
    parser.add_argument("--old", type=Path)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    e = catalog_event(args.event)
    root = args.root / e["event_name"]
    if not args.offline:
        download(e, root / "FDSN", args.long_orbit, args.count, args.skip_first)
    folders = [root / "FDSN"]
    if args.old and not args.long_orbit:
        folders.append(args.old / e["event_name"])
    prepare(e, folders, root / "observed.npz", args.long_orbit)
