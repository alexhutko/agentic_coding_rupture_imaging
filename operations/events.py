"""Earthquakes from USGS, and the record of what was done for each one.

USGS asks automatic programs to read its feeds (https://earthquake.usgs.gov/earthquakes/feed/), which are
renewed every minute and hold the same earthquakes as the ComCat search page. One past earthquake comes
from the ComCat search itself.

An earthquake is a dictionary: id, utc, lat, lon, depth_km, mag, mag_type, title, ids (all its IDs).
"""
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import unicodedata

import requests

import settings

FEED = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_{}.geojson"
SEARCH = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def _event(feature):
    p, (lon, lat, depth) = feature["properties"], feature["geometry"]["coordinates"]
    t = datetime.fromtimestamp(p["time"] / 1000, timezone.utc)
    return dict(id=feature["id"], ids=[i for i in (p.get("ids") or "").split(",") if i], utc=t.isoformat(timespec="milliseconds"),
                lat=lat, lon=lon, depth_km=max(0.0, 10.0 if depth is None else depth), mag=round(float(p["mag"]), 1),
                mag_type=p.get("magType") or "", title=p["title"], place=p.get("place") or "", status=p.get("status") or "")


def recent():
    """Earthquakes of MIN_MAGNITUDE and larger in the last LOOKBACK_HOURS."""
    reply = requests.get(FEED.format("day" if settings.LOOKBACK_HOURS <= 24 else "week"), timeout=20)
    reply.raise_for_status()
    found = [_event(f) for f in reply.json()["features"]
             if f["properties"]["type"] == "earthquake" and f["properties"]["mag"] is not None]
    return [e for e in found if e["mag"] >= settings.MIN_MAGNITUDE and minutes_since(e["utc"]) <= 60 * settings.LOOKBACK_HOURS]


def past(event_id):
    reply = requests.get(SEARCH, params=dict(eventid=event_id, format="geojson"), timeout=30)
    reply.raise_for_status()
    return _event(reply.json())


def minutes_since(utc):
    return (datetime.now(timezone.utc) - datetime.fromisoformat(utc)).total_seconds() / 60


def name(e):
    """2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5, the form the imaging programs expect."""
    place = unicodedata.normalize("NFKD", place_name(e)).encode("ascii", "ignore").decode()
    place = re.sub(r"[^A-Za-z0-9]+", "_", place).strip("_") or "Unnamed"
    return f"{e['utc'][:10].replace('-', '_')}_M{e['mag']:.1f}_{place}_{e['id']}"


def place_name(e):
    """'295 km ESE of Attu Station, Alaska' -> 'Attu Station, Alaska'."""
    return re.sub(r"^\d+(\.\d+)? ?km [NESW]{1,3} of ", "", e["place"]).strip()


def origin_folder(e):
    """Working folder of this earthquake with this origin. A changed origin gets a new folder, so that
    images from two origins are never mixed."""
    t = e["utc"][:19].replace("-", "").replace(":", "")
    return settings.DATA_DIR / "events" / e["id"] / f"{t}_{e['lat']:.2f}_{e['lon']:.2f}_{e['depth_km']:.0f}km_M{e['mag']:.1f}"


def changed(a, b):
    """True if USGS changed the origin enough to make the images again."""
    north = (a["lat"] - b["lat"]) * 111.195
    east = ((a["lon"] - b["lon"] + 180) % 360 - 180) * 111.195 * math.cos(math.radians(a["lat"]))
    seconds = abs((datetime.fromisoformat(a["utc"]) - datetime.fromisoformat(b["utc"])).total_seconds())
    return (math.hypot(north, east) > settings.CHANGED_KM or abs(a["depth_km"] - b["depth_km"]) > settings.CHANGED_KM
            or seconds > settings.CHANGED_S or round(abs(a["mag"] - b["mag"]), 1) >= settings.CHANGED_MAGNITUDE)


# ---- The record: .status/<id>/event.json (newest origin) and .status/<id>/<step>.json -------------------
def folder(event_id):
    return settings.STATUS_DIR / event_id


def read(path, default=None):
    return json.loads(path.read_text()) if path.is_file() else default


def write(path, content):
    """Written to a second file first, so that a reader never sees half of it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f"{path.name}.{os.getpid()}.part")
    part.write_text(json.dumps(content, indent=1, ensure_ascii=False) + "\n")
    os.replace(part, path)


def known_as(e):
    """USGS sometimes changes the preferred ID in the first hour. Keep the one seen first."""
    for i in [e["id"], *e["ids"]]:
        if (folder(i) / "event.json").is_file():
            return dict(e, id=i)
    return e


def all_known():
    """Every earthquake on record, newest first."""
    found = [read(f) for f in Path(settings.STATUS_DIR).glob("*/event.json")]
    return sorted(found, key=lambda e: e["utc"], reverse=True)
