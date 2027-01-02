"""Read the published W-phase magnitude (Mww) from the USGS earthquake catalog.

Use the magnitude type and contributing agency recorded in ComCat. A preferred
Mw, Mwc or Mwb has a different meaning even when its numeric value is similar.
"""

import argparse
import csv
from functools import lru_cache
from importlib.resources import files
import json
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "guides/wphase/usgs_wphase.tsv"
if not TABLE.parent.is_dir():
    TABLE = Path(str(files("rupture_imaging_wphase").joinpath("usgs_wphase.tsv")))
SERVICE = "https://earthquake.usgs.gov/fdsnws/event/1/query"


@lru_cache(maxsize=1)
def published_magnitudes(stamp):
    with TABLE.open() as f:
        return {r["event"]: r for r in csv.DictReader(f, delimiter="\t")}


def catalog_value(event):
    row = (
        published_magnitudes(TABLE.stat().st_mtime_ns).get(event)
        if TABLE.is_file()
        else None
    )
    if not row:
        return "—", ""
    val = row["Mww"] or "—"
    return val, row["source_url"]


def catalog_credit(event):
    row = (
        published_magnitudes(TABLE.stat().st_mtime_ns).get(event)
        if TABLE.is_file()
        else None
    )
    if row and row["agency"].lower() == "duputel":
        return "ComCat credits Duputel with the catalog W-phase magnitude. "
    return ""


def origin_magnitude(event):
    preferred = event.findtext("{*}preferredMagnitudeID")
    estimates = []
    for mag in event.findall("{*}magnitude"):
        if mag.findtext("{*}type", "").strip().lower() != "mww":
            continue
        agency = mag.findtext("{*}creationInfo/{*}agencyID", "")
        value = mag.findtext("{*}mag/{*}value")
        if value is not None:
            estimates.append(
                (
                    (
                        agency.lower() in ("us", "usgs", "official"),
                        mag.get("publicID") == preferred,
                        mag.findtext("{*}creationInfo/{*}creationTime", ""),
                    ),
                    value,
                    agency,
                )
            )
    return max(estimates)[1:] if estimates else None


def refresh(events, cache):
    from download_queue import DownloadRun
    from federated import exchange
    from concurrent.futures import ThreadPoolExecutor
    import requests

    cache.mkdir(parents=True, exist_ok=True)

    def download(name, params):
        path = cache / name
        if not path.exists():
            run = DownloadRun("USGS-W-phase-" + name)
            for attempt in (1, 2):
                try:
                    response = exchange(SERVICE, params, run=run, kind="event")
                    response.raise_for_status()
                    if not response.content:
                        raise ValueError("Empty USGS catalog reply for " + name)
                    if params["format"] == "xml":
                        ET.fromstring(response.content)
                    else:
                        response.json()
                    temp = path.with_suffix(path.suffix + ".part")
                    temp.write_bytes(response.content)
                    temp.replace(path)
                    break
                except requests.RequestException as e:
                    if (
                        attempt == 2
                        or getattr(getattr(e, "response", None), "status_code", None)
                        == 429
                    ):
                        raise
        return path

    cats = {}
    for year in sorted({int(e["utc"][:4]) for e in events}):
        p = dict(
            format="xml",
            starttime=f"{year}-01-01",
            endtime=f"{year + 1}-01-01",
            minmagnitude=6.85,
            includeallmagnitudes="true",
        )
        xml = ET.parse(download(str(year) + ".xml", p))
        for e in xml.findall(".//{*}event"):
            prefix = "{http://anss.org/xmlns/catalog/0.1}"
            key = e.get(prefix + "eventsource", "") + e.get(prefix + "eventid", "")
            cats[key] = origin_magnitude(e)

    def find(ev):
        ident = ev["id"]
        v = cats.get(ident)
        params = dict(eventid=ident, format="xml", includeallmagnitudes="true")
        link = SERVICE + "?" + urlencode(params)
        if ident not in cats:
            e = ET.parse(download(ident + ".xml", params)).find(".//{*}event")
            v = origin_magnitude(e)
        if v:
            return ev["event_name"], *v, "Magnitude reported as Mww", link
        params = dict(eventid=ident, format="geojson")
        detail = json.loads(download(ident + ".json", params).read_bytes())
        preferred = detail["properties"]
        if str(preferred.get("magType", "")).lower() == "mww":
            return (
                ev["event_name"],
                str(preferred["mag"]),
                preferred.get("net", ""),
                "Preferred Mww",
                link,
            )
        tensors = preferred["products"].get("moment-tensor", [])
        measures = []
        for t in tensors:
            q = t["properties"]
            if str(
                q.get("derived-magnitude-type", "")
            ).strip().lower() == "mww" and q.get("derived-magnitude"):
                measures.append(
                    (
                        (
                            t.get("source") == "us",
                            t.get("preferredWeight", 0),
                            t.get("updateTime", 0),
                        ),
                        q["derived-magnitude"],
                        q.get("eventsource") or t["source"],
                        t,
                    )
                )
        if measures:
            _, value, agency, t = max(measures, key=lambda r: r[0])
            return (
                ev["event_name"],
                str(value),
                agency,
                "Moment-tensor product reports Mww",
                SERVICE + "?" + urlencode(params),
            )
        return (
            ev["event_name"],
            "",
            "",
            "No published Mww in the ComCat magnitudes or typed moment tensors",
            SERVICE + "?" + urlencode(params),
        )

    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(find, events))
    temp = TABLE.with_suffix(".part")
    with temp.open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(("event", "Mww", "agency", "catalog_entry", "source_url"))
        w.writerows(rows)
    temp.replace(TABLE)
    print(
        f"Examined {len(rows)} earthquakes, found {sum(bool(r[1]) for r in rows)} W-phase magnitudes",
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", required=True, type=Path)
    a = p.parse_args()
    with (ROOT / "catalog/events.csv").open() as f:
        refresh(list(csv.DictReader(f)), a.cache)
