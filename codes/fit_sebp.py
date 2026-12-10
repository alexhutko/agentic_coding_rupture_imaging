#!/usr/bin/env python3
"""Fit station time offsets and horizontal slowness corrections from known earthquakes.

Supply apparent (uncalibrated BP) and independently located catalog coordinates
for the same early P pulse. Each row of the design matrix is one earthquake,
and the three columns are an intercept, north offset and east offset. The
fit uses the same propagation model and station geometry for the two locations.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.io import loadmat

import bp_stack
from check_music_reference import distance
from sebp import COLUMNS, offsets


def read(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def fit(locations, stations, depth, reference, model="iasp91", mat=None, cache=None):
    if len(locations) < 3 or len(stations) < 2:
        raise ValueError("Need at least three calibration earthquakes and two stations")
    ids = [r["station"] for r in stations]
    if len(set(ids)) != len(ids) or len({r["event"] for r in locations}) != len(locations):
        raise ValueError("Duplicate station or calibration earthquake")
    slat = np.array([float(r["latitude"]) for r in stations])
    slon = np.array([float(r["longitude"]) for r in stations])
    alat, alon, clat, clon = np.array(
        [
            [float(r[k]) for k in ("apparent_lat", "apparent_lon", "catalog_lat", "catalog_lon")]
            for r in locations
        ]
    ).T
    center = (alat.mean(), np.degrees(np.unwrap(np.radians(alon))).mean())
    north, east = offsets(alat, alon, *center)
    G = np.column_stack((np.ones(len(locations)), north, east))
    if np.linalg.matrix_rank(G) < 3:
        raise ValueError("The calibration earthquakes do not constrain both horizontal gradients")
    matdata = loadmat(mat, simplify_cells=True) if mat else None
    residual = []
    for i, r in enumerate(locations):
        z = float(r.get("depth_km") or depth)
        if matdata is not None:
            if not matdata["dep"].min() <= z <= matdata["dep"].max():
                raise ValueError("Calibration depth outside published P table")
            dr = matdata["dis"]
            tt = [np.interp(z, matdata["dep"], col) for col in matdata["Ptt"].T]
        else:
            dr, tt = bp_stack.tt_table(z, model, cache_dir=cache)
        if matdata is not None:
            # The workshop's P table uses the spherical distance in distance22.m.
            app = distance(alat[i], alon[i], slat, slon)
            cat = distance(clat[i], clon[i], slat, slon)
        else:
            # For a catalog run follow the geocentric latitude convention in its scan.
            app = bp_stack.dist_az(alat[i], alon[i], slat, slon)[0]
            cat = bp_stack.dist_az(clat[i], clon[i], slat, slon)[0]
        d = np.interp(cat, dr, tt, left=np.nan, right=np.nan) - np.interp(
            app, dr, tt, left=np.nan, right=np.nan
        )
        residual.append(d - (d[ids.index(reference)] if reference else d.mean()))
    D = np.array(residual)
    if not np.isfinite(D).all():
        raise ValueError("A calibrator or trial location is outside the travel-time table")
    coeff = np.linalg.lstsq(G, D, rcond=None)[0].T
    return center, coeff, G, D


def run(args):
    rows, stations = read(args.locations), read(args.stations)
    center, coeff, G, D = fit(
        rows,
        stations,
        args.depth_km,
        args.reference_station,
        args.model,
        args.travel_table,
        args.cache,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(COLUMNS)
        for r, c in zip(stations, coeff, strict=True):
            w.writerow([args.event_id, args.array, r["station"], *center, *c])
    if args.holdout:
        args.holdout.parent.mkdir(parents=True, exist_ok=True)
        with args.holdout.open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["withheld_event", "uncorrected_rms_s", "corrected_rms_s", "assessment"])
            for j, r in enumerate(rows):
                keep = np.arange(len(rows)) != j
                if np.linalg.matrix_rank(G[keep]) != 3:
                    w.writerow([r["event"], "", "", "insufficient independent geometry"])
                    continue
                pred = G[j] @ np.linalg.lstsq(G[keep], D[keep], rcond=None)[0]
                observed = D[j] - D[j].mean()
                err = observed - (pred - pred.mean())
                w.writerow(
                    [
                        r["event"],
                        np.sqrt(np.mean(observed**2)),
                        np.sqrt(np.mean(err**2)),
                        "differential travel times",
                    ]
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stations", type=Path, required=True)
    p.add_argument("--locations", type=Path, required=True)
    p.add_argument("--event-id", required=True)
    p.add_argument("--array", required=True)
    p.add_argument("--depth-km", type=float, required=True)
    p.add_argument("--reference-station")
    p.add_argument("--model", default="iasp91")
    p.add_argument("--travel-table", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--holdout", type=Path)
    run(p.parse_args())
