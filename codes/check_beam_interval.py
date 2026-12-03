"""Measure the effect of the beam time step on the M7.9 Wenchuan source images.

Run 'prepare' on the full-length 50 Hz traces written by run_BP.py with
-save-spacing-input -minspacing 0. For each station count, save the fixed
seismograms and travel times for the entire production grid in a work
directory. 'scan' repeats the production observed and point-source stacks.
Only the time between beam samples changes. Write the location, power and
half-power lobe assessment of each one-second image for the comparison.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import perf_counter

import bp_data
import bp_metrics
import bp_params
import bp_stack as bp
import numpy as np

REGIONS = {"EU": ("EU_az320", (400, 100, 50, 25)), "AK": ("AK_az020", (100, 50, 25))}
# Every interval is an integer number of 50 Hz waveform samples. The wide
# end tests what happens when just a few beam samples fall inside a taper.
INTERVALS = (
    0.04,
    0.06,
    0.08,
    0.10,
    0.12,
    0.14,
    0.16,
    0.18,
    0.20,
    0.22,
    0.24,
    0.26,
    0.28,
    0.30,
    0.32,
    0.34,
    0.40,
    0.50,
    0.64,
    1.00,
    1.20,
    2.00,
    4.00,
)


def station_sets(data, targets):
    """Find the integer-km minimum separation closest to each requested count."""
    lat, lon, ids = data["lat"], data["lon"], data["station"]
    cc, snr = data["stack_cc"], data["snr"]
    eligible = np.ones(len(lat), dtype=bool)
    selected = {}
    for radius in range(1001):
        mask = bp_data.spaced_stations(lat, lon, ids, eligible, cc, snr, radius)
        count = int(mask.sum())
        for target in targets:
            if target not in selected or abs(count - target) < abs(
                selected[target][1].sum() - target
            ):
                selected[target] = (radius, mask)
        if all(val[1].sum() == n for n, val in selected.items()):
            break
    return selected


def prepare(inputs, production, work, results, region):
    """Keep alignment and amplitude normalization fixed across all time steps."""
    name, targets = REGIONS[region]
    with np.load(inputs / f"spacing_input_{name}.npz") as src:
        data = dict(src)
    state = json.loads((production / "render-state.json").read_text())
    ev, par = state["ev"], state["par"]
    info = next(a for a in state["arrays"] if a["name"] == name)
    if len(data["station"]) != info["n_after_stack_cc"]:
        raise ValueError(
            "Reprocessed station count differs from production before thinning"
        )
    with bp.array_products(production, name) as archive:
        lat, lon = archive["lat_vec"], archive["lon_vec"]
        # Check the original aligned traces against every retained catalog trace.
        index = {s: i for i, s in enumerate(data["station"])}
        rows = np.array([index[s] for s in archive["used_id"]])
        start = round((float(archive["tr_t0"]) - float(data["t0"])) / float(data["dt"]))
        catalog_traces = archive["tr_bp"]
        if not (
            np.array_equal(data["shifts"][rows], archive["used_shift"])
            and np.array_equal(
                data["traces"][rows, start : start + catalog_traces.shape[1]],
                catalog_traces,
            )
        ):
            raise ValueError(
                "Reprocessed seismograms or their MCCC shifts differ from the catalog"
            )
    grid_lat, grid_lon = np.repeat(lat, len(lon)), np.tile(lon, len(lat))
    geom = bp.tt_table(
        ev["depth"],
        par["ttmodel"],
        Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"],
    )
    sets = station_sets(data, targets)
    results.mkdir(parents=True, exist_ok=True)
    with (results / f"Wenchuan_{region}_stations.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "station",
                "latitude_deg",
                "longitude_deg",
                "MCCC_shift_s",
                "stack_CC",
                "SNR",
            ]
            + [f"used_at_target_{target}" for target in targets]
        )
        for i, s in enumerate(data["station"]):
            w.writerow(
                [
                    s,
                    *[
                        f"{data[k][i]:.6f}"
                        for k in ("lat", "lon", "shifts", "stack_cc", "snr")
                    ],
                    *[int(sets[t][1][i]) for t in targets],
                ]
            )
    for target, (spacing, keep) in sets.items():
        folder = work / f"{region}{target}"
        folder.mkdir(parents=True, exist_ok=True)
        y, x, shift = (data[k][keep] for k in ("lat", "lon", "shifts"))
        t0, dt = float(data["t0"]), float(data["dt"])
        tr = bp.normalize_traces(
            data["traces"][keep], t0, dt, shift, -5.0, info["norm_win_end"]
        )
        delays = bp.time_shifts(grid_lat, grid_lon, y, x, ev["lat"], ev["lon"], *geom)[
            0
        ]
        np.save(folder / "delays.npy", delays)
        weights = bp.station_weights(y, x, bp_params.WEIGHT_DIST_KM)
        pulse = bp.arf_traces(
            1, tr.shape[1], t0, dt, par["tri_width"], info["fmin"], info["fmax"]
        )
        np.savez(
            folder / "traces.npz",
            tr=tr,
            shift=shift,
            weights=weights,
            pulse=pulse,
            lat=lat,
            lon=lon,
            t0=t0,
            dt=dt,
        )
        header = {
            "region": region,
            "station_target": target,
            "count": int(keep.sum()),
            "spacing_km": spacing,
            "t_start": par["t_start"],
            "t_end": par["t_end"],
            "t_win": info["t_win"],
            "t_avg": par["t_avg"],
            "nroot": par["nroot"],
            "latitude": ev["lat"],
            "longitude": ev["lon"],
            "norm_end": info["norm_win_end"],
        }
        (folder / "settings.json").write_text(json.dumps(header))
        print(
            f"{region} {target}: {int(keep.sum())} stations, {spacing} km minimum separation",
            flush=True,
        )


def verify_control(inputs, production, results, region):
    """Reproduce all four original 10 km catalog power histories at 65 grid points."""
    name = REGIONS[region][0]
    state = json.loads((production / "render-state.json").read_text())
    ev, p = state["ev"], state["par"]
    info = next(a for a in state["arrays"] if a["name"] == name)
    with np.load(inputs / f"spacing_input_{name}.npz") as f:
        d = dict(f)
    mask = bp_data.spaced_stations(
        d["lat"],
        d["lon"],
        d["station"],
        np.ones(len(d["lat"]), bool),
        d["stack_cc"],
        d["snr"],
        info["station_min_spacing_km"],
    )
    y, x, sh = (d[k][mask] for k in ("lat", "lon", "shifts"))
    t0, dt = float(d["t0"]), float(d["dt"])
    tr = bp.normalize_traces(d["traces"][mask], t0, dt, sh, -5.0, info["norm_win_end"])
    with bp.array_products(production, name, power="both") as z:
        if not np.array_equal(d["station"][mask], z["used_id"]):
            raise ValueError("The 10 km station identities differ from the catalog")
        g = np.linspace(0, len(z["glat"]) - 1, 65, dtype=int)
        # A strided set from first to last along a flattened square grid
        # follows a diagonal. Spread the samples over both dimensions.
        g = (g + np.arange(len(g)) * 137) % len(z["glat"])
        g[0] = len(z["glat"]) // 2
        table = bp.tt_table(
            ev["depth"],
            p["ttmodel"],
            Path(__file__).resolve().parents[2] / "data/backprojection" / ev["id"],
        )
        delays = bp.time_shifts(
            z["glat"][g], z["glon"][g], y, x, ev["lat"], ev["lon"], *table
        )[0]
        w = bp.station_weights(y, x, bp_params.WEIGHT_DIST_KM)
        pulse = bp.arf_traces(
            1, tr.shape[1], t0, dt, p["tri_width"], info["fmin"], info["fmax"]
        )
        rows = []
        for source, samples, shift, synthetic in (
            ("", tr, sh, False),
            ("arf_", pulse, np.zeros_like(sh), True),
        ):
            scan = bp.stack(
                samples,
                t0,
                dt,
                delays,
                shift,
                w,
                p["t_start"],
                p["t_end"],
                info.get("dt_beam", p["dt_beam"]),
                1.0,
                p["nroot"],
                info["t_win"],
                p["t_avg"],
                sampling="nearest",
                point_source=synthetic,
            )
            for k in ("lin", "root"):
                ref = z[source + k][g]
                error = np.max(abs(scan[k] - ref)) / ref.max()
                if error > 5e-6:
                    raise ValueError(
                        f"Catalog reproduction error: {source + k} {error}"
                    )
                rows.append(
                    [region, len(y), len(g), len(scan["tau"]), source + k, error]
                )
        with (results / f"Wenchuan_{region}_reproduction.tsv").open("w") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "region",
                    "stations",
                    "grid_points",
                    "times",
                    "field",
                    "max_abs_error_over_peak",
                ]
            )
            writer.writerows(rows)


def scan(folder, step, phase=0.0):
    """Stack the full grid. A nonzero phase shifts the internal beam lattice only."""
    label = f"{round(step * 100):03d}-{round(phase * 100):02d}"
    dest = folder / f"scan-{label}.npz"
    if dest.is_file():
        return folder.name, step, phase, "already complete"
    par = json.loads((folder / "settings.json").read_text())
    with np.load(folder / "traces.npz") as f:
        tr, shift, weights, pulse, lat, lon = [
            f[k] for k in ("tr", "shift", "weights", "pulse", "lat", "lon")
        ]
        dt, t0 = float(f["dt"]), float(f["t0"])
    delays = np.load(folder / "delays.npy", mmap_mode="r")
    start, end, win, avg, nroot = [
        par[k] for k in ("t_start", "t_end", "t_win", "t_avg", "nroot")
    ]

    # The production stack below supplies the usual clock. For a second
    # clock phase use the same solver and smooth back onto the same whole
    # seconds. Neither the waveform time origin nor the reported times move.
    def form(data, corrections, synthetic):
        if phase == 0.0:
            return bp.stack(
                data,
                t0,
                dt,
                delays,
                corrections,
                weights,
                start,
                end,
                step,
                1.0,
                nroot,
                win,
                avg,
                sampling="nearest",
                point_source=synthetic,
            )
        tau = bp.beam_axis(start, end, step, win, avg) + phase
        prepared = bp.prepare_stack_traces(data, dt, weights, tau, nroot, "nearest")
        valid = np.isfinite(delays).all(axis=1)
        out = {
            k: np.empty((len(delays), round(end - start) + 1), np.float32)
            for k in ("lin", "root")
        }
        out["direct_p"] = valid
        nz = np.flatnonzero(data[0]) if synthetic else None
        extent = (int(nz[0]), int(nz[-1])) if synthetic else None
        for first in range(0, len(delays), 256):
            part = slice(first, first + 256)
            d = np.where(valid[part, None], delays[part], 0.0)
            beams = bp.beams_on_grid(
                prepared, t0, dt, d, corrections, tau, nroot, "nearest", extent
            )
            for k, b in zip(("lin", "root"), beams):
                b[~valid[part]] = 0.0
                out["tau"], out[k][part], _ = bp.beam_power(
                    b, tau, start, end, 1.0, win, avg
                )
        return out

    t1 = perf_counter()
    obs = form(tr, shift, False)
    t2 = perf_counter()
    arf = form(pulse, np.zeros_like(shift), True)
    t3 = perf_counter()
    glat, glon = np.repeat(lat, len(lon)), np.tile(lon, len(lat))
    t, valid = obs["tau"], obs["direct_p"]
    clock = bp.beam_axis(start, end, step, win, avg) + phase
    actual = clock[1] - clock[0]
    output = {
        "time": t,
        "dt_beam": step,
        "phase": phase,
        "observed_s": t2 - t1,
        "arf_s": t3 - t2,
        "n_win": len(bp.hann_weights(win, actual)),
        "n_avg": len(bp.hann_weights(avg, actual)),
        "valid_cells": int(valid.sum()),
    }
    for k in ("lin", "root"):
        pk = bp_metrics.peaks(obs[k], t, glat, glon, valid)
        clean, _ = bp_metrics.isolated_power_peaks(
            obs[k], arf[k], (len(lat), len(lon)), 0.05, valid
        )
        resolution = bp_metrics.arf_metrics(
            arf[k], t, glat, glon, lat, lon, par["latitude"], par["longitude"]
        )
        for field in ("lat", "lon", "pow", "median"):
            output[f"{k}_{field}"] = pk[field]
        output[f"{k}_clean"] = clean
        for field in ("major_km", "minor_km", "major_az", "dur25", "clipped"):
            output[f"{k}_arf_{field}"] = resolution[field]
    tmp = dest.with_suffix(".tmp.npz")
    np.savez(tmp, **output)
    tmp.replace(dest)
    return folder.name, step, phase, round(t3 - t1, 2)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="command", required=True)
    prep = cmds.add_parser("prepare")
    for name in ("inputs", "production", "work", "results"):
        prep.add_argument(name, type=Path)
    prep.add_argument("region", choices=REGIONS)
    verify = cmds.add_parser("verify")
    for name in ("inputs", "production", "results"):
        verify.add_argument(name, type=Path)
    verify.add_argument("region", choices=REGIONS)
    run = cmds.add_parser("scan")
    run.add_argument("work", type=Path)
    run.add_argument("--workers", type=int, default=1)
    run.add_argument("--regions", nargs="+", choices=REGIONS, default=list(REGIONS))
    run.add_argument("--intervals", type=float, nargs="+", default=INTERVALS)
    run.add_argument(
        "--shift-clock",
        action="store_true",
        help="Offset the first beam by about half a step, rounded to a 50 Hz sample",
    )
    args = p.parse_args()
    if args.command == "prepare":
        prepare(args.inputs, args.production, args.work, args.results, args.region)
    elif args.command == "verify":
        verify_control(args.inputs, args.production, args.results, args.region)
    else:
        with ProcessPoolExecutor(args.workers) as pool:
            jobs = [
                pool.submit(
                    scan,
                    args.work / f"{region}{n}",
                    step,
                    ((round(step / 0.02) // 2) * 0.02 if args.shift_clock else 0.0),
                )
                for step in args.intervals
                for region in args.regions
                for n in REGIONS[region][1]
            ]
            for job in as_completed(jobs):
                print(*job.result(), flush=True)
