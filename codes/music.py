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
    if (
        k < 1
        or k >= count
        or not np.isclose(2 * time_bandwidth, k)
        or frequency_stride < 1
    ):
        raise ValueError(
            "Use a positive integer 2*NW below the window length and a positive frequency stride"
        )
    tapers = (
        tukey(count, 0.5)[None, :] if k == 1 else dpss(count, time_bandwidth, Kmax=k)
    )
    centered = traces - traces.mean(axis=1, keepdims=True)
    freq = np.fft.rfftfreq(count, 1 / sample_hz)
    bins = np.flatnonzero((freq >= band[0]) & (freq <= band[1]))[::frequency_stride]
    if not len(bins):
        raise ValueError("The window contains no Fourier bin in the requested passband")
    x = np.fft.rfft(centered[:, None, :] * tapers, axis=-1)
    return freq[bins], x[:, :, bins].transpose(2, 0, 1)


def source_maps(spectra, frequencies, delays, rank=1):
    """Return MUSIC and conventional spectral beam maps [window, grid point].

    For each frequency, X holds one station spectrum per taper. The covariance
    is X X* / K. Its leading eigenvectors span the signal subspace. For a unit-
    modulus steering vector a, its squared projection on the orthogonal noise
    subspace is N - sum(|u* a|^2). MUSIC divides N by this residual. Small
    residuals identify source locations whose delays match the observed phases.
    Conventional power is a* (X X* / K) a / N. Sum both over frequencies.
    """
    windows = len(spectra)
    n, k = spectra[0].shape[1:]
    if not 1 <= rank <= min(n - 1, k):
        raise ValueError(
            "Signal rank must fit the available tapers and leave a noise subspace"
        )
    valid = np.flatnonzero(np.isfinite(delays).all(axis=1))
    if not len(valid):
        raise ValueError("No grid points with a direct P at every station")
    music = np.zeros((windows, len(delays)))
    conventional = np.zeros_like(music)
    for i, f in enumerate(frequencies):
        vectors = []
        for spectrum in spectra:
            X = spectrum[i]
            u, s, _ = np.linalg.svd(X, full_matrices=False)
            if s[rank - 1] <= np.finfo(float).eps * max(X.shape) * s[0]:
                raise ValueError(
                    "The signal rank exceeds the numerical rank of a frequency window"
                )
            vectors.append(u[:, :rank].conj())
        for a in range(0, len(valid), 2048):
            ix = valid[a : a + 2048]
            steering = np.exp(-2j * np.pi * f * delays[ix].astype(float))
            for j, spectrum in enumerate(spectra):
                projection = np.sum(np.abs(steering @ vectors[j]) ** 2, axis=1)
                # A perfect synthetic match has zero denominator. Bound only
                # roundoff so the result remains printable and comparable.
                music[j, ix] += n / np.maximum(
                    n - projection, 32 * np.finfo(float).eps * n
                )
                conventional[j, ix] += np.sum(
                    np.abs(steering @ spectrum[i].conj()) ** 2, axis=1
                ) / (k * n)
    music[:, ~np.isfinite(delays).all(axis=1)] = np.nan
    conventional[:, ~np.isfinite(delays).all(axis=1)] = np.nan
    return music, conventional
