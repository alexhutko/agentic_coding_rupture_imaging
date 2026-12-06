"""Test P travel-time and map corrections with independently located nearby earthquakes.

Each calibration earthquake is imaged on its observed first P using mainshock
station statics. Hold one entire earthquake out before fitting any correction or
identifying a suspect calibration location. All distances are horizontal kilometres.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

import bp_data
import bp_stack
import sebp
from calibrate_aftershocks import read_rows, table
from compare_imaging import spectral_fields
from fit_sebp import fit

METHODS = ("BP", "MUSIC")
BAND = (0.25, 1.0)
LENGTHS = (50.0, 100.0)
GRID_KM = 2.0


def position(lat, lon, center):
    """East and north offsets from the mainshock, on the travel-time sphere."""
    distance, az = bp_stack.dist_az(*center, lat, lon)
    a = np.radians(az)
    return np.stack(
        (
            distance * bp_stack.KM_PER_DEG * np.sin(a),
            distance * bp_stack.KM_PER_DEG * np.cos(a),
        ),
        axis=-1,
    )


def geographic(xy, center):
    xy = np.asarray(xy)
    return bp_stack.point_at(
        *center,
        np.linalg.norm(xy, axis=-1) / bp_stack.KM_PER_DEG,
        np.degrees(np.arctan2(xy[..., 0], xy[..., 1])),
    )


def local_offsets(points, offsets, targets, width):
    """Average nearby displacement vectors with a Gaussian kernel.

    Require three calibration earthquakes within one bandwidth. Return missing
    values outside that support. Coordinates are apparent (uncorrected) locations.
    """
    targets = np.atleast_2d(targets)
    if len(points) < 3:
        return np.full((len(targets), 2), np.nan)
    distances = cdist(targets, points)
    weights = np.exp(-0.5 * (distances / width) ** 2)
    answer = weights @ offsets / np.maximum(weights.sum(axis=1, keepdims=True), 1e-30)
    answer[(distances <= width).sum(axis=1) < 3] = np.nan
    return answer


def training_set(app, catalog):
    """Identify inconsistent vectors using the other training earthquakes only.

    Each vector is compared with the median of its three nearest neighbours.
    Use a 10 km floor and three scaled median absolute deviations. Fewer than
    six earthquakes do not give a stable estimate of the scatter.
    """
    count = len(app)
    if count < 6:
        return np.arange(count)
    offsets = catalog - app
    distances = cdist(app, app)
    np.fill_diagonal(distances, np.inf)
    nearest = distances.argsort(axis=1)[:, :3]
    disagreement = np.linalg.norm(offsets - np.median(offsets[nearest], axis=1), axis=1)
    med = np.median(disagreement)
    cutoff = max(10.0, med + 3 * 1.4826 * np.median(abs(disagreement - med)))
    return np.flatnonzero(disagreement <= cutoff)


def smoothing_length(app, catalog):
    """Select 50 or 100 km on identical, independently predicted training locations."""
    if len(app) < 5:
        return 100.0
    errors = []
    for i in range(len(app)):
        use = np.arange(len(app)) != i
        residual = catalog[use] - app[use]
        row = [
            np.linalg.norm(
                app[i] + local_offsets(app[use], residual, app[i], h)[0] - catalog[i]
            )
            for h in LENGTHS
        ]
        if np.isfinite(row).all():
            errors.append(row)
    if len(errors) < 3:
        return 100.0
    return LENGTHS[int(np.argmin(np.median(errors, axis=0)))]


def observed_first_p(origin, picks, folder, model_cache):
    """Keep the first-P quality decisions, then image the actual velocity seismograms.

    The calibration earthquake's MCCC shifts select coherent records and the
    normalization window. Only the mainshock statics enter the imaging delays.
    Applying the earthquake's own MCCC shifts here would align it at its catalog epicenter.
    """
    from obspy import UTCDateTime

    y, x, depth = (float(origin[k]) for k in ("latitude", "longitude", "depth"))
    ev = dict(
        id=origin["id"], lat=y, lon=x, depth=depth, time=UTCDateTime(origin["time"])
    )
    travel = bp_stack.tt_table(depth, cache_dir=model_cache)
    sta, _ = bp_data.find_stations(
        ev, 30, 90, True, ("HHZ", "BHZ"), folder, available_only=True
    )
    sta["tt_p"] = np.interp(sta["dist"], *travel)
    ids = {bp_data.station_id(sta, i): i for i in range(len(sta["lat"]))}
    idx = np.array([ids[v["station"]] for v in picks])
    _, traces, _, t0, dt, keep, *_ = bp_data.preprocess(
        sta, idx, ev, folder, 10.0, *BAND, 2.0, sample_rate=50.0
    )
    if not keep.all():
        raise ValueError("The archived accepted station list did not reproduce")
    time = t0 + dt * np.arange(traces.shape[1])
    for trace, row in zip(traces, picks, strict=True):
        center = float(row["aftershock_shift_s"])
        window = (time >= center - 2) & (time <= center + 8)
        trace /= max(1e-30, np.max(abs(trace[window])))
    lat, lon = sta["lat"][idx], sta["lon"][idx]
    weight = bp_stack.station_weights(lat, lon, 250.0)
    # A 200 km wide search is centered on the catalog location. Reject boundary peaks.
    axis = np.arange(-100, 101, GRID_KM)
    east, north = np.meshgrid(axis, axis)
    grid_lat, grid_lon = geographic(
        np.column_stack((east.ravel(), north.ravel())), (y, x)
    )
    delay, _, _ = bp_stack.time_shifts(grid_lat, grid_lon, lat, lon, y, x, *travel)
    mean = np.mean(delay, axis=1)
    return dict(
        traces=traces,
        t0=t0,
        dt=dt,
        stations=picks,
        weight=weight,
        shifts=np.array([float(v["main_shift_s"]) for v in picks]),
        lat=grid_lat,
        lon=grid_lon,
        delay=delay,
        mean=mean,
        shape=east.shape,
        depth=depth,
        id=ev["id"],
        catalog_lat=y,
        catalog_lon=x,
    )


def image_pulse(data, method, correction=None):
    """Integrate the first P from −2 to +8 s and return its strongest interior grid point."""
    delay = data["delay"].copy()
    if correction is not None:
        center, coeff = correction
        sebp.correct(delay, data["lat"], data["lon"], center, coeff)
    valid = np.isfinite(delay).all(axis=1)
    if not valid.any():
        return None, "No grid points have direct P at all accepted stations"
    curve = np.arange(-2.0, 9.0)
    tr, t0, dt, sh, weights = (
        data[k] for k in ("traces", "t0", "dt", "shifts", "weight")
    )
    if method == "BP":
        maps = bp_stack.stack(
            tr,
            t0,
            dt,
            delay,
            sh,
            weights,
            -2,
            8,
            0.26,
            1.0,
            3,
            5.0,
            0.0,
            sampling="nearest",
            root_only=True,
        )["root"].T
    else:
        fields, freq = spectral_fields(
            tr,
            t0,
            dt,
            sh,
            weights,
            delay,
            curve,
            BAND,
            10.0,
            1.0,
            data["mean"],
            valid,
            music_only=True,
        )
        maps = np.maximum(fields[0] - len(freq), 0.0)
    power = np.sum(maps, axis=0)
    power[~valid] = 0.0
    if not np.any(power > 0):
        return None, "No coherent power in the first P"
    index = int(np.argmax(power))
    iy, ix = np.unravel_index(index, data["shape"])
    if min(ix, iy, data["shape"][0] - 1 - iy, data["shape"][1] - 1 - ix) < 2:
        return None, "First-P image reached the edge of the 200 km search"
    return (data["lat"][index], data["lon"][index]), ""


def station_fit(events, stations, depth, models):
    """Fit the same station-time correction used by the mainshock imager."""
    if len(events) < 3:
        return None
    try:
        center, coeff, design, _ = fit(events, stations, depth, None, cache=models)
    except ValueError as exc:
        if any(w in str(exc) for w in ("constrain", "outside", "three calibration")):
            return None
        raise
    if np.linalg.cond(design[:, 1:]) > 30:
        return None
    return center, coeff


def run(folder, array, center, output):
    """Withhold each nearby earthquake before applying the three corrections to its P image."""
    output.mkdir(parents=True, exist_ok=True)
    models = folder.parent / "travel_times"
    origins = read_rows(folder / "candidate_origins.tsv")
    accepted = {}
    ordinary = {m: [] for m in METHODS}
    reasons = []
    for o in origins:
        path = folder / array / (o["id"] + "_P.tsv")
        picks = read_rows(path) if path.is_file() else []
        if len(picks) < 8:
            reasons.append(
                dict(
                    event=o["id"],
                    method="Both",
                    stations=len(picks),
                    reason="Fewer than eight coherent P records",
                )
            )
            continue
        data = observed_first_p(o, picks, folder / "observations" / o["id"], models)
        accepted[o["id"]] = data
        for method in METHODS:
            loc, note = image_pulse(data, method)
            if loc is None:
                reasons.append(
                    dict(event=o["id"], method=method, stations=len(picks), reason=note)
                )
                continue
            ordinary[method].append(
                dict(
                    event=o["id"],
                    apparent_lat=loc[0],
                    apparent_lon=loc[1],
                    catalog_lat=data["catalog_lat"],
                    catalog_lon=data["catalog_lon"],
                    depth_km=data["depth"],
                    stations=len(picks),
                )
            )
    table(output / "selection.tsv", ("event", "method", "stations", "reason"), reasons)
    for method, events in ordinary.items():
        rows = []
        for i, held in enumerate(events):
            e = held["event"]
            d = accepted[e]
            train = [v for j, v in enumerate(events) if j != i]
            a = position(
                np.array([v["apparent_lat"] for v in train]),
                np.array([v["apparent_lon"] for v in train]),
                center,
            )
            c = position(
                np.array([v["catalog_lat"] for v in train]),
                np.array([v["catalog_lon"] for v in train]),
                center,
            )
            keep = training_set(a, c)
            aa, cc = a[keep], c[keep]
            h = smoothing_length(aa, cc)
            start = position(held["apparent_lat"], held["apparent_lon"], center)
            target = position(held["catalog_lat"], held["catalog_lon"], center)
            positions = {"ordinary": start}
            if len(aa) > 0:
                positions["static"] = start + np.median(cc - aa, axis=0)
            sm = start + local_offsets(aa, cc - aa, start, h)[0]
            if np.isfinite(sm).all():
                positions["smooth"] = sm
            coeff = station_fit(
                [train[j] for j in keep], d["stations"], d["depth"], models
            )
            if coeff is not None:
                loc, note = image_pulse(d, method, coeff)
                if loc is not None:
                    positions["station_time"] = position(*loc, center)
            for key in ("ordinary", "station_time", "static", "smooth"):
                pred = positions.get(key, np.array([np.nan, np.nan]))
                valid = np.isfinite(pred).all()
                rows.append(
                    dict(
                        event=e,
                        correction=key,
                        stations=held["stations"],
                        training=len(keep),
                        excluded=" ".join(
                            v["event"] for j, v in enumerate(train) if j not in keep
                        ),
                        width_km=h,
                        catalog_east_km=target[0],
                        catalog_north_km=target[1],
                        east_km=pred[0] if valid else "",
                        north_km=pred[1] if valid else "",
                        error_km=np.linalg.norm(pred - target) if valid else "",
                        supported=int(valid),
                    )
                )
        fields = (
            "event",
            "correction",
            "stations",
            "training",
            "excluded",
            "width_km",
            "catalog_east_km",
            "catalog_north_km",
            "east_km",
            "north_km",
            "error_km",
            "supported",
        )
        table(output / (method + "_withheld.tsv"), fields, rows)
        table(
            output / (method + "_apparent.tsv"),
            (
                "event",
                "apparent_lat",
                "apparent_lon",
                "catalog_lat",
                "catalog_lon",
                "depth_km",
                "stations",
            ),
            events,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("calibration", type=Path)
    p.add_argument("array")
    p.add_argument(
        "--center", type=float, nargs=2, required=True, metavar=("LAT", "LON")
    )
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    run(args.calibration, args.array, args.center, args.out)
