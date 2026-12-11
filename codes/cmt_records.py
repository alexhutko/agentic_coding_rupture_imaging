"""Turn three-component long-period records into displacement in metres.

Use one location code per station and read the recorded channel orientations.
Keep absolute displacement in metres. The inversion uses these amplitudes to
estimate seismic moment and relative amplitudes between stations.
"""

import csv
from collections import defaultdict
from io import BytesIO
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, Inventory, read_inventory
from obspy.geodetics import locations2degrees
from obspy.signal.rotate import rotate2zne
from scipy.signal import resample_poly

from federated import atomic, read_mseed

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


def prepare(event, folders, filename, record_end_s, response_periods=None, minimum_stations=8):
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
    periods = response_periods or (100, 500)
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
    times = np.arange(-1000, record_end_s, dt)
    early, late = -180, min(3100, record_end_s - dt)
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
        raw_record_end_s=record_end_s,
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
