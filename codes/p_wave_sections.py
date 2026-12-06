"""Trace selection, display passband and time limits for first-P record sections."""

import csv
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import signal

import bp_align


def display_bands(broad, imaging, dt):
    """Return 10 Hz records for plotting. The saved broad records already have a 0.02 Hz high-pass."""
    ratio = Fraction(10 * float(dt)).limit_denominator(1000)

    def resample(records):
        return signal.resample_poly(
            records, ratio.numerator, ratio.denominator, axis=-1
        )

    broad = resample(broad)
    lowpass = signal.butter(4, 1.0, btype="lowpass", fs=10, output="sos")
    return signal.sosfiltfilt(lowpass, broad, axis=-1), resample(imaging), 0.1


def shifted_records(traces, t0, dt, shift, seconds):
    """Sample station i at time t + shift[i], retaining its observed polarity."""
    time = t0 + dt * np.arange(traces.shape[1])
    return np.array(
        [
            np.interp(seconds + lag, time, tr)
            for tr, lag in zip(traces, shift, strict=True)
        ]
    )


def normalize_rows(waves):
    peak = np.max(np.abs(waves), axis=1)
    return waves / np.where(peak > 0, peak, 1)[:, None]


def stack_cc(waves, t0, dt, shifts, onset, global_array=False):
    """Signed, zero-lag first-P correlation with the normalized stack of the other accepted stations."""
    n = len(shifts)
    return bp_align.correlation_with_p_stack(
        waves, t0, dt, shifts, np.ones(n), np.ones(n, bool), onset, global_array
    )


def correlation_comb(cc, maximum=10):
    """Choose stations nearest equally spaced CCC values, including the two extremes."""
    ordered = np.flatnonzero(np.isfinite(cc))
    ordered = ordered[np.argsort(cc[ordered], kind="stable")]
    if len(ordered) <= maximum:
        return ordered
    values = cc[ordered]
    if values[-1] == values[0]:
        return ordered[np.rint(np.linspace(0, len(ordered) - 1, maximum)).astype(int)]
    targets = np.linspace(values[0], values[-1], maximum)
    selected = [0]
    for j, target in enumerate(targets[1:-1], 1):
        lo, hi = selected[-1] + 1, len(ordered) - (maximum - j) + 1
        selected.append(lo + int(np.argmin(abs(values[lo:hi] - target))))
    return ordered[[*selected, len(ordered) - 1]]


def distance_comb(distances, maximum=24):
    """Keep the epicentral-distance range and leave space between drawn seismograms."""
    ordered = np.argsort(distances, kind="stable")
    if len(ordered) == 1:
        return ordered
    spread = np.ptp(distances)
    if spread == 0:
        return ordered[:1]
    gap = spread / (maximum - 1)
    selected = [ordered[0]]
    for i in ordered[1:-1]:
        if (
            distances[i] - distances[selected[-1]] >= gap
            and distances[ordered[-1]] - distances[i] >= gap
        ):
            selected.append(i)
    return np.array([*selected, ordered[-1]])


def display_end(broad, t0, dt, shifts, signal_end):
    """Extend +30 s when the first 30 s contain less than half the eventual signed stack peak."""
    last = min(signal_end, t0 + dt * (broad.shape[1] - 1) - max(0, max(shifts)))
    if last <= 30:
        return max(1, int(np.floor(last)))
    seconds = np.arange(0, last, max(dt, 0.2))
    stack = np.abs(
        normalize_rows(shifted_records(broad, t0, dt, shifts, seconds)).mean(axis=0)
    )
    hits = np.flatnonzero(stack >= 0.5 * stack.max())
    if not hits.size or seconds[hits[0]] <= 30:
        return 30
    return min(int(np.floor(last)), int(15 * np.ceil((seconds[hits[0]] + 8) / 15)))


def station_rows(path):
    """Read the native BP station table, including the rejected stations."""
    with path.open() as source:
        header = next(source).lstrip("#").split()
        return [dict(zip(header, line.split())) for line in source if line.strip()]


def load_records(path):
    """Read accepted seismograms and geometry only, including from older full-grid archives."""
    path = Path(path)
    with np.load(path, allow_pickle=False) as f:
        records = {
            k: f[k]
            for k in (
                "tr_bb",
                "tr_bp",
                "tr_dt",
                "tr_t0",
                "used_shift",
                "used_dist",
                "used_az",
                "all_keep",
                "all_az",
                "all_dist",
            )
        }
        if "used_id" in f:
            records["used_id"] = f["used_id"]
            return records

    # Early full-grid files kept station names in the adjacent text table.
    array = path.stem.split("_", 1)[1]
    rows = [r for r in station_rows(path.with_name(f"stations_{array}.txt")) if r["USED"] == "1"]
    distance = np.array([float(row["DIST"]) for row in rows])
    if distance.shape != records["used_dist"].shape or not np.allclose(
        distance, records["used_dist"], rtol=0, atol=0.001
    ):
        raise ValueError(f"{path.name}: stored traces and station table disagree in distance or order")
    records["used_id"] = np.array([
        ".".join((r["NET"], r["STA"], r["LOC"].replace("--", ""), r["CHA"])) for r in rows
    ])
    return records


def catalog_records(directory, array, event, par, *, full_record=False, data_dir=None):
    """Rebuild accepted vertical P records locally after the catalog releases its plot files.

    The published station table fixes identity, polarity and correction. Use
    the precise coordinates from the frozen channel inventory when available.
    An existing first-P review supplies the correction to 0.00001 s when it
    agrees with the event's station table at its printed 0.01 s precision.
    """
    from obspy import UTCDateTime
    import bp_data
    import bp_stack

    directory = Path(directory).resolve()
    project = directory.parent.parent.parent
    cache = Path(data_dir) if data_dir else project / "data" / "backprojection" / directory.name
    inventory = cache / "federated_channels.tsv"
    if not inventory.is_file() and not (cache / "local").is_dir():
        raise FileNotFoundError(
            f"Missing local catalog channel inventory for {directory.name}"
        )

    event = dict(event, time=UTCDateTime(event["time"]))
    table = directory / ("stations_" + array["name"] + ".txt")
    rows = station_rows(table)
    accepted = np.array([r["USED"] == "1" for r in rows])
    used = [r for r, keep in zip(rows, accepted, strict=True) if keep]
    if not used:
        raise ValueError(f"No accepted stations in {table.name}")
    sta = {
        key.lower(): np.array([r[key] for r in used])
        for key in ("NET", "STA", "LOC", "CHA")
    }
    sta["loc"][sta["loc"] == "--"] = ""
    sta["client"] = np.array([r["CLIENT"] for r in used])
    ids = [bp_data.station_id(sta, i) for i in range(len(used))]

    coordinates = {}
    for source in (inventory, cache / "selected_channels.tsv"):
        if source.is_file():
            with source.open() as f:
                for r in csv.DictReader(f, delimiter="	"):
                    loc = "" if r["loc"] == "--" else r["loc"]
                    coordinates[".".join([r["net"], r["sta"], loc, r["cha"]])] = (
                        float(r["lat"]),
                        float(r["lon"]),
                    )
    lat, lon = np.array(
        [
            coordinates.get(sid, (float(r["LAT"]), float(r["LON"])))
            for sid, r in zip(ids, used, strict=True)
        ]
    ).T
    distance, az = bp_stack.dist_az(event["lat"], event["lon"], lat, lon)
    sta["tt_p"] = np.interp(
        distance, *bp_stack.tt_table(event["depth"], par.get("ttmodel", "iasp91"), cache_dir=str(cache))
    )
    _, band, broad, t0, dt, passed, reason, _, _ = bp_data.preprocess(
        sta,
        np.arange(len(used)),
        event,
        str(cache),
        par["t_end"],
        array["fmin"],
        array["fmax"],
        0.0,
        sample_rate=par.get("sample_rate", 50.0),
    )
    if not passed.all():
        bad = next(i for i, v in enumerate(passed) if not v)
        raise ValueError(
            f"Cannot reconstruct {ids[bad]} from local observations: {reason[bad]}"
        )
    shifts = np.array([float(r["SHIFT"]) for r in used])
    review = (
        Path(__file__).resolve().parents[1]
        / "validation/mccc-review/stations"
        / (directory.name + ".tsv")
    )
    if "mccc_shifts_s" in array:
        shifts = np.array([array["mccc_shifts_s"][sid] for sid in ids])
    elif review.is_file():
        with review.open() as f:
            measured = {
                r["station"]: float(r["production_shift_s"])
                for r in csv.DictReader(f, delimiter="	")
                if r["array"] == array["name"]
            }
        if measured.keys() == set(ids):
            precise = np.array([measured[s] for s in ids])
            if np.all(abs(precise - shifts) <= 0.00501):
                shifts = precise
    pol = np.array([int(r["POL"]) for r in used])[:, None]
    # Match the stored trace interval used by the original figure and MUSIC.
    i = round((-30.0 - t0) / dt)
    j = round((min(par["t_end"], 200.0) + 20.0 - t0) / dt)
    if full_record:
        i, j = 0, band.shape[1]
    return dict(
        tr_bb=broad[:, i:j] * pol,
        tr_bp=band[:, i:j] * pol,
        tr_t0=t0 + i * dt,
        tr_dt=dt,
        used_id=np.array(ids),
        used_lat=lat,
        used_lon=lon,
        used_shift=shifts,
        used_dist=distance,
        used_az=az,
        all_keep=accepted,
        all_dist=np.array([float(r["DIST"]) for r in rows]),
        all_az=np.array([float(r["AZ"]) for r in rows]),
    )
