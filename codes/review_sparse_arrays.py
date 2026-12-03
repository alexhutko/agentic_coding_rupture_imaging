#!/usr/bin/env python3
"""Recover first-P sections for stations retained in arrays too small to image.

The original station text files retain identifiers, polarity and station
correction to 0.01 s even when there is no saved beam. Read the local MiniSEED
and instrument responses for those stations. Keep a receipt even for an empty
array or an earthquake without observations.
"""

import argparse, csv, json, os, sys, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from obspy import UTCDateTime
import bp_align, bp_data, bp_params, bp_stack
from review_catalog_mccc import (
    ROOT,
    measure_array,
    table,
    SUMMARY_FIELDS,
    STATION_FIELDS,
)


def recover(task):
    row, project, out = task
    name = row["event_name"]
    directory = project / "results/backprojection" / name
    dest = out / name
    dest.mkdir(exist_ok=True, parents=True)
    if (dest / "attempts.tsv").is_file():
        return
    cache = project / "data/backprojection" / name
    if (directory / "render-state.json").is_file():
        state = json.loads((directory / "render-state.json").read_text())
        ev = state["ev"]
        par = state["par"]
        imaged = {a["name"] for a in state["arrays"]}
    else:
        ev = dict(
            id=name,
            lat=float(row["lat"]),
            lon=float(row["lon"]),
            depth=float(row["depth_km"]),
            mag=float(row["mag"]),
            time=row["utc"],
            place=row["title"].split(" - ")[-1]
            if "title" in row
            else row["event_name"]
            .split("_M")[-1]
            .split("_", 1)[-1]
            .rsplit("_", 1)[0]
            .replace("_", " "),
        )
        par = bp_params.event_parameters(ev)
        imaged = set()
    ev["time"] = UTCDateTime(ev["time"])
    receipts = []
    summaries = []
    stations = []
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        temp = Path(tmp)
        for roster in sorted(directory.glob("stations_*.txt")):
            arr = roster.stem.removeprefix("stations_")
            if arr in imaged:
                continue
            lines = [
                r.split() for r in roster.read_text().splitlines()[1:] if r.strip()
            ]
            good = [r for r in lines if len(r) >= 16 and r[15] == "1"]
            if not good:
                receipts.append((name, arr, len(lines), 0, "no retained stations"))
                continue
            sta = {
                k: np.array([r[j] for r in good])
                for j, k in enumerate(("net", "sta", "loc", "cha"))
            }
            sta["loc"][sta["loc"] == "--"] = ""
            sta["dist"] = np.array([float(r[6]) for r in good])
            sta["client"] = np.array([r[8] for r in good])
            sta["tt_p"] = np.interp(
                sta["dist"], *bp_stack.tt_table(ev["depth"], cache_dir=cache)
            )
            kind = "global" if arr == "GLOBAL_LF" else "regional"
            f1, f2 = (0.05, 0.25) if kind == "global" else (0.25, 1.0)
            lo, b, bb, t0, dt, passed, _, _, _ = bp_data.preprocess(
                sta, np.arange(len(good)), ev, str(cache), par["t_end"], f1, f2, 0.0
            )
            if not np.all(passed):
                raise ValueError(
                    f"{name} {arr}: {sum(~passed)} previously retained local waveforms unavailable"
                )
            shift = np.array([float(r[9]) for r in good])
            sign = np.array([int(r[10]) for r in good])
            sid = np.array([bp_data.station_id(sta, i) for i in range(len(good))])
            az = np.array([float(r[7]) for r in good])
            onset = 0.0
            if len(good) >= 3:
                *_, measure = bp_align.check_first_arrivals(
                    bb, t0, dt, shift, sign, passed, kind == "global"
                )
                if np.isfinite(measure):
                    onset = measure
            src = temp / (arr + "_records.npz")
            np.savez_compressed(
                src,
                tr_bb=bb * sign[:, None],
                tr_bp=b * sign[:, None],
                tr_t0=t0,
                tr_dt=dt,
                used_id=sid,
                used_shift=shift,
                used_dist=sta["dist"],
                used_az=az,
                all_keep=passed,
                all_az=az,
                all_dist=sta["dist"],
            )
            a = dict(
                name=arr,
                first_highpass_Hz=0.05,
                first_window_end_s=par["xc_win_lo"] - 5,
                first_max_lag_s=par.get("xc_maxlag", bp_params.XC_MAX_LAG),
                kind=kind,
                first_P_s=onset,
            )
            s, r, p = measure_array(ev, a, par, src)
            s[-2] = "review"
            s[-1] = "fewer than ten retained stations" + ("; " + s[-1] if s[-1] else "")
            summaries.append(s)
            stations.extend(r)
            np.savez_compressed(temp / (arr + ".npz"), **p)
            receipts.append(
                (
                    name,
                    arr,
                    len(lines),
                    len(good),
                    "retained stations recovered from local seismograms",
                )
            )
        table(temp / "arrays.tsv", SUMMARY_FIELDS, summaries)
        table(temp / "stations.tsv", STATION_FIELDS, stations)
        table(
            temp / "attempts.tsv",
            ("event", "array", "candidates", "retained", "outcome"),
            receipts,
        )
        for f in temp.iterdir():
            if f.name != "attempts.tsv":
                os.replace(f, dest / f.name)
        os.replace(temp / "attempts.tsv", dest / "attempts.tsv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--jobs", type=int, default=3)
    a = p.parse_args()
    sys.path.insert(0, str(ROOT))
    from resource_monitoring.common import nice_catalog_work

    nice_catalog_work()
    with (ROOT / "catalog/events.csv").open() as f:
        rows = list(csv.DictReader(f))
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for _ in pool.map(recover, [(r, a.project, a.out) for r in rows]):
            pass
