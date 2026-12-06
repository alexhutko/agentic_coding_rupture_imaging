"""Sparse inversion of teleseismic P-wave spectra, following Yao et al. (2011).

A column of A is the phase at each station from one grid point. At a single
frequency d contains the observed complex station amplitudes. Find complex
source amplitudes q that minimize 0.5 ||Aq - d||² + lambda sum |q|. The
absolute values couple the real and imaginary parts of each source. Reserve
entire stations to test whether the inferred sources predict unseen data.
"""

from figure_titles import heading as figure_heading

import argparse
import json
from pathlib import Path

import numpy as np


def shrink(z, threshold):
    """Reduce a complex coefficient's modulus and retain its phase."""
    return z * np.maximum(0.0, 1.0 - threshold / np.maximum(np.abs(z), np.finfo(float).tiny))


def invert(A, d, fraction, tolerance=0.002):
    """Complex LASSO by coordinate descent on the most violated columns.

    Check the dual bound on the *whole* grid after each active-set solve. The
    returned gap is an upper bound on excess objective relative to the solution.
    Columns are normalized on the fitting stations and rescaled before prediction.
    """
    if not 0 < fraction <= 1 or A.ndim != 2 or d.shape != (len(A),):
        raise ValueError(
            "Supply a station-by-source matrix, a station vector and 0 < lambda fraction <= 1"
        )
    norm = np.linalg.norm(A, axis=0)
    if (
        not np.isfinite(A).all()
        or not np.isfinite(d).all()
        or min(norm) <= 0
        or np.linalg.norm(d) == 0
    ):
        raise ValueError("Nonfinite or zero-energy observations or steering vectors")
    X = np.ascontiguousarray((A / norm).T.conj())
    b = X @ d
    lam = fraction * max(abs(b))
    q = np.zeros(len(b), complex)
    active = np.array([], int)
    residual = d.copy()
    for attempt in range(65):
        corr = X @ residual
        theta = residual * min(1.0, lam / max(float(abs(corr).max()), np.finfo(float).tiny))
        objective = 0.5 * np.vdot(residual, residual).real + lam * abs(q).sum()
        dual = np.vdot(theta, d).real - 0.5 * np.vdot(theta, theta).real
        gap = max(0.0, objective - dual) / max(objective, np.finfo(float).tiny)
        if gap <= tolerance or attempt == 64:
            return q / norm, float(gap)
        violation = np.abs(corr) - lam
        violation[active] = -np.inf
        worst = np.argsort(violation)[-8:]
        active = np.union1d(active[abs(q[active]) > 0], worst[violation[worst] > 0])
        if not len(active):
            raise ArithmeticError("Empty sparse working set with a positive dual gap")
        gram = X[active] @ X[active].conj().T
        coef = q[active].copy()
        gradient = b[active] - gram @ coef
        for sweep in range(300):
            largest = 0.0
            for k in range(len(active)):
                update = shrink(coef[k] + gradient[k], lam) - coef[k]
                if abs(update) > 0:
                    coef[k] += update
                    gradient -= gram[:, k] * update
                    largest = max(largest, abs(update))
            if largest < 0.0001 * lam:
                break
        q[active] = coef
        residual = d - X[active].conj().T @ coef
    raise AssertionError("Unreachable end of sparse inversion")


def select(A, d, group, fractions):
    """Choose lambda on the tuning stations. Score the chosen fit once on the test stations."""
    fit, tuning, test = group >= 2, group == 1, group == 0
    tested = []

    def error(mask, coef):
        return np.linalg.norm(A[mask] @ coef - d[mask]) / np.linalg.norm(d[mask])

    for fraction in fractions:
        q, gap = invert(A[fit], d[fit], fraction)
        tested.append((fraction, float(error(tuning, q)), gap))
    chosen = min(tested, key=lambda item: item[1])[0]
    q, gap = invert(A[~test], d[~test], chosen)
    return q, chosen, float(error(test, q)), gap, tested


def study(project, cache, out, spacing=4.0):
    """First Tohoku comparison using the archived North American P records and MCCC shifts."""
    import matplotlib

    matplotlib.use("Agg")
    import bp_stack
    import matplotlib.pyplot as plt
    from compare_imaging import REFERENCES, observations, write_table
    from comparison_figures import panel, relative
    from imaging_options import scales
    from music import spectral_windows
    from plot_paired_imaging import footer, save

    name, bounds, _ = REFERENCES["Tohoku"]
    event_dir = project / "results/backprojection" / name
    state = json.loads((event_dir / "render-state.json").read_text())
    ev = state["ev"]
    array = next(a for a in state["arrays"] if a["name"] == "NA_az040")
    tr, t0, dt, ids, slat, slon, sh, *_ = observations(project, name, array, state, cache)
    glat, glon, lat, lon = bp_stack.make_grid(
        ev["lat"], ev["lon"], state["par"]["grid_hw"], spacing / bp_stack.KM_PER_DEG, bounds
    )
    table = bp_stack.tt_table(ev["depth"], cache_dir=project / "data/backprojection" / name)
    delay = bp_stack.time_shifts(glat, glon, slat, slon, ev["lat"], ev["lon"], *table)[0]
    valid = np.isfinite(delay).all(axis=1)
    delay = delay[valid]
    frequency = 0.5
    A = np.exp((-2j * np.pi * frequency) * delay.T)
    dist, bearings = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)
    order = np.lexsort((ids, dist, bearings))
    group = np.empty(len(ids), int)
    group[order] = np.arange(len(ids)) % 5
    out.mkdir(parents=True, exist_ok=True)
    write_table(
        out / "Tohoku_CS_stations.tsv",
        ("station", "latitude", "longitude", "station_split"),
        [
            (s, y, x, ("test", "tuning", "fit", "fit", "fit")[g])
            for s, y, x, g in zip(ids, slat, slon, group, strict=True)
        ],
    )
    divisor = scales(tr, t0, dt, sh, -5.0, array["norm_win_end"], "peak")
    iy, ix = np.unravel_index(
        np.argmin(bp_stack.dist_az(ev["lat"], ev["lon"], glat, glon)[0]), (len(lat), len(lon))
    )
    good = np.flatnonzero(valid)
    known = [
        int(np.flatnonzero(good == np.ravel_multi_index((iy, ix), (len(lat), len(lon))))[0]),
        int(
            np.flatnonzero(
                good
                == np.ravel_multi_index(
                    (iy + round(52 / spacing), ix + round(24 / spacing)), (len(lat), len(lon))
                )
            )[0]
        ),
    ]
    rng = np.random.default_rng(3178)
    synth = A[:, known[0]] + 0.7j * A[:, known[1]]
    synth += 0.03 * (rng.normal(size=len(ids)) + 1j * rng.normal(size=len(ids)))
    examples = [("Two prescribed sources", synth, None)]
    for clock in (30.0, 60.0):
        seconds = clock + (np.arange(round(10 / dt)) - (round(10 / dt) - 1) / 2) * dt
        sampling = t0 + np.arange(tr.shape[1]) * dt
        waves = np.array(
            [
                np.interp(seconds + s, sampling, row) / amp
                for row, s, amp in zip(tr, sh, divisor, strict=True)
            ]
        )
        bins, spectra = spectral_windows(waves, 1 / dt, (0.25, 1.0))
        f = int(np.argmin(abs(bins - frequency)))
        if not np.isclose(bins[f], frequency):
            raise ValueError("The observed Fourier bin must match the steering frequency")
        examples.append((f"P window centered at {clock:g} s", spectra[f, :, 0], clock))
    fig, axs = plt.subplots(1, 3, figsize=(10.2, 4.6))
    fig.subplots_adjust(left=0.065, right=0.98, top=0.80, bottom=0.30, wspace=0.22)
    az = np.degrees(np.angle(np.mean(np.exp(1j * np.deg2rad(bearings))))) % 360
    sparse = []
    metrics = []
    tuning = []
    for i, (label, d, clock) in enumerate(examples):
        q, lam, test_error, gap, grid = select(A, d, group, (0.08, 0.16, 0.32))
        field = np.zeros(len(glat))
        field[valid] = relative(abs(q) ** 2)
        im = panel(axs[i], dict(lat_vec=lat, lon_vec=lon), ev, field, valid, az, i == 2)
        keep = np.flatnonzero(abs(q) > np.finfo(float).eps * max(abs(q)))
        axs[i].scatter(
            glon[good[keep]],
            glat[good[keep]],
            s=5 + 60 * field[good[keep]],
            c=field[good[keep]],
            cmap=im.cmap,
            vmin=0,
            vmax=1,
            edgecolor="#404040",
            lw=0.35,
            zorder=8,
        )
        if i == 0:
            axs[i].scatter(
                glon[good[known]], glat[good[known]], marker="+", s=70, lw=1.4, c="black", zorder=10
            )
        axs[i].set_title(label + f"\nTest residual {test_error:.2f}", fontsize=9)
        metrics.append((label, frequency, lam, test_error, gap, len(keep)))
        tuning.extend((label, *v) for v in grid)
        for j in keep:
            sparse.append(
                (
                    label,
                    glat[good[j]],
                    glon[good[j]],
                    q[j].real,
                    q[j].imag,
                    field[good[j]],
                    "NA" if clock is None else clock - delay[j].mean(),
                )
            )
    figure_heading(fig,
        f"2011-03-11 M9.1 Tohoku, Japan  ·  North America (N={len(ids)})\nCompressive sensing of 0.5 Hz P waves",
        fontsize=13,
        y=0.975,
    )
    cb = fig.colorbar(im, cax=fig.add_axes([0.35, 0.205, 0.30, 0.02]), orientation="horizontal")
    cb.set_label("Relative squared source coefficient", fontsize=8)
    footer(
        fig,
        "Crosses mark the two prescribed sources. Each map is scaled by its largest squared coefficient. Observed times refer to the center of a 10 s aligned P window. The residual is the complex spectral prediction error on withheld stations divided by their observed amplitude norm. A zero prediction gives 1.",
    )
    save(fig, out, "Tohoku_North_America_compressive_sensing")
    write_table(
        out / "Tohoku_CS_validation.tsv",
        (
            "window",
            "frequency_Hz",
            "lambda_over_max",
            "withheld_relative_error",
            "relative_dual_gap",
            "nonzero_sources",
        ),
        metrics,
    )
    write_table(
        out / "Tohoku_CS_tuning.tsv",
        ("window", "lambda_over_max", "tuning_relative_error", "relative_dual_gap"),
        tuning,
    )
    write_table(
        out / "Tohoku_CS_sources.tsv",
        (
            "window",
            "latitude",
            "longitude",
            "coefficient_real",
            "coefficient_imag",
            "relative_squared_modulus",
            "source_time_s",
        ),
        sparse,
    )
    write_table(
        out / "Tohoku_CS_synthetic.tsv",
        ("latitude", "longitude", "coefficient_real", "coefficient_imag"),
        [
            (glat[good[j]], glon[good[j]], a.real, a.imag)
            for j, a in zip(known, (1 + 0j, 0.7j), strict=True)
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument(
        "--input-cache", type=Path, help="optional local cache of the aligned catalog observations"
    )
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--spacing-km", type=float, default=4.0)
    a = p.parse_args()
    study(a.project.resolve(), a.input_cache, a.out, a.spacing_km)
