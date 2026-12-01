"""Freeze a public USGS origin inventory and select the independent development events."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import unicodedata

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

REFERENCE_NAMES = {"sumatra-2004": "Sumatra Andaman", "wenchuan": "Wenchuan", "maule": "Maule",
                   "tohoku": "Tohoku", "indian-ocean": "Wharton Basin", "illapel": "Illapel",
                   "palu": "Palu", "turkiye": "Elbistan Turkiye", "myanmar": "Mandalay Myanmar"}


def event_name(event):
    """Date and magnitude from the frozen origin, readable locality, and the complete provider ID."""
    if event.get("event_name"):
        return event["event_name"]
    place = REFERENCE_NAMES.get(event.get("reference"))
    if not place:
        place = event.get("title", "").split(" - ", 1)[-1]
        place = re.sub(r"^\d+(?:\.\d+)?\s*km\s+[NSEW]{1,3}\s+of\s+", "", place, flags=re.I)
        place = re.sub(r"^(?:The\s+)?\d{4}\s+", "", place, flags=re.I)
        place = re.split(r"\s+earthquake\b", place, maxsplit=1, flags=re.I)[0]
    ascii_place = unicodedata.normalize("NFKD", place).encode("ascii", "ignore").decode()
    locality = re.sub(r"[^A-Za-z0-9]+", "_", ascii_place).strip("_") or "Unknown_location"
    locality = locality[:1].upper() + locality[1:]
    origin = datetime.fromisoformat(event["utc"].replace("Z", "+00:00"))
    day = origin.astimezone(timezone.utc) if origin.tzinfo else origin
    return f"{day:%Y_%m_%d}_M{float(event['mag']):.1f}_{locality}_{event['id']}"


def event_keys(event):
    return tuple(filter(None, (event["id"], event_name(event), event.get("reference"),
                              *event.get("aliases", "").split("|"))))


def event_dir(base, event):
    """Use a named directory; also read an existing ID-only checkout or staged archive."""
    named = base / event_name(event)
    legacy = base / event["id"]
    return legacy if not named.exists() and legacy.is_dir() else named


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
        columns = list(events[0])
        columns.insert(1, "event_name")
        w = csv.DictWriter(stream, fieldnames=columns,lineterminator="\n")
        w.writeheader()
        for event in events:
            w.writerow(dict(event, event_name=event_name(event)))
    print(f"Frozen inventory: {len(events)} events, {len(selected)} development references")
    for e in events:
        if e["reference"]: print(e["reference"],e["id"],e["utc"],e["mag"])


def events():
    with INVENTORY.open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for key in ["lat","lon","depth_km","mag"]:
            row[key] = float(row[key])
        row["event_name"] = event_name(row)
    return rows


if __name__ == "__main__":
    freeze()
