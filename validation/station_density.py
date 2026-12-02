"""Compare Wenchuan's European beam at the station density available in Japan.

For a North American source (Denali), compute the horizontal slowness at the
epicenter along paths to Japanese stations with observed vertical P channels.
Match those slowness differences in Europe after rotating the mean array
azimuth to the European azimuth. The waveform experiment uses Wenchuan data
throughout. This measures the effect of array sampling, independent of whether
a Japanese station recorded the 2002 Denali earthquake.
"""

import argparse
import csv
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from numba import set_num_threads
from obspy import read
import bp_stack as bp
import bp_metrics as metrics
import bp_params


def japanese_geometry(folder):
    """Read station coordinates and require a returned vertical broadband channel."""
    offered = {}
    for f in sorted(folder.glob("*.stations")):
        for line in f.read_text().splitlines():
            if line.startswith("#") or "|" not in line:
                continue
            n, s, lat, lon, _, site, *_ = line.split("|")
            if n == "JP" or "japan" in site.lower():
                offered[n + "." + s] = [float(lat), float(lon)]
    actual = set()
    for f in sorted(folder.glob("*.seed")):
        for tr in read(str(f), headonly=True):
            if tr.stats.channel in ("HHZ", "BHZ"):
                actual.add(tr.stats.network + "." + tr.stats.station)
    return {k: offered[k] for k in sorted(actual & offered.keys())}


def relative_slowness(ev, positions, lookup):
    """Horizontal P slowness in radial and transverse array coordinates, s/km."""
    d, az = bp.dist_az(ev["lat"], ev["lon"], positions[:, 0], positions[:, 1])
    table, tt = lookup
    p = np.interp(d, table, np.gradient(tt, table)) / bp.KM_PER_DEG
    en = np.column_stack((p * np.sin(np.radians(az)), p * np.cos(np.radians(az))))
    center = en.mean(axis=0)
    radial = center / np.linalg.norm(center)
    return (en - center) @ np.column_stack((radial, [-radial[1], radial[0]])), d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("event", "japanese_minute", "work", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--cpus", type=int, default=1)
    a = p.parse_args()
    set_num_threads(a.cpus)
    a.work.mkdir(parents=True, exist_ok=True)
    a.out.mkdir(parents=True, exist_ok=True)
    state = json.loads((a.event / "render-state.json").read_text())
    ev, par = state["ev"], state["par"]
    r = next(i for i in state["arrays"] if i["name"] == "EU_az315")
    used = [
        row.split()
        for row in (a.event / ("stations_" + r["name"] + ".txt"))
        .read_text()
        .splitlines()
        if row and not row.startswith("#") and row.split()[15] == "1"
    ]
    with np.load(a.event / Path(r["npz"]).name) as z:
        coords = np.column_stack((z["used_lat"], z["used_lon"]))
        t0, dt = float(z["tr_t0"]), float(z["tr_dt"])
        static = z["used_shift"]
        tr = bp.normalize_traces(z["tr_bp"], t0, dt, static, -5.0, r["norm_win_end"])
        glat, glon, lat, lon = (z[k] for k in ("glat", "glon", "lat_vec", "lon_vec"))
    if len(used) != len(coords) or not np.allclose(
        coords, np.array([[float(x[4]), float(x[5])] for x in used]), atol=0.0001
    ):
        raise ValueError("Station table does not match the saved seismograms")
    jp = japanese_geometry(a.japanese_minute)
    denali = dict(lat=63.5141, lon=-147.4529, depth=4.2)
    jtab = bp.tt_table(denali["depth"], cache_dir=a.work)
    tab = bp.tt_table(ev["depth"], cache_dir=a.work)
    # Merge nearly collocated stations for the geometry experiment. Keep all
    # returned network/station IDs and the retained physical site in the table.
    site, location = [], []
    with (a.out / "Japan_station_geometry.tsv").open("w") as out:
        print(
            "network_station\tlatitude_deg\tlongitude_deg\tDenali_distance_deg\tgeometry_representative",
            file=out,
        )
        for name, xy in jp.items():
            d = float(bp.dist_az(denali["lat"], denali["lon"], *xy)[0])
            if not 30 <= d <= 90:
                rep = "outside direct-P annulus"
            else:
                matches = [
                    i
                    for i, co in enumerate(location)
                    if bp.dist_az(*co, *xy)[0] * bp.KM_PER_DEG < 2.0
                ]
                if matches:
                    rep = site[matches[0]]
                else:
                    site.append(name)
                    location.append(xy)
                    rep = name
            print(name, *xy, round(d, 2), rep, sep="\t", file=out)
    j, _ = relative_slowness(denali, np.asarray(location), jtab)
    e, _ = relative_slowness(ev, coords, tab)
    ji, ei = linear_sum_assignment(cdist(j, e))
    indices = list(map(int, ei))
    distance = np.min(cdist(e, e[indices]), axis=1)
    groups = {"geometry-matched": indices.copy()}
    for size in (50, 100):
        while len(indices) < min(size, len(used)):
            distance[indices] = -1
            new = int(np.argmax(distance))
            indices.append(new)
            distance = np.minimum(distance, np.linalg.norm(e - e[new], axis=1))
        groups[str(size)] = indices.copy()
    groups["all"] = list(range(len(used)))
    with (a.out / "Wenchuan_station_subsets.tsv").open("w") as f:
        print(
            "selection\tstation\tlatitude_deg\tlongitude_deg\tmatched_Japanese_site\tslowness_misfit_s_per_km",
            file=f,
        )
        for label, ids in groups.items():
            for pos, i in enumerate(ids):
                matched = label == "geometry-matched"
                print(
                    label,
                    ".".join(used[i][:2]),
                    *coords[i],
                    site[ji[pos]] if matched else "--",
                    f"{np.linalg.norm(e[i] - j[ji[pos]]):.6f}" if matched else "--",
                    sep="\t",
                    file=f,
                )
    delays, *_ = bp.time_shifts(
        glat, glon, coords[:, 0], coords[:, 1], ev["lat"], ev["lon"], *tab
    )
    # Use the full point-source interval of the published European-array
    # reference, including times before origin. A partial response changes
    # the measured width along the source-to-array direction.
    arf_t0 = -140.0
    arf_samples = 1 + round((par["t_end"] + 55 - arf_t0) / dt)
    impulse = bp.arf_traces(
        len(tr), arf_samples, arf_t0, dt, par["tri_width"], r["fmin"], r["fmax"]
    )
    # The archived station traces cover -30 to +170 s; compare the common
    # central interval only and independently verify its peaks against the
    # original full-input stack.
    with (a.out / "Wenchuan_station_density.tsv").open("w") as f:
        print(
            "selection\tstations\tpeak_time_s\tpeak_latitude\tpeak_longitude\tarf_major_km\tarf_minor_km\tseconds_above_5pct_with_isolated_location\tn_common_isolated_times\tmedian_separation_km\tp90_separation_km\tcurve_cc\tstack_wall_s",
            file=f,
        )
        truth = None
        for name in ("all", "geometry-matched", "50", "100"):
            ids = np.asarray(groups[name])
            weights = bp.station_weights(
                coords[ids, 0], coords[ids, 1], bp_params.WEIGHT_DIST_KM
            )
            options = (
                weights,
                0.0,
                110.0,
                par["dt_beam"],
                1.0,
                2,
                r["t_win"],
                par["t_avg"],
            )
            start = time.perf_counter()
            c = bp.stack(tr[ids], t0, dt, delays[:, ids], static[ids], *options)
            arf = bp.stack(
                impulse[ids],
                arf_t0,
                dt,
                delays[:, ids],
                np.zeros(len(ids)),
                weights,
                par["t_start"],
                par["t_end"],
                par["dt_beam"],
                1.0,
                2,
                r["t_win"],
                par["t_avg"],
            )
            elapsed = time.perf_counter() - start
            t = c["tau"]
            pk = metrics.peaks(c["root"], t, glat, glon)
            clean, _ = metrics.isolated_power_peaks(
                c["root"],
                arf["root"],
                (len(lat), len(lon)),
                par["peak_fraction"],
                c["direct_p"],
            )
            response = metrics.arf_metrics(
                arf["root"], arf["tau"], glat, glon, lat, lon, ev["lat"], ev["lon"]
            )
            if truth is None:
                truth = pk, clean
            reference, selection = truth
            ix = selection & clean
            delta = (
                bp.dist_az(
                    pk["lat"][ix],
                    pk["lon"][ix],
                    reference["lat"][ix],
                    reference["lon"][ix],
                )[0]
                * bp.KM_PER_DEG
            )
            med, q90 = (
                np.quantile(delta, [0.5, 0.9]) if len(delta) else [np.nan, np.nan]
            )
            imax = int(np.argmax(pk["pow"]))
            print(
                name,
                len(ids),
                t[imax],
                round(pk["lat"][imax], 4),
                round(pk["lon"][imax], 4),
                round(response["major_km"], 1),
                round(response["minor_km"], 1),
                int(clean.sum()),
                int(ix.sum()),
                round(med, 2),
                round(q90, 2),
                round(float(np.corrcoef(pk["pow"], reference["pow"])[0, 1]), 4),
                round(elapsed, 1),
                sep="\t",
                file=f,
                flush=True,
            )
            with (a.out / ("Wenchuan_peak_track_" + name + ".tsv")).open("w") as g:
                print(
                    "time_s\tlatitude_deg\tlongitude_deg\trelative_beam_power\tisolated",
                    file=g,
                )
                for row in zip(
                    t,
                    pk["lat"],
                    pk["lon"],
                    pk["pow"] / pk["pow"].max(),
                    clean.astype(int),
                ):
                    print(*[f"{v:.6g}" for v in row], sep="\t", file=g)
            del c, arf


if __name__ == "__main__":
    main()
