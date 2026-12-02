"""Find event-epoch broadband vertical channels by source azimuth or GSN membership."""
import csv
from fnmatch import fnmatchcase
from pathlib import Path

from obspy import UTCDateTime

from .geometry import SPHERE, distance_deg
from .transport import is_empty


def survey_routes(client, event, array, store):
    """Reconcile EarthScope's radial channel inventory with EIDA provider routes.

    AZ000, AZ030, ... AZ330 denote 30°-wide swaths centered on those bearings.
    AZ000 crosses north. A swath defines candidates for waveform QC. GSN uses
    time-specific virtual-network membership from EarthScope. Waveform downloads
    always use explicit NSLC rows, including HHZ. Returned network/station IDs
    are discovery counts until responses and waveforms have been inspected.
    """
    from .acquire import FED, EIDA, atomic_bytes, parse_routes
    folder = Path(store).parents[1] / "worldwide-vertical-inventory"
    folder.mkdir(parents=True, exist_ok=True)
    origin = UTCDateTime(event["utc"])
    bounds = dict(starttime=origin.strftime("%Y-%m-%dT%H:%M:%S"),
                  endtime=(origin+3600).strftime("%Y-%m-%dT%H:%M:%S"))
    radial = dict(latitude=event["lat"], longitude=event["lon"], minradius=30, maxradius=90)
    ids = dict(net="*", sta="*", loc="*", cha="BHZ,HHZ", **bounds)

    def fetch(filename, url, params, kind):
        target = folder / filename
        if not target.exists():
            response = client.request(url, params, kind=kind, expect_data=filename!="eida.routes")
            if is_empty(response, kind):
                return ""
            atomic_bytes(target, response.content)
        return target.read_text()

    fed = parse_routes(fetch("fed.routes", FED, dict(**ids, **radial, format="request", includeoverlaps="true"), "routes"))
    eida = parse_routes(fetch("eida.routes", EIDA, dict(network="*", channel="BHZ,HHZ", **bounds,
                                                        service="dataselect", format="post"), "routes"), eida=True)
    catalog = fetch("channels.txt", FED, dict(**ids, **radial, format="text", level="channel"), "other")
    if array == "GSN":
        text = fetch("gsn.csv","https://service.earthscope.org/irisws/virtualnetwork/1/query",
                     dict(code="_GSN", format="csv", definition="false", **bounds), "other")
        members = {(row[1],row[2]) for row in csv.reader(text.splitlines()) if len(row)>2 and row[0]=="_GSN"}
    else:
        center = int(array[2:])
        if array != f"AZ{center:03d}" or center not in range(0,360,30):
            raise ValueError("Choose AZ000, AZ030, ..., AZ330 or GSN")

    channels = set()
    for line in catalog.splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split("|")
        net, sta, loc, cha = fields[:4]
        lat, lon = map(float,fields[4:6])
        if not 30 <= distance_deg(event["lat"], event["lon"], lat, lon) <= 90:
            continue
        if array == "GSN":
            if (net,sta) not in members:
                continue
        else:
            az, _, _ = SPHERE.inv(event["lon"],event["lat"],lon,lat)
            if not -15 <= (az-center+180)%360-180 < 15:
                continue
        channels.add((net,sta,loc or "--",cha))

    answer = {(st,ds,row) for st,ds,row in fed if row[:4] in channels}
    # EIDA routes may give network wildcards. Expand against identified channel
    # epochs before posting requests to the data center, at most 200 per POST.
    for st,ds,rule in eida:
        for ident in channels:
            if all(fnmatchcase(value, pattern) for value,pattern in zip(ident,rule[:4])):
                answer.add((st,ds,(*ident,*rule[4:])))
    return sorted(answer)
