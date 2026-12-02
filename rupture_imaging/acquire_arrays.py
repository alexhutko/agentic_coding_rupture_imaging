"""Discover all event-epoch BHZ and HHZ channels from 30 to 90 degrees.

Group channels by source-to-station azimuth. Write each group's candidate
roster, then request time windows around P from the provider named by the
federator. Both vertical bands enter waveform QC before duplicate sites or
dense clusters are removed. A separate --gsn pass uses the virtual GSN.
"""

import argparse
import json
from collections import defaultdict
from fnmatch import fnmatchcase
from pathlib import Path

import numpy as np
from obspy import UTCDateTime
from obspy.geodetics import locations2degrees

from .backprojection import GEOD, KM_PER_DEGREE, first_p_table
from .fdsn import Cache, Federation, atomic
from .image_event import write_table
from .reference_events import CASES


def acquire(case, event, root, cache, table_folder, gsn=False, sectors=None, inventory_only=False):
    lat, lon = float(event["Latitude"]), float(event["Longitude"])
    utc = UTCDateTime(event["Time"])
    last = CASES[case][1][-1]
    table = first_p_table(float(event["Depth"]), table_folder)
    federation = Federation(cache)
    listing = federation.catalog(utc, utc + 1, lat, lon, 30, 90, net="_GSN" if gsn else "*")
    groups = defaultdict(dict)
    provider = ""
    for line in listing.splitlines():
        if line.startswith("#DATACENTER="):
            provider = line.split("=", 1)[1].split(",")[0]
        fields = line.split("|")
        if len(fields) < 6 or line.startswith("#"):
            continue
        net, sta, loc, chan = fields[:4]
        loc = loc or "--"
        if chan not in ("BHZ", "HHZ"):
            continue
        rlat, rlon = map(float, fields[4:6])
        az, _, metres = GEOD.inv(lon, lat, rlon, rlat)
        delta = locations2degrees(lat, lon, rlat, rlon)
        if not 30 <= delta <= 90:
            continue
        arrival = np.interp(metres / (1000 * KM_PER_DEGREE), *table)
        sector = "GSN" if gsn else f"AZ{int((az % 360) // 45) * 45:03d}"
        key = (net, sta, loc, chan)
        address = federation.providers.get(provider, "").split("/fdsnws/")[0]
        if not address:
            address = next(
                (
                    h
                    for h, pat in federation.eida_routes
                    if all(fnmatchcase(v, p) for v, p in zip(key, pat))
                ),
                "",
            )
        candidate = (
            *key,
            rlat,
            rlon,
            round(delta, 4),
            round(az % 360, 4),
            address,
            str(utc + arrival - 100),
            str(utc + arrival + last + 100),
        )
        if key not in groups[sector] or address:
            groups[sector][key] = candidate
    root.mkdir(exist_ok=True, parents=True)
    # Visit the sparsest sectors first; a dense continental array cannot hold
    # up independent azimuths. Metadata-only runs still list every sector.
    for sector, records in sorted(groups.items(), key=lambda pair: len(pair[1])):
        folder = root / sector
        folder.mkdir(exist_ok=True)
        rows = sorted(records.values())
        write_table(
            folder / "candidates.tsv",
            (
                "network",
                "station",
                "location",
                "channel",
                "lat",
                "lon",
                "distance_deg",
                "azimuth_deg",
                "provider",
                "start_utc",
                "end_utc",
            ),
            rows,
        )
        if inventory_only or (sectors and sector not in sectors):
            continue
        receipt = folder / "manifest.json"
        if receipt.is_file():
            continue
        by_provider = defaultdict(list)
        for *key, rlat, rlon, delta, az, address, start, end in rows:
            if address:
                by_provider[address].append((*key, start, end))
        # A receipt contains each request's outcome in invocation order.
        # Individual failures remain inspectable. Completed raw replies are
        # cached, so an interrupted sector is safe to restart.
        cache.inputs.clear()
        for address, requested in by_provider.items():
            for i in range(0, len(requested), 40):
                federation.client(address).get_waveforms_bulk(requested[i : i + 40])
                federation.inventories.clear()
        atomic(
            receipt,
            (
                json.dumps(
                    {
                        "inputs": cache.inputs,
                        "array": sector,
                        "event": event,
                        "acquisition_notes": federation.failures,
                        "control_checks": cache.probes,
                    },
                    indent=2,
                )
                + "\n"
            ).encode(),
        )
        federation.failures.clear()
    return groups


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("--event-metadata", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--cache", type=Path, default=Path("../data/restart/fdsn"))
    p.add_argument("--tables", type=Path, default=Path("../data/restart/travel-times"))
    p.add_argument("--gsn", action="store_true")
    p.add_argument("--inventory-only", action="store_true")
    p.add_argument(
        "--sectors", nargs="+", help="fetch named 45-degree sectors, e.g. AZ045 AZ180; default all"
    )
    a = p.parse_args()
    acquire(
        a.case,
        json.loads(a.event_metadata.read_text())["BackProjection"]["Event"],
        a.output,
        Cache(a.cache),
        a.tables,
        a.gsn,
        a.sectors,
        a.inventory_only,
    )
