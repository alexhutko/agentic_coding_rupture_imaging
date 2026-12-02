"""Locate coherent teleseismic P waves by testing candidate source positions.

Each input trace already has the predicted hypocentral P arrival at zero,
an empirical station timing correction from first-arrival cross-correlation,
and an amplitude scale set by its own early-P RMS. Thus a source at the
hypocenter should line up across the stations at its emission time. A source
elsewhere needs one additional travel-time correction per receiver. The output
is relative beam power as a function of source time, north and east.

The BP guide and validation/bp_reference.py give observed-event examples.
"""
import numpy as np
from numba import njit, prange, set_num_threads
from scipy.signal import butter, sosfiltfilt

from .bp_clusters import cluster_representatives
from .geometry import dimensions, distance_deg, local_grid, source_grid, travel_shifts
from .quality import BP_BAND, RATE


def select_sites(data, count=None):
    """Return row indices into a QC-passed array, in the original order if using all.

    For a subset, start with the station of highest median onset correlation.
    Repeatedly add the station farthest from its nearest selected neighbor.
    Asking for progressively larger counts gives nested sets for sensitivity tests.
    """
    available = len(data["ids"])
    if count is not None and count < 1:
        raise ValueError("Station count must be positive")
    if count is None or count >= available:
        return np.arange(available)

    latitude, longitude = data["lat"], data["lon"]
    separation = distance_deg(latitude[:, None], longitude[:, None], latitude, longitude)
    picked = [int(np.argmax(data["cc"]))]
    nearest = separation[picked[0]].copy()
    while len(picked) < count:
        nearest[picked] = -1
        station = int(np.argmax(nearest))
        picked.append(station)
        nearest = np.minimum(nearest, separation[station])
    return np.asarray(picked)


def density_weights(lat, lon):
    """Downweight clusters of receivers that sample nearly the same ray paths.

    Each neighbor adds a Gaussian contribution to a station's local count,
    including a contribution of one from the site itself. The angular scale in
    degrees is the median third-neighbor distance (last neighbor for small arrays),
    floored at 0.1°. Inverse counts are normalized to sum to one.
    """
    separation = distance_deg(lat[:, None], lon[:, None], lat, lon)
    neighbor = min(3, len(lat) - 1)
    radius = max(0.1, np.median(np.sort(separation, axis=1)[:, neighbor]))
    count = np.exp(-0.5 * (separation / radius)**2).sum(axis=1)
    weights = 1 / count
    return weights / weights.sum()


def finite_runs(traces):
    """List contiguous finite sample ranges [start, stop) once per station.

    offsets[j]:offsets[j+1] indexes the ranges for station j. Knowing the ends
    of gaps lets the inner loop interpolate contiguous data without bridging a
    gap or repeating finite-value tests at every trial position.
    """
    finite = np.isfinite(traces)
    edges = np.diff(finite, axis=1, prepend=False, append=False)
    rows, bounds = np.nonzero(edges)
    offsets = np.r_[0, np.cumsum(np.bincount(rows, minlength=len(traces)) // 2)]
    return offsets, bounds[::2], bounds[1::2]


# njit compiles the numerical loops to native machine code for the input types.
# parallel=True lets prange distribute independent trial positions among CPU
# threads. Each worker sums stations in the same order. cache=True reuses the
# compiled program on later runs. Waveforms and beam values are computed anew.
@njit(parallel=True, cache=True)
def scan(traces, rooted, shifts, weights, centers, half, root, offsets, starts, stops):
    """Calculate two source-time series of beam power at every trial position.

    traces[station, sample] contains normalized, aligned P records. At a trial
    source the predicted arrival changes by shifts[point, station] samples
    relative to the hypocenter. For source time 12 s and a +0.35 s travel-time
    change, read the trace at 12.35 s. At 10 Hz that is halfway between its
    samples at 12.3 and 12.4 s. An unavailable travel time excludes the station.

    At each time, sum interpolated traces and divide by contributing weight.
    Squaring that mean gives the linear beam power. Repeat on signed Nth roots
    of the original samples. If the latter mean is m, its power after restoring
    amplitude is abs(m)**(2*N). Constructing signed roots before interpolation
    matters because rooting is nonlinear. Opposite first motions can cancel.

    centers are sample indices on the same time axis as the traces. At each
    center take the mean of the instantaneous powers from center-half through
    center+half inclusive. A sample needs 80% of the array weight. A window
    needs 80% valid samples. Missing windows return NaN in both [time, point]
    arrays. Accumulators use float64. Published grids use float32.
    """
    point_count, station_count = shifts.shape
    first = centers[0] - half
    sample_count = centers[-1] + half - first + 1
    linear = np.empty((len(centers), point_count), np.float32)
    nth_root = np.empty_like(linear)

    for point in prange(point_count):
        amplitude_sum = np.zeros(sample_count)
        root_sum = np.zeros(sample_count)
        # Each station contributes a constant weight throughout each finite run.
        # Record its entry and exit and recover the total by a cumulative sum.
        weight_change = np.zeros(sample_count + 1)
        for station in range(station_count):
            delay = shifts[point, station]
            if not np.isfinite(delay):
                continue
            whole = int(np.floor(delay))
            fraction = delay - whole
            next_offset = int(fraction > 0)
            origin = first + whole
            weight = weights[station]
            left_weight = weight * (1.0 - fraction)
            right_weight = weight * fraction
            for run in range(offsets[station], offsets[station + 1]):
                begin = max(0, starts[run] - origin)
                # An exactly sampled arrival needs only its own finite value.
                end = min(sample_count, stops[run] - origin - next_offset)
                if end <= begin:
                    continue
                weight_change[begin] += weight
                weight_change[end] -= weight
                for sample in range(begin, end):
                    left = sample + origin
                    right = left + next_offset
                    amplitude_sum[sample] += left_weight * traces[station, left] + right_weight * traces[station, right]
                    root_sum[sample] += left_weight * rooted[station, left] + right_weight * rooted[station, right]

        # Windows overlap. Compute each instantaneous power once, then average.
        weight_present = 0.0
        for sample in range(sample_count):
            weight_present += weight_change[sample]
            if weight_present < 0.8 - 1e-12:
                amplitude_sum[sample] = np.nan
                continue
            mean_amplitude = amplitude_sum[sample] / weight_present
            mean_root = root_sum[sample] / weight_present
            amplitude_sum[sample] = mean_amplitude * mean_amplitude
            if root == 2.0:
                squared = mean_root * mean_root
                root_sum[sample] = squared * squared
            else:
                root_sum[sample] = abs(mean_root)**(2 * root)

        for frame in range(len(centers)):
            begin = centers[frame] - first - half
            count = 0
            linear_power = 0.0
            root_power = 0.0
            for sample in range(begin, begin + 2 * half + 1):
                if np.isfinite(amplitude_sum[sample]):
                    linear_power += amplitude_sum[sample]
                    root_power += root_sum[sample]
                    count += 1
            if count >= 0.8 * (2 * half + 1):
                linear[frame, point] = linear_power / count
                nth_root[frame, point] = root_power / count
            else:
                linear[frame, point] = np.nan
                nth_root[frame, point] = np.nan
    return linear, nth_root


def measure(traces, centers, shifts, weights, root, shape):
    """Turn one set of aligned traces into two maps at each requested source time.

    Both earthquake records and the synthetic point-source pulse go through this
    function so their images use identical delays, weights, gap rules and power
    windows. Convert each station sample x to sign(x)*abs(x)**(1/root) for the
    second stack. The linear stack uses x. At 10 Hz the ±2.5 s window includes
    51 sample times. Return linear and Nth-root powers in [frame, north, east]
    order. Rows of shifts follow the flattened geographic grid in row-major order.
    """
    rooted = (np.sign(traces) * np.abs(traces)**(1/root)).astype(np.float32)
    half = int(2.5 * RATE)
    linear, nth = scan(traces, rooted, shifts, weights, centers, half, root, *finite_runs(traces))
    return linear.reshape((-1, *shape)), nth.reshape((-1, *shape))


def bp(event, data, *, cpus=1, stations=None, root=2., spacing=None, density=True, band=None, thin_clusters=True,
       density_fraction=0.35, min_pair_correlation=None):
    """Image an event and measure how this array images a pulse at its hypocenter.

    Input lat/lon are degrees, event depth and source grid spacing are km. data
    holds station rows and a common time vector sampled at RATE relative to
    predicted P. Apply the event-to-station 30°–90° direct-P bound here too so
    previously prepared arrays cannot bypass it. Return selected indices into
    the original array for figures and station rosters.
    """
    if not np.isfinite(root) or root < 1:
        raise ValueError("Stack root must be at least 1")
    set_num_threads(cpus)
    distances = distance_deg(event["lat"], event["lon"], data["lat"], data["lon"])
    eligible = np.flatnonzero((distances >= 30) & (distances <= 90))
    if not eligible.size:
        raise ValueError("No stations in the direct-P interval of 30–90 degrees")
    owners = np.full(len(data["lat"]), -1, dtype=int)
    owners[eligible] = eligible
    cluster_radius = 0.
    aperture = eligible
    if thin_clusters:
        eligible, owners, cluster_radius = cluster_representatives(data, aperture, density_fraction, min_pair_correlation)
    subset = {key: data[key][eligible] for key in ("ids", "cc", "lat", "lon")}
    chosen = eligible[select_sites(subset, stations)]
    lat, lon = data["lat"][chosen], data["lon"][chosen]
    if density and len(eligible) < len(aperture) and len(chosen) == len(eligible):
        # Compute the geographic weights *before* thinning. Each representative
        # inherits the sum of the original weights in its neighborhood. This
        # preserves remote stations' weights and the overall influence of each patch.
        original = density_weights(data["lat"][aperture], data["lon"][aperture])
        weights = np.bincount(owners[aperture], weights=original, minlength=len(owners))[chosen]
    elif density:
        weights = density_weights(lat, lon)
    else:
        weights = np.full(len(chosen), 1 / len(chosen))
    axis, grid_lat, grid_lon = source_grid(event, spacing)
    shifts = np.ascontiguousarray(travel_shifts(event, grid_lat, grid_lon, lat, lon) * RATE)
    traces = np.ascontiguousarray(data["aligned"][chosen], dtype=np.float32)
    time = data["time"]

    # Report no later than the last time with broad input coverage. The scan
    # makes a second, position-specific check after applying the travel shifts.
    usable = np.flatnonzero(np.sum(np.isfinite(traces) * weights[:, None], axis=0) >= 0.85)
    if not usable.size or time[usable[-1]] <= 3:
        raise ValueError("Insufficient post-P waveform coverage to form a BP window")
    duration = min(dimensions(event["mag"])[1], time[usable[-1]] - 3)
    seconds = np.arange(0., duration, 2.)
    centers = np.rint((seconds - time[0]) * RATE).astype(np.int64)
    linear, images = measure(traces, centers, shifts, weights, root, grid_lat.shape)

    # The predicted hypocentral arrival has already been removed at each station.
    # An impulse there is simultaneous at t=0. Give every station the same
    # filtered pulse and its actual data gaps to see where the array smears it.
    band = band if band is not None else data.get("imaging_band", BP_BAND)
    synthetic = point_source(event, time, traces, band)
    arf_time = np.arange(-16., 18., 2.)
    arf_centers = np.rint((arf_time - time[0]) * RATE).astype(np.int64)
    arf_linear, arf = measure(synthetic, arf_centers, shifts, weights, root, grid_lat.shape)
    return dict(axis=axis, lat=grid_lat, lon=grid_lon, time=seconds, images=images, linear=linear,
                arf=arf, arf_linear=arf_linear, arf_time=arf_time, weights=weights, stations=chosen, root=root, imaging_band=np.asarray(band), cluster_owner=owners, cluster_radius_km=cluster_radius)


def point_source(event, time, traces, band):
    """Construct a unit-peak bandpassed hypocentral pulse with the real data gaps."""
    width = np.clip(.35 * 10**(.22 * (event["mag"] - 7)), .35, 1.5)
    triangle = np.maximum(0, 1 - np.abs(time) / width)
    filt = butter(3, band, fs=RATE, btype="bandpass", output="sos")
    pulse = sosfiltfilt(filt, triangle)
    pulse /= np.max(np.abs(pulse))
    return np.ascontiguousarray(np.where(np.isfinite(traces), pulse, np.nan), dtype=np.float32)



def response_detail(event, data, result, axis):
    """Resolve the zero-source-time array response on a separate local grid in km.

    Only the plotted origin-time frame is calculated. Use the actual station
    selection, response band, root, weights and gaps from the observed run.
    """
    _, lat, lon = local_grid(event, axis)
    ix = result["stations"]
    delays = travel_shifts(event, lat, lon, data["lat"][ix], data["lon"][ix]) * RATE
    synthetic = point_source(event, data["time"], data["aligned"][ix], result.get("imaging_band", BP_BAND))
    center = np.array([int(round(-data["time"][0]*RATE))])
    _, image = measure(synthetic, center, delays, result["weights"], float(result.get("root", 2.)), lat.shape)
    return image[0]
