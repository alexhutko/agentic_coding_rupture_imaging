"""Frequency-domain MUSIC and conventional beamforming on a horizontal source grid.

Rows of the input are P seismograms shifted to the same hypocentral P arrival.
For a trial source the extra delay at each station is its predicted P time
minus the hypocentral P time. A delayed waveform has Fourier phase -2 pi f dt.
"""

import numpy as np
from scipy.signal.windows import dpss, tukey


def spectral_windows(traces, sample_hz, band, time_bandwidth=0.5, frequency_stride=2):
    """Complex Fourier coefficients [frequency, station, taper] in a single time window.

    Follow cmtmall.m in Meng and Bao's example. Subtract each trace mean, apply
    2*NW orthogonal tapers, and transform. Their one-taper example (NW=0.5)
    uses a Tukey taper with cosine fraction 0.5. Select Fourier bins inside the
    stated passband. The tutorial samples every second bin.
    """
    count = traces.shape[1]
    k = int(round(2 * time_bandwidth))
    if k < 1 or k >= count or not np.isclose(2 * time_bandwidth, k) or frequency_stride < 1:
        raise ValueError(
            "Use a positive integer 2*NW below the window length and a positive frequency stride"
        )
    tapers = tukey(count, 0.5)[None, :] if k == 1 else dpss(count, time_bandwidth, Kmax=k)
    centered = traces - traces.mean(axis=1, keepdims=True)
    freq = np.fft.rfftfreq(count, 1 / sample_hz)
    bins = np.flatnonzero((freq >= band[0]) & (freq <= band[1]))[::frequency_stride]
    if not len(bins):
        raise ValueError("The window contains no Fourier bin in the requested passband")
    x = np.fft.rfft(centered[:, None, :] * tapers, axis=-1)
    return freq[bins], x[:, :, bins].transpose(2, 0, 1)


def source_maps(spectra, frequencies, delays, rank=1, station_weights=None, include_conventional=True):
    """Compute MUSIC and conventional beam power on the same grid and Fourier bins.

    Let w sum to the station count N. Multiply every row of the observed
    spectra and of the trial phase vector by sqrt(w). The squared length of
    the weighted phase vector is N. Its squared projection outside the signal
    subspace is the MUSIC denominator. Equal weights recover MUSICBP's units.
    Neither the observed station weights nor the trace divisors are estimated
    from the strength of later rupture pulses.
    """
    windows = len(spectra)
    n, k = spectra[0].shape[1:]
    if not 1 <= rank <= min(n - 1, k):
        raise ValueError("Signal rank must fit the available tapers and leave a noise subspace")
    w = np.ones(n) if station_weights is None else np.asarray(station_weights, dtype=float)
    if w.shape != (n,) or not np.isfinite(w).all() or np.any(w <= 0):
        raise ValueError("Supply one positive finite weight for each retained station")
    w = w / w.max()
    w *= n / w.sum()
    sqrt_w = np.sqrt(w)
    valid = np.flatnonzero(np.isfinite(delays).all(axis=1))
    if not len(valid):
        raise ValueError("No grid points with a direct P at every station")
    maps = np.zeros((2 if include_conventional else 1, windows, len(delays)))
    floor = 32 * np.finfo(float).eps * n
    for i, f in enumerate(frequencies):
        # Pack the windows into columns, so all of them can use the same travel-time phases.
        obs = np.stack([s[i] for s in spectra], axis=1) * sqrt_w[:, None, None]
        if k == 1:
            # A one-column spectrum spans the signal subspace exactly. The
            # same dot product yields conventional power and MUSIC projection.
            energy = np.sum(abs(obs[:, :, 0]) ** 2, axis=0)
            if np.any(energy <= 0):
                raise ValueError("Zero spectral energy in a frequency window")
        else:
            vectors = []
            for window in range(windows):
                u, singular, _ = np.linalg.svd(obs[:, window, :], full_matrices=False)
                if singular[rank - 1] <= np.finfo(float).eps * max(n, k) * singular[0]:
                    raise ValueError(
                        "The signal rank exceeds the numerical rank of a frequency window"
                    )
                vectors.append(u[:, :rank])
            vectors = np.stack(vectors, axis=1).reshape(n, -1).conj()
        observed = obs.reshape(n, -1).conj()
        for first in range(0, len(valid), 1024):
            ix = valid[first : first + 1024]
            phase = np.exp((-2j * np.pi * f) * delays[ix].astype(float)) * sqrt_w
            dots = phase @ observed
            power = np.sum(abs(dots.reshape(len(ix), windows, k)) ** 2, axis=2)
            if k == 1:
                projection = power / energy
            else:
                projection = np.sum(
                    abs((phase @ vectors).reshape(len(ix), windows, rank)) ** 2, axis=2
                )
            maps[0][:, ix] += (n / np.maximum(n - projection, floor)).T
            if include_conventional:
                maps[1][:, ix] += (power / (k * n)).T
    maps[:, :, ~np.isfinite(delays).all(axis=1)] = np.nan
    return maps[0], maps[1] if include_conventional else None
