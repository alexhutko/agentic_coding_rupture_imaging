"""
bp_metrics.py - numbers taken from a backprojection image, the quality
grade, and the writers of the text output files.

What it does
    From a beam-power cube power[n_g, n_tau] (grid point by source time):
      - the peak curve (largest power on the grid at each second) and the
        track (where that peak is),
      - duration, rupture axis, length, percent unilateral, speed,
      - the size of the array response function (ARF), used to decide
        whether the source is resolved at all,
      - a quality grade A to D with the reasons spelled out.

Read this before trusting the numbers
    Beam power of band-limited P waves is NOT moment rate and not slip.
    The peak track is biased toward the array ("swimming"), and every
    threshold below is an empirical choice in bp_params.py.  Speed from
    peak tracking is good to about 0.5 km/s at best.
    The source guide defines each measured quantity.
"""

import json
import math
import os

import numpy as np
from scipy import ndimage

import bp_params
import bp_stack


# ----------------------------------------------------------------------
# Peak curve and track
# ----------------------------------------------------------------------
def peaks(power, tau, glat, glon, valid_grid=None):
    """
    Largest beam power on the grid at each output time, and where it is.

    Inputs:  power[n_g, n_tau], tau[n_tau], glat[n_g], glon[n_g]
    Output:  dictionary of arrays of length n_tau:
             time, lat, lon, pow (the maximum), median (grid median, a
             measure of the background), idx (grid point number)
    """
    # Require a direct P arrival to every station for each trial hypocenter.
    # Zero-filled cells outside the common aperture would bias the grid median.
    cells = np.flatnonzero(valid_grid) if valid_grid is not None else None
    if cells is not None and not len(cells):
        raise ValueError("No trial hypocenter has direct P coverage at every station")
    covered = power if cells is None or len(cells) == len(power) else power[cells]
    n_tau = power.shape[1]
    idx = np.argmax(covered, axis=0)
    if covered is not power:
        idx = cells[idx]
    pk = {}
    pk["time"] = np.array(tau, dtype=float)
    pk["idx"] = idx
    pk["lat"] = glat[idx]
    pk["lon"] = glon[idx]
    pk["pow"] = power[idx, np.arange(n_tau)].astype(float)
    pk["median"] = np.median(covered, axis=0).astype(float)
    return pk


def isolated_power_peaks(power, response, grid_shape, threshold=0.05, valid_grid=None):
    """Test the half-power footprint of each candidate against the point source.

    Register the point-source half-power contour on the observed maximum.
    Require one compact lobe, wholly inside the source grid. At least 80%
    of its cells must lie within the translated response (one cell tolerance).
    A separate half-power lobe rules out a unique source position.
    """
    from scipy.ndimage import binary_dilation, label

    connected = np.ones((3, 3), int)
    nlat, nlon = grid_shape
    time = int(np.argmax(response.max(axis=0)))
    arf = response[:, time].reshape(grid_shape)
    center = np.unravel_index(np.argmax(arf), grid_shape)
    arflabel, _ = label(arf >= 0.5 * arf.max(), connected)
    main = arflabel == arflabel[center]
    allowed = binary_dilation(main, structure=connected)
    clip = np.any(np.r_[main[0], main[-1], main[:, 0], main[:, -1]])
    missing = (
        (np.asarray(valid_grid).reshape(grid_shape) == 0)
        if valid_grid is not None
        else np.zeros(grid_shape, bool)
    )
    boundary = binary_dilation(missing, structure=connected)
    clip = clip or np.any(main & boundary)
    peak = power.max(axis=0)
    eligible = peak >= threshold * peak.max()
    clean = np.zeros(len(peak), bool)
    details = []
    for k in range(len(peak)):
        ncomp = 0
        area = 0
        overlap = np.nan
        reason = "below threshold"
        if eligible[k] and peak[k] > 0:
            field = power[:, k].reshape(grid_shape)
            pos = np.unravel_index(np.argmax(field), grid_shape)
            mask = field >= 0.5 * peak[k]
            groups, ncomp = label(mask, connected)
            component = groups == groups[pos]
            y, x = np.nonzero(component)
            area = len(y)
            yy = y - pos[0] + center[0]
            xx = x - pos[1] + center[1]
            inside = (yy >= 0) & (yy < nlat) & (xx >= 0) & (xx < nlon)
            overlap = float(allowed[yy[inside], xx[inside]].sum() / area)
            if clip:
                reason = "array response clipped"
            elif np.any(np.r_[mask[0], mask[-1], mask[:, 0], mask[:, -1]]):
                reason = "half-power contour reaches boundary"
            elif np.any(mask & boundary):
                reason = "half-power contour reaches direct-P limit"
            elif ncomp > 1:
                reason = "separate half-power lobes"
            elif overlap < 0.8:
                reason = "broader than array response"
            else:
                clean[k] = True
                reason = "isolated"
        details.append((int(ncomp), area, float(overlap), reason))
    return clean, details


def first_last_above(curve, tau, level):
    """First and last time at which curve >= level; (nan, nan) if never."""
    k = np.where(curve >= level)[0]
    if len(k) == 0:
        return float("nan"), float("nan")
    return float(tau[k[0]]), float(tau[k[-1]])


def local_maxima(curve, level):
    """Indices of local maxima in time of curve with value >= level."""
    k_list = []
    for k in range(1, len(curve) - 1):
        if curve[k] >= level and curve[k] > curve[k - 1] and curve[k] >= curve[k + 1]:
            k_list.append(k)
    return np.array(k_list, dtype=int)


# ----------------------------------------------------------------------
# Size of the time-summed image at half its maximum (used for the ARF)
# ----------------------------------------------------------------------
def half_max_size(image, lat_vec, lon_vec, ev_lat, ev_lon):
    """
    Size of the region where a map image is >= 50% of its maximum.

    Inputs:  image[n_lat, n_lon], lat_vec, lon_vec, epicenter
    Output:  dictionary: major_km, minor_km (extent along the two
             principal axes of the region), major_az (deg, 0-180),
             area_km2, clipped (True if the region touches the grid edge,
             in which case the sizes are lower bounds)

    Only the connected patch that contains the maximum is measured.
    """
    n_lat, n_lon = image.shape
    mask = image >= 0.5 * image.max()
    labels, n_labels = ndimage.label(mask)
    i_max, j_max = np.unravel_index(np.argmax(image), image.shape)
    patch = labels == labels[i_max, j_max]
    ii, jj = np.where(patch)
    x, y = bp_stack.local_km(ev_lat, ev_lon, lat_vec[ii], lon_vec[jj])
    cell_km = (lat_vec[1] - lat_vec[0]) * bp_stack.KM_PER_DEG

    out = {}
    out["clipped"] = bool(
        ii.min() == 0 or ii.max() == n_lat - 1 or jj.min() == 0 or jj.max() == n_lon - 1
    )
    out["area_km2"] = float(len(ii) * cell_km * cell_km)
    if len(ii) < 3:
        out["major_km"] = cell_km
        out["minor_km"] = cell_km
        out["major_az"] = float("nan")
        return out
    # Principal axes of the patch (about its own center).
    xm = x - x.mean()
    ym = y - y.mean()
    cov = np.array(
        [[np.sum(xm * xm), np.sum(xm * ym)], [np.sum(xm * ym), np.sum(ym * ym)]]
    )
    eigval, eigvec = np.linalg.eigh(cov)
    u_major = eigvec[:, 1]  # eigh returns the largest eigenvalue last
    u_minor = eigvec[:, 0]
    s_major = xm * u_major[0] + ym * u_major[1]
    s_minor = xm * u_minor[0] + ym * u_minor[1]
    # Extent = distance between outermost cell centers plus one cell.
    out["major_km"] = float(s_major.max() - s_major.min() + cell_km)
    out["minor_km"] = float(s_minor.max() - s_minor.min() + cell_km)
    out["major_az"] = float(math.degrees(math.atan2(u_major[0], u_major[1])) % 180.0)
    return out


def arf_metrics(power_arf, tau, glat, glon, lat_vec, lon_vec, ev_lat, ev_lon):
    """
    Resolution numbers from the array response cube: size of the
    time-summed image at half maximum, and the duration of its peak curve
    at the two duration levels.  A real source must be longer or last
    longer than these to be called resolved.
    """
    pk = peaks(power_arf, tau, glat, glon)
    curve = pk["pow"] / pk["pow"].max()
    image = power_arf.sum(axis=1).reshape(len(lat_vec), len(lon_vec))
    out = half_max_size(image, lat_vec, lon_vec, ev_lat, ev_lon)
    t1, t2 = first_last_above(curve, tau, bp_params.LEVEL_DUR_LOW)
    out["dur10"] = t2 - t1
    t1, t2 = first_last_above(curve, tau, bp_params.LEVEL_DUR_HIGH)
    out["dur25"] = t2 - t1
    return out


# ----------------------------------------------------------------------
# Rupture metrics
# ----------------------------------------------------------------------
def weighted_line(t, s, w):
    """
    Weighted least-squares line s = a + v*t.
    Returns (v, standard error of v, a); all nan if it cannot be fitted.
    """
    n = len(t)
    nan = float("nan")
    if n < 3:
        return nan, nan, nan
    w_sum = np.sum(w)
    t_mean = np.sum(w * t) / w_sum
    s_mean = np.sum(w * s) / w_sum
    s_tt = np.sum(w * (t - t_mean) ** 2)
    if s_tt <= 0.0:
        return nan, nan, nan
    v = np.sum(w * (t - t_mean) * (s - s_mean)) / s_tt
    resid = s - s_mean - v * (t - t_mean)
    v_err = math.sqrt(np.sum(w * resid**2) / (n - 2) / s_tt)
    return float(v), float(v_err), float(s_mean - v * t_mean)


def line_through_origin(t, s, w):
    """
    Weighted least-squares line through the origin, s = v*t: the rupture
    front is at the hypocenter (s = 0) at the origin time (t = 0).
    Returns (v, standard error of v); nan if it cannot be fitted.
    """
    n = len(t)
    nan = float("nan")
    s_tt = np.sum(w * t * t)
    if n < 3 or s_tt <= 0.0:
        return nan, nan
    v = np.sum(w * s * t) / s_tt
    resid = s - v * t
    v_err = math.sqrt(np.sum(w * resid**2) / (n - 1) / s_tt)
    return float(v), float(v_err)


def migration_fit(metrics, branch):
    """Fit distance = intercept + speed × time to the accepted one-second locations.

    The radial slope describes epicentral distance after the first ten seconds.
    On the backward branch, distance increases toward negative along-axis position.
    Use the same points as the backward origin-constrained estimate, ending when
    that branch first reaches its measured length. Weight each second by beam power.
    """
    t = np.asarray(metrics["track_time"])
    w = np.asarray(metrics["track_pow"])
    if branch == "radial":
        distance = np.asarray(metrics["track_dist"])
        use = t > 10.0
    elif branch == "backward":
        distance = -np.asarray(metrics["track_s"])
        end = metrics["l_minus"]
        if not (metrics["length"] > 0 and end > 0.25 * metrics["length"]):
            return None
        reached = np.flatnonzero(distance >= end)
        if not len(reached):
            return None
        use = (distance > 0) & (t > 0) & (t <= t[reached[0]])
    else:
        raise ValueError(f"Unknown migration fit: {branch}")
    use &= np.isfinite(distance) & np.isfinite(w) & (w > 0)
    if not metrics["resolved"] or use.sum() < 5:
        return None
    times = t[use]
    speed, error, intercept = weighted_line(times, distance[use], w[use])
    if not np.isfinite(speed):
        return None
    return dict(speed=speed, error=error, intercept=intercept,
                start=float(times.min()), end=float(times.max()), n=int(use.sum()))


def weighted_percentile(values, w, percent):
    """
    The value below which `percent` percent of the total weight lies
    (values sorted, weights accumulated, linear interpolation).
    """
    order = np.argsort(values)
    v = np.asarray(values)[order]
    cum = np.cumsum(np.asarray(w)[order])
    return float(np.interp(percent / 100.0 * cum[-1], cum, v))


def rupture_metrics(pk, ev_lat, ev_lon, n_lat, n_lon, arf):
    """
    Rupture numbers from the peak curve and track of one power cube.

    Inputs:  pk      output of peaks() for the data cube
             ev_lat, ev_lon  epicenter
             n_lat, n_lon    grid dimensions (to detect peaks on the edge)
             arf     output of arf_metrics() (or None)
    Output:  dictionary; the entries are explained where they are computed.
    """
    nan = float("nan")
    tau = pk["time"]
    curve = pk["pow"] / pk["pow"].max()  # normalized peak curve
    m = {}
    m["raw_max"] = float(pk["pow"].max())

    # 1. Noise level: median of the peak curve before the rupture starts.
    before = (tau >= -30.0) & (tau <= -10.0)
    m["noise"] = float(np.median(curve[before])) if before.any() else nan

    # 2. Duration at the two levels: first to last time above the level.
    m["t10_first"], m["t10_last"] = first_last_above(
        curve, tau, bp_params.LEVEL_DUR_LOW
    )
    m["t25_first"], m["t25_last"] = first_last_above(
        curve, tau, bp_params.LEVEL_DUR_HIGH
    )
    m["dur10"] = m["t10_last"] - m["t10_first"]
    m["dur25"] = m["t25_last"] - m["t25_first"]
    # The 10% level means little if the noise is within a factor 3 of it.
    m["dur10_reliable"] = bool(
        m["noise"] == m["noise"] and bp_params.LEVEL_DUR_LOW >= 3.0 * m["noise"]
    )

    # 3. Time and place of the maximum.
    k_max = int(np.argmax(curve))
    m["t_max"] = float(tau[k_max])
    m["lat_max"] = float(pk["lat"][k_max])
    m["lon_max"] = float(pk["lon"][k_max])
    d, az = bp_stack.dist_az(ev_lat, ev_lon, pk["lat"][k_max], pk["lon"][k_max])
    m["dist_max_km"] = float(d * bp_stack.KM_PER_DEG)
    m["az_max"] = float(az)

    # 4. Track points (used for axis, length, speed) and bursts.
    track = (
        (tau >= 0.0)
        & (curve >= pk.get("threshold", bp_params.LEVEL_TRACK))
        & pk.get("clean", True)
    )
    x, y = bp_stack.local_km(ev_lat, ev_lon, pk["lat"], pk["lon"])
    t_tr = tau[track]
    x_tr = x[track]
    y_tr = y[track]
    w_tr = curve[track]
    m["n_track"] = int(track.sum())
    k_burst = local_maxima(curve, bp_params.LEVEL_BURST)
    if "clean" in pk:
        k_burst = np.asarray(
            [k for k in k_burst if pk["clean"][k] and tau[k] >= 0], dtype=int
        )
    m["burst_time"] = [float(v) for v in tau[k_burst]]
    m["burst_lat"] = [float(v) for v in pk["lat"][k_burst]]
    m["burst_lon"] = [float(v) for v in pk["lon"][k_burst]]
    m["burst_pow"] = [float(v) for v in curve[k_burst]]
    m["n_many_peaks"] = int(len(local_maxima(curve, bp_params.LEVEL_MANY_PEAKS)))
    # Is any burst within one cell of the grid edge?  Then the grid is too
    # small or the image is noise.
    i_lat = pk["idx"][k_burst] // n_lon
    i_lon = pk["idx"][k_burst] % n_lon
    m["edge_burst"] = bool(
        np.any(
            (i_lat <= 1) | (i_lat >= n_lat - 2) | (i_lon <= 1) | (i_lon >= n_lon - 2)
        )
    )

    # 5. Rupture axis: the direction through the epicenter along which the
    #    power-weighted track points spread the most (principal axis of the
    #    second moments about the epicenter).  Positive = the side with
    #    more summed power.
    for key in [
        "axis_az",
        "l_plus",
        "l_minus",
        "length",
        "unilateral_pct",
        "power_frac_plus",
        "speed",
        "speed_err",
        "speed_free",
        "speed_free_err",
        "speed_free_a",
        "speed_neg",
        "speed_neg_err",
        "speed_simple",
        "t_lplus",
    ]:
        m[key] = nan
    m["speed_n"] = 0
    s_tr = np.zeros(len(t_tr))
    moment = np.array(
        [
            [np.sum(w_tr * x_tr * x_tr), np.sum(w_tr * x_tr * y_tr)],
            [np.sum(w_tr * x_tr * y_tr), np.sum(w_tr * y_tr * y_tr)],
        ]
    )
    if len(t_tr) > 0 and np.trace(moment) > 0.0:
        eigval, eigvec = np.linalg.eigh(moment)
        ux, uy = eigvec[0, 1], eigvec[1, 1]
        s_tr = x_tr * ux + y_tr * uy  # position along the axis (km)
        if np.sum(w_tr[s_tr > 0]) < np.sum(w_tr[s_tr < 0]):
            ux, uy, s_tr = -ux, -uy, -s_tr
        m["axis_az"] = float(math.degrees(math.atan2(ux, uy)) % 360.0)

        # 6. Length on each side of the epicenter: the positions below and
        #    above which 5% of the summed power of the track points lies.
        #    (The outermost points themselves are not used: a single stray
        #    peak far from the rest would otherwise set the length.)
        m["l_plus"] = max(0.0, weighted_percentile(s_tr, w_tr, 95.0))
        m["l_minus"] = max(0.0, -weighted_percentile(s_tr, w_tr, 5.0))
        m["length"] = m["l_plus"] + m["l_minus"]

        # 7. Percent unilateral: 100 = one-sided, 0 = symmetric bilateral.
        if m["length"] > 0.0:
            m["unilateral_pct"] = 100.0 * abs(m["l_plus"] - m["l_minus"]) / m["length"]
        m["power_frac_plus"] = float(np.sum(w_tr[s_tr > 0]) / np.sum(w_tr))

        # 8. Speed on the positive side, from the track points up to the
        #    time the far end (l_plus) is first reached.
        #    'speed'      line through the origin (hypocenter at the origin
        #                 time), power-weighted: the number to quote;
        #    'speed_free' the same points with a free intercept: larger
        #                 when the first strong radiation comes late;
        #    'speed_simple' length / time, from the far end alone.
        reached = np.where(s_tr >= m["l_plus"])[0]
        m["t_lplus"] = (
            float(t_tr[reached[0]])
            if len(reached) > 0
            else float(t_tr[np.argmax(s_tr)])
        )
        sel = (s_tr > 0) & (t_tr > 0) & (t_tr <= m["t_lplus"])
        m["speed_n"] = int(sel.sum())
        if sel.sum() >= 5:
            m["speed"], m["speed_err"] = line_through_origin(
                t_tr[sel], s_tr[sel], w_tr[sel]
            )
            m["speed_free"], m["speed_free_err"], m["speed_free_a"] = weighted_line(
                t_tr[sel], s_tr[sel], w_tr[sel]
            )
        if m["t_lplus"] > 0.0:
            m["speed_simple"] = m["l_plus"] / m["t_lplus"]
        if m["length"] > 0.0 and m["l_minus"] > 0.25 * m["length"]:
            reached = np.where(-s_tr >= m["l_minus"])[0]
            t_lminus = t_tr[reached[0]] if len(reached) > 0 else t_tr[np.argmin(s_tr)]
            sel = (s_tr < 0) & (t_tr > 0) & (t_tr <= t_lminus)
            if sel.sum() >= 5:
                m["speed_neg"], m["speed_neg_err"] = line_through_origin(
                    t_tr[sel], -s_tr[sel], w_tr[sel]
                )
    # Keep the track for the figures.
    m["track_time"] = [float(v) for v in t_tr]
    m["track_s"] = [float(v) for v in s_tr]
    m["track_pow"] = [float(v) for v in w_tr]
    m["track_lat"] = [float(v) for v in pk["lat"][track]]
    m["track_lon"] = [float(v) for v in pk["lon"][track]]
    m["track_dist"] = [float(v) for v in np.hypot(x_tr, y_tr)]

    # A long wave train alone does not establish spatial migration. Compare
    # the along-axis extent with the projected half-power width of the ARF.
    # Record temporal broadening separately. Distinct source times can share
    # a location or have no unique location at all.
    m["spatial_resolved"] = False
    m["temporal_resolved"] = False
    if arf is not None:
        m["temporal_resolved"] = bool(
            np.isfinite(m["dur25"]) and m["dur25"] >= 1.5 * arf["dur25"]
        )
        delta = np.radians(m["axis_az"] - arf["major_az"])
        width = np.hypot(
            arf["major_km"] * np.cos(delta), arf["minor_km"] * np.sin(delta)
        )
        m["arf_width_along_axis_km"] = float(width)
        distinct = len(t_tr) >= 2 and (t_tr[-1] - t_tr[0]) >= arf["dur25"]
        m["spatial_resolved"] = bool(
            distinct
            and np.isfinite(width)
            and width > 0
            and m["length"] >= 1.5 * width
            and not arf["clipped"]
        )
    m["resolved"] = m["spatial_resolved"]

    # 10. Crude magnitude from duration alone (inverse of the duration rule
    #     in bp_params.rupture_duration; rough, half a unit or worse).
    if m["dur25"] == m["dur25"] and m["dur25"] > 0.0:
        m["m_dur"] = 2.0 * (math.log10(m["dur25"]) + 2.2)
    else:
        m["m_dur"] = nan
    return m


def map_clutter(power, covered=None):
    """Share of the source map brighter than 20% of its maximum, after summing power over time.

    power[n_g, n_t] is the beam power. covered[n_g] marks grid points with a direct P.
    """
    summed = np.asarray(power.sum(axis=1), dtype=float)
    if covered is not None:
        summed = summed[np.asarray(covered, dtype=bool)]
    top = summed.max() if len(summed) else 0.0
    return float(np.mean(summed > bp_params.CLUTTER_LEVEL * top)) if top > 0 else 1.0


def quality(m, sta_info, par):
    """
    Quality grade A (best) to D for one array, with reasons, plus warnings
    that do not change the grade.

    The grade describes the BP image (Nth-root stack, N = 3 in the catalog) on
    the stations used by BP alone. MUSIC and CS have no grade of their own.

    Inputs:  m         output of rupture_metrics() (Nth-root cube)
             sta_info  dictionary: n_used, mean_cc_lo, az_spread, dist_spread,
                       pass2 ('used', 'discarded', 'skipped'),
                       frac_contaminated {phase: fraction of stations}
                       n_no_response
             par       parameter dictionary (uses mag, mag_source)
    Output:  grade (one letter), reasons (list of text), warnings (list of text)

    The grade starts at A and drops one letter for each reason.  Only the
    "more than 5 peaks above 70%" rule is from EarthScope; the other
    thresholds are empirical.
    """
    reasons = []
    if sta_info["n_used"] < 20:
        reasons.append("fewer than 20 stations (%d)" % sta_info["n_used"])
    if sta_info["mean_cc_lo"] < 0.7:
        reasons.append(
            "mean low-band correlation below 0.7 (%.2f)" % sta_info["mean_cc_lo"]
        )
    if sta_info["az_spread"] < 15.0 or sta_info["dist_spread"] < 15.0:
        reasons.append(
            "small array aperture (azimuth range %.0f deg, distance range %.0f deg)"
            % (sta_info["az_spread"], sta_info["dist_spread"])
        )
    if m["noise"] == m["noise"] and m["noise"] > 0.1:
        reasons.append(
            "peak beam power less than 10 times the pre-event level (ratio %.1f)"
            % (1.0 / m["noise"])
        )
    if m["n_many_peaks"] > bp_params.MAX_MANY_PEAKS:
        reasons.append(
            "more than %d separate peaks above %.0f%% of the maximum (%d)"
            % (
                bp_params.MAX_MANY_PEAKS,
                100 * bp_params.LEVEL_MANY_PEAKS,
                m["n_many_peaks"],
            )
        )
    if m["edge_burst"]:
        reasons.append("a burst lies on the edge of the grid")
    if sta_info["pass2"] == "discarded":
        reasons.append("BP-band alignment refinement failed and was discarded")
    clutter = m.get("clutter", 0.0)
    if clutter > bp_params.CLUTTER_LOSES_GRADE:
        reasons.append(
            "cluttered map (%.0f%% of it is brighter than %.0f%% of the maximum)"
            % (100 * clutter, 100 * bp_params.CLUTTER_LEVEL)
        )
    grade = "ABCD"[min(3, len(reasons))]
    if clutter > bp_params.CLUTTER_NOT_PUBLISHED:
        grade = "D"

    warnings = []
    if par["mag_source"] != "given":
        warnings.append(
            "magnitude not given on the command line (%s)" % par["mag_source"]
        )
    if sta_info["n_no_response"] > 0:
        warnings.append(
            "%d local traces used without instrument response"
            % sta_info["n_no_response"]
        )
    if not m["dur10_reliable"]:
        warnings.append(
            "duration at the 10% level is unreliable (pre-event level too high)"
        )
    if par["mag"] < bp_params.MAG_DESIGN_MIN:
        warnings.append(
            "magnitude %.1f is below the M %.1f design range of the method"
            % (par["mag"], bp_params.MAG_DESIGN_MIN)
        )
    return grade, reasons, warnings


# ----------------------------------------------------------------------
# Text output
# ----------------------------------------------------------------------
def fmt(value, form="%.1f", unit=""):
    """Format a number for the summary; 'n/a' for NaN or None."""
    if value is None or (isinstance(value, float) and value != value):
        return "n/a"
    return (form % value) + unit


def metric_lines(m, arf, indent="    "):
    """Lines of text describing one set of rupture metrics (for the summary file)."""
    lines = []
    add = lines.append
    add(
        "%speak beam power / pre-event level : %s"
        % (indent, fmt(1.0 / m["noise"] if m["noise"] else float("nan")))
    )
    add(
        "%sduration, 10%% level   : %s  (from %s to %s)%s   ARF: %s"
        % (
            indent,
            fmt(m["dur10"], "%.0f", " s"),
            fmt(m["t10_first"], "%.0f"),
            fmt(m["t10_last"], "%.0f", " s"),
            "" if m["dur10_reliable"] else " UNRELIABLE",
            fmt(arf["dur10"], "%.0f", " s"),
        )
    )
    add(
        "%sduration, 25%% level   : %s  (from %s to %s)   ARF: %s"
        % (
            indent,
            fmt(m["dur25"], "%.0f", " s"),
            fmt(m["t25_first"], "%.0f"),
            fmt(m["t25_last"], "%.0f", " s"),
            fmt(arf["dur25"], "%.0f", " s"),
        )
    )
    add(
        "%smaximum               : at %s, lat %.3f lon %.3f, %s from epicenter toward azimuth %s"
        % (
            indent,
            fmt(m["t_max"], "%.0f", " s"),
            m["lat_max"],
            m["lon_max"],
            fmt(m["dist_max_km"], "%.0f", " km"),
            fmt(m["az_max"], "%.0f", " deg"),
        )
    )
    add(
        "%sbursts (>= 50%% of max): %d at t = %s s"
        % (
            indent,
            len(m["burst_time"]),
            ", ".join(["%.0f" % t for t in m["burst_time"]]),
        )
    )
    if m["resolved"]:
        add(
            "%srupture axis azimuth  : %s" % (indent, fmt(m["axis_az"], "%.0f", " deg"))
        )
        add(
            "%slength (5-95%% of power): %s  (%s forward, %s backward)   ARF major axis: %s"
            % (
                indent,
                fmt(m["length"], "%.0f", " km"),
                fmt(m["l_plus"], "%.0f"),
                fmt(m["l_minus"], "%.0f", " km"),
                fmt(arf["major_km"], "%.0f", " km"),
            )
        )
        add(
            "%spercent unilateral    : %s  (100 = one-sided, 0 = symmetric bilateral); "
            "fraction of power on forward side %s"
            % (
                indent,
                fmt(m["unilateral_pct"], "%.0f", " %"),
                fmt(m["power_frac_plus"], "%.2f"),
            )
        )
        add(
            "%sspeed (line through origin): %s +- %s  from %d points; backward side: %s"
            % (
                indent,
                fmt(m["speed"], "%.2f"),
                fmt(m["speed_err"], "%.2f", " km/s"),
                m["speed_n"],
                fmt(m["speed_neg"], "%.2f", " km/s"),
            )
        )
        add(
            "%sspeed (free intercept): %s +- %s;  speed (length / time): %s"
            % (
                indent,
                fmt(m["speed_free"], "%.2f"),
                fmt(m["speed_free_err"], "%.2f", " km/s"),
                fmt(m["speed_simple"], "%.2f", " km/s"),
            )
        )
    else:
        add(
            "%sSOURCE NOT RESOLVED: the image is not distinguishable from a point source for this array."
            % indent
        )
        add("%srupture axis, length, percent unilateral, speed: not resolved" % indent)
        add(
            "%s(ARF major axis %s, ARF duration at 25%% level %s)"
            % (
                indent,
                fmt(arf["major_km"], "%.0f", " km"),
                fmt(arf["dur25"], "%.0f", " s"),
            )
        )
    add(
        "%sduration magnitude    : %s  (rough, from duration only, not a magnitude determination)"
        % (indent, fmt(m["m_dur"], "%.1f"))
    )
    return lines


def peak_filename(ev, array, stack):
    """Use the earthquake and array names to identify each six-column text file."""
    suffix = "_linear_PeakAmps.txt" if stack == "lin" else "_PeakAmps.txt"
    return bp_params.event_filename(ev, array + suffix)


def write_peak_history(directory, ev, array, stack, observed, response):
    """Write EarthScope's six columns for one stack, in its native beam-power units.

    Each output time contributes one row, including noise before origin and weak
    late arrivals. Latitude and longitude locate the largest observed power on
    the covered source grid. A zero field has no location. DataMedian is the
    spatial median of the observations. ARFPeak is the largest point-source power
    anywhere on the same grid at the same time. Its maximum can lie elsewhere.
    """
    rows = np.column_stack((observed["time"], observed["lat"], observed["lon"],
                            observed["pow"], observed["median"], response["pow"]))
    rows[observed["pow"] == 0, 1:3] = np.nan
    path = os.path.join(directory, peak_filename(ev, array, stack))
    np.savetxt(path, rows, header="Time        Lat         Lon        DataPeak       DataMedian     ARFPeak",
               comments="", fmt=("%8.2f", "%10.5f", "%11.5f", "%14.7e", "%14.7e", "%14.7e"))


def export_peak_histories(directory, ev, res):
    """Write the six-column peak tables from compact histories or an older full grid."""
    with np.load(os.path.join(directory, os.path.basename(res["npz"]))) as cube:
        if "peak_root" in cube:
            for stack in ("root", "lin"):
                if "peak_" + stack not in cube:
                    continue
                obs = {k: cube[k + "_" + stack] for k in ("lat", "lon", "median")}
                obs.update(time=cube["tau"], pow=cube["peak_" + stack])
                write_peak_history(
                    directory,
                    ev,
                    res["name"],
                    stack,
                    obs,
                    {"pow": cube["peak_arf_" + stack]},
                )
            return
        grid = [cube["tau"], cube["glat"], cube["glon"], cube.get("direct_p")]
        for stack in ("root", "lin"):
            if stack not in cube:
                continue
            observed = peaks(cube[stack], *grid)
            response = peaks(cube["arf_" + stack], *grid)
            write_peak_history(directory, ev, res["name"], stack, observed, response)


def write_peaks(filename, tau, pk_lin, pk_root, arf_lin, arf_root, nroot):
    """
    Peak file: one line per second, for the linear and the Nth-root stack.
    Columns follow the EarthScope peak file (time, lat, lon, data peak,
    data median, ARF peak) with the ARF peak location added.  Powers are
    normalized by the largest value of their own cube's peak curve.
    """
    with open(filename, "w") as f:
        for label, pk, arf in [
            ("linear stack (N=1)", pk_lin, arf_lin),
            ("Nth-root stack (N=%d)" % nroot, pk_root, arf_root),
        ]:
            if pk is None:
                continue
            f.write("# %s\n" % label)
            f.write(
                "#%9s%10s%10s%13s%13s%13s%10s%10s\n"
                % (
                    "Time",
                    "Lat",
                    "Lon",
                    "DataPeak",
                    "DataMedian",
                    "ARFPeak",
                    "ARFLat",
                    "ARFLon",
                )
            )
            d_max = pk["pow"].max()
            a_max = arf["pow"].max()
            for k in range(len(tau)):
                f.write(
                    "%10.1f%10.3f%10.3f%13.5e%13.5e%13.5e%10.3f%10.3f\n"
                    % (
                        tau[k],
                        pk["lat"][k],
                        pk["lon"][k],
                        pk["pow"][k] / d_max,
                        pk["median"][k] / d_max,
                        arf["pow"][k] / a_max,
                        arf["lat"][k],
                        arf["lon"][k],
                    )
                )


def write_stations(filename, sta):
    """
    Station file: every station that was considered for an array, whether
    it was used, and if not, why.  sta is a dictionary of equal-length arrays.
    """
    with open(filename, "w") as f:
        f.write(
            "#NET STA   LOC CHA      LAT       LON    DIST     AZ  CLIENT      SHIFT POL  CC_LO  CC_HI     SNR "
            "WEIGHT USED REASON\n"
        )
        for i in range(len(sta["net"])):
            f.write(
                "%-4s %-5s %-3s %-3s %8.4f %9.4f %7.3f %6.2f  %-10s %6.2f %3d %6.2f %6.2f %7.1f %6.3f %4d %s\n"
                % (
                    sta["net"][i],
                    sta["sta"][i],
                    sta["loc"][i] if sta["loc"][i] else "--",
                    sta["cha"][i],
                    sta["lat"][i],
                    sta["lon"][i],
                    sta["dist"][i],
                    sta["az"][i],
                    sta["client"][i],
                    sta["shift"][i],
                    sta["pol"][i],
                    sta["cc_lo"][i],
                    sta["cc_hi"][i],
                    sta["snr"][i],
                    sta["weight"][i],
                    1 if sta["keep"][i] else 0,
                    sta["reason"][i],
                )
            )


def clean_for_json(obj):
    """Turn NumPy numbers and arrays into plain Python; NaN becomes None (null)."""
    if isinstance(obj, dict):
        return {str(k): clean_for_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean_for_json(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [clean_for_json(v) for v in obj.tolist()]
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        value = float(obj)
        return (
            None
            if (value != value or value in (float("inf"), float("-inf")))
            else value
        )
    return obj


def hide_unresolved(m):
    """
    Copy of a metrics dictionary in which axis, length, percent unilateral
    and speed are blanked (NaN) when the source is not resolved.  The raw
    values stay available under 'unresolved_raw' for diagnosis only.
    """
    out = dict(m)
    if not m["resolved"]:
        keys = [
            "axis_az",
            "l_plus",
            "l_minus",
            "length",
            "unilateral_pct",
            "power_frac_plus",
            "speed",
            "speed_err",
            "speed_free",
            "speed_free_err",
            "speed_neg",
            "speed_neg_err",
            "speed_simple",
        ]
        out["unresolved_raw"] = {k: m[k] for k in keys}
        for k in keys:
            out[k] = float("nan")
    return out


def write_json(filename, content):
    """Write a dictionary as a JSON file (machine-readable twin of the summary)."""
    with open(filename, "w") as f:
        json.dump(clean_for_json(content), f, indent=1)


CATALOG_COLUMNS = [
    "id",
    "time",
    "lat",
    "lon",
    "depth",
    "mag",
    "array",
    "n_sta",
    "band",
    "nroot",
    "duration_10",
    "duration_25",
    "t_max",
    "length",
    "az",
    "unilateral_pct",
    "speed",
    "speed_err",
    "arf_major",
    "arf_minor",
    "grade",
    "resolved",
    "wall_s",
]


def append_catalog(filename, rows):
    """
    Append lines to the cross-event catalog (CSV, fixed columns).  One line
    per event, array, band and stacking root.  A second run of the same
    event appends again; compare_events.py uses the last entry.

    rows: list of dictionaries with the keys in CATALOG_COLUMNS.
    """
    new_file = not os.path.exists(filename)
    with open(filename, "a") as f:
        if new_file:
            f.write(",".join(CATALOG_COLUMNS) + "\n")
        for row in rows:
            cells = []
            for col in CATALOG_COLUMNS:
                v = row[col]
                if isinstance(v, (float, np.floating)):
                    cells.append("nan" if v != v else "%.7g" % v)
                else:
                    cells.append(str(v))
            f.write(",".join(cells) + "\n")


def write_summary(filename, ev, par, run, results):
    """
    Human-readable summary of one run: what was asked, what data were
    used, what came out, and what it cost in time, memory and storage.

    Inputs:  ev, par   event and parameter dictionaries
             run       run-level items collected in run_BP.py (counts,
                       timings, memory, storage, command line)
             results   list of per-array result dictionaries
    """
    import platform
    import numpy
    import obspy

    lines = []
    add = lines.append
    add("BACKPROJECTION SUMMARY   event %s" % run["ev_id"])
    add("=" * 78)
    add("command      : %s" % run["command"])
    add("code version : git commit %s" % run["git_commit"])
    add(
        "software     : Python %s, ObsPy %s, NumPy %s"
        % (platform.python_version(), obspy.__version__, numpy.__version__)
    )
    add("")
    add("EVENT")
    add(
        "  origin time %s   latitude %.4f   longitude %.4f   depth %.1f km"
        % (ev["time"], ev["lat"], ev["lon"], ev["depth"])
    )
    add("  magnitude used for scaling: %.1f (%s)" % (par["mag"], par["mag_source"]))
    if par["mag"] < bp_params.MAG_DESIGN_MIN:
        add(
            "  *** BELOW THE M %.1f DESIGN RANGE: this method is not well suited to such a small event. ***"
            % bp_params.MAG_DESIGN_MIN
        )
    add("")
    add("PARAMETERS")
    add(
        "  method: delay-and-sum beam stacking of P waves; main result Nth-root stack N = %d; "
        "linear stack as baseline" % par["nroot"]
    )
    add(
        "  rough rupture duration from magnitude and depth: %.0f s (rule of thumb)"
        % par["t_rup"]
    )
    add(
        "  grid: half-width %.2f deg, step %.3f deg of latitude; BP time %.0f to %.0f s; regional beam step %g s"
        % (
            par["grid_hw"],
            par["grid_step"],
            par["t_start"],
            par["t_end"],
            par["dt_beam"],
        )
    )
    if "sampling" in par:
        add("  waveform sample rate %.1f Hz, %s sample delays" % (par["sample_rate"], par["sampling"]))
    add(
        "  bands: regional arrays %.2f-%.2f Hz; global array %.2f-%.2f Hz; frame averaging %.0f s"
        % (par["fmin"], par["fmax"], par["lfmin"], par["lfmax"], par["t_avg"])
    )
    add(
        "  stations: %.1f to %.1f degrees, azimuth half-width %.0f degrees."
        % (par["dmin"], par["dmax"], par["azwidth"])
    )
    add(
        "  alignment: low-band window %.1f s, BP-band window %.1f s, largest shift %.1f s, "
        "CC threshold %.2f (global %.2f), SNR threshold %.1f, second pass %s"
        % (
            par["xc_win_lo"],
            par["xc_win_hi"],
            par["xc_maxlag"],
            par["ccmin"],
            par["ccmin_global"],
            par["snrmin"],
            "off" if par["norefine"] else "on",
        )
    )
    add(
        "  ARF triangle width %.1f s; travel-time model %s"
        % (par["tri_width"], par["ttmodel"])
    )
    scheme = par.get("station_weights", "density")
    if scheme == "density":
        add("  inverse station density within %g km" % par.get("weight_radius_km", 250))
    else:
        add(
            "  station weights from supplied table"
            if scheme == "file"
            else "  equal station weights"
        )
    if par.get("normalization") == "std":
        end = 30 if par["normwin"] is None else par["normwin"]
        add("  each seismogram is divided by its standard deviation from aligned P to P+%g s" % end)
    elif par["normwin"] is None:
        add(
            "  trace normalization window: starts at P-5 s; the end is chosen for each array from a stack of"
        )
        add(
            "    its aligned P waves (see each array below) and is never later than P+%.0f s"
            % par["norm_win_end"]
        )
    else:
        add(
            "  trace normalization window: P-5 to P+%.0f s (given on the command line)"
            % par["normwin"]
        )
    add("  fast mode: %s" % ("yes" if par["fast"] else "no"))
    add("")
    add("DATA")
    add(
        "  data centers asked: %s; channels: %s"
        % (
            ", ".join(run["clients"]) if run["clients"] else "none",
            ", ".join(run["chans"]),
        )
    )
    for text in run["messages"]:
        add("  WARNING: %s" % text)
    add("  stations found in distance range : %d" % run["n_found"])
    add(
        "  stations with archived waveforms before SNR and coherence checks: %d"
        % run["n_thinned"]
    )
    c = run["download"]
    add(
        "  stations: %d candidates, %d already on disk, %d requested, %d received, %d no data, "
        "%d provider errors, %d not requested before the time limit"
        % (
            c["wanted"],
            c["in_cache"],
            c["requested"],
            c["received"],
            c.get("no_data", c.get("nodata", 0)),
            c.get("provider_error", c.get("errors", 0)),
            c.get("not_requested_time_budget", 0),
        )
    )
    add(
        "  waveform requests use the preferred vertical component, then available alternatives."
    )
    if len(run["stale_arrays"]) > 0:
        add(
            "  NOTE: the results directory also holds files of an earlier run for arrays that are not part of"
        )
        add("    this run: %s" % ", ".join(run["stale_arrays"]))
    add("")
    for res in results:
        add(
            "ARRAY %s   (%s, %.2f-%.2f Hz)"
            % (res["name"], res["kind"], res["fmin"], res["fmax"])
        )
        add("-" * 78)
        add(
            "  assigned %d, after SNR and continuity checks %d, used %d"
            % (res["n_assigned"], res["n_after_preprocess"], res["n_used"])
        )
        if "n_after_stack_cc" in res:
            add("  %d passed SNR, MCCC and the aligned P-stack correlation; minimum retained station spacing %.4g km"
                % (res["n_after_stack_cc"], res["station_min_spacing_km"]))
        for reason in sorted(res["culls"]):
            add("    culled, %-32s: %d" % (reason, res["culls"][reason]))
        if res["dropped"]:
            add("  *** %s ***" % res["message"])
            add("")
            continue
        add(
            "  distance %.1f to %.1f deg; azimuth %.0f to %.0f deg (spread %.0f deg)"
            % (
                res["dist_range"][0],
                res["dist_range"][1],
                res["az_range"][0],
                res["az_range"][1],
                res["az_spread"],
            )
        )
        add(
            "  mean low-band CC %.2f; mean BP-band CC %s; rms alignment shift %.2f s; second pass %s "
            "(%d stations refined); polarities flipped %d"
            % (
                res["mean_cc_lo"],
                fmt(res["mean_cc_hi"], "%.2f"),
                res["rms_shift"],
                res["pass2"],
                res["n_pass2_ok"],
                res["n_flipped"],
            )
        )
        add("  stack sampling interval %g s, beam power window %.1f s, frame averaging %g s"
            % (res.get("dt_beam", par["dt_beam"]), res["t_win"], par["t_avg"]))
        if res.get("normalization") == "std":
            add("  standard-deviation window from aligned P to P+%g s" % res["norm_win_end"])
        elif res["norm_win_auto"]:
            add(
                "  normalization window P-5 to P+%.1f s: first large peak of the P-wave stack at P+%.1f s; "
                "%.0f%% of the traces"
                % (
                    res["norm_win_end"],
                    res["norm_t_peak"],
                    100 * res["norm_frac_unstable"],
                )
            )
            add(
                "    change their scale factor by more than 10%% if the end is moved by +-%.1f s"
                % (0.5 * res["t_win"])
            )
        else:
            add("  normalization window P-5 to P+%.1f s (given)" % res["norm_win_end"])
        add("  grid travel times " + res.get("travel_times", "1-D"))
        for key, label in [
            ("root", "Nth-root stack, N = %d (main result)" % res["nroot"]),
            ("lin", "linear stack (baseline)"),
        ]:
            if "arf_" + key not in res:
                continue
            arf = res["arf_" + key]
            add("  %s" % label)
            add(
                "    array response (50%% of time-summed image): %.0f x %.0f km, long axis at azimuth %s%s"
                % (
                    arf["major_km"],
                    arf["minor_km"],
                    fmt(arf["major_az"], "%.0f", " deg"),
                    " (touches grid edge: lower bound)" if arf["clipped"] else "",
                )
            )
            lines.extend(metric_lines(res["m_" + key], arf))
        add(
            "  later phases, median delay after P: %s"
            % ", ".join(
                [
                    "%s %s" % (ph, fmt(res["phase_delay"][ph], "%.0f", " s"))
                    for ph in sorted(res["phase_delay"])
                ]
            )
        )
        add("  QUALITY GRADE %s" % res["grade"])
        for text in res["reasons"]:
            add("    reason : %s" % text)
        for text in res["warnings"]:
            add("    warning: %s" % text)
        add(
            "  time: pre-process %.1f s, align %.1f s, stack (data + ARF) %.1f s"
            % (
                res["timing"]["preprocess"],
                res["timing"]["align"],
                res["timing"]["stack"],
            )
        )
        add("")
    if run["combined"] is not None:
        res = run["combined"]
        add(
            "COMBINED IMAGE of %d regional arrays (incoherent sum of normalized images, not a joint stack)"
            % res["n_arrays"]
        )
        add("-" * 78)
        add("  arrays in the sum: %s" % ", ".join(res["members"]))
        if len(res["left_out"]) > 0:
            add(
                "  left out because of quality grade C or D: %s"
                % ", ".join(res["left_out"])
            )
        lines.extend(metric_lines(res["m_root"], res["arf_root"], "  "))
        add("")
    b = run["between"]
    if len(b) > 0:
        add("BETWEEN ARRAYS")
        add(
            "  duration at the 25%% level ranges from %.0f to %.0f s"
            % (b["dur25_min"], b["dur25_max"])
        )
        add(
            "  rupture azimuths of resolved arrays: %s"
            % (", ".join(["%.0f" % a for a in b["axis_az"]]) or "none")
        )
        if b["warning"]:
            add("  WARNING: %s" % b["warning"])
        add("")
    add("RESOURCES")
    if "station_preparation_workers" in run:
        add(
            "  CPU budget %d. Prepare up to %d arrays together. Stack one array at a time with up to %d threads."
            % (
                run["cpu_budget"],
                run["station_preparation_workers"],
                run["stack_threads_per_array"],
            )
        )
    elif "cpu_budget" in run:
        add(
            "  CPU budget %d; up to %d simultaneous arrays with %d stacking threads per array"
            % (run["cpu_budget"], run["n_cpu_used"], run["stack_threads_per_array"])
        )
    else:
        add("  up to %d simultaneous arrays" % run["n_cpu_used"])
    add(
        "  peak RAM: main process %.0f MB, largest worker process %.0f MB"
        % (run["ram_parent_mb"], run["ram_child_mb"])
    )
    add(
        "  storage: data cache %.1f MB, results %.1f MB"
        % (run["storage_cache_mb"], run["storage_results_mb"])
    )
    for stage in run["stage_time"]:
        add("  wall clock, %-26s: %7.1f s" % (stage, run["stage_time"][stage]))
    add("  wall clock, %-26s: %7.1f s" % ("TOTAL", run["wall_s"]))
    add(
        "  CPU time (all processes)              : %7.1f s  (%.3f CPU-hours)"
        % (run["cpu_s"], run["cpu_s"] / 3600.0)
    )
    add("")
    add(
        "Interpret apparent source migration in light of the point-source response and agreement between arrays."
    )
    with open(filename, "w") as f:
        f.write("\n".join(lines) + "\n")


def add_regional_power(total, fields):
    """Add one qualified array to the running, equally weighted regional sum in RAM."""
    if not total:
        total.update(
            {k: fields[k] for k in ("tau", "glat", "glon", "lat_vec", "lon_vec")}
        )
        total["direct_p"] = fields["direct_p"].copy()
    else:
        total["direct_p"] &= fields["direct_p"]
    for key in ("lin", "root", "arf_lin", "arf_root"):
        if key in fields:
            bp_stack.add_relative_power(total, key, fields[key])


def finish_combined(total, regional, ev, out_dir, par):
    """Measure the accumulated regional power and retain its peak histories and static maps."""
    import bp_plots

    tau, glat, glon, lat_vec, lon_vec, coverage = (
        total[k] for k in ("tau", "glat", "glon", "lat_vec", "lon_vec", "direct_p")
    )
    threshold = par["peak_fraction"]
    for key in ("lin", "root", "arf_lin", "arf_root"):
        if key in total:
            bp_stack.normalize_regional_sum(total[key], coverage)
    out = {
        "name": "COMBINED",
        "kind": "combined",
        "dropped": False,
        "n_arrays": len(regional),
        "members": [res["name"] for res in regional],
        "left_out": [],
        "n_used": int(sum([res["n_used"] for res in regional])),
        "fmin": regional[0]["fmin"],
        "fmax": regional[0]["fmax"],
        "nroot": regional[0]["nroot"],
        "npz": os.path.join(out_dir, "plot_COMBINED.npz"),
    }
    histories = {}
    for key in ["lin", "root"]:
        if key not in total:
            continue
        out["arf_" + key] = arf_metrics(
            total["arf_" + key], tau, glat, glon, lat_vec, lon_vec, ev["lat"], ev["lon"]
        )
        pk = peaks(total[key], tau, glat, glon, coverage)
        point = peaks(total["arf_" + key], tau, glat, glon, coverage)
        histories[key], histories["arf_" + key] = pk, point
        write_peak_history(out_dir, ev, out["name"], key, pk, point)
        pk["clean"], _ = isolated_power_peaks(
            total[key],
            total["arf_" + key],
            (len(lat_vec), len(lon_vec)),
            threshold,
            coverage,
        )
        pk["threshold"] = threshold
        out["m_" + key] = rupture_metrics(
            pk, ev["lat"], ev["lon"], len(lat_vec), len(lon_vec), out["arf_" + key]
        )
    np.savez(
        out["npz"],
        tau=tau,
        lat_vec=lat_vec,
        lon_vec=lon_vec,
        direct_p=coverage,
        **bp_plots.static_maps(total, par, histories),
    )
    return out
