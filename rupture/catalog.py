"""Freeze a public USGS origin inventory and select the independent development events."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path

from .transport import Downloader, data_root, save_json

REPO = Path(__file__).resolve().parents[1]
INVENTORY = REPO / "catalog" / "events.csv"
CUTOFF = "2026-12-01T00:00:00"
# Day and approximate UTC hour distinguish the Turkish and Indian Ocean doublets.
REFERENCES = {"sumatra-2004": ("2004-12-26", 0), "wenchuan": ("2008-05-12", 6),
              "maule": ("2010-02-27", 6), "tohoku": ("2011-03-11", 5),
              "indian-ocean": ("2012-04-11", 8), "illapel": ("2015-09-16", 22),
              "palu": ("2018-09-28", 10), "turkiye": ("2023-02-06", 10),
              "myanmar": ("2025-03-28", 6)}


def freeze():
    """Retain an original USGS response and a portable CSV of the preferred origins."""
    cache = data_root() / "usgs" / (CUTOFF[:10]+".geojson")
    if not cache.exists():
        url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
        params = dict(format="geojson", starttime="2000-01-01", endtime=CUTOFF,
                      minmagnitude="7", eventtype="earthquake", orderby="time-asc")
        response = Downloader().request(url, params)
        save_json(cache, response.json())
    raw = json.loads(cache.read_text())
    events = []
    for f in raw["features"]:
        p = f["properties"]
        lon, lat, depth = f["geometry"]["coordinates"]
        origin = datetime.fromtimestamp(p["time"]/1000, timezone.utc)
        reference = next((k for k,(d,h) in REFERENCES.items()
                          if d == str(origin.date()) and h == origin.hour), "")
        events.append(dict(id=f["id"], utc=origin.isoformat(timespec="milliseconds"), lat=lat,
                           lon=lon, depth_km=depth, mag=p["mag"], mag_type=p["magType"],
                           updated_utc=datetime.fromtimestamp(p["updated"]/1000, timezone.utc).isoformat(),
                           reference=reference, aliases="|".join(sorted(set(p.get("ids","").strip(",").split(","))-{f["id"]})), title=p["title"]))
    selected = [e["reference"] for e in events if e["reference"]]
    if sorted(selected) != sorted(REFERENCES):
        raise ValueError(f"Check reference-event matches: {selected}")
    INVENTORY.parent.mkdir(exist_ok=True)
    with INVENTORY.open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=events[0],lineterminator="\n")
        w.writeheader()
        w.writerows(events)
    print(f"Frozen inventory: {len(events)} events, {len(selected)} development references")
    for e in events:
        if e["reference"]: print(e["reference"],e["id"],e["utc"],e["mag"])


def events():
    with INVENTORY.open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for key in ["lat","lon","depth_km","mag"]:
            row[key] = float(row[key])
    return rows


if __name__ == "__main__":
    freeze()
