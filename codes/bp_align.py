"""
bp_align.py - alignment of P waves across an array by cross-correlation.

Why
    The travel times of a 1-D Earth model are wrong by up to a few seconds
    at individual stations because of 3-D structure under the source, along
    the path and under the station.  Left alone, these errors destroy the
    coherence of the stack at periods near 1 s.  They are measured by
    cross-correlating the first seconds of the P wave between all station
    pairs ("multi-channel cross-correlation", VanDecar & Crosson 1990, in
    its simplest form) and removed.

Side effect to keep in mind
    Alignment pins the first P energy to the catalog hypocenter.  The whole
    image is relative to that point, and the station corrections found for
    the hypocenter are assumed to hold for the entire source region.

P-wave alignment
    Pass 1, low band 0.05-0.25 Hz: robust; also a sanity check that culls
            stations whose long-period P wave does not look like the others
            (gappy, noisy, wrong response, wrong polarity).
    Pass 2, the BP band: a small refinement (at most half a period).

The broadband first-arrival check compares early and extended P windows.
Only the first coherent part of the P wave is used.  The window length
scales with the rough rupture duration and is never longer than 20 s.

Sign convention
    shift[i] > 0 means the P wave at station i arrives LATER than predicted.
    The aligned trace is  s_i(t) = x_i(t + shift[i]).
"""

import numpy as np
from scipy import signal

import bp_params

WIN_LEAD_LO = 5.0  # the pass-1 window starts this many s before predicted P
WIN_LEAD_HI = 3.0  # the pass-2 window starts this many s before aligned P


def mccc(tr, t0, dt, win_start, win_len, max_lag, allow_flip, shift0=None):
    """
    Relative time shifts of all traces from cross-correlation of all pairs.

    Inputs:  tr[n, n_samp]  traces, time axis t = t0 + j*dt (t = 0 at predicted P)
             win_start      window start (s relative to P), e.g. -5
             win_len        window length (s)
             max_lag        largest lag searched (s)
             allow_flip     True: a pair may match with opposite sign
                            (global arrays that cross nodal planes)
             shift0[n]      optional starting shifts (s); the window of
                            trace i is cut at win_start + shift0[i]
    Outputs: shift[n]  delay of each trace (s), including shift0, relative
                       to the array mean of the measured part
             cc[n]     mean peak correlation of each trace with the others
             pol[n]    +1 or -1.
                       allow_flip False: -1 marks a trace that correlates
                         better with the others upside down.
                       allow_flip True: sign of the trace relative to the
                         reference trace (the one with the highest cc).
             cc_flip[n] mean peak correlation the trace would have with the
                       others if it alone were turned upside down; used to
                       tell "reversed polarity" from "just noisy"

    Method: each window is demeaned, tapered (10% at each end) and scaled
    to unit energy.  For every pair (i,j) the lag of the largest
    correlation is found (refined to a fraction of a sample by fitting a
    parabola through the peak).  That lag estimates delay_i - delay_j.
    The delay of trace i is the mean over j of these lags.  This is the
    least-squares solution of the pair equations with zero mean delay.
    """
    n, n_samp = tr.shape
    n_win = int(round(win_len / dt)) + 1
    n_lag = int(round(max_lag / dt))
    if shift0 is None:
        shift0 = np.zeros(n)

    # --- Cut, demean, taper and normalize the windows.
    w = np.zeros((n, n_win))
    cut_shift = np.zeros(n)  # shift actually applied when cutting (whole samples)
    for i in range(n):
        j1 = int(round((win_start + shift0[i] - t0) / dt))
        j1 = max(0, min(n_samp - n_win, j1))
        w[i] = tr[i, j1 : j1 + n_win]
        cut_shift[i] = t0 + j1 * dt - win_start
    w = w - w.mean(axis=1)[:, None]
    w = w * signal.windows.tukey(n_win, 0.2)[None, :]
    energy = np.sqrt((w * w).sum(axis=1))
    energy[energy == 0.0] = 1.0
    w = w / energy[:, None]

    # --- Cross-correlate all pairs through the Fourier transform.
    #     cc_ij(m) = SUM_t w_i(t+m) w_j(t); its peak is at m = delay_i - delay_j.
    n_fft = 1
    while n_fft < 2 * n_win:
        n_fft = 2 * n_fft
    spec = np.fft.rfft(w, n_fft, axis=1)
    lag = np.zeros((n, n))  # lag of the chosen peak (s)
    peak_pos = np.zeros((n, n))  # largest positive correlation
    peak_neg = np.zeros((n, n))  # largest negative correlation (as a positive number)
    for i in range(n):
        cc = np.fft.irfft(spec[i][None, :] * np.conj(spec), n_fft, axis=1)
        # Reorder so that column m corresponds to lag (m - n_lag) samples.
        c = np.concatenate([cc[:, n_fft - n_lag :], cc[:, : n_lag + 1]], axis=1)
        m_pos, peak_pos[i] = parabola_peak(c)
        m_neg, peak_neg[i] = parabola_peak(-c)
        if allow_flip:
            use_neg = peak_neg[i] > peak_pos[i]
            lag[i] = np.where(use_neg, m_neg, m_pos)
        else:
            lag[i] = m_pos
    lag = (lag - n_lag) * dt

    # --- Station values: mean over the other stations (not itself).
    off_diag = 1.0 - np.eye(n)
    n_others = max(1, n - 1)
    mean_pos = (peak_pos * off_diag).sum(axis=1) / n_others
    mean_neg = (peak_neg * off_diag).sum(axis=1) / n_others
    shift = lag.mean(axis=1) + cut_shift

    if allow_flip:
        signed = np.where(peak_neg > peak_pos, -peak_neg, peak_pos)
        cc = (np.abs(signed) * off_diag).sum(axis=1) / n_others
        ref = int(np.argmax(cc))
        pol = np.where(signed[:, ref] < 0.0, -1, 1)
        pol[ref] = 1
    else:
        cc = mean_pos
        pol = np.where(mean_neg > mean_pos, -1, 1)
    return shift, cc, pol, mean_neg


def parabola_peak(c):
    """
    Position and height of the maximum of each row of c[n, m], refined by
    a parabola through the largest sample and its two neighbors.
    Returns (position in samples, peak value); a maximum on the first or
    last column is returned as is.
    """
    n, m = c.shape
    rows = np.arange(n)
    k = np.argmax(c, axis=1)
    k_mid = np.clip(k, 1, m - 2)
    y1 = c[rows, k_mid - 1]
    y2 = c[rows, k_mid]
    y3 = c[rows, k_mid + 1]
    curv = y1 - 2.0 * y2 + y3
    curv[curv == 0.0] = -1.0e-20
    frac = 0.5 * (y1 - y3) / curv
    inside = (k == k_mid) & (np.abs(frac) <= 1.0)
    pos = np.where(inside, k_mid + frac, k)
    val = np.where(inside, y2 - 0.25 * (y1 - y3) * frac, c[rows, k])
    return pos, val


def align_array(tr_lo, tr_bp, t0, dt, keep_in, par, allow_flip, refine=True):
    """
    Align one array.  See the module header for the two passes.

    Inputs:  tr_lo[n_sta, n_samp]  low-band traces (0.05-0.25 Hz)
             tr_bp[n_sta, n_samp]  traces in the BP band
             t0, dt                time axis (t = 0 at predicted P)
             keep_in[n_sta]        True for stations that passed the earlier checks
             par                   parameter dictionary; uses xc_win_lo,
                                   xc_win_hi, xc_maxlag, ccmin, fmin, fmax
             allow_flip            False for regional arrays (a station with
                                   reversed polarity is culled);
                                   True for the global array (it is flipped)
             refine                False skips pass 2
    Output:  dictionary with arrays of length n_sta
               shift (s), pol (+1/-1), cc_lo, cc_hi (NaN = not measured),
               keep (True/False), reason (text, why a station was culled)
             and scalars
               pass2  'used', 'discarded' or 'skipped'
               n_pass2_ok, n_polarity, n_flipped, n_lowcc
    """
    n_sta = tr_lo.shape[0]
    out = {}
    out["shift"] = np.zeros(n_sta)
    out["pol"] = np.ones(n_sta, dtype=int)
    out["cc_lo"] = np.full(n_sta, np.nan)
    out["cc_hi"] = np.full(n_sta, np.nan)
    out["keep"] = np.array(keep_in, dtype=bool)
    out["reason"] = np.array([""] * n_sta, dtype=object)
    out["pass2"] = "skipped"
    out["n_pass2_ok"] = 0
    out["n_polarity"] = 0
    out["n_flipped"] = 0
    out["n_lowcc"] = 0

    # The correlation window must not reach back into the noise window.
    win_start = -WIN_LEAD_LO
    assert win_start >= bp_params.SNR_NOISE_WIN[1]
    win_len = par["xc_win_lo"]
    max_lag = par["xc_maxlag"]
    ccmin = par["ccmin"]

    idx = np.where(out["keep"])[0]
    if len(idx) < 3:
        return out

    # ------------------------------------------------------------------
    # Pass 1: low band
    # ------------------------------------------------------------------
    shift, cc, pol, cc_flip = mccc(
        tr_lo[idx], t0, dt, win_start, win_len, max_lag, allow_flip
    )
    lo = tr_lo
    if allow_flip:
        # Global array: turn reversed traces over, then measure again as
        # if all had the same polarity.
        out["pol"][idx] = pol
        out["n_flipped"] = int((pol < 0).sum())
        lo = tr_lo * out["pol"][:, None]
        shift, cc, pol, cc_flip = mccc(
            lo[idx], t0, dt, win_start, win_len, max_lag, False
        )
    else:
        # Regional array: a trace that matches the others better upside
        # down (and well enough to be believed) is culled, not flipped.
        bad = (pol < 0) & (cc_flip >= ccmin)
        if bad.any():
            out["keep"][idx[bad]] = False
            out["reason"][idx[bad]] = "polarity reversed"
            out["cc_lo"][idx[bad]] = -cc_flip[bad]
            out["n_polarity"] = int(bad.sum())
            idx = idx[~bad]
            if len(idx) < 3:
                return out
            shift, cc, pol, cc_flip = mccc(
                lo[idx], t0, dt, win_start, win_len, max_lag, False
            )

    # Cull stations that do not resemble the others.
    low = cc < ccmin
    out["keep"][idx[low]] = False
    out["reason"][idx[low]] = "low-band CC below %.2f" % ccmin
    out["cc_lo"][idx[low]] = cc[low]
    out["n_lowcc"] = int(low.sum())
    idx = idx[~low]
    shift = shift[~low]
    if len(idx) < 3:
        return out

    # Measure once more with the survivors only, with each window now cut
    # at the shifted position so that all windows hold the same part of
    # the wave train.
    shift, cc, pol, cc_flip = mccc(
        lo[idx], t0, dt, win_start, win_len, max_lag, False, shift0=shift
    )
    shift = shift - shift.mean()
    out["shift"][idx] = shift
    out["cc_lo"][idx] = cc

    # ------------------------------------------------------------------
    # Pass 2: BP band, refinement of at most half a period
    # ------------------------------------------------------------------
    if refine and not allow_flip:
        fc = np.sqrt(par["fmin"] * par["fmax"])
        max_lag2 = 0.5 / fc
        shift2, cc2, pol2, cc_flip2 = mccc(
            tr_bp[idx],
            t0,
            dt,
            -WIN_LEAD_HI,
            par["xc_win_hi"],
            max_lag2,
            False,
            shift0=shift,
        )
        out["cc_hi"][idx] = cc2
        # shift2 is relative to the mean of the pass-2 measurement; put it
        # on the same reference as pass 1 before comparing.
        shift2 = shift2 - shift2.mean() + shift.mean()
        ok = cc2 >= bp_params.CC_MIN_REFINE
        out["n_pass2_ok"] = int(ok.sum())
        if ok.sum() >= 0.5 * len(idx):
            # A station keeps its pass-1 shift unless its BP-band waveform
            # is similar enough to the others to trust the refinement.
            shift = np.where(ok, shift2, shift)
            shift = shift - shift.mean()
            out["shift"][idx] = shift
            out["pass2"] = "used"
        else:
            out["pass2"] = "discarded"
    return out


def core_stations(lat, lon, snr, keep, spacing_km, least=10):
    """Evenly spread stations that decide what the P wave looks like. True for each of them.

    Take the clearest record first, and skip stations within spacing_km of one already
    taken. Halve the distance until there are enough.
    """
    xyz = np.array([np.cos(np.radians(lat)) * np.cos(np.radians(lon)),
                    np.cos(np.radians(lat)) * np.sin(np.radians(lon)), np.sin(np.radians(lat))]).T
    order = [i for i in np.argsort(-np.nan_to_num(snr)) if keep[i]]
    while True:
        chosen = []
        for i in order:
            if not chosen or np.max(xyz[chosen] @ xyz[i]) < np.cos(spacing_km / 6371.0):
                chosen.append(i)
        if len(chosen) >= min(least, len(order)) or spacing_km < 5:
            mask = np.zeros(len(keep), bool)
            mask[chosen] = True
            return mask, spacing_km
        spacing_km /= 2


def match_stack(tr, t0, dt, win_start, win_len, max_lag, shifts, members, stations):
    """Lag and correlation of each station with the stack of the members (without itself)."""
    n_win = int(round(win_len / dt)) + 1
    n_lag = int(round(max_lag / dt))
    taper = signal.windows.tukey(n_win, 0.2)
    time = t0 + dt * np.arange(tr.shape[1])
    grid = win_start + dt * np.arange(-n_lag, n_win + n_lag)

    def cut(i, shift):
        return np.interp(grid + shift, time, tr[i])

    waves = {}
    for i in members:
        w = cut(i, shifts[i])[n_lag:n_lag + n_win]
        w = (w - w.mean()) * taper
        waves[i] = w / max(np.linalg.norm(w), 1e-30)
    total = np.sum(list(waves.values()), axis=0)
    lag, cc, flipped = (np.zeros(len(stations)) for _ in range(3))
    for k, i in enumerate(stations):
        ref = total - waves[i] if i in waves else total
        ref = ref / max(np.linalg.norm(ref), 1e-30)
        section = np.lib.stride_tricks.sliding_window_view(cut(i, shifts[i]), n_win)
        w = (section - section.mean(axis=1, keepdims=True)) * taper
        c = (w @ ref) / np.maximum(np.linalg.norm(w, axis=1), 1e-30)
        m, peak = parabola_peak(c[None, :])
        lag[k], cc[k] = (m[0] - n_lag) * dt, peak[0]
        flipped[k] = parabola_peak(-c[None, :])[1][0]
    return lag, cc, flipped


def align_to_core(tr_lo, tr_bp, t0, dt, keep_in, par, core, refine=True):
    """Match the core stations with each other, and then every station with their stack.

    The core is evenly spread, so no dense network decides which P waves are accepted.
    """
    out = align_array(tr_lo, tr_bp, t0, dt, np.asarray(keep_in, bool) & core, par, False, refine)
    members = np.flatnonzero(out["keep"])
    if len(members) < 3:
        return out
    stations = np.flatnonzero(keep_in)
    start = np.zeros(len(core))
    start[members] = out["shift"][members]
    limit = par.get("core_cc", par["ccmin"])
    lag, cc, flip = match_stack(tr_lo, t0, dt, -WIN_LEAD_LO, par["xc_win_lo"], par["xc_maxlag"], start, members, stations)
    out["keep"][:] = False
    out["reason"][:] = ""
    out["cc_lo"][:] = np.nan
    out["cc_lo"][stations] = cc
    upside = (flip > cc) & (flip >= limit)
    low = ~upside & (cc < limit)
    out["reason"][stations[upside]] = "polarity reversed"
    out["reason"][stations[low]] = "low-band CC below %.2f" % limit
    good = stations[~upside & ~low]
    out["keep"][good] = True
    out["n_polarity"], out["n_lowcc"] = int(upside.sum()), int(low.sum())
    shift = start.copy()
    shift[stations] += lag
    if refine and out["pass2"] == "used" and len(good) >= 3:
        fc = np.sqrt(par["fmin"] * par["fmax"])
        lag2, cc2, _ = match_stack(tr_bp, t0, dt, -WIN_LEAD_HI, par["xc_win_hi"], 0.5 / fc, shift,
                                   [i for i in members if out["keep"][i]], good)
        ok = cc2 >= bp_params.CC_MIN_REFINE
        shift[good[ok]] += lag2[ok]
        out["cc_hi"][:] = np.nan
        out["cc_hi"][good] = cc2
        out["n_pass2_ok"] = int(ok.sum())
    out["shift"][:] = 0.0
    out["shift"][good] = shift[good] - shift[good].mean()
    return out


def weighted_median(values, weights):
    """Median over the first axis, where each row counts by its weight."""
    order = np.argsort(values, axis=0)
    total = np.cumsum(weights[order], axis=0)
    k = np.argmax(total >= 0.5 * total[-1], axis=0)
    return np.take_along_axis(values, np.take_along_axis(order, k[None], axis=0), axis=0)[0]


def check_first_arrivals(broad, t0, dt, shifts, polarity, keep, global_array=False, vote=None):
    """Check whether two windows on the first broadband P arrival give the same delay.

    Measure each residual lag against a median stack of the other stations.
    Do not align on the largest later pulse. Use the first sustained increase
    in array amplitude near predicted P to place the windows. A delay is
    accepted only when the early and extended P windows agree and neither
    admits a comparably well correlated second cycle.
    """
    idx = np.flatnonzero(keep)
    result = np.full((len(keep), 5), np.nan)
    if len(idx) < 3:
        return shifts.copy(), keep.copy(), result, np.nan
    fs = 1 / dt
    low, high = (0.07, 0.45) if global_array else (0.16, 1.0)
    sos = signal.butter(3, (low, high), fs=fs, btype="bandpass", output="sos")
    # Sample relative to the long-period MCCC correction. Use a common scale
    # only for forming the reference waveform, preserving the polarity of P.
    t = np.arange(round(-18 / dt), round(25 / dt) + 1) * dt
    original = t0 + np.arange(broad.shape[1]) * dt
    aligned = np.empty((len(idx), len(t)))
    for k, i in enumerate(idx):
        wave = signal.sosfiltfilt(sos, broad[i]) * polarity[i]
        aligned[k] = np.interp(t + shifts[i], original, wave)
        peak = np.max(abs(aligned[k, (t >= -4) & (t <= 13)]))
        aligned[k] /= max(peak, np.finfo(float).tiny)
    votes = None if vote is None else np.asarray(vote, dtype=float)[idx]
    envelope = np.median(abs(signal.hilbert(aligned, axis=1)), axis=0) if votes is None else weighted_median(abs(signal.hilbert(aligned, axis=1)), votes)
    noise = np.median(envelope[(t >= -14) & (t <= -7)])
    threshold = max(3 * noise, 0.14 * np.max(envelope[(t >= -2) & (t <= 12)]))
    duration = max(1, round(0.6 / dt))
    sustained = np.convolve(
        (envelope >= threshold).astype(int), np.ones(duration), "valid"
    )
    hits = np.flatnonzero(
        (sustained >= duration)
        & (t[: len(sustained)] >= -4)
        & (t[: len(sustained)] <= 10)
    )
    updated, good = shifts.copy(), keep.copy()
    if not len(hits):
        good[idx] = False
        return updated, good, result, np.nan
    onset = t[hits[0]]
    lag_limit = 3.0 if global_array else 2.4
    nl = int(round(lag_limit / dt))
    bounds = ((-1.0, 6.0), (-1.0, 10.0)) if global_array else ((-0.8, 3.7), (-0.8, 7.0))
    masks = [np.flatnonzero((t >= onset + a) & (t <= onset + b)) for a, b in bounds]
    ordered = np.argsort(aligned, axis=0)
    mid = len(idx) // 2
    ordered_data = np.take_along_axis(aligned, ordered, axis=0)
    rank = np.argsort(ordered, axis=0)
    everyone = None if votes is None else weighted_median(aligned, votes)
    for k, i in enumerate(idx):
        # Exact median excluding the station under test; time samples in
        # the template may come from different stations.
        if len(idx) % 2 == 0:
            ref = np.where(rank[k] < mid, ordered_data[mid], ordered_data[mid - 1])
        else:
            ref = 0.5 * (
                np.where(rank[k] < mid, ordered_data[mid], ordered_data[mid - 1])
                + np.where(rank[k] <= mid, ordered_data[mid + 1], ordered_data[mid])
            )
        if votes is not None:
            # A station with a negligible vote need not be taken out of its own reference.
            if votes[k] < 0.01 * votes.sum():
                ref = everyone
            else:
                without = votes.copy()
                without[k] = 0.0
                ref = weighted_median(aligned, without)
        measures = []
        for sample in masks:
            refcut = ref[sample] - ref[sample].mean()
            section = aligned[k, sample[0] - nl : sample[-1] + nl + 1]
            windows = np.lib.stride_tricks.sliding_window_view(section, len(sample))
            demeaned = windows - windows.mean(axis=1, keepdims=True)
            cc = (demeaned @ refcut) / np.maximum(
                np.linalg.norm(demeaned, axis=1) * np.linalg.norm(refcut), 1e-15
            )
            m, peak = parabola_peak(cc[None, :])
            best = int(np.argmax(cc))
            alternatives = signal.find_peaks(cc)[0]
            alternatives = alternatives[np.abs(alternatives - best) * dt > 0.65 / high]
            separation = peak[0] - max([cc[q] for q in alternatives], default=0.0)
            interior = 0 < best < len(cc) - 1
            measures.append(((m[0] - nl) * dt, peak[0], separation, interior))
        early, late = measures
        result[i] = early[0], late[0], early[1], late[1], min(early[2], late[2])
        agree = 0.6 if global_array else 0.35
        good[i] = (
            early[3]
            and late[3]
            and min(early[1], late[1]) >= 0.6
            and abs(early[0] - late[0]) <= agree
            and result[i, 4] >= 0.06
        )
        if good[i]:
            updated[i] += early[0]
    if good.any():
        updated[good] -= np.median(updated[good])
    return updated, good, result, onset


def p_correlation_window(onset, global_array=False):
    """Limits in seconds relative to the aligned theoretical P arrival."""
    begin, end = (-1., 10.) if global_array else (-.8, 7.)
    return min(0., onset + begin), onset + end


def correlation_with_p_stack(traces, t0, dt, shifts, polarity, keep, onset, global_array=False, vote=None):
    """Correlate each MCCC-shifted first P wave with the stack of the other stations.

    Measure the zero-lag correlation in the BP band, using the extended first-P
    window from the independent onset check. Demean and scale each contributing
    trace to unit energy so that one large amplitude cannot set the reference.
    """
    cc = np.full(len(keep), np.nan)
    ids = np.flatnonzero(keep)
    if len(ids) < 2 or not np.isfinite(onset):
        return cc
    begin, end = p_correlation_window(onset, global_array)
    seconds = begin + dt * np.arange(round((end - begin) / dt) + 1)
    time = t0 + dt * np.arange(traces.shape[1])
    waves = np.array([np.interp(seconds + shifts[i], time, traces[i]) * polarity[i] for i in ids])
    waves -= waves.mean(axis=1, keepdims=True)
    energy = np.linalg.norm(waves, axis=1)
    waves /= np.maximum(energy[:, None], np.finfo(float).tiny)
    votes = np.ones(len(ids)) if vote is None else np.asarray(vote, dtype=float)[ids]
    other = (votes[:, None] * waves).sum(axis=0) - votes[:, None] * waves
    norm = np.linalg.norm(other, axis=1)
    good = (energy > 0.) & (norm > 0.)
    cc[ids[good]] = np.clip(np.sum(waves[good] * other[good], axis=1) / norm[good], -1., 1.)
    return cc


def stack_for_first_pass(records, t0, dt, selected, shifts, signs, end):
    """Mean low-frequency P stack normalized by its largest absolute amplitude.

    Scale each station by its peak on the same fixed signal interval before
    stacking. The reference maximum is measured from 0 s to end, independently
    of the MCCC window length. The pre-P trace is retained for plotting.
    """
    t = np.arange(round(-12 / dt), round(end / dt) + 1) * dt
    original = t0 + np.arange(records.shape[1]) * dt
    acc = np.zeros(len(t))
    for i in selected:
        y = np.interp(t + shifts[i], original, records[i]) * signs[i]
        scale = abs(y[t >= 0]).max()
        if scale:
            acc += y / scale
    ref = abs(acc[t >= 0]).max() if len(selected) else 0.0
    return t, acc / ref if ref else acc


def coarse_alignment(
    records,
    tr_bp,
    t0,
    dt,
    keep,
    par,
    allow_flip=False,
    refine=True,
    fraction=None,
    signal_end=150.0,
    onset_limit=25.0,
):
    """Extend the first MCCC window until it includes a specified P-stack amplitude.

    Use the earliest crossing of the requested fraction of the absolute peak
    of the whole earthquake stack. Re-estimate the static corrections after
    extending the window and test the achieved fraction on the resulting stack.
    End the search at onset_limit seconds after predicted P so that an isolated
    late subevent cannot stand in for the first arrival.
    """
    if fraction is not None and not 0 < fraction <= 1:
        raise ValueError("Fraction must lie in (0,1]")
    params = par.copy()
    start = -WIN_LEAD_LO
    end = start + params["xc_win_lo"]
    for iteration in range(4):
        params["xc_win_lo"] = end - start
        ali = align_array(records, tr_bp, t0, dt, keep, params, allow_flip, False)
        ids = np.flatnonzero(ali["keep"])
        t, stack = stack_for_first_pass(
            records, t0, dt, ids, ali["shift"], ali["pol"], signal_end
        )
        inside = (t >= start) & (t <= end + dt / 4)
        achieved = float(np.max(abs(stack[inside]))) if ids.size else 0.0
        passed = fraction is None or achieved >= fraction
        if passed or iteration == 3 or end >= onset_limit - dt / 2:
            break
        possible = np.flatnonzero(
            (t > end) & (t <= onset_limit) & (abs(stack) >= fraction)
        )
        # Add half a period at the 0.25 Hz upper corner so a threshold
        # crossing does not fall at the edge of the correlation taper.
        end = (
            min(onset_limit, float(t[possible[0]]) + 2.0)
            if possible.size
            else onset_limit
        )
    if refine and passed:
        ali = align_array(records, tr_bp, t0, dt, keep, params, allow_flip, True)
    return ali, {
        "end_s": float(end),
        "start_s": start,
        "fraction_achieved": achieved,
        "passed": bool(passed),
        "iterations": iteration + 1,
        "time": t,
        "stack": stack,
    }
