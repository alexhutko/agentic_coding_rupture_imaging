"""Reuse archived MiniSEED and responses when they cover the catalog earthquake.

The federated inventory still determines which station and vertical component
are eligible. This program copies observations only. Earlier shifts, station
weights and beam-power calculations are never imported.
"""

import argparse
import csv
import hashlib
from pathlib import Path
import warnings
import json
from obspy import read, read_inventory

ROOT = Path(__file__).resolve().parents[1]
from federated import exclusive

SHORT = {
    "2002-11-03": "denali2002",
    "2004-12-26": "sumatra2004",
    "2008-05-12": "wenchuan2008",
    "2010-02-27": "maule2010",
    "2011-03-11": "tohoku2011",
    "2016-11-13": "kaikoura2016",
}


def save(st, inv, case, origin):
    lines = []
    for sid in sorted({tr.id for tr in st}):
        net, sta, loc, cha = sid.split(".")
        if cha not in ("BHZ", "HHZ"):
            continue
        selected = st.select(id=sid)
        t1 = min(t.stats.starttime for t in selected)
        t2 = max(t.stats.endtime for t in selected)
        wave = case / "waveforms" / (sid + ".mseed")
        xml = case / "stations" / (sid + ".xml")
        if wave.exists() and xml.exists():
            continue
        try:
            inv.get_response(sid, t1)
        except Exception as err:
            print(sid, "skipped, no usable instrument response:", str(err)[:100], flush=True)
            continue
        epoch = inv.select(network=net, station=sta, location=loc, channel=cha, time=t1)
        tmp = xml.with_suffix(".xml.tmp")
        epoch.write(str(tmp), format="STATIONXML")
        tmp.replace(xml)
        tmp = wave.with_suffix(".mseed.tmp")
        selected.write(str(tmp), format="MSEED")
        tmp.replace(wave)
        lines.append(f"{sid} {t1} {t2} ok {origin}\n")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplied", type=Path)
    args = parser.parse_args()
    with (ROOT / "catalog/events.csv").open() as s:
        rows = list(csv.DictReader(s))
    for row in rows:
        short = SHORT.get(row["utc"][:10])
        if not row["reference"] and not short:
            continue
        case = ROOT.parent / "data/backprojection" / row["event_name"]
        for sub in ("waveforms", "stations"):
            (case / sub).mkdir(exist_ok=True, parents=True)
        # An event index is appended under the same lock as current downloads.
        lines = []
        if short and args.supplied:
            source = args.supplied / "data_cache" / short
            for wave in (source / "waveforms").glob("*.mseed"):
                sid = wave.stem
                xml = source / "stations" / (sid + ".xml")
                if not xml.exists() or (case / "waveforms" / wave.name).exists():
                    continue
                with warnings.catch_warnings(record=True) as notes:
                    warnings.simplefilter("always")
                    try:
                        st = read(str(wave))
                    except Exception as err:
                        print(wave.name, "skipped, cannot be read:", str(err)[:100], flush=True)
                        continue
                if any("integrity" in str(n.message).lower() for n in notes):
                    continue
                try:
                    lines += save(
                        st, read_inventory(str(xml)), case, "supplied-public-archive"
                    )
                except Exception as err:
                    print(sid, str(err)[:120], flush=True)
        for manifest in sorted(
            (ROOT.parent / "data/fdsn" / row["event_name"]).glob("*/manifest.json")
        ):
            for f in json.loads(manifest.read_text())["files"]:
                wave = manifest.parent / f["wave"]
                xml = manifest.parent / f["xml"]
                if hashlib.sha256(wave.read_bytes()).hexdigest() != f["sha256"]:
                    raise ValueError("MiniSEED checksum mismatch: " + wave.name)
                with warnings.catch_warnings(record=True) as notes:
                    warnings.simplefilter("always")
                    try:
                        st = read(str(wave))
                    except Exception as err:
                        print(wave.name, "skipped, cannot be read:", str(err)[:100], flush=True)
                        continue
                if any("integrity" in str(n.message).lower() for n in notes):
                    continue
                try:
                    lines += save(st, read_inventory(str(xml)), case, f["provider"])
                except Exception as err:
                    print(wave.name, str(err)[:120], flush=True)
        with (
            exclusive(case / "index.lock"),
            (case / "waveforms/index.txt").open("a") as idx,
        ):
            idx.writelines(lines)
        print(row["event_name"], len(lines), "archived channels reused", flush=True)


if __name__ == "__main__":
    main()
