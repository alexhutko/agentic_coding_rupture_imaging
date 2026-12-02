"""Prepare vertical-component P waveforms for a delay-and-sum source scan.

Every output trace uses seconds relative to the predicted hypocentral P,
corrected for the empirical onset shift. Times in the scan can therefore be
read directly as earthquake source times. Input traces have already been
normalized and weighted by the time they enter the beamformer.
"""

import csv
from pathlib import Path

import numpy as np
from pyproj import Geod

GEOD = Geod(ellps="WGS84")
STATION_FIELDS = (
    "nslc",
    "latitude_deg",
    "longitude_deg",
    "distance_deg",
    "azimuth_deg",
    "predicted_p_s",
    "alignment_shift_s",
    "weight",
    "polarity",
    "provider",
)


def save_records(output, rows, times, aligned, before, event, array, band, provenance):
    """Store continuous aligned records and a human-readable station and origin ledger."""
    with (output / "stations.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(STATION_FIELDS)
        writer.writerows(rows)
    np.savez_compressed(
        output / "aligned.npz",
        time=times,
        traces=np.asarray(aligned, np.float32),
        before=np.asarray(before, np.float32),
        stations=[r[0] for r in rows],
        latitude=[r[1] for r in rows],
        longitude=[r[2] for r in rows],
        weight=[r[7] for r in rows],
        event_lat=float(event["Latitude"]),
        event_lon=float(event["Longitude"]),
        depth=float(event["Depth"]),
        utc=event["Time"],
        name=event["Region"],
        array=array,
        band=band,
    )
    (output / "input.txt").write_text(
        f"Earthquake\t{event['Region']}\nOrigin UTC\t{event['Time']}\n"
        f"Latitude (deg)\t{event['Latitude']}\nLongitude (deg)\t{event['Longitude']}\n"
        f"Depth (km)\t{event['Depth']}\nArray\t{array}\nPassband (Hz)\t{band[0]}–{band[1]}\n"
        f"Stations\t{len(rows)}\nSample interval (s)\t{times[1] - times[0]:.4f}\n{provenance}\n"
    )


def export_earthscope_records(output, traces, originals, origin, event, network):
    """Read the EarthScope input to its stacker while its UTC and weights are still available.

    Each filtered trace has already been response corrected, normalized,
    shifted and multiplied by the native density weight. Its clock was reset
    by EarthScope when the hypocentral P was aligned. Keep only the shared
    measured interval. The second set of traces is for the onset figure.
    """
    from obspy.geodetics import locations2degrees

    rows, aligned, before = [], [], []
    records = sorted(traces.values(), key=lambda r: r["tr_filter"].id)
    begin = max(float(r["tr_filter"].stats.starttime - origin) for r in records)
    end = min(float(r["tr_filter"].stats.endtime - origin) for r in records)
    times = np.arange(np.ceil(begin * 20), np.floor(end * 20) + 1) / 20
    for record in records:
        trace = record["tr_filter"]
        raw = originals[id(trace)]
        aligned.append(np.interp(times, trace.times(reftime=origin), trace.data))
        before.append(
            np.interp(
                times,
                raw.times(reftime=origin + record["phase_delay"]),
                raw.data,
                left=np.nan,
                right=np.nan,
            )
        )
        lat, lon = float(record["lat"]), float(record["lon"])
        evlat, evlon = float(event["Latitude"]), float(event["Longitude"])
        az, _, _ = GEOD.inv(evlon, evlat, lon, lat)
        rows.append(
            (
                trace.id,
                lat,
                lon,
                locations2degrees(evlat, evlon, lat, lon),
                az % 360,
                record["phase_delay"],
                record["mccc_delay"],
                record["weight"],
                1,
                record["dc"],
            )
        )
    save_records(
        output,
        rows,
        times,
        aligned,
        before,
        event,
        network,
        (0.05, 0.25) if network == "GSN" else (0.25, 1.0),
        "Prepared by pinned EarthScope code. Weights are already applied to the samples.",
    )
    return len(rows)


def read_public_waveforms(manifest, cache):
    """Yield MiniSEED streams with their epoch-matched response inventories.

    Accept both the staged regional bulk batches and the audited HTTP
    receipts from the EarthScope program. Verify waveform hashes before use.
    """
    import hashlib
    import json

    from obspy import read, read_inventory

    data = json.loads(manifest.read_text())
    if "files" in data:
        pairs = [
            (manifest.parent / f["wave"], manifest.parent / f["xml"], f["provider"], f["sha256"])
            for f in data["files"]
        ]
    else:
        inventory = {}
        pairs = []
        for key, f in data["inputs"].items():
            if not f.get("bytes"):
                continue
            host = f["url"].split("/fdsnws/")[0]
            if f["kind"] == "station":
                inventory[host] = cache / (key + ".bin")
            elif f["kind"] == "waveform" and host in inventory:
                pairs.append((cache / (key + ".bin"), inventory[host], host, f["sha256"]))
    for wave, xml, provider, sha in pairs:
        if hashlib.sha256(wave.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Waveform checksum mismatch in {wave.name}")
        stream = read(str(wave), format="MSEED")
        stream.merge(method=-1)  # Join exactly contiguous records only, never fill a gap.
        yield stream, read_inventory(str(xml), format="STATIONXML"), provider


def measure_pair_delays(waveforms, lat, lon, snr, dt, worldwide):
    """Use P-wave cross-correlations to solve empirical station delays (MCCC).

    For a pair i,j, a positive lag means P at station j arrived later than P
    at i after the theoretical P corrections. Fit d[j] - d[i] to all usable
    pair lags. The median correction is fixed at zero. Connect nearby sites
    and several high-SNR anchors so separate clusters share a common clock.
    """
    from scipy.signal import correlate
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
    from scipy.sparse.linalg import lsqr
    from scipy.spatial.distance import cdist

    xyz = np.column_stack(
        (
            np.cos(np.radians(lat)) * np.cos(np.radians(lon)),
            np.cos(np.radians(lat)) * np.sin(np.radians(lon)),
            np.sin(np.radians(lat)),
        )
    )
    distances = cdist(xyz, xyz)
    n = len(lat)
    neighbors = np.argsort(distances, axis=1)[:, 1:13]
    anchors = np.argsort(snr)[-min(5, n) :]
    pairs = sorted(
        {
            tuple(sorted((i, int(j))))
            for i in range(n)
            for j in np.r_[neighbors[i], anchors]
            if i != j
        }
    )
    # The supplied cut starts at -8 s. Slide a fixed comparison window
    # in the other station; identical-length piecewise norms remove bias.
    lagmax = round(4 / dt)

    def scores(i, j, start, stop):
        ia, ib = round((8 + start) / dt), round((8 + stop) / dt)
        a = waveforms[i, ia:ib].copy()
        a -= a.mean()
        b = waveforms[j, ia - lagmax : ib + lagmax]
        sums = np.r_[0.0, np.cumsum(b, dtype=float)]
        squares = np.r_[0.0, np.cumsum(b * b, dtype=float)]
        length = len(a)
        variance = np.maximum(
            1.0e-24,
            squares[length:] - squares[:-length] - (sums[length:] - sums[:-length]) ** 2 / length,
        )
        return correlate(b, a, mode="valid", method="direct") / (
            np.linalg.norm(a) * np.sqrt(variance) + 1e-24
        )

    edges = []
    for i, j in pairs:
        cc = scores(i, j, -1, 15 if worldwide else 10)
        k = int(np.argmax(cc))
        sign = 1
        if worldwide:
            inverse = int(np.argmin(cc))
            if -cc[inverse] > max(0.72, cc[k]) and scores(i, j, 16, 28)[inverse] < -0.55:
                k, sign = inverse, -1
        if sign * cc[k] >= (0.48 if worldwide else 0.55) and 0 < k < 2 * lagmax:
            edges.append((i, j, (k - lagmax) * dt, sign * cc[k], sign))
    if not edges:
        raise ValueError("No station pairs passed the P waveform correlation test")
    i, j, lag, cc, sign = np.asarray(edges).T
    i, j, sign = i.astype(int), j.astype(int), sign.astype(int)

    def graph(a, b, values):
        return coo_matrix((values, (a, b)), shape=(n, n)).tocsr()

    adjacency = graph(i, j, cc) + graph(j, i, cc)
    _, labels = connected_components(adjacency, directed=False)
    group = np.bincount(labels).argmax()
    keep = (labels[i] == group) & (labels[j] == group)
    # Set relative first-motion polarity using the strongest links. Drop
    # links contradicted by the resulting signs. Positive is the default.
    tree = minimum_spanning_tree(
        graph(i[keep], j[keep], 2 - cc[keep]) + graph(j[keep], i[keep], 2 - cc[keep])
    )
    links = {k: [] for k in range(n)}
    sign_map = {(a, b): s for a, b, s in zip(i, j, sign)}
    for a, b in zip(*tree.nonzero()):
        s = sign_map[tuple(sorted((a, b)))]
        links[a].append((b, s))
        links[b].append((a, s))
    polarity = np.ones(n, int)
    anchor = int(np.flatnonzero(labels == group)[np.argmax(snr[labels == group])])
    todo = [(anchor, -1)]
    while todo:
        a, parent = todo.pop()
        for b, s in links[a]:
            if b != parent:
                polarity[b] = polarity[a] * s
                todo.append((b, a))
    keep &= polarity[i] * polarity[j] == sign
    i, j, lag, cc = i[keep], j[keep], lag[keep], cc[keep]
    matrix = coo_matrix(
        (
            np.tile([-1.0, 1.0], len(i)),
            (np.repeat(np.arange(len(i)), 2), np.column_stack((i, j)).ravel()),
        ),
        shape=(len(i), n),
    ).tocsr()
    weight = cc**2
    for _ in range(4):
        shift = lsqr(matrix.multiply(weight[:, None]), lag * weight, atol=1e-8, btol=1e-8)[0]
        residual = np.abs(matrix @ shift - lag)
        weight = cc**2 * np.minimum(1.0, 0.35 / np.maximum(residual, 1e-6))
    good = residual <= 0.8
    # Recheck connectivity after residual rejection. A disconnected component
    # has a free common time shift and cannot share the main array clock.
    _, labels = connected_components(graph(i[good], j[good], cc[good]), directed=False)
    group = np.bincount(labels).argmax()
    good &= (labels[i] == group) & (labels[j] == group)
    if good.sum() < 2:
        raise ValueError("Insufficient mutually consistent station delays")
    weight = cc[good] ** 2
    shift = lsqr(matrix[good].multiply(weight[:, None]), lag[good] * weight, atol=1e-8, btol=1e-8)[
        0
    ]
    count = np.bincount(np.r_[i[good], j[good]], minlength=n)
    accepted = (count >= 2) & (labels == group)
    if not accepted.any():
        raise ValueError("No stations have two consistent P correlations")
    shift -= np.median(shift[accepted])
    quality = np.bincount(
        np.r_[i[good], j[good]], weights=np.tile(cc[good], 2), minlength=n
    ) / np.maximum(count, 1)
    return accepted, shift, quality, polarity, distances * 6371


def prepare(event, array, manifests, cache, table_folder, output, last_second, thin=True):
    """Remove instrument responses, screen noise and align on P before thinning dense clusters."""
    from obspy import UTCDateTime

    from .backprojection import KM_PER_DEGREE, first_p_table

    output.mkdir(parents=True, exist_ok=False)
    worldwide = array.upper().endswith("GSN")
    band = (0.05, 0.25) if worldwide else (0.25, 1.0)
    epoch = UTCDateTime(event["Time"])
    evlat, evlon = float(event["Latitude"]), float(event["Longitude"])
    angles, travel = first_p_table(float(event["Depth"]), table_folder)
    observations = {}
    rejects = []
    for manifest in manifests:
        for stream, inventory, provider in read_public_waveforms(manifest, cache):
            for tr in stream:
                if tr.stats.channel not in ("BHZ", "HHZ") or not tr.stats.npts:
                    continue
                try:
                    geom = inventory.get_coordinates(tr.id, tr.stats.starttime)
                    lat, lon = geom["latitude"], geom["longitude"]
                    az, _, metres = GEOD.inv(evlon, evlat, lon, lat)
                    # Use angular epicentral distance for the 30–90 selection,
                    # and the EarthScope ellipsoidal length for iasp91 delays.
                    from obspy.geodetics import locations2degrees

                    delta = locations2degrees(evlat, evlon, lat, lon)
                    if not 30 <= delta <= 90:
                        raise ValueError("outside 30–90 degrees")
                    predicted = np.interp(metres / (1000 * KM_PER_DEGREE), angles, travel)
                    arrival = epoch + predicted
                    if (
                        tr.stats.starttime > arrival - 27
                        or tr.stats.endtime < arrival + last_second + 6
                    ):
                        raise ValueError("insufficient continuous P/noise/source window")
                    tr.stats.response = inventory.get_response(tr.id, tr.stats.starttime)
                    nyquist = tr.stats.sampling_rate / 2
                    tr.detrend("linear")
                    tr.remove_response(
                        output="VEL",
                        pre_filt=(
                            band[0] * 0.35,
                            band[0] * 0.65,
                            min(2 * band[1], 0.8 * nyquist),
                            min(3 * band[1], 0.95 * nyquist),
                        ),
                        water_level=60,
                        taper=True,
                        taper_fraction=0.02,
                    )
                    tr.filter(
                        "bandpass", freqmin=band[0], freqmax=band[1], corners=4, zerophase=True
                    )
                    # Retain both sides of P for the noise test; each shifted
                    # record is later cropped to support shared by all stations.
                    begin = max(-130.0, float(tr.stats.starttime - arrival) + 3)
                    end = min(last_second + 130.0, float(tr.stats.endtime - arrival) - 3)
                    times = np.arange(np.ceil(begin * 20), np.floor(end * 20) + 1) / 20
                    samples = np.interp(times, tr.times(reftime=arrival), tr.data)
                    noise = samples[(times >= -24) & (times <= -6)]
                    signal = samples[(times >= 0) & (times <= 18)]
                    snr = np.sqrt(np.mean(signal**2) / max(np.mean(noise**2), 1e-45))
                    scale = np.max(np.abs(signal))
                    if not np.isfinite(samples).all() or not (snr >= 2 and scale > 0):
                        raise ValueError("filtered P/noise RMS ratio below 2 or invalid samples")
                    site = (tr.stats.network, tr.stats.station)
                    if site in observations:
                        previous = observations[site]
                        if snr <= previous[5]:
                            rejects.append(
                                (tr.id, "duplicate site; alternate vertical has higher SNR")
                            )
                            continue
                        rejects.append(
                            (previous[0], "duplicate site; alternate vertical has higher SNR")
                        )
                    observations[site] = (
                        tr.id,
                        lat,
                        lon,
                        delta,
                        az % 360,
                        snr,
                        predicted,
                        times,
                        samples / scale,
                        provider,
                    )
                # ObsPy response readers report unavailable epochs and some
                # malformed instrument stages as plain Exception. Retain the
                # channel-specific reason without losing other stations.
                except Exception as exc:  # noqa: BLE001
                    rejects.append((tr.id, str(exc).replace("\n", " ")))

    def write_rejections():
        with (output / "excluded-stations.tsv").open("w") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(("channel", "reason"))
            writer.writerows(rejects)

    write_rejections()
    records = sorted(observations.values())
    if len(records) < 5:
        raise ValueError(f"Only {len(records)} continuous high-SNR stations")
    dt = 0.1
    cut = np.arange(-8, 34 + dt / 2, dt)
    w = np.stack([np.interp(cut, r[7], r[8]) for r in records])
    lat, lon, snr = map(np.array, zip(*[(r[1], r[2], r[5]) for r in records]))
    mask, shift, quality, polarity, dist = measure_pair_delays(w, lat, lon, snr, dt, worldwide)
    keep = np.flatnonzero(mask)
    if len(keep) < 5:
        raise ValueError(f"Only {len(keep)} stations passed MCCC")
    for i in np.flatnonzero(~mask):
        rejects.append(
            (records[i][0], "fewer than two consistent onset correlations in main component")
        )
    sub = dist[np.ix_(keep, keep)]
    radius = float(np.clip(np.median(np.sort(sub, axis=1)[:, min(4, len(keep) - 1)]), 10, 120))
    neighbors = (sub < radius).sum(axis=1)
    weights = {i: 1 / count for i, count in zip(keep, neighbors)}
    retained = []
    # Favor high mean correlation in a redundant patch. Sparse receivers
    # survive even if the array already has several hundred stations.
    for pos in np.argsort(-quality[keep], kind="stable"):
        i = keep[pos]
        nearby = (
            [j for j in retained if dist[i, j] < radius / 2]
            if thin and not worldwide and neighbors[pos] >= 6
            else []
        )
        if nearby:
            closest = min(nearby, key=lambda j: dist[i, j])
            weights[closest] += weights[i]
            rejects.append(
                (records[i][0], "dense cluster; weight transferred to " + records[closest][0])
            )
        else:
            retained.append(i)
    retained.sort()
    begin = max(records[i][7][0] - shift[i] for i in retained)
    end = min(records[i][7][-1] - shift[i] for i in retained)
    times = np.arange(np.ceil(begin * 20), np.floor(end * 20) + 1) / 20
    rows = []
    before = []
    aligned = []
    for i in retained:
        nslc, lat, lon, delta, az, snr, pred, t, u, provider = records[i]
        before.append(np.interp(times, t, u))
        aligned.append(weights[i] * polarity[i] * np.interp(times + shift[i], t, u))
        rows.append((nslc, lat, lon, delta, az, pred, shift[i], weights[i], polarity[i], provider))
    write_rejections()
    with (output / "station-qc.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "channel",
                "snr_rms",
                "mean_accepted_pair_correlation",
                "mccc_shift_s",
                "polarity",
                "used",
            )
        )
        writer.writerows(
            (r[0], r[5], quality[i], shift[i], polarity[i], int(i in retained))
            for i, r in enumerate(records)
        )
    save_records(
        output,
        rows,
        times,
        aligned,
        before,
        event,
        array,
        band,
        f"QC-first station selection. {len(records)} sites passed SNR, {len(keep)} passed MCCC.\n"
        f"Density radius (km)\t{radius:.2f}\nMeasured input range (s)\t{times[0]} to {times[-1]}\n"
        "Station weights multiply unit-peak P waveforms before taking their signed roots.",
    )
    (output / "source-manifests.txt").write_text(
        "".join(str(p.resolve()) + "\n" for p in manifests)
    )


if __name__ == "__main__":
    import argparse
    import json

    from .reference_events import CASES

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("array")
    parser.add_argument("manifests", nargs="+", type=Path)
    parser.add_argument("--event-metadata", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--cache", type=Path, default=Path("../data/restart/fdsn"))
    parser.add_argument("--tables", type=Path, default=Path("../data/restart/travel-times"))
    parser.add_argument("--keep-dense", action="store_true")
    args = parser.parse_args()
    origin = json.loads(args.event_metadata.read_text())["BackProjection"]["Event"]
    prepare(
        origin,
        args.array,
        args.manifests,
        args.cache,
        args.tables,
        args.output,
        CASES[args.case][1][-1],
        thin=not args.keep_dense,
    )
