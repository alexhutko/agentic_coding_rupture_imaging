"""Reduce redundant local patches within one SNR- and MCCC-screened BP array."""
import numpy as np
from scipy.sparse.csgraph import connected_components

from .geometry import distance_deg


def cluster_representatives(data, eligible, density_fraction=0.35, min_correlation=None):
    """Return retained original row numbers, a representative per row and the search radius.

    A dense core has at least four other sites within a fraction of the array's
    median fourth-neighbor distance. Join touching cores, including their immediate
    neighbors. Leave every station outside these patches untouched. Within a patch,
    give first choice to the highest median MCCC, breaking ties by SNR and NSLC.
    A site can be omitted only in favor of a *retained* site within the search
    radius. An optional signed-correlation threshold additionally tests the aligned P onset. This prevents chains of short links
    from collapsing an entire elongated array into one station.

    When requested, pair correlations are signed, zero-lag Pearson correlations of the imaging
    traces in the first 15 s after predicted P. Require at least 80% common
    finite samples. These thresholds are working choices tested against the full
    Sumatra European array. The returned representative equals the site's own
    original index for every retained station and -1 outside the direct-P aperture.
    """
    owner = np.full(len(data["lat"]), -1, dtype=int)
    owner[eligible] = eligible
    if len(eligible) < 6:
        return eligible, owner, 0.
    lat, lon = data["lat"][eligible], data["lon"][eligible]
    km = np.deg2rad(distance_deg(lat[:, None], lon[:, None], lat, lon)) * 6371.
    radius = density_fraction * np.median(np.partition(km, 4, axis=1)[:, 4])
    nearby = km <= radius
    core = nearby.sum(axis=1) >= 5  # The diagonal counts the station itself.
    # A border station may touch two cores. Process them as one patch while
    # preserving the distance and waveform tests for every replacement.
    edges = nearby & (core[:, None] | core)
    _, labels = connected_components(edges, directed=False)
    time = data["time"]
    samples = (time >= 0) & (time < 15)
    traces = data["aligned"][np.ix_(eligible, samples)] if min_correlation is not None else None
    snr = data["snr"][eligible] if "snr" in data else np.zeros(len(eligible))
    order = np.lexsort((data["ids"][eligible], -snr, -data["cc"][eligible]))
    for patch in np.unique(labels[core]):
        accepted = []
        for local in order[labels[order] == patch]:
            # Test closest retained neighbor first, then any other nearby candidate.
            for representative in sorted(accepted, key=lambda site: km[local, site]):
                if km[local, representative] > radius:
                    break
                if min_correlation is None:
                    owner[eligible[local]] = eligible[representative]
                    break
                a, b = traces[local], traces[representative]
                finite = np.isfinite(a) & np.isfinite(b)
                if finite.sum() < max(3, .80 * len(a)):
                    continue
                x, y = a[finite] - a[finite].mean(), b[finite] - b[finite].mean()
                norm = np.linalg.norm(x) * np.linalg.norm(y)
                if norm > 0 and np.dot(x, y) / norm >= min_correlation:
                    owner[eligible[local]] = eligible[representative]
                    break
            if owner[eligible[local]] == eligible[local]:
                accepted.append(local)
    return eligible[owner[eligible] == eligible], owner, float(radius)
