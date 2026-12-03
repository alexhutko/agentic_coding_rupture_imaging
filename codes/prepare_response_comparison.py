"""Prepare paired velocity and counts from the same archived vertical seismograms.

Wenchuan uses a spatially thinned subset of the accepted European array. For
Maule, repeat the first-P checks on the original GSN candidates as well as
preserving the 13-station catalog aperture for a fixed-station comparison.
"""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import bp_align
import bp_data
import bp_params
import bp_stack as bp
import numpy as np
from check_beam_interval import station_sets
from obspy import UTCDateTime

EVENTS = {"Wenchuan": "EU_az320", "Maule": "GLOBAL_LF"}
PROJECT = Path(__file__).resolve().parents[2]


def table(path, records):
    """Write a tab-separated table with named columns."""
    with path.open("w") as out:
        writer = csv.DictWriter(
            out, fieldnames=records[0].keys(), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)


def event_inputs(event):
    (folder,) = (PROJECT / "results/backprojection").glob("*_" + event + "_*")
    state = json.loads((folder / "render-state.json").read_text())
    ev, par = state["ev"], state["par"]
    array = next(a for a in state["arrays"] if a["name"] == EVENTS[event])
    return folder, ev, par, array, PROJECT / "data/backprojection" / ev["id"]


def instrument_phases(event, results):
    """Measure the forward StationXML response to velocity at both corners and band center."""
    from obspy import read_inventory

    _, ev, _, array, cache = event_inputs(event)
    origin = UTCDateTime(ev["time"])
    low, high = array["fmin"], array["fmax"]
    frequencies = np.array([low, np.sqrt(low * high), high])
    records = []
    with (results / f"{event}_stations.tsv").open() as source:
        for station in csv.DictReader(source, delimiter="\t"):
            if station["fixed"] != "1":
                continue
            sid = station["station"]
            net, sta, loc, cha = sid.split(".")
            inv = read_inventory(cache / "stations" / (sid + ".xml")).select(
                network=net, station=sta, location=loc, channel=cha, time=origin
            )
            sensor = inv[0][0][0].sensor
            response = inv.get_response(
                sid, origin
            ).get_evalresp_response_for_frequencies(frequencies, output="VEL")
            phase = np.angle(response, deg=True)
            records.append(
                dict(
                    station=sid,
                    sensor=(sensor.description or sensor.model or "") if sensor else "",
                    phase_low_deg=round(phase[0], 2),
                    phase_center_deg=round(phase[1], 2),
                    phase_high_deg=round(phase[2], 2),
                    counts_per_velocity_high_over_low=round(
                        abs(response[-1] / response[0]), 4
                    ),
                )
            )
    table(results / f"{event}_instrument_phases.tsv", records)


def repeat_alignment(processed, sta, names, par, array):
    """Repeat the catalog SNR, MCCC, polarity, broadband onset and spacing tests."""
    low, band, broad, t0, dt, keep, reasons, snr, _ = processed
    global_array = array["kind"] == "global"
    ccmin = par["ccmin_global"] if global_array else par["ccmin"]
    windows = {k: par[k] for k in ("xc_win_lo", "xc_win_hi", "xc_maxlag")}
    windows.update(ccmin=ccmin, fmin=array["fmin"], fmax=array["fmax"])
    ali = bp_align.align_array(
        low,
        band,
        t0,
        dt,
        keep,
        windows,
        allow_flip=global_array,
        refine=not par["norefine"],
    )
    reasons = np.where(reasons != "", reasons, ali["reason"])
    shift, kept, _, onset = bp_align.check_first_arrivals(
        broad, t0, dt, ali["shift"], ali["pol"], ali["keep"], global_array
    )
    reasons[ali["keep"] & ~kept] = "ambiguous first P arrival"
    cc = bp_align.correlation_with_p_stack(
        band, t0, dt, shift, ali["pol"], kept, onset, global_array
    )
    passed = kept & (cc >= ccmin)
    reasons[kept & ~passed] = "low correlation with aligned P stack"
    used = bp_data.spaced_stations(
        sta["lat"], sta["lon"], names, passed, cc, snr, par["station_min_spacing_km"]
    )
    minimum = bp_params.MIN_ARRAY_STA_AFTER_CULL
    if par["automatic_station_spacing"] and used.sum() < minimum <= passed.sum():
        used = passed
    reasons[passed & ~used] = "interstation spacing"
    return dict(
        used=used,
        shift=shift,
        pol=ali["pol"],
        cc=cc,
        snr=snr,
        reason=reasons.astype(str),
        band=band,
    )


def prepare(event, work, results, repeats):
    folder, ev, par, array, cache = event_inputs(event)
    name = array["name"]
    work.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    ev["time"] = UTCDateTime(ev["time"])
    bp_params.SAMPLE_RATE = par["sample_rate"]
    # The stored catalog order also determines the reference sign for GSN.
    rows = [
        s.split()
        for s in (folder / f"stations_{name}.txt").read_text().splitlines()
        if s and not s.startswith("#")
    ]
    roster = {
        ".".join([r[0], r[1], "" if r[2] == "--" else r[2], r[3]]): r for r in rows
    }
    with bp.array_products(folder, name) as z:
        ids = z["used_id"]
        fixed_shift = dict(zip(ids, z["used_shift"]))
        spacing = array["station_min_spacing_km"]
        if event == "Wenchuan":
            scores = dict(
                station=ids,
                lat=z["used_lat"],
                lon=z["used_lon"],
                stack_cc=z["used_stack_cc"],
                snr=z["used_snr"],
            )
            spacing, selected = station_sets(scores, [70])[70]
            if selected.sum() != 70:
                # Integer-km steps can skip a count. Resolve the transition in
                # 0.05 km steps using the same correlation and SNR ranking.
                eligible = np.ones(len(ids), bool)
                for radius in np.arange(max(0, spacing - 5), spacing + 5.01, 0.05):
                    tried = bp_data.spaced_stations(
                        scores["lat"],
                        scores["lon"],
                        ids,
                        eligible,
                        scores["stack_cc"],
                        scores["snr"],
                        radius,
                    )
                    if tried.sum() == 70:
                        spacing, selected = round(radius, 2), tried
                        break
                else:
                    raise ValueError(
                        "No 70-station interval near the catalog spacing transition"
                    )
            candidates = list(ids[selected])
        else:
            candidates = list(roster)
        # The catalog saves the filtered BP-band traces after polarity reversal.
        catalog_waveforms = z["tr_bp"]
        catalog_start = float(z["tr_t0"])
    names = np.asarray(candidates)
    fixed = np.array([s in fixed_shift for s in names])
    shift0 = np.array([fixed_shift.get(s, np.nan) for s in names])
    pol0 = np.array([int(roster[s][10]) for s in names])

    if not all(
        (cache / fname).is_file()
        for fname in ("federated_channels.tsv", "selected_channels.tsv")
    ):
        raise FileNotFoundError(
            "The archived federated inventory and selected channels are required"
        )
    full, _ = bp_data.find_stations(
        ev, 30, 90, ["cached"], ["HHZ", "BHZ"], cache, available_only=True
    )
    index = {bp_data.station_id(full, i): i for i in range(len(full["net"]))}
    sta = bp_data.subset(full, [index[s] for s in names])
    sta["tt_p"] = np.interp(
        sta["dist"], *bp.tt_table(ev["depth"], par["ttmodel"], cache)
    )

    def preprocess(idx, velocity):
        return bp_data.preprocess(
            sta,
            idx,
            ev,
            cache,
            par["t_end"],
            array["fmin"],
            array["fmax"],
            par["snrmin"],
            first_band=(0.05, 0.25),
            correct_response=velocity,
        )

    # Load ObsPy's plugins before timing. Alternate which branch is timed first
    # on each pass. Timers include reading local files and all waveform filters.
    for mode in (True, False):
        preprocess([np.flatnonzero(fixed)[0]], mode)
    times, branches = [], {}
    for repeat in range(repeats):
        for velocity in (True, False) if repeat % 2 == 0 else (False, True):
            branch = "velocity" if velocity else "counts"
            start = perf_counter()
            processed = preprocess(np.arange(len(names)), velocity)
            elapsed = perf_counter() - start
            times.append(
                dict(
                    pair=repeat + 1,
                    branch=branch,
                    stations=len(names),
                    preprocess_s=round(elapsed, 6),
                )
            )
            if repeat == 0:
                branches[branch] = repeat_alignment(processed, sta, names, par, array)
                t0, dt = processed[3:5]
                print(
                    event,
                    branch,
                    "stations passing independent checks:",
                    branches[branch]["used"].sum(),
                    flush=True,
                )
    table(results / f"{event}_timing.tsv", times)
    vel, counts = branches["velocity"], branches["counts"]
    j = round((catalog_start - t0) / dt)
    rows = {s: i for i, s in enumerate(ids)}
    catalog = catalog_waveforms[[rows[s] for s in names[fixed]]]
    if not np.array_equal(
        catalog, vel["band"][fixed, j : j + catalog.shape[1]] * pol0[fixed, None]
    ):
        raise ValueError(
            "Corrected seismograms differ from the archived catalog traces"
        )
    if event == "Maule" and not (
        np.array_equal(fixed, vel["used"])
        and np.array_equal(vel["shift"][fixed], shift0[fixed])
        and np.array_equal(vel["pol"][fixed], pol0[fixed])
    ):
        raise ValueError("Corrected GSN alignment does not reproduce the catalog")
    if any(
        np.any(np.max(abs(d["band"][fixed]), axis=1) == 0) for d in branches.values()
    ):
        raise ValueError("A fixed-roster seismogram has no usable samples")
    cut = slice(round((-5 - t0) / dt), round((35 - t0) / dt) + 1)
    stations = []
    for i, sid in enumerate(names):
        v, c = (d["band"][i, cut] for d in (vel, counts))
        corr = np.corrcoef(v, c)[0, 1] if min(v.std(), c.std()) > 0 else np.nan
        row = dict(
            station=sid,
            lat=sta["lat"][i],
            lon=sta["lon"][i],
            distance_deg=round(sta["dist"][i], 5),
            azimuth_deg=round(sta["az"][i], 5),
            fixed=int(fixed[i]),
            fixed_shift_s=round(shift0[i], 5),
            fixed_sign=pol0[i] if fixed[i] else "",
            counts_velocity_CC=round(corr, 6),
        )
        for branch, d in branches.items():
            row.update(
                {
                    f"{branch}_{k}": v
                    for k, v in (
                        ("used", int(d["used"][i])),
                        ("shift_s", round(d["shift"][i], 5)),
                        ("sign", int(d["pol"][i])),
                        ("SNR", round(d["snr"][i], 4)),
                        ("stack_CC", round(d["cc"][i], 5)),
                        ("reason", "accepted" if d["used"][i] else d["reason"][i]),
                    )
                }
            )
        stations.append(row)
    table(results / f"{event}_stations.tsv", stations)
    instrument_phases(event, results)
    np.savez(
        work / f"{event}_traces.npz",
        names=names,
        lat=sta["lat"],
        lon=sta["lon"],
        fixed=fixed,
        fixed_shift=shift0,
        fixed_pol=pol0,
        t0=t0,
        dt=dt,
        spacing_km=spacing,
        **{
            b + "_" + k: d[k]
            for b, d in branches.items()
            for k in ("band", "used", "shift", "pol")
        },
    )
    print(
        event,
        "fixed aperture:",
        fixed.sum(),
        "; station spacing:",
        spacing,
        "km; archived corrected waveforms reproduced",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--events", nargs="+", choices=EVENTS, default=list(EVENTS))
    parser.add_argument("--repeats", type=int, default=4)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("At least one timing pair is required")
    for name in args.events:
        prepare(name, args.work, args.results, args.repeats)
