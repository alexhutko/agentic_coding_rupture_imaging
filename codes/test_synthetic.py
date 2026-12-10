#!/usr/bin/env python3
"""
test_synthetic.py - known-answer tests of the backprojection codes with
synthetic data.  No network access and no downloaded data are needed.

Run from the project directory:
    ./codes/test_synthetic.py        (or .venv/bin/python codes/test_synthetic.py)
Each test prints PASS or FAIL with the numbers it measured.  The exit
status is 0 only if all thirteen tests pass. The same checks run under
pytest, with each measurement reported if its tolerance is exceeded.

Common setup (unless a test says otherwise)
    Epicenter at 0 N, 0 E, depth 20 km.  40 stations at random positions in
    an azimuth wedge 300-350 deg, 35-85 deg away.  Each trace is zero
    except for a 1 Hz Ricker pulse at the time a P wave from the stated
    source would arrive.  Band 0.25-1.0 Hz, grid +-2 deg at 0.1 deg,
    5 s power window, 10 s frame averaging, as for an M 6.9 event.

What these tests can and cannot show
    The synthetic arrival times are computed with the same travel-time
    table and distance formula as the stacking, so the tests check the
    logic (signs, indexing, windows, metrics), not the accuracy of the
    Earth model or of the distance formula. Each check gives its tolerance.
    The tolerances for the point-source response and unilateral rupture
    tests are estimates.
"""

import os
import sys

# Start again with the project's own Python (.venv) if this one lacks the
# packages, as run_BP.py does.
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import obspy  # noqa: F401
    import scipy  # noqa: F401
except ImportError:
    venv_python = os.path.join(HERE, ".venv", "bin", "python")
    if os.path.exists(venv_python) and not sys.prefix.startswith(
        os.path.join(HERE, ".venv")
    ):
        os.execv(venv_python, [venv_python] + sys.argv)
    raise

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bp_align  # noqa: E402
import bp_data  # noqa: E402
import bp_metrics  # noqa: E402
import bp_params  # noqa: E402
import bp_stack  # noqa: E402

EV_LAT, EV_LON, EV_DEPTH = 0.0, 0.0, 20.0
DT = 0.05  # trace sample interval (s)
T0 = -140.0  # trace start relative to predicted P (s)
T_END = 60.0  # BP end time (s)
N_SAMP = int(round((T_END + 55.0 - T0) / DT)) + 1
FMIN, FMAX = 0.25, 1.0
T_WIN = bp_params.power_window(FMIN, FMAX)  # 5 s
T_AVG = 10.0
ARRAY_AZ = 325.0  # center of the station wedge

TABLE = None  # travel-time table, made once (and kept in data_cache/)
CACHE_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "..",
    "data",
    "backprojection",
    "synthetic",
)


def table():
    global TABLE
    if TABLE is None:
        TABLE = bp_stack.tt_table(EV_DEPTH, "iasp91", CACHE_DIR)
    return TABLE


def make_stations(n_sta=40, seed=1):
    """Random stations in the azimuth wedge 300-350 deg at 35-85 deg."""
    rng = np.random.default_rng(seed)
    az = rng.uniform(300.0, 350.0, n_sta)
    dist = rng.uniform(35.0, 85.0, n_sta)
    lat, lon = bp_stack.point_at(EV_LAT, EV_LON, dist, az)
    return lat, lon


def ricker(t, freq=1.0):
    """Ricker pulse with peak frequency freq (Hz), centered on t = 0."""
    a = (np.pi * freq * t) ** 2
    return (1.0 - 2.0 * a) * np.exp(-a)


def synthetic_traces(sta_lat, sta_lon, sources, fmin=FMIN, fmax=FMAX):
    """
    Traces for a list of point sources (lat, lon, tau, amplitude), filtered
    to the band and normalized like data.  Returns [n_sta, N_SAMP].
    """
    tab_dist, tab_time = table()
    t = T0 + DT * np.arange(N_SAMP)
    tr = np.zeros((len(sta_lat), N_SAMP))
    for s_lat, s_lon, s_tau, s_amp in sources:
        dT, dmin, dmax = bp_stack.time_shifts(
            np.array([s_lat]),
            np.array([s_lon]),
            sta_lat,
            sta_lon,
            EV_LAT,
            EV_LON,
            tab_dist,
            tab_time,
        )
        for i in range(len(sta_lat)):
            tr[i] += s_amp * ricker(t - (s_tau + dT[0, i]))
    tr = bp_stack.bandpass(tr, DT, fmin, fmax)
    return bp_stack.normalize_traces(tr, T0, DT, np.zeros(len(sta_lat)), -5.0, 60.0)


def run_stack(
    tr, sta_lat, sta_lon, nroot, grid_hw=2.0, step=0.1, t_win=T_WIN, t_avg=T_AVG
):
    """Grid, time shifts and stack for the common setup.  Returns everything the tests need."""
    tab_dist, tab_time = table()
    glat, glon, lat_vec, lon_vec = bp_stack.make_grid(EV_LAT, EV_LON, grid_hw, step)
    dT, dmin, dmax = bp_stack.time_shifts(
        glat, glon, sta_lat, sta_lon, EV_LAT, EV_LON, tab_dist, tab_time
    )
    weight = bp_stack.station_weights(sta_lat, sta_lon, bp_params.WEIGHT_DIST_KM)
    cube = bp_stack.stack(
        tr,
        T0,
        DT,
        dT,
        np.zeros(len(sta_lat)),
        weight,
        -30.0,
        T_END,
        0.1,
        1.0,
        nroot,
        t_win,
        t_avg,
        save_unsmoothed=True,
    )
    return cube, glat, glon, lat_vec, lon_vec


def cube_max(power, tau, glat, glon):
    """Location and time of the largest value of a cube."""
    g, k = np.unravel_index(np.argmax(power), power.shape)
    return glat[g], glon[g], tau[k]


def line_source(az, length_km, speed, step_s):
    """Point sources every step_s seconds along azimuth az from the epicenter."""
    sources = []
    t = 0.0
    while speed * t <= length_km + 1.0e-6:
        lat, lon = bp_stack.point_at(
            EV_LAT, EV_LON, speed * t / bp_stack.KM_PER_DEG, az
        )
        sources.append((float(lat), float(lon), t, 1.0))
        t += step_s
    return sources


def metrics_for(sources, sta_lat, sta_lon, nroot=2):
    """Stack a synthetic source and its ARF and return the rupture metrics."""
    tr = synthetic_traces(sta_lat, sta_lon, sources)
    cube, glat, glon, lat_vec, lon_vec = run_stack(tr, sta_lat, sta_lon, nroot)
    arf_tr = bp_stack.arf_traces(len(sta_lat), N_SAMP, T0, DT, 2.0, FMIN, FMAX)
    arf_cube, glat, glon, lat_vec, lon_vec = run_stack(arf_tr, sta_lat, sta_lon, nroot)
    arf = bp_metrics.arf_metrics(
        arf_cube["root"], arf_cube["tau"], glat, glon, lat_vec, lon_vec, EV_LAT, EV_LON
    )
    pk = bp_metrics.peaks(cube["root"], cube["tau"], glat, glon)
    m = bp_metrics.rupture_metrics(pk, EV_LAT, EV_LON, len(lat_vec), len(lon_vec), arf)
    return m, arf


# ----------------------------------------------------------------------
def check_01_point_source_off_center():
    """Point source at (+0.5, -0.3) deg, tau = 20 s: found within one cell and 1 s, N = 1, 2, 4."""
    sta_lat, sta_lon = make_stations()
    tr = synthetic_traces(sta_lat, sta_lon, [(0.5, -0.3, 20.0, 1.0)])
    ok = True
    text = []
    for nroot in [1, 2, 4]:
        cube, glat, glon, lat_vec, lon_vec = run_stack(tr, sta_lat, sta_lon, nroot)
        lat, lon, tau = cube_max(cube["root"], cube["tau"], glat, glon)
        good = (
            abs(lat - 0.5) <= 0.1001
            and abs(lon + 0.3) <= 0.1001
            and abs(tau - 20.0) <= 1.0
        )
        ok = ok and good
        text.append("N=%d: lat %.2f lon %.2f tau %.0f" % (nroot, lat, lon, tau))
    return ok, "; ".join(text)


def check_02_point_source_at_hypocenter():
    """Point source at the hypocenter, tau = 0: peak at the center cell at tau = 0 +- 0.5 s."""
    sta_lat, sta_lon = make_stations()
    tr = synthetic_traces(sta_lat, sta_lon, [(EV_LAT, EV_LON, 0.0, 1.0)])
    ok = True
    text = []
    for nroot in [1, 2]:
        cube, glat, glon, lat_vec, lon_vec = run_stack(tr, sta_lat, sta_lon, nroot)
        lat, lon, tau = cube_max(cube["root"], cube["tau"], glat, glon)
        ok = ok and abs(lat) < 1e-6 and abs(lon) < 1e-6 and abs(tau) <= 0.5
        text.append("N=%d: lat %.2f lon %.2f tau %.1f" % (nroot, lat, lon, tau))
    return ok, "; ".join(text)


def check_03_two_sources():
    """Two equal sources 100 km and 30 s apart: two maxima, each within one cell and 1.5 s; linear amplitudes within 20%."""
    sta_lat, sta_lon = make_stations()
    lat2, lon2 = bp_stack.point_at(EV_LAT, EV_LON, 100.0 / bp_stack.KM_PER_DEG, 55.0)
    truth = [(EV_LAT, EV_LON, 5.0), (float(lat2), float(lon2), 35.0)]
    tr = synthetic_traces(
        sta_lat,
        sta_lon,
        [
            (truth[0][0], truth[0][1], truth[0][2], 1.0),
            (truth[1][0], truth[1][1], truth[1][2], 1.0),
        ],
    )
    cube, glat, glon, lat_vec, lon_vec = run_stack(tr, sta_lat, sta_lon, 1)
    pk = bp_metrics.peaks(cube["lin"], cube["tau"], glat, glon)
    curve = pk["pow"] / pk["pow"].max()
    k_max = bp_metrics.local_maxima(curve, 0.5)
    ok = len(k_max) == 2
    text = ["%d maxima" % len(k_max)]
    if ok:
        for k, (lat, lon, tau) in zip(k_max, truth):
            good = (
                abs(pk["lat"][k] - lat) <= 0.1001
                and abs(pk["lon"][k] - lon) <= 0.1001
                and abs(pk["time"][k] - tau) <= 1.5
            )
            ok = ok and good
            text.append(
                "t %.0f lat %.2f lon %.2f (true %.0f %.2f %.2f)"
                % (pk["time"][k], pk["lat"][k], pk["lon"][k], tau, lat, lon)
            )
        ratio = curve[k_max[0]] / curve[k_max[1]]
        ok = ok and 0.8 <= ratio <= 1.25
        text.append("amplitude ratio %.2f" % ratio)
    return ok, "; ".join(text)


def check_04_alignment():
    """Random shifts +-2 s, noise at SNR 5, one inverted and one noise-only trace."""
    rng = np.random.default_rng(4)
    n_sta = 40
    t = T0 + DT * np.arange(N_SAMP)
    delay = rng.uniform(-2.0, 2.0, n_sta)
    i_inv, i_noise = 7, 23
    # The pulse here is a 3 s triangle followed by a weaker, longer coda,
    # so that it has energy in both the low band and the BP band (a 1 Hz
    # Ricker pulse has almost none below 0.25 Hz).
    raw = np.zeros((n_sta, N_SAMP))
    for i in range(n_sta):
        if i == i_noise:
            continue
        tt = t - delay[i]
        raw[i] = np.maximum(0.0, 1.0 - np.abs(tt - 1.5) / 1.5) - 0.5 * np.maximum(
            0.0, 1.0 - np.abs(tt - 5.0) / 2.0
        )
    raw[i_inv] = -raw[i_inv]
    # White noise scaled so that the BP-band signal-to-noise ratio (as the
    # code defines it: ratio of largest amplitudes) is about 5.
    noise = rng.standard_normal((n_sta, N_SAMP))
    sig_amp = np.abs(bp_stack.bandpass(raw[0], DT, FMIN, FMAX)).max()
    noise_amp = np.abs(bp_stack.bandpass(noise[0], DT, FMIN, FMAX)).max()
    raw = raw + noise * sig_amp / noise_amp / 5.0
    tr_lo = bp_stack.bandpass(raw, DT, 0.05, 0.25)
    tr_bp = bp_stack.bandpass(raw, DT, FMIN, FMAX)
    par = {
        "xc_win_lo": 10.0,
        "xc_win_hi": 5.0,
        "xc_maxlag": 5.0,
        "ccmin": 0.55,
        "fmin": FMIN,
        "fmax": FMAX,
    }
    ok = True
    text = []

    # As in run_BP.py, the signal-to-noise check comes before alignment.
    snr = np.array([bp_data.snr_ratio(tr_bp[i], T0, DT) for i in range(n_sta)])
    keep_in = snr >= bp_params.SNR_MIN
    ok = ok and (not keep_in[i_noise]) and keep_in.sum() == n_sta - 1
    text.append(
        "SNR check culls the noise-only trace: %s (its SNR %.1f, median of the others %.1f)"
        % (not keep_in[i_noise], snr[i_noise], np.median(snr[keep_in]))
    )

    # Regional mode: the inverted trace must be culled, not flipped.
    reg = bp_align.align_array(tr_lo, tr_bp, T0, DT, keep_in, par, allow_flip=False)
    good = reg["keep"]
    err = (reg["shift"][good] - reg["shift"][good].mean()) - (
        delay[good] - delay[good].mean()
    )
    rms = np.sqrt(np.mean(err**2))
    ok = ok and rms <= 0.1 and (not reg["keep"][i_inv]) and good.sum() == n_sta - 2
    ok = ok and reg["reason"][i_inv] == "polarity reversed"
    text.append(
        'regional: rms shift error %.3f s, %d kept, inverted trace "%s", pass 2 %s'
        % (rms, good.sum(), reg["reason"][i_inv], reg["pass2"])
    )

    # Global mode: the inverted trace must be flipped and kept.
    par["ccmin"] = 0.45
    glo = bp_align.align_array(tr_lo, tr_bp, T0, DT, keep_in, par, allow_flip=True)
    good = glo["keep"]
    err = (glo["shift"][good] - glo["shift"][good].mean()) - (
        delay[good] - delay[good].mean()
    )
    rms = np.sqrt(np.mean(err**2))
    others = good.copy()
    others[i_inv] = False
    flipped = glo["keep"][i_inv] and np.all(glo["pol"][others] == -glo["pol"][i_inv])
    ok = ok and rms <= 0.1 and flipped and good.sum() == n_sta - 1
    text.append(
        "global: rms shift error %.3f s, %d kept, inverted trace flipped: %s"
        % (rms, good.sum(), flipped)
    )

    # For the record (not a pass condition): what the low-band correlation
    # check alone would do with the noise-only trace if the SNR check had
    # let it through.  It is NOT rejected: in a 10 s window of 0.05-0.25 Hz
    # data there are so few independent samples that noise correlates well
    # with anything once the best lag is searched for.
    par["ccmin"] = 0.55
    alone = bp_align.align_array(
        tr_lo, tr_bp, T0, DT, np.ones(n_sta, dtype=bool), par, allow_flip=False
    )
    text.append(
        "WEAKNESS: without the SNR check the alignment keeps the noise-only trace: %s (its low-band CC %.2f)"
        % (alone["keep"][i_noise], alone["cc_lo"][i_noise])
    )
    return ok, "; ".join(text)


def check_05_arf():
    """ARF: peak at the hypocenter at tau = 0; elongated toward the array; swims toward the array at about 1/p."""
    sta_lat, sta_lon = make_stations()
    tab_dist, tab_time = table()
    arf_tr = bp_stack.arf_traces(len(sta_lat), N_SAMP, T0, DT, 2.0, FMIN, FMAX)
    cube, glat, glon, lat_vec, lon_vec = run_stack(arf_tr, sta_lat, sta_lon, 1)
    lat, lon, tau = cube_max(cube["lin"], cube["tau"], glat, glon)
    ok = abs(lat) < 1e-6 and abs(lon) < 1e-6 and abs(tau) <= 0.5
    text = ["peak at lat %.2f lon %.2f tau %.1f" % (lat, lon, tau)]

    # Shape of the time-summed image.
    image = cube["lin"].sum(axis=1).reshape(len(lat_vec), len(lon_vec))
    size = bp_metrics.half_max_size(image, lat_vec, lon_vec, EV_LAT, EV_LON)
    az_diff = abs((size["major_az"] - ARRAY_AZ + 90.0) % 180.0 - 90.0)
    ok = ok and az_diff <= 20.0 and size["major_km"] > 1.5 * size["minor_km"]
    text.append(
        "50%% patch %.0f x %.0f km, long axis %.0f deg (array at %.0f)"
        % (size["major_km"], size["minor_km"], size["major_az"], ARRAY_AZ)
    )

    # Swimming: before frame averaging the peak moves toward the array.
    # p = mean horizontal slowness of the array (s/km).
    d, az = bp_stack.dist_az(EV_LAT, EV_LON, sta_lat, sta_lon)
    p = (
        np.mean(
            np.interp(d + 0.5, tab_dist, tab_time)
            - np.interp(d - 0.5, tab_dist, tab_time)
        )
        / bp_stack.KM_PER_DEG
    )
    pk = bp_metrics.peaks(cube["lin_raw"], cube["tau"], glat, glon)
    sel = np.abs(pk["time"]) <= 3.0
    x, y = bp_stack.local_km(EV_LAT, EV_LON, pk["lat"][sel], pk["lon"][sel])
    toward = x * np.sin(np.radians(ARRAY_AZ)) + y * np.cos(np.radians(ARRAY_AZ))
    swim = np.polyfit(pk["time"][sel], toward, 1)[0]
    ok = ok and 0.5 / p <= swim <= 2.0 / p
    text.append(
        "swims toward the array at %.1f km/s (1/p = %.1f km/s)" % (swim, 1.0 / p)
    )
    return ok, "; ".join(text)


def check_06_arf_band_and_root():
    """ARF 50% area: smaller at 0.5-2 Hz than at 0.25-1 Hz; smaller for the Nth-root stack than for linear."""
    sta_lat, sta_lon = make_stations()
    area = {}
    for f1, f2 in [(0.25, 1.0), (0.5, 2.0)]:
        arf_tr = bp_stack.arf_traces(len(sta_lat), N_SAMP, T0, DT, 1.0, f1, f2)
        for nroot in [2, 4]:
            cube, glat, glon, lat_vec, lon_vec = run_stack(
                arf_tr, sta_lat, sta_lon, nroot, t_win=bp_params.power_window(f1, f2)
            )
            for key in ["lin", "root"]:
                image = cube[key].sum(axis=1).reshape(len(lat_vec), len(lon_vec))
                size = bp_metrics.half_max_size(image, lat_vec, lon_vec, EV_LAT, EV_LON)
                area[(f1, key if key == "lin" else nroot)] = size["area_km2"]
    ok = (
        area[(0.5, "lin")] < area[(0.25, "lin")]
        and area[(0.25, 2)] < area[(0.25, "lin")]
        and area[(0.25, 4)] < area[(0.25, "lin")]
    )
    text = (
        "area km2: 0.25-1 Hz linear %.0f, N=2 %.0f, N=4 %.0f; 0.5-2 Hz linear %.0f"
        % (area[(0.25, "lin")], area[(0.25, 2)], area[(0.25, 4)], area[(0.5, "lin")])
    )
    return ok, text


def check_07_unilateral():
    """Unilateral rupture, 100 km at 3 km/s: speed 3.0 +- 0.6, azimuth within 20 deg, percent unilateral > 80."""
    sta_lat, sta_lon = make_stations()
    ok = True
    text = []
    # Toward azimuth 20 deg, then directly away from the array (azimuth 145 deg).
    for az_true in [20.0, 145.0]:
        m, arf = metrics_for(line_source(az_true, 100.0, 3.0, 5.0), sta_lat, sta_lon)
        az_err = abs((m["axis_az"] - az_true + 180.0) % 360.0 - 180.0)
        good = (
            abs(m["speed"] - 3.0) <= 0.6
            and az_err <= 20.0
            and m["unilateral_pct"] > 80.0
        )
        ok = ok and good
        text.append(
            "az %.0f: speed %.2f +- %.2f km/s, axis %.0f deg, unilateral %.0f%%, length %.0f km, "
            "duration(25%%) %.0f s, resolved %s"
            % (
                az_true,
                m["speed"],
                m["speed_err"],
                m["axis_az"],
                m["unilateral_pct"],
                m["length"],
                m["dur25"],
                m["resolved"],
            )
        )
    return ok, "; ".join(text)


def check_08_bilateral():
    """Symmetric bilateral rupture, 60 km each way: percent unilateral < 30."""
    sta_lat, sta_lon = make_stations()
    sources = line_source(20.0, 60.0, 3.0, 5.0) + line_source(200.0, 60.0, 3.0, 5.0)[1:]
    m, arf = metrics_for(sources, sta_lat, sta_lon)
    ok = m["unilateral_pct"] < 30.0
    return ok, "unilateral %.0f%%, forward %.0f km, backward %.0f km, axis %.0f deg" % (
        m["unilateral_pct"],
        m["l_plus"],
        m["l_minus"],
        m["axis_az"],
    )


def check_09_root_identity():
    """Identical traces: the Nth-root beam equals the input trace; N = 1 equals the linear beam."""
    rng = np.random.default_rng(9)
    one = rng.standard_normal(2001).astype(np.float32)
    tr = np.tile(one, (12, 1))
    dT = np.zeros((1, 12), dtype=np.float32)
    weight = rng.uniform(0.2, 1.0, 12)
    tau = 0.05 * np.arange(2001)
    ok = True
    text = []
    for nroot in [1, 2, 4]:
        lin, root = bp_stack.stack_beams(
            tr, 0.0, 0.05, dT, np.zeros(12), weight, tau, nroot
        )
        err_lin = np.abs(lin[0] - one).max()
        err_root = np.abs(root[0] - one).max()
        ok = ok and err_lin < 1e-4 and err_root < 1e-4
        text.append(
            "N=%d: max error linear %.1e, root %.1e" % (nroot, err_lin, err_root)
        )
    return ok, "; ".join(text)


def check_10_thinning():
    """Dense-patch thinning preserves isolated stations elsewhere in the array."""
    rng = np.random.default_rng(10)
    lat = np.r_[40 + rng.normal(0, 0.01, 100), 50 + np.arange(8)]
    lon = np.r_[10 + rng.normal(0, 0.01, 100), np.full(8, -5.0)]
    n = len(lat)
    ids = np.array([f"ST{i:03d}" for i in range(n)])
    cc = np.full(n, .85)
    cc[0] = .95
    good = np.ones(n, bool)
    good[1] = False
    snr = np.linspace(3, 20, n)
    mask = bp_data.spaced_stations(lat, lon, ids, good, cc, snr, 20.)
    all_good = bp_data.spaced_stations(lat, lon, ids, good, cc, snr, 0.)
    ok = mask[-8:].all() and mask[0] and mask[:100].sum() == 1 and np.array_equal(all_good, good)
    return ok, "retained %d clustered and %d isolated stations" % (mask[:100].sum(), mask[-8:].sum())


def check_11_ladders():
    """Map extent grows with magnitude at constant 2 km spatial sampling."""
    pars = [
        bp_params.scale_by_magnitude(m, 20.0) for m in (6.9, 7.0, 7.9, 8.0, 8.8, 9.2)
    ]
    ok = all(
        p["grid_step"] == 2.0 / 111.195 and (p["dmin"], p["dmax"]) == (30.0, 90.0)
        for p in pars
    )
    return (
        ok and all(a["grid_hw"] < b["grid_hw"] for a, b in zip(pars, pars[1:]))
    ), str([round(p["grid_hw"] * 111.195) for p in pars])


def check_12_noise_only():
    """Noise only: the result must come out unresolved or grade D."""
    rng = np.random.default_rng(12)
    sta_lat, sta_lon = make_stations()
    tr = bp_stack.bandpass(rng.standard_normal((len(sta_lat), N_SAMP)), DT, FMIN, FMAX)
    tr = bp_stack.normalize_traces(tr, T0, DT, np.zeros(len(sta_lat)), -5.0, 60.0)
    cube, glat, glon, lat_vec, lon_vec = run_stack(tr, sta_lat, sta_lon, 2)
    arf_tr = bp_stack.arf_traces(len(sta_lat), N_SAMP, T0, DT, 2.0, FMIN, FMAX)
    arf_cube, glat, glon, lat_vec, lon_vec = run_stack(arf_tr, sta_lat, sta_lon, 2)
    arf = bp_metrics.arf_metrics(
        arf_cube["root"], arf_cube["tau"], glat, glon, lat_vec, lon_vec, EV_LAT, EV_LON
    )
    pk = bp_metrics.peaks(cube["root"], cube["tau"], glat, glon)
    m = bp_metrics.rupture_metrics(pk, EV_LAT, EV_LON, len(lat_vec), len(lon_vec), arf)
    d, az = bp_stack.dist_az(EV_LAT, EV_LON, sta_lat, sta_lon)
    sta_info = {
        "n_used": len(sta_lat),
        "mean_cc_lo": 0.1,
        "az_spread": 50.0,
        "dist_spread": 50.0,
        "pass2": "discarded",
        "frac_contaminated": {},
        "n_no_response": 0,
    }
    grade, reasons, warnings = bp_metrics.quality(
        m, sta_info, {"mag": 6.9, "mag_source": "given"}
    )
    ok = (not m["resolved"]) or grade == "D"
    return (
        ok,
        "resolved %s, grade %s, peak/pre-event level %.1f, %d peaks above 70%%"
        % (m["resolved"], grade, 1.0 / m["noise"], m["n_many_peaks"]),
    )


def check_13_normalization_window():
    """Normalization window: ends after the first common arrival, not on the flank of a later one."""
    rng = np.random.default_rng(13)
    n_sta = 30
    t = T0 + DT * np.arange(N_SAMP)
    # First arrival at 5 s: the same amplitude (1) at every station.
    # Second arrival at 25 s: amplitude between 0.3 and 3, different at
    # every station (as rupture directivity would make it).
    amp2 = rng.uniform(0.3, 3.0, n_sta)
    tr = np.zeros((n_sta, N_SAMP))
    for i in range(n_sta):
        tr[i] = (
            ricker(t - 5.0)
            + amp2[i] * ricker(t - 25.0)
            + 0.02 * rng.standard_normal(N_SAMP)
        )
    tr = bp_stack.bandpass(tr, DT, FMIN, FMAX)
    first = np.abs(tr[:, (t > 3.0) & (t < 7.0)]).max(
        axis=1
    )  # true size of the first arrival
    win_end, info = bp_stack.normalization_window(
        tr, T0, DT, np.zeros(n_sta), -5.0, 60.0, T_WIN
    )
    out = bp_stack.normalize_traces(tr, T0, DT, np.zeros(n_sta), -5.0, win_end)
    scale = tr[:, 3000] / np.where(
        out[:, 3000] != 0.0, out[:, 3000], 1.0
    )  # factor applied to each trace
    worst = np.abs(scale / first - 1.0).max()
    # Unstable fraction if the window were closed on the flank of the second arrival (24 s).
    k_flank = int(np.argmin(np.abs(info["t_cand"] - 24.0)))
    ok = (
        abs(info["t_peak"] - 5.0) < 1.5
        and 7.0 <= win_end <= 21.5
        and info["frac_unstable"] <= 0.05
        and worst < 0.05
        and info["frac"][k_flank] > 0.3
    )
    return ok, (
        "early peak at %.1f s (true 5), window end %.1f s (allowed 7 to 21.5), unstable traces there %.0f%%, "
        "worst scale-factor error %.1f%%; unstable traces for an end at 24 s: %.0f%%"
        % (
            info["t_peak"],
            win_end,
            100 * info["frac_unstable"],
            100 * worst,
            100 * info["frac"][k_flank],
        )
    )


CHECKS = (
    check_01_point_source_off_center,
    check_02_point_source_at_hypocenter,
    check_03_two_sources,
    check_04_alignment,
    check_05_arf,
    check_06_arf_band_and_root,
    check_07_unilateral,
    check_08_bilateral,
    check_09_root_identity,
    check_10_thinning,
    check_11_ladders,
    check_12_noise_only,
    check_13_normalization_window,
)


if __name__ == "__main__":
    n_fail = 0
    for test in CHECKS:
        try:
            ok, text = test()
        except Exception as err:  # a crash is a failure, but the other tests still run
            ok, text = False, "CRASHED: %r" % err
        if not ok:
            n_fail += 1
        print(
            "%s  %s\n      %s\n      -> %s"
            % ("PASS" if ok else "FAIL", test.__name__, test.__doc__.strip(), text)
        )
    print("\n%d of %d tests passed" % (len(CHECKS) - n_fail, len(CHECKS)))
    sys.exit(1 if n_fail else 0)
else:
    import pytest

    @pytest.mark.parametrize(
        "measure", CHECKS, ids=[fn.__name__.removeprefix("check_") for fn in CHECKS]
    )
    def test_synthetic_backprojection(measure):
        passed, measurements = measure()
        assert passed, measurements
