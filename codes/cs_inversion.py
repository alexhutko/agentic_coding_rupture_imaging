"""Locate sparse radiators from complex P-wave spectra, following Yin et al. (2018).

At one frequency d is the station spectrum and each column of A contains
the predicted P phases from one source. Minimize sum(abs(d-Ax)) plus lambda
times sum(abs(x)). Both moduli are complex magnitudes. The supplied MATLAB
high-frequency example uses lambda = 0.6 times the number of stations.
"""

import numpy as np
from scipy import sparse


def solve_columns(matrix, data, penalty):
    """Solve the complex absolute-deviation problem on a given set of grid points.

    An upper bound on a complex magnitude is a three-dimensional cone:
    t >= sqrt(real**2 + imag**2). There is one cone per residual and one per
    source. The station multipliers from the solution allow a test of whether any
    omitted grid point can improve the fit.
    """
    import clarabel

    n, k = matrix.shape
    re, im = (
        sparse.csc_matrix(matrix.real, dtype=float),
        sparse.csc_matrix(matrix.imag, dtype=float),
    )
    ident = sparse.eye(k, format="csc")
    real = sparse.vstack([sparse.hstack([re, -im]), sparse.hstack([-ident, 0 * ident])])
    imag = sparse.vstack([sparse.hstack([im, re]), sparse.hstack([0 * ident, -ident])])
    zero = sparse.csc_matrix((n + k, 2 * k))
    g = sparse.hstack(
        [
            sparse.vstack([zero, real, imag]),
            sparse.vstack(
                [-sparse.eye(n + k), sparse.csc_matrix((2 * (n + k), n + k))]
            ),
        ],
        format="csr",
    )
    # Clarabel takes one cone at a time in (magnitude bound, real, imaginary) order.
    order = np.arange(3 * (n + k)).reshape(3, -1).T.ravel()
    g = g[order].tocsc()
    rhs = np.zeros((n + k, 3))
    rhs[:n, 1] = data.real
    rhs[:n, 2] = data.imag
    cost = np.r_[np.zeros(2 * k), np.ones(n), np.full(k, penalty)]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.tol_gap_rel = 2.0e-7
    settings.tol_feas = 1.0e-8
    solver = clarabel.DefaultSolver(
        sparse.csc_matrix((len(cost), len(cost))),
        cost,
        g,
        rhs.ravel(),
        [clarabel.SecondOrderConeT(3) for _ in range(n + k)],
        settings,
    )
    sol = solver.solve()
    if str(sol.status) not in ("Solved", "AlmostSolved"):
        raise ArithmeticError(f"Complex sparse inversion stopped with {sol.status}")
    x = np.asarray(sol.x)
    mult = np.asarray(sol.z).reshape(-1, 3)[:n]
    return x[:k] + 1j * x[k : 2 * k], -mult[:, 1] - 1j * mult[:, 2]


def sparse_sources(steering_h, data, first_correlation, fraction=0.6, tolerance=0.003):
    """Return source cells, complex strengths and a relative whole-grid optimality bound.

    Rows of steering_h are conjugated station phase vectors. A zero source is
    optimal if no grid point correlates above lambda with the residual phases.
    Otherwise solve on candidate columns, then scan the entire grid with the
    dual residual. Rescaling it to satisfy every station and source constraint
    supplies a lower bound on the objective. A small primal–dual gap certifies
    the numerical solution even where adjacent source cells are nearly identical.
    """
    penalty = fraction * len(data)
    norm = float(np.abs(data).sum())
    if norm == 0 or np.max(np.abs(first_correlation)) <= penalty:
        return np.array([], int), np.array([], complex), 0.0
    active = np.array([], int)
    score = np.abs(first_correlation).copy()
    for _ in range(50):
        score[active] = -np.inf
        eligible = np.flatnonzero(score > penalty)
        if not len(eligible):
            raise ArithmeticError("No violating source column before convergence")
        new = eligible[np.argsort(score[eligible])[-min(6, len(eligible)) :]]
        active = np.union1d(active, new)
        a = steering_h[active].conj().T.astype(complex)
        x, y = solve_columns(a, data, penalty)
        score = np.abs(steering_h @ y.astype(np.complex64))
        scale = min(
            1.0,
            1.0 / max(float(np.abs(y).max()), 1e-15),
            penalty / max(float(score.max()), 1e-15),
        )
        primal = float(np.abs(data - a @ x).sum() + penalty * np.abs(x).sum())
        dual = float(np.vdot(y, data).real * scale)
        gap = max(0.0, (primal - dual) / max(primal, 1e-15))
        if gap <= tolerance:
            keep = np.abs(x) > 1.0e-6 * max(np.abs(x).max(), 1e-15)
            return active[keep], x[keep], gap
    raise ArithmeticError(
        f"Whole-grid relative optimality gap {gap:g} exceeds {tolerance:g}"
    )


def source_power(traces, t0, dt, shifts, weight, delay, mean, valid, times, band,
                 window, step, fraction=0.6):
    """Invert fixed P windows on the same stations and travel times as BP and MUSIC.

    At each frequency solve Yin et al.'s complex L1 residual plus sparse-source
    penalty. A station's weight multiplies its residual. Weights sum to the
    station count so changing their overall scale leaves the penalty unchanged.
    Summed squared coefficients are reported at origin time u minus mean dT.
    """
    from run_CS import spectra
    from cs_figures import source_clock

    samples = t0 + dt * np.arange(traces.shape[1])
    aligned = np.stack([np.interp(samples + shift, samples, tr) for shift, tr in zip(shifts, traces, strict=True)])
    first = np.floor((times[0] + mean[valid].min()) / step) * step
    last = np.ceil((times[-1] + mean[valid].max()) / step) * step + step
    clock = np.arange(first, last + step / 2, step)
    selected = np.flatnonzero(valid)
    w = np.asarray(weight, float) / np.mean(weight)
    p = dict(trace=aligned, dt=dt, t0=t0, width=window, clock=clock,
             band=band, valid=valid, times=times, mean=mean)
    frequencies, phases, scale, _ = spectra(p)
    if not len(frequencies):
        raise ValueError("No CS frequencies inside the requested passband and window")
    power = np.zeros((len(clock), len(delay)), dtype="f4")
    max_gap = 0.
    for k, freq in enumerate(frequencies):
        operator = np.ascontiguousarray(np.exp((2j*np.pi*freq)*delay[selected]) * w, dtype="c8")
        # At the zero-source solution the L1 subgradient is the observed unit phase.
        phase = np.ascontiguousarray(phases[k])
        corr = operator @ phase
        for j in range(len(clock)):
            idx, x, gap = sparse_sources(operator, w * phase[:, j], corr[:, j], fraction)
            power[j, selected[idx]] += np.abs(x * scale[k, j])**2
            max_gap = max(max_gap, gap)
    field, _ = source_clock(power, p)
    return field, frequencies, max_gap
