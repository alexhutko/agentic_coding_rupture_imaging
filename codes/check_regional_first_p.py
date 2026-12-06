"""Recheck first P using the event inventory and the vertical seismograms on disk.

Hubbard Glacier tests time window and epicentral distance separately, on the
same downloaded station pool. For the GSN use every available IU and II record.
Compare keeping recorded polarities with allowing the sign of the first arrival
to reverse. Never select a sign by looking at the imaged rupture.
"""

import argparse
import csv
import json
from pathlib import Path
import numpy as np
from obspy import UTCDateTime
import bp_align
import bp_data
import bp_stack


def region(stations, case):
    a, b = stations["lat"], stations["lon"]
    if case == "central":
        return (a >= 33) & (a <= 49) & (b >= -104) & (b <= -91)
    if case == "Australia":
        return (a >= -48) & (a <= -9) & (b >= 111) & (b <= 158)
    if case == "IU+II":
        return np.isin(stations["net"], ["IU", "II"])
    return bp_data.az_difference(stations["az"], 100) <= 25


def table(filename, rows):
    if not rows:
        return
    with filename.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def measure(records, t0, dt, shifts, signs, keep, start, stop):
    """Signed zero-lag CCC with the normalized stack of the other stations."""
    t = t0 + dt * np.arange(records.shape[1])
    sec = np.arange(start, stop + dt / 2, dt)
    ids = np.flatnonzero(keep)
    cc = np.full(len(keep), np.nan)
    if len(ids) < 3:
        return cc
    x = np.array(
        [
            s * np.interp(sec + delay, t, records[i])
            for i, delay, s in zip(ids, shifts[ids], signs[ids])
        ]
    )
    x -= x.mean(axis=1)[:, None]
    x /= np.maximum(np.linalg.norm(x, axis=1)[:, None], 1e-24)
    ref = x.sum(axis=0) - x
    cc[ids] = (x * ref).sum(axis=1) / np.maximum(np.linalg.norm(ref, axis=1), 1e-24)
    return cc


def check(project, name, out, additional=None):
    cache = project / "data/backprojection" / name
    raw = project / "results/backprojection" / name
    state = json.loads((raw / "render-state.json").read_text())
    ev = state["ev"].copy()
    ev["time"] = UTCDateTime(ev["time"])
    par = state["par"]
    regional = "Hubbard" in name
    australian = "Bharatpur" in name
    footprint = (
        "North America" if regional else ("Australia" if australian else "IU+II")
    )
    chan = ("HHZ", "BHZ")
    # For a targeted fresh search, keep the previous inventory and waveform funnel explicit.
    offered, _ = bp_data.find_stations(ev, 30, 90, True, chan, cache)
    saved, _ = bp_data.find_stations(ev, 30, 90, True, chan, cache, available_only=True)
    sta = saved
    if additional:
        sta, _ = bp_data.find_stations(
            ev, 30, 90, True, chan, additional, available_only=True
        )
        cache = additional

    if regional:
        with (raw/"stations_NA_az100.txt").open() as f:
            header=f.readline().lstrip("#").split()
            members={(q["NET"],q["STA"]) for line in f if line.strip() for q in [dict(zip(header,line.split()))]}
        old_ids=set(zip(saved["net"],saved["sta"]))
    def membership(source, stage):
        geographically=region(source,footprint)
        if not regional or stage=="offered":return geographically
        # The catalog partitions adjacent swaths. Reuse every station assigned to
        # this exact published array; add only genuinely new records inside its swath.
        return np.array([k in members or (k not in old_ids and inside) for k,inside in
                         zip(zip(source["net"],source["sta"]),geographically)],dtype=bool)

    def station_rows(source, stage):
        for i in np.flatnonzero(
            membership(source, stage)
            | (region(source, "central") if regional else False)
        ):
            yield dict(
                stage=stage,
                station=bp_data.station_id(source, i),
                latitude=source["lat"][i],
                longitude=source["lon"][i],
                distance_deg=source["dist"][i],
                azimuth_deg=source["az"][i],
                in_array=int(membership(source, stage)[i]),
            )

    out.mkdir(exist_ok=True, parents=True)
    stages = [*station_rows(offered, "offered"), *station_rows(saved, "downloaded")]
    if additional:
        stages += list(station_rows(sta, "targeted download"))
    table(out / "stations.tsv", stages)
    idx = np.flatnonzero(membership(sta, "downloaded"))
    if len(idx) < 3:
        return
    sta = bp_data.subset(sta, idx)
    # The observed window ends well before rupture imaging finishes. Use original
    # full-event preprocessing so changes of taper or response do not enter the trial.
    table_tt = bp_stack.tt_table(
        ev["depth"], cache_dir=project / "data/backprojection" / name
    )
    sta["tt_p"] = np.interp(sta["dist"], *table_tt)
    glob = not (regional or australian)
    fmin, fmax = (0.05, 0.25) if glob else (0.25, 1.0)
    lo, band, broad, t0, dt, clean, reason, snr, _ = bp_data.preprocess(
        sta,
        np.arange(len(idx)),
        ev,
        cache,
        par["t_end"],
        fmin,
        fmax,
        par["snrmin"],
        sample_rate=50.0,
    )
    threshold = par["ccmin_global" if glob else "ccmin"]
    trials = []
    roster = []
    for dmax in (55, 70, 90) if regional else (90,):
        initial = clean & (sta["dist"] <= dmax)
        if initial.sum() < 4:
            continue
        base = dict(
            xc_win_lo=par["xc_win_lo"],
            xc_win_hi=par["xc_win_hi"],
            xc_maxlag=par["xc_maxlag"],
            ccmin=threshold,
            fmin=fmin,
            fmax=fmax,
        )
        settings = (
            (
                ("recorded polarity", False, par["xc_maxlag"]),
                ("flip allowed, 5 s", True, 5.0),
                ("flip allowed, 2 s", True, 2.0),
            )
            if glob
            else (("regional", False, par["xc_maxlag"]),)
        )
        for policy, flip, lag in settings:
            base["xc_maxlag"] = lag
            ali = bp_align.align_array(
                lo, band, t0, dt, initial, base, flip, refine=True
            )
            sh, k, _, onset = bp_align.check_first_arrivals(
                broad, t0, dt, ali["shift"], ali["pol"], ali["keep"], glob
            )
            if not np.isfinite(onset):
                onset = 0.0
            late = onset + (10 if glob else 7)
            windows = [
                ("original", onset - (1 if glob else 0.8), late),
                ("from zero", min(0.0, onset - (1 if glob else 0.8)), late),
                ("from -5 s", min(-5.0, onset - (1 if glob else 0.8)), late),
            ]
            if glob:
                windows.append(
                    ("from -5 s, extended", min(-5.0, onset - 1), max(late, 20.0))
                )
            for label, start, stop in windows:
                keep = k.copy()
                for _ in range(len(keep)):
                    cc = measure(band, t0, dt, sh, ali["pol"], keep, start, stop)
                    good = keep & (cc >= threshold)
                    if np.array_equal(keep, good):
                        break
                    keep = good
                ids = np.array([bp_data.station_id(sta, i) for i in range(len(keep))])
                keep = bp_data.spaced_stations(
                    sta["lat"], sta["lon"], ids, keep, cc, snr, 10.0
                )
                used = np.flatnonzero(keep)
                central = region(sta, "central") & keep
                az = np.sort(sta["az"][keep])
                gap = np.max(np.diff(np.r_[az, az[0] + 360])) if len(az) else 360.0
                trials.append(
                    dict(
                        event=name,
                        array=footprint,
                        max_distance_deg=dmax,
                        policy=policy,
                        window=label,
                        start_s=round(start, 2),
                        end_s=round(stop, 2),
                        downloaded=int((sta["dist"] <= dmax).sum()),
                        SNR_passed=int(initial.sum()),
                        accepted=len(used),
                        central_US=int(central.sum()),
                        flipped=int(np.count_nonzero(keep & (ali["pol"] == -1))),
                        azimuth_gap_deg=round(gap, 1),
                        median_CCC=round(float(np.median(cc[keep])), 3)
                        if len(used)
                        else "",
                    )
                )
                for i in used:
                    roster.append(
                        dict(
                            policy=policy,
                            window=label,
                            max_distance_deg=dmax,
                            station=ids[i],
                            polarity=ali["pol"][i],
                            shift_s=sh[i],
                            CCC=cc[i],
                            distance_deg=sta["dist"][i],
                            latitude=sta["lat"][i],
                            longitude=sta["lon"][i],
                        )
                    )
    table(out / "trials.tsv", trials)
    table(out / "accepted.tsv", roster)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--additional", type=Path)
    a = p.parse_args()
    check(a.project.resolve(), a.event, a.out, a.additional)
