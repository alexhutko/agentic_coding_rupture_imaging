"""Check the sparse rupture calculation against a known migration and an independent convex solution."""

import argparse
import csv
from itertools import product
from pathlib import Path

import bp_stack
import numpy as np
from compare_imaging import write_table
from cs_figures import source_clock
from cs_inversion import sparse_sources
from run_CS import read_case, solve, spectra
from scipy.optimize import linprog
from scipy.signal.windows import tukey


def independent_lp(out):
    """For real phases ±1 the complex problem has a real optimum, check it with HiGHS."""
    rng = np.random.default_rng(3178)
    n, k = 37, 65
    a = rng.choice([-1.0, 1.0], size=(n, k))
    d = a[:, 4] - 0.65 * a[:, 51] + rng.normal(0, 0.03, n)
    lam = 0.24 * n
    # Write the absolute residuals and sources as positive minus negative parts.
    costs = np.r_[np.full(2 * k, lam), np.ones(2 * n)]
    equality = np.hstack([a, -a, np.eye(n), -np.eye(n)])
    lp = linprog(costs, A_eq=equality, b_eq=d, method="highs")
    assert lp.success
    h = a.T.astype("c8")
    ids, x, gap = sparse_sources(
        h, d.astype(complex), h @ np.sign(d).astype("c8"), lam / n
    )
    value = abs(d - a[:, ids] @ x).sum() + lam * abs(x).sum()
    relative = abs(value - lp.fun) / lp.fun
    if relative > 3e-6 or set(ids[np.argsort(abs(x))[-2:]]) != {4, 51}:
        raise AssertionError("Independent real-valued convex reference failed")
    write_table(
        out / "independent_solver.tsv",
        (
            "channels",
            "grid_cells",
            "linear_program_objective",
            "complex_solver_objective",
            "relative_difference",
            "whole_grid_gap",
        ),
        [(n, k, lp.fun, value, relative, gap)],
    )


def refinement(project, cache, out):
    """Compare the released grid refinement rule with a full fine-grid search on real data."""
    p = read_case(project, cache, "Tohoku", "NA_az040", "HF", True)
    freq, phase, scale, _ = spectra(p)
    fi = int(np.argmin(abs(freq - 0.625)))
    shape = (len(p["lat_vec"]), len(p["lon_vec"]))
    n = len(p["stations"])
    f = freq[fi]
    h = np.exp(2j * np.pi * f * p["delay"]).astype("c8")
    valid = p["valid"]
    results = []
    for u in [30, 60]:
        j = int(np.flatnonzero(p["clock"] == u)[0])
        d = phase[fi, :, j]
        amp = scale[fi, j]
        full, xf, gf = sparse_sources(h[valid], d, h[valid] @ d, 0.6)
        full = np.flatnonzero(valid)[full]
        # Nine by ten coarse locations, eight fine intervals apart. Add neighbors
        # around active sources in three passes and retain previously visited cells.
        grid = {
            int(iy * shape[1] + ix): 1
            for ix in range(0, 9 * 8, 8)
            for iy in range(0, 10 * 8, 8)
            if valid[iy * shape[1] + ix]
        }
        for level in range(4):
            cells = np.array(sorted(grid))
            cols = h[cells]
            ii, xx, _ = sparse_sources(cols, d, cols @ d, 0.6, tolerance=0.00015)
            chosen = cells[ii]
            if level == 3 or not len(xx):
                break
            for k, amplitude in zip(chosen, abs(xx) * amp, strict=True):
                if amplitude <= max(1e-7, 1e-4 * max(abs(xx)) * amp):
                    continue
                iy, ix = divmod(k, shape[1])
                old = grid[k]
                step = 8 // (2**old)
                if step < 1:
                    continue
                grid[k] = old + 1
                for dy, dx in product((-step, 0, step), repeat=2):
                    yy, zz = iy + dy, ix + dx
                    index = yy * shape[1] + zz
                    if 0 <= yy < shape[0] and 0 <= zz < shape[1] and valid[index]:
                        grid.setdefault(index, old + 1)
        if len(xf) and len(xx):
            g = full[abs(xf).argmax()]
            q = chosen[abs(xx).argmax()]
            km = (
                bp_stack.dist_az(
                    p["glat"][g], p["glon"][g], p["glat"][q], p["glon"][q]
                )[0]
                * bp_stack.KM_PER_DEG
            )
        else:
            km = np.nan

        def objective(ix, x, phases):
            return abs(phases - h[ix].conj().T @ x).sum() + 0.6 * n * abs(x).sum()

        results.append(
            (
                u,
                f,
                len(grid),
                int(valid.sum()),
                len(chosen),
                len(full),
                km,
                objective(chosen, xx, d),
                objective(full, xf, d),
                gf,
            )
        )
    write_table(
        out / "Tohoku_adaptive_grid.tsv",
        (
            "aligned_P_s",
            "frequency_Hz",
            "adaptive_grid_cells",
            "full_grid_cells",
            "adaptive_nonzero",
            "full_nonzero",
            "strongest_separation_km",
            "adaptive_objective",
            "full_objective",
            "full_relative_dual_gap",
        ),
        results,
    )


def known_rupture(project, cache, out):
    """Insert four observed 12 s P wavelets along the Illapel paper's northwestward path."""
    p = read_case(project, cache, "Illapel", "NA_az345", "HF", True)
    ev = p["ev"]
    dt = p["dt"]
    t = p["t0"] + np.arange(p["trace"].shape[1]) * dt
    ids = p["stations"]
    slat, slon = np.array(
        [[float(r[k]) for r in ids] for k in ["latitude", "longitude"]]
    )
    times = np.arange(4) * 20.0 + 10.0
    dist = np.arange(4) * 42.0
    lat, lon = bp_stack.point_at(
        ev["lat"], ev["lon"], dist / bp_stack.KM_PER_DEG, 315.0
    )
    tab = bp_stack.tt_table(
        ev["depth"], cache_dir=project / "data/backprojection" / ev["id"]
    )
    delays = bp_stack.time_shifts(lat, lon, slat, slon, ev["lat"], ev["lon"], *tab)[0]
    # Keep station-specific phase and amplitude in the real first-P pulse. Define
    # injection time at the peak of the array-mean wavelet energy envelope.
    select = (t >= 0) & (t < 12)
    wave = p["trace"][:, select].astype(float) * tukey(select.sum(), 0.5)
    wave /= abs(wave).max(axis=1)[:, None]
    center = t[select][np.mean(wave**2, axis=0).argmax()]
    wave_t = t[select] - center
    rng = np.random.default_rng(20150916)
    synthetic = rng.uniform(-0.04, 0.04, p["trace"].shape)
    for t_src, delay in zip(times, delays, strict=True):
        for i, row in enumerate(wave):
            synthetic[i] += np.interp(
                t - t_src - delay[i], wave_t, row, left=0, right=0
            )
    p["trace"] = synthetic.astype("f4")
    p["times"] = np.arange(0.0, 86.0, 2.0)
    p["clock"] = p["clock"][p["clock"] <= 102]
    work = out / "Illapel_four_pulses"
    work.mkdir(exist_ok=True)
    solve(p, work, 0.6)
    cube = np.zeros((len(p["clock"]), len(p["mean"])), dtype="f4")
    with (work / "sources.tsv").open() as src:
        for r in csv.DictReader(src, delimiter="\t"):
            j = round((float(r["aligned_P_s"]) - p["clock"][0]) / 2)
            cube[j, int(r["grid_index"])] += (
                float(r["real"]) ** 2 + float(r["imag"]) ** 2
            )
    power, _ = source_clock(cube, p)
    measured = []
    for i, u in enumerate(times):
        near = np.flatnonzero(abs(p["times"] - u) < 10)
        j, k = np.unravel_index(power[near].argmax(), power[near].shape)
        j = near[j]
        if power[j, k] <= 0:
            raise ValueError("No recovered synthetic source in the prescribed interval")
        location_error = (
            bp_stack.dist_az(lat[i], lon[i], p["glat"][k], p["glon"][k])[0]
            * bp_stack.KM_PER_DEG
        )
        ex, no = bp_stack.local_km(ev["lat"], ev["lon"], p["glat"][k], p["glon"][k])
        along = (no - ex) / np.sqrt(2.0)
        measured.append(
            (
                u,
                dist[i],
                lat[i],
                lon[i],
                p["times"][j],
                p["glat"][k],
                p["glon"][k],
                along,
                location_error,
            )
        )
    write_table(
        out / "Illapel_known_rupture.tsv",
        (
            "injected_s",
            "injected_distance_km",
            "true_lat",
            "true_lon",
            "recovered_s",
            "peak_lat",
            "peak_lon",
            "recovered_along_315_km",
            "position_error_km",
        ),
        measured,
    )


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--project", type=Path, required=True)
    a.add_argument("--cache", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    independent_lp(a.out)
    refinement(a.project, a.cache, a.out)
    known_rupture(a.project, a.cache, a.out)
