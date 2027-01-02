"""Measure and test an aftershock slowness calibration for a mainshock array.

Cross-correlate the first P pulse of each smaller earthquake. Subtract the
mainshock's measured station statics and locate that pulse with ordinary P
times at the independently reported depth. The differences between apparent
and catalog epicenters give the station slowness corrections of Meng et al.
(2016). Locate each withheld earthquake again using only the other earthquakes
to fit the correction. All location tests use the observed differential times.
"""

import argparse
import csv
import errno
import json
import os
import shutil
from datetime import timedelta
from io import StringIO
from pathlib import Path

import bp_align
import bp_data
import bp_stack
import numpy as np
import sebp
from federated import Cache, atomic, exclusive
from fit_sebp import fit
from obspy import UTCDateTime
from requests import RequestException
from scipy.optimize import least_squares

ORIGIN_SELECTION = "independent-origin-search-and-shared-records-v3"
COMCAT = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def read_rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def table(path, keys, rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, keys, delimiter="\t", lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    atomic(path, buf.getvalue().encode())


def distributed(lat, lon, count, start=0):
    """Spread the retained stations or calibration earthquakes over their full aperture."""
    chosen = [start]
    nearest = np.full(len(lat), np.inf)
    while len(chosen) < min(count, len(lat)):
        last = chosen[-1]
        nearest = np.minimum(nearest, bp_stack.dist_az(lat[last], lon[last], lat, lon)[0])
        nearest[chosen] = -1
        chosen.append(int(nearest.argmax()))
    return chosen


def candidates(ev, root, cache, period="both", maximum_events=12, radius_km=None):
    """Choose similar-depth earthquakes distributed around the mainshock from ComCat.

    Before-only uses records available at the mainshock origin. Keep a separate
    search on either side so that a productive aftershock sequence cannot bury
    all earlier events under a limit on the number of catalog rows.
    """
    path = root / "candidate_origins.tsv"
    t = UTCDateTime(ev["time"]).datetime
    radius = float(np.clip(100 * 10 ** (0.5 * (ev["mag"] - 7.3)), 90, 550)) if radius_km is None else radius_km
    span = max(20, .15 * ev["depth"])
    query = dict(format="csv", eventtype="earthquake", latitude=ev["lat"],
                 longitude=ev["lon"], maxradiuskm=round(radius), minmagnitude=5.,
                 maxmagnitude=6.2, mindepth=max(0, ev["depth"]-span),
                 maxdepth=ev["depth"]+span, orderby="magnitude", limit=max(100, 4 * maximum_events))
    limits = {"prior": (t-timedelta(days=5*365),t-timedelta(seconds=1)),
              "after": (t+timedelta(hours=2),t+timedelta(days=90))}
    intervals = list(limits) if period == "both" else [period]
    selection = root / "origin_query.tsv"
    parameters = {**query, "period":period, "origin":t.isoformat(),
                  "lookback_days":5*365, "after_days":90, "maximum_events":maximum_events}
    query_rows = [dict(parameter=k,value=str(v)) for k,v in sorted(parameters.items())]
    fields = ("id","time","latitude","longitude","depth","mag","horizontalError","status","period")
    used = root / "origins_used_offline.tsv"
    survey = root / "origin_search_coverage.tsv"
    if path.is_file() and selection.is_file() and read_rows(selection)==query_rows:
        used.unlink(missing_ok=True)
        survey.unlink(missing_ok=True)
        return read_rows(path)
    unique = {}
    coverage = []
    partial = False
    for side in intervals:
        first,last=limits[side]
        params={**query, "starttime":first.isoformat(), "endtime":last.isoformat()}
        try:
            body=cache.fetch(COMCAT,params=params,kind="event",optional=True)
            matches = csv.DictReader(StringIO(body.decode()))
            source = "ComCat search"
        except (FileNotFoundError, RequestException):
            if not cache.offline:
                raise
            # Older runs saved aftershocks alone. A missing earlier ComCat search
            # must not discard those observed earthquakes. Recheck their eligibility.
            partial = True
            matches = read_rows(path) if path.is_file() else []
            source = "Previously selected earthquakes on disk"
        count = 0
        for row in matches:
            if not row.get("id") or row.get("status")!="reviewed" or not row.get("depth"):
                continue
            if not first <= UTCDateTime(row["time"]).datetime <= last:
                continue
            if not (query["mindepth"] <= float(row["depth"]) <= query["maxdepth"]
                    and query["minmagnitude"] <= float(row["mag"]) <= query["maxmagnitude"]):
                continue
            if source != "ComCat search":
                degrees = bp_stack.dist_az(ev["lat"], ev["lon"], float(row["latitude"]), float(row["longitude"]))[0]
                if degrees * bp_stack.KM_PER_DEG > query["maxradiuskm"]:
                    continue
            row["period"]=side
            unique[row["id"]]=row
            count += 1
        coverage.append(dict(period=side, source=source, eligible=count))
    rows=sorted(unique.values(),key=lambda r:(-float(r["mag"]),r["id"]))
    if len(rows)>maximum_events:
        lat,lon=np.array([[float(r["latitude"]),float(r["longitude"])] for r in rows]).T
        rows=[rows[i] for i in distributed(lat,lon,maximum_events)]
    if partial:
        # Keep the original selection and its query together. A later online
        # run can still complete the missing side of the catalog search.
        table(used,fields,rows)
        table(survey,("period","source","eligible"),coverage)
    else:
        table(path,fields,rows)
        table(selection,("parameter","value"),query_rows)
        used.unlink(missing_ok=True)
        survey.unlink(missing_ok=True)
    return rows


def station_roster(source, array):
    path = source / ("stations_" + array + ".txt")
    rows = []
    with path.open() as stream:
        header = stream.readline().lstrip("#").split()
        for line in stream:
            r = dict(zip(header, line.split()))
            if r["USED"] == "1":
                sid = ".".join((r["NET"], r["STA"], r["LOC"].replace("--", ""), r["CHA"]))
                rows.append(
                    dict(
                        station=sid,
                        latitude=float(r["LAT"]),
                        longitude=float(r["LON"]),
                        main_shift_s=float(r["SHIFT"]),
                        first_P_CCC=float(r["CC_LO"]),
                    )
                )
    return rows


def observations(ev, directory, ids, data_cache, model_cache, offline, other_archives=()):
    """Intersect a fresh federated inventory with mainshock channels before fetching P windows."""
    directory.mkdir(parents=True, exist_ok=True)
    saved = directory / "all_routes"
    saved.mkdir(exist_ok=True)
    cache = Cache(data_cache, offline=offline, event=ev["id"])
    travel = bp_stack.tt_table(ev["depth"], cache_dir=model_cache)
    inventories = [saved]
    if offline:
        # The same M5 earthquake can calibrate two mainshocks. Reuse its
        # original waveform and response together, matched by complete SEED ID.
        for other in other_archives:
            inventories.append(other / "all_routes")
            for station in ids:
                pair = (Path("waveforms") / (station + ".mseed"), Path("stations") / (station + ".xml"))
                if not all((other / path).is_file() for path in pair):
                    continue
                for path in pair:
                    target = directory / path
                    if not target.exists():
                        target.parent.mkdir(exist_ok=True)
                        try:
                            os.link(other / path, target)
                        except OSError as exc:
                            if exc.errno != errno.EXDEV:
                                raise
                            shutil.copyfile(other / path, target)
        if not any((folder / "federated_channels.tsv").is_file() for folder in inventories):
            raise FileNotFoundError("No local station inventory for this calibration earthquake")
    else:
        cache.verify_earthscope()
        bp_data.find_stations(ev, 30, 90, True, ("HHZ", "BHZ"), saved, cache=cache)
        bp_data.alternative_routes(ev, saved, cache)
    for name in ("federated_channels.tsv", "alternative_routes.tsv"):
        keys = ("net", "sta", "loc", "cha", "lat", "lon", "provider")
        wanted = []
        seen = set()
        for folder in inventories:
            path = folder / name
            for row in read_rows(path) if path.is_file() else []:
                sid = ".".join((row["net"], row["sta"], row["loc"].replace("--", ""), row["cha"]))
                identity = (sid, row["provider"])
                if sid in ids and identity not in seen:
                    wanted.append(row)
                    seen.add(identity)
        table(directory / name, keys, wanted)
    # Acquisition checks both continuous P and StationXML coverage at the aftershock epoch.
    from contextlib import nullcontext

    # A live aftershock request takes one of the host's download turns, like a mainshock.
    turn = nullcontext() if offline else cache.run.queue.download_turn(cache.run)
    try:
        with turn:
            bp_data.acquire_observations(
                ev, 30, 90, ("HHZ", "BHZ"), directory, travel, 10.0, cache, cache_only=offline
            )
    finally:
        cache.write_receipts(directory)
    sta, _ = bp_data.find_stations(
        ev, 30, 90, True, ("HHZ", "BHZ"), directory, cache=cache, available_only=True
    )
    sta["tt_p"] = np.interp(sta["dist"], *travel)
    return sta, travel


def measure(sta, ev, directory, anchor, band, global_array):
    """Measure P times on the same channels used to determine mainshock station statics."""
    lookup = {r["station"]: r for r in anchor}
    idx = [i for i in range(len(sta["lat"])) if bp_data.station_id(sta, i) in lookup]
    counts = dict(
        aftershock=ev["id"],
        reference_stations=len(anchor),
        records=len(idx),
        passing_SNR=0,
        passing_MCCC=0,
        consistent_first_P=0,
        passing_stack_CCC=0,
    )
    if len(idx) < 8:
        return [], counts
    lo, hi, broad, t0, dt, keep, _, snr, _ = bp_data.preprocess(
        sta, np.array(idx), ev, directory, 10.0, *band, 2.0, sample_rate=25.0
    )
    win = 10 / band[1]
    par = dict(
        xc_win_lo=max(15.0, win),
        xc_win_hi=max(6.0, win / 2),
        xc_maxlag=5.0,
        ccmin=0.50 if global_array else 0.55,
        fmin=band[0],
        fmax=band[1],
    )
    shifts = bp_align.align_array(lo, hi, t0, dt, keep, par, global_array)
    counts.update(passing_SNR=int(keep.sum()), passing_MCCC=int(shifts["keep"].sum()))
    arrival, good, _, onset = bp_align.check_first_arrivals(
        broad, t0, dt, shifts["shift"], shifts["pol"], shifts["keep"], global_array
    )
    counts["consistent_first_P"] = int(good.sum())
    # Confirm the early pulse remains coherent in the imaging band after the low-band alignment.
    ccc = bp_align.correlation_with_p_stack(
        hi, t0, dt, arrival, shifts["pol"], good, onset, global_array
    )
    rows = []
    for j in np.flatnonzero(good & (ccc >= 0.6)):
        i = idx[j]
        sid = bp_data.station_id(sta, i)
        residual = float(arrival[j]) - lookup[sid]["main_shift_s"]
        rows.append(
            dict(
                station=sid,
                latitude=sta["lat"][i],
                longitude=sta["lon"][i],
                observed_P_s=sta["tt_p"][i] + residual,
                main_shift_s=lookup[sid]["main_shift_s"],
                aftershock_shift_s=arrival[j],
                CCC=ccc[j],
                SNR=snr[j],
            )
        )
    counts["passing_stack_CCC"] = len(rows)
    return rows, counts


def locate(origin, observed, travel, correction=None):
    """Locate one first-P pulse from relative arrival times at fixed depth. Origin time is free."""
    lat, lon, arrivals = np.array(
        [[float(r[k]) for k in ("latitude", "longitude", "observed_P_s")] for r in observed]
    ).T
    if correction:
        center, lookup = correction
        coeff = np.array([lookup[r["station"]] for r in observed])

    def position(xy):
        return bp_stack.point_at(
            float(origin["latitude"]),
            float(origin["longitude"]),
            np.hypot(*xy) / bp_stack.KM_PER_DEG,
            np.degrees(np.arctan2(*xy)),
        )

    def residual(xy):
        y, x = position(xy)
        d = bp_stack.dist_az(y, x, lat, lon)[0]
        times = np.interp(d, *travel)[None, :]
        if correction:
            sebp.correct(times, np.array([y]), np.array([x]), center, coeff)
        err = times[0] - arrivals
        return err - err.mean()

    result = least_squares(
        residual, [0.0, 0.0], bounds=(-150.0, 150.0), diff_step=0.001, loss="soft_l1", f_scale=0.20
    )
    if not result.success or np.linalg.matrix_rank(result.jac) != 2:
        raise ValueError("Differential P times do not resolve two horizontal coordinates")
    # A narrow array can fit times while constraining only one direction. A
    # 0.1 s picking uncertainty is a lower bound when this residual is very small.
    sigma = max(0.1, 1.4826 * np.median(np.abs(result.fun - np.median(result.fun))))
    if sigma / np.linalg.svd(result.jac, compute_uv=False)[-1] > 20:
        raise ValueError(
            "Differential P times do not resolve the weaker horizontal direction within 20 km"
        )
    y, x = position(result.x)
    return float(y), float(x), float(np.hypot(*result.x)), int(max(abs(result.x)) > 149.5)


def validate(event, array, roster, band, records, directory, model_cache):
    """Withhold an entire earthquake, including every P time recorded for it."""
    # The coefficient table is written last. A failed remeasurement must not
    # leave an earlier set of coefficients beside the new location evidence.
    for name in ("sebp.tsv", "withheld.tsv", "locations.tsv", "calibration_period.txt"):
        (directory / name).unlink(missing_ok=True)
    pairs = []
    quality = []
    for origin, picks, travel in records:
        audit = dict(event=origin["id"], coherent_first_P=len(picks), result="", location_error_km="")
        quality.append(audit)
        if len(picks) < 8:
            audit["result"] = "Fewer than eight accepted first P arrivals"
            continue
        try:
            y, x, error, edge = locate(origin, picks, travel)
        except ValueError as exc:
            if "do not resolve" in str(exc):
                audit["result"] = str(exc)
                continue
            raise
        audit["location_error_km"] = error
        audit["result"] = "Reached search boundary" if edge else "Used in location test"
        if not edge:
            pairs.append(
                dict(
                    event=origin["id"],
                    apparent_lat=y,
                    apparent_lon=x,
                    catalog_lat=origin["latitude"],
                    catalog_lon=origin["longitude"],
                    depth_km=origin["depth"],
                    uncorrected_offset_km=error,
                )
            )
    table(directory / "location_quality.tsv", ("event", "coherent_first_P", "location_error_km", "result"), quality)
    if pairs:
        table(directory / "locations.tsv", tuple(pairs[0]), pairs)
    if len(pairs) < 4:
        return f"Usable relative P times for {len(pairs)} of {len(records)} nearby earthquakes. At least four locations are needed to test a correction."
    data = {o["id"]: (o, picks, t) for o, picks, t in records}
    ids = [r["station"] for r in roster]
    holdouts = []
    for held in pairs:
        train = [r for r in pairs if r is not held]
        center, coeff, design, _ = fit(
            train, roster, float(held["depth_km"]), None, cache=model_cache
        )
        # Nearly collinear epicenters constrain only one horizontal slowness gradient.
        if np.linalg.cond(design[:, 1:]) > 30:
            return "Withholding one earthquake leaves a nearly collinear calibration geometry"
        o, picks, travel = data[held["event"]]
        y, x, err, edge = locate(o, picks, travel, (center, dict(zip(ids, coeff, strict=True))))
        holdouts.append(
            dict(
                withheld_event=held["event"],
                stations=len(picks),
                training_events=len(train),
                catalog_horizontal_error_km=o.get("horizontalError", ""),
                uncorrected_offset_km=held["uncorrected_offset_km"],
                withheld_corrected_offset_km=err,
                predicted_lat=y,
                predicted_lon=x,
                search_boundary=edge,
            )
        )
    table(directory / "withheld.tsv", tuple(holdouts[0]), holdouts)
    center, coeff, _, _ = fit(pairs, roster, float(pairs[0]["depth_km"]), None, cache=model_cache)
    rows = [
        dict(zip(sebp.COLUMNS, [event, array, sid, *center, *c], strict=True))
        for sid, c in zip(ids, coeff, strict=True)
    ]
    atomic(directory / "band.tsv", f"{band[0]}\t{band[1]}\n".encode())
    table(directory / "sebp.tsv", sebp.COLUMNS, rows)
    _, reason = sebp.tested_table(event, array, ids, band, directory.parent.parent)
    return reason


def run(sources, output, data_cache, offline=False, remeasure=False, period="both", *,
        maximum_events=12, maximum_stations=100, selected_arrays=(), radius_km=None):
    if maximum_events < 4 or maximum_stations < 8:
        raise ValueError("At least four candidate earthquakes and eight stations are needed")
    states = []
    for directory in sources:
        path = directory / "alignment.json"
        states.append(
            (
                directory,
                json.loads(
                    (path if path.is_file() else directory / "render-state.json").read_text()
                ),
            )
        )
    main = states[0][1]["ev"]
    event = main["id"]
    root = output / event
    root.mkdir(parents=True, exist_ok=True)
    models = output / "travel_times"
    receipts = []
    with exclusive(root / "selection.lock"):
        arrays = {}
        for directory, state in states:
            if state["ev"]["id"] != event:
                raise ValueError("Aftershock calibration received two different mainshocks")
            for a in state["arrays"]:
                if a.get("dropped") or a["kind"] == "combined":
                    continue
                array = a["name"]
                if selected_arrays and array not in selected_arrays:
                    continue
                dest = root / array
                dest.mkdir(exist_ok=True)
                roster = station_roster(directory, array)
                shifts = a.get("mccc_shifts_s", {})
                for station in roster:
                    station["main_shift_s"] = shifts.get(
                        station["station"], station["main_shift_s"]
                    )
                ids = [r["station"] for r in roster]
                band = (a["fmin"], a["fmax"])
                table(dest / "measurement_band.tsv", ("low_Hz", "high_Hz"),
                      [dict(low_Hz=band[0], high_Hz=band[1])])
                existing, note = sebp.tested_table(event, array, ids, band, output, allow_transfer=period=="both")
                if existing and period != "both":
                    selected_period = dest / "calibration_period.txt"
                    if not selected_period.is_file() or selected_period.read_text().strip() != period:
                        existing = None
                        (dest / "sebp.tsv").unlink(missing_ok=True)
                if existing and not remeasure:
                    receipts.append((array, note))
                    continue
                lat, lon = np.array([[r["latitude"], r["longitude"]] for r in roster]).T
                anchor = [
                    roster[i]
                    for i in distributed(
                        lat, lon, maximum_stations, int(np.argmax([r["first_P_CCC"] for r in roster]))
                    )
                ]
                table(dest / "mainshock_stations.tsv", tuple(anchor[0]), anchor)
                arrays[array] = (roster, anchor, band, a["kind"] == "global", dest)
        if arrays:
            cache = Cache(data_cache, offline=offline, event=event + "-aftershock-origins")
            try:
                if not offline:
                    cache.verify_earthscope()
                origins = candidates(main, root, cache, period, maximum_events, radius_km)
            except (FileNotFoundError, RequestException) as exc:
                reason = ("No archived list of nearby earthquakes for this event." if offline
                          else "The earthquake catalog did not return the nearby events.")
                origins = []
            else:
                # A regional catalog can place a shallow hypocenter above sea level.
                # iasp91 begins at zero depth. Keep the published depth in the roster
                # and record its exclusion before computing any predicted P arrivals.
                for origin in origins:
                    if float(origin["depth"]) < 0:
                        receipts.append((origin["id"], "Catalog depth above the iasp91 surface"))
                origins = [origin for origin in origins if float(origin["depth"]) >= 0]
                reason = f"{len(origins)} eligible nearby earthquakes"
                coverage = root / "origin_search_coverage.tsv"
                if coverage.is_file():
                    available = ", ".join(f"{v['period']} {v['eligible']} ({v['source']})" for v in read_rows(coverage))
                    receipts.append(("Nearby earthquake search", available))
                    reason += " in the available archived records"
            selected = {r["station"] for _, anchor, *_ in arrays.values() for r in anchor}
            records = {name: [] for name in arrays}
            selection_counts = {name: [] for name in arrays}
            other_records = {}
            if offline and len(origins) >= 4:
                wanted_ids = {o["id"] for o in origins}
                for path in output.glob("*/observations/*/all_routes/federated_channels.tsv"):
                    source = path.parents[1]
                    if source.name in wanted_ids and source.parent.parent != root:
                        other_records.setdefault(source.name, []).append(source)
            for origin in origins if len(origins) >= 4 else []:
                ev = dict(
                    id=origin["id"],
                    time=UTCDateTime(origin["time"]),
                    lat=float(origin["latitude"]),
                    lon=float(origin["longitude"]),
                    depth=float(origin["depth"]),
                    mag=float(origin["mag"]),
                )
                directory = root / "observations" / ev["id"]
                try:
                    sta, travel = observations(ev, directory, selected, data_cache, models, offline,
                                               sorted(other_records.get(ev["id"], [])))
                except (FileNotFoundError, RequestException) as exc:
                    receipts.append(
                        (ev["id"], "Earthquake records unavailable (" + type(exc).__name__ + ")")
                    )
                    continue
                for name, (_, anchor, band, world, dest) in arrays.items():
                    picks, counts = measure(sta, ev, directory, anchor, band, world)
                    selection_counts[name].append(counts)
                    if picks:
                        table(dest / (ev["id"] + "_P.tsv"), tuple(picks[0]), picks)
                    records[name].append((origin, picks, travel))
            for name, (roster, _, band, _, dest) in arrays.items():
                # A shorter candidate list must not leave old picks or location
                # tests beside the earthquakes examined in this run.
                measured = {str(origin["id"]) for origin, picks, _ in records[name] if picks}
                for old in dest.glob("*_P.tsv"):
                    if old.name[:-6] not in measured:
                        old.unlink()
                if selection_counts[name]:
                    table(
                        dest / "aftershock_selection.tsv",
                        tuple(selection_counts[name][0]),
                        selection_counts[name],
                    )
                else:
                    (dest / "aftershock_selection.tsv").unlink(missing_ok=True)
                if len(origins) >= 4:
                    try:
                        note = validate(event, name, roster, band, records[name], dest, models)
                        if (dest / "sebp.tsv").is_file():
                            atomic(dest / "calibration_period.txt", (period + "\n").encode())
                    except ValueError as exc:
                        if not any(
                            s in str(exc) for s in ("do not constrain", "do not resolve", "outside")
                        ):
                            raise
                        note = str(exc)
                else:
                    for filename in ("sebp.tsv", "band.tsv", "withheld.tsv", "locations.tsv", "location_quality.tsv", "calibration_period.txt"):
                        (dest / filename).unlink(missing_ok=True)
                    note = reason
                receipts.append((name, note))
        table(
            root / "assessment.tsv",
            ("array_or_aftershock", "assessment"),
            [dict(array_or_aftershock=n, assessment=s) for n, s in receipts],
        )
    return receipts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", nargs="+", type=Path, help="mainshock alignment or render-state directories"
    )
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--data-cache", required=True, type=Path, help="shared federated HTTP cache"
    )
    parser.add_argument("--offline", action="store_true")
    parser.add_argument(
        "--remeasure",
        action="store_true",
        help="repeat the first-P measurements on cached aftershocks",
    )
    parser.add_argument("--calibrators", choices=("prior","after","both"), default="both")
    parser.add_argument("--maximum-events", type=int, default=12)
    parser.add_argument("--maximum-stations", type=int, default=100)
    parser.add_argument("--array", action="append", default=[], help="Repeat to measure selected arrays")
    parser.add_argument("--radius-km", type=float, help="Search radius around the mainshock epicenter")
    args = parser.parse_args()
    for name, result in run(args.source, args.out, args.data_cache, args.offline, args.remeasure, args.calibrators,
                            maximum_events=args.maximum_events, maximum_stations=args.maximum_stations,
                            selected_arrays=args.array, radius_km=args.radius_km):
        print(name, result)
