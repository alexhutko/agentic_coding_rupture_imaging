"""Align and select first P in the frequency band used for the rupture images."""

import numpy as np
from bp_align import mccc
from p_wave_sections import shifted_records


def select_first_p(
    traces, start, dt, shifts, band, onset=0.0, cutoff=0.55, eligible=None
):
    """Refine the archived P delays, measure SNR, and correlate with the other stations.

    Keep the median change from the archived array delays at zero. Search less than half
    a period at the high corner, so a neighboring cycle cannot replace first P.
    A rejected trace never contributes to the final correlation or source image.
    """
    n = len(traces)
    shifts = np.asarray(shifts, dtype=float).copy()
    membership = (
        np.ones(n, bool) if eligible is None else np.array(eligible, dtype=bool)
    )
    end_p = max(8.0, 2.0 / band[0])
    # Low-frequency first P needs a longer record. The early arrival (not a
    # later maximum of the event) anchors the correlation window in both bands.
    begin = min(0., onset - 1.)
    window = begin + dt * np.arange(round((onset + end_p - begin) / dt) + 1)
    noise = np.arange(max(start - shifts.min() + dt, -50), -10 + dt / 2, dt)
    if len(noise) < round(5 / dt):
        raise ValueError(
            "At least five seconds of pre-P noise are needed for station selection"
        )
    signal = np.arange(-5, 35 + dt / 2, dt)
    peak_noise = np.max(abs(shifted_records(traces, start, dt, shifts, noise)), axis=1)
    peak_P = np.max(abs(shifted_records(traces, start, dt, shifts, signal)), axis=1)
    snr = np.divide(peak_P, peak_noise, out=np.zeros(n), where=peak_noise > 0)
    membership &= np.isfinite(snr) & (snr >= 2)
    accepted = membership.copy()
    selected = np.flatnonzero(accepted)
    if len(selected) >= 3:
        original = shifts[selected]
        refined = mccc(
            traces[selected],
            start,
            dt,
            window[0],
            window[-1] - window[0],
            min(1.5, 0.45 / band[1]),
            False,
            shift0=original,
        )[0]
        shifts[selected] = refined - np.median(refined - original)
    section = shifted_records(traces, start, dt, shifts, window)
    section -= section.mean(axis=1, keepdims=True)
    lengths = np.linalg.norm(section, axis=1)
    section /= np.maximum(lengths[:, None], 1e-30)

    def correlations(keep):
        stack = section[keep].sum(axis=0) - section * keep[:, None]
        length = np.linalg.norm(stack, axis=1)
        coeff = np.sum(section * stack, axis=1) / np.maximum(length, 1e-30)
        return np.where((lengths > 0) & (length > 0), np.clip(coeff, -1, 1), np.nan)

    while accepted.sum() >= 2:
        cc = correlations(accepted)
        revised = accepted & (cc >= cutoff)
        if np.array_equal(revised, accepted):
            break
        accepted = revised
    cc = correlations(accepted)
    return shifts, cc, snr, accepted, (float(window[0]), float(window[-1]))
