"""Passbands, time windows, array geometry and magnitude-dependent map extents.

The regional P stacks follow the 0.25–1 Hz EarthScope analysis. A lower
frequency band is used for the global array. All distances given as degrees
are epicentral distances on the travel-time sphere.
"""

import math
from functools import lru_cache


@lru_cache(maxsize=1)
def usgs_event_names():
    """USGS preferred named-earthquake headings, keyed by origin time on the UTC clock."""
    import csv

    with catalog_file("preferred_event_names.tsv").open() as f:
        return {
            row["UTC_minute"]: row["figure_name"]
            for row in csv.DictReader(f, delimiter="\t")
        }


@lru_cache(maxsize=1)
def other_event_names():
    """Established names that USGS does not give, and town names whose letters the catalog title lost."""
    import csv

    from pathlib import Path

    with catalog_file("earthquake_names.tsv").open() as f:
        names = {row["UTC_minute"]: row["name"] for row in csv.DictReader(f, delimiter="\t")}
    # Places of new earthquakes, written by operations/run_stage.py from the USGS title.
    new = Path(__file__).resolve().parents[1] / "data/places.tsv"
    if new.is_file():
        with new.open() as f:
            for row in csv.DictReader(f, delimiter="\t"):
                names.setdefault(row["UTC_minute"], row["name"])
    return names


@lru_cache(maxsize=1)
def catalog_places():
    """The place in each catalog title, keyed by origin time on the UTC clock."""
    import csv

    with catalog_file("events.csv").open() as f:
        return {row["utc"][:16]: row["title"].partition(" - ")[2] or row["title"] for row in csv.DictReader(f)}


def plain_place(text):
    """'27 km SSW of Iquique, Chile' -> 'Iquique, Chile'; '2009 Samoa Earthquake' -> 'Samoa'."""
    import re

    text = re.sub(r"^\d+(\.\d+)? ?km [NESW]{1,3} of ", "", str(text).strip())
    text = re.sub(r"^(The )?(19|20)\d\d ", "", text)
    text = re.sub(r" Earthquake$", "", text).strip()
    return text[:1].upper() + text[1:]


def event_place(origin, default):
    """The earthquake name for titles and captions (investigator rule of 2026-12-14).

    In order: the USGS name of a named earthquake, an established name from
    catalog/earthquake_names.tsv, the place in the catalog title without the
    distance ('Iquique, Chile', not '27 km SSW of Iquique, Chile'), the default.
    """
    key = str(origin)[:16]
    for names in (usgs_event_names(), other_event_names()):
        if names.get(key):
            return names[key]
    return plain_place(catalog_places().get(key) or default)

# ----------------------------------------------------------------------
# Fixed constants
# ----------------------------------------------------------------------

# Frequency bands (Hz).  EarthScope values.
BAND_HIGH = (0.25, 1.0)  # regional (continental-scale) arrays
BAND_LOW = (0.05, 0.25)  # global low-frequency array; also the check band
BAND_BROAD = (0.02, 2.0)  # only for showing waveforms in figure 1
FILTER_POLES = 4  # Butterworth, run forward and backward (zero phase)

SAMPLE_RATE = 50.0  # waveform samples per second in a standard catalog run
BEAM_PERIOD_FRACTION = 0.26  # stack sampling interval as a fraction of the shortest period

# Signal-to-noise windows, seconds relative to predicted P.  EarthScope values.
SNR_SIGNAL_WIN = (-5.0, 35.0)
SNR_NOISE_WIN = (-50.0, -10.0)
SNR_MIN = 2.0

# Cross-correlation thresholds for keeping a station.  EarthScope values.
CC_MIN_REGIONAL = 0.55
CC_MIN_GLOBAL = 0.45
CC_MIN_REFINE = 0.60  # second alignment pass (BP band)
# Stations this far apart decide what the first P looks like, so that no dense
# network dominates. Every station is then compared with their stack (tested on
# 40 earthquakes with distances of 50, 100 and 250 km).
CORE_SPACING_KM = 100.0
CC_MIN_CORE = 0.60
XC_MAX_LAG = 5.0  # largest time shift searched in pass 1 (s)

# Signed stacking root used for the production data and synthetic array response.
NROOT = 3
TT_MODEL = "iasp91"  # EarthScope
T_START = -30.0  # BP start time relative to origin (s), EarthScope
DT_OUT = 1.0  # time step of the output images (s)

# Station selection.
AZ_HALFWIDTH = 25.0  # half-width of an array's azimuth window (deg), EarthScope
MIN_ARRAY_STA = 15  # fewest stations to form an array
MIN_ARRAY_STA_AFTER_CULL = 10  # an array with fewer good stations is dropped
N_ARRAYS = 8  # most automatic arrays (1 in fast mode)
MIN_STATION_SPACING_KM = 10.0  # Elbistan, Illapel and Mandalay paired source tests
WEIGHT_DIST_KM = 250.0  # neighbors inside this distance share weight (EarthScope)

# Fixed array centers of the EarthScope archive (used with -arrays NA,EU,AU).
FIXED_ARRAY_CENTERS = {"NA": (38.9, -98.4), "EU": (51.6, 20.6), "AU": (-24.3, 134.4)}

# Region names for automatic arrays: the array is named after the nearest
# center to the mean station position.  NA, EU, AU are the EarthScope centers;
# the other centers supply geographic labels for the selected stations.
REGION_CENTERS = {
    "NA": (38.9, -98.4),
    "EU": (51.6, 20.6),
    "AU": (-24.3, 134.4),
    "AK": (63.0, -150.0),
    "SA": (-15.0, -60.0),
    "AF": (5.0, 20.0),
    "AS": (40.0, 95.0),
    "JP": (37.0, 138.0),
    "NEC": (46.0, 125.0),
    "PAC": (15.0, -165.0),
    "ANT": (-80.0, 0.0),
}

# Thresholds for rupture metrics.
LEVEL_DUR_LOW = 0.10  # duration measured where peak power >= this
LEVEL_DUR_HIGH = 0.25  # and this
LEVEL_TRACK = 0.05  # relative peak power for a compact, isolated source
LEVEL_BURST = 0.50  # local maxima called "bursts" (EarthScope)
LEVEL_MANY_PEAKS = 0.70  # quality rule: count of local maxima above this (EarthScope)
MAX_MANY_PEAKS = 5
# Clutter: the share of the BP map, summed over the rupture, that is brighter than
# CLUTTER_LEVEL of its maximum. The limit and all other grade rules are in grades.py.
CLUTTER_LEVEL = 0.20
# The map is calculated at least this far from the epicenter (km), so that smearing fills the same
# share for small and large earthquakes. Figures of smaller earthquakes show only the center.
CALCULATED_HALF_WIDTH_KM = 280.0
MAG_DESIGN_MIN = 6.5  # below this the method is not expected to resolve the source

# ----------------------------------------------------------------------
# Figure style shared by all figures (and by later methods, so that
# images can be compared side by side).
# ----------------------------------------------------------------------
FIG_DPI = 300
FONT_SIZE = 8
COLOR_EPICENTER = "k"
COLOR_COAST = "0.35"
COLOR_TRENCH = "#1f77b4"
COLOR_LINEAR = "#1f77b4"  # linear stack curves
COLOR_ROOT = "0.25"  # Nth-root stack curves
COLOR_ARF = "#d62728"  # array response curves and contours
# Red oval on BP maps: contour of the array response function (ARF), the image of a synthetic
# point source, as a share of its peak power. Investigator decision, December 10, 2026.
ARF_CONTOUR = 0.25
# Name of the BP sources after the deconvolution (investigator decision, 17 December 2026).
SMEARING_REMOVED = "BP smearing removed"
COLOR_ARF_OVAL = "#e8001c"
COLOR_SPEED_LINES = ["#7f7f7f", "#7f7f7f", "#7f7f7f"]  # 2, 3, 4 km/s reference lines
SPEED_LINES = [2.0, 3.0, 4.0]
# Beam-power ramp sampled from the color bar in Lay et al. (2016), Fig. 3.
# Time uses green through crimson with a white and black marker outline.
TIME_CMAP = "rupture_source_time"
POWER_CMAP_COLORS = [
    (0.0, "#ffffff"),
    (0.04, "#f9f7f6"),
    (0.08, "#f2f0f0"),
    (0.12, "#e0d0cb"),
    (0.16, "#c7a59f"),
    (0.2, "#b2896c"),
    (0.24, "#a27f30"),
    (0.28, "#96761d"),
    (0.32, "#9a8620"),
    (0.36, "#9e9720"),
    (0.4, "#bdb039"),
    (0.44, "#e2c671"),
    (0.48, "#eed8a7"),
    (0.52, "#dbe2da"),
    (0.56, "#cce5f5"),
    (0.6, "#a9d1ed"),
    (0.64, "#89bbe3"),
    (0.68, "#75a2d3"),
    (0.72, "#6589c2"),
    (0.76, "#5a71b1"),
    (0.8, "#5b61a6"),
    (0.84, "#5d559d"),
    (0.88, "#654a94"),
    (0.92, "#714490"),
    (0.96, "#7f4390"),
    (1.0, "#7e428f"),
]


# ----------------------------------------------------------------------
# Magnitude and depth scaling
# ----------------------------------------------------------------------
def rupture_duration(mag, depth):
    """
    Rough rupture duration T_rup in seconds.

    T_rup = 10**(0.5*mag - 2.2), which gives 20 s at M7, 63 s at M8,
    158 s at M8.8 and 200 s at M9.  Deep earthquakes are shorter for the
    same magnitude, so the value is multiplied by a factor that falls
    linearly from 1.0 at 50 km depth to 0.6 at 600 km depth.

    This number is used only for window lengths and warnings, never for
    the grid size or the BP time span.
    """
    t_rup = 10.0 ** (0.5 * mag - 2.2)
    if depth <= 50.0:
        factor = 1.0
    elif depth >= 600.0:
        factor = 0.6
    else:
        factor = 1.0 - 0.4 * (depth - 50.0) / 550.0
    return t_rup * factor


def clip(x, low, high):
    """Return x limited to the range low..high."""
    return max(low, min(high, x))


def power_window(fmin, fmax):
    """
    Length (s) of the sliding window used to turn the beam into beam power:
    2.5 periods of the band's center frequency sqrt(fmin*fmax).
    5 s for 0.25-1 Hz (the EarthScope value), 22 s for 0.05-0.25 Hz.
    """
    return 2.5 / math.sqrt(fmin * fmax)


def beam_interval(fmax, sample_rate, fraction=BEAM_PERIOD_FRACTION):
    """Return the stack sampling interval (s) for this array's high-frequency corner (Hz).

    Successive stacks read an integer number of waveform samples apart.
    Use the largest such interval at or below fraction / fmax. At 50 Hz
    this gives 0.26 s for a 1 Hz corner and 1.04 s for a 0.25 Hz corner.
    """
    if not all(math.isfinite(v) and v > 0 for v in (fmax, sample_rate, fraction)):
        raise ValueError("High corner, waveform sample rate and beam fraction must be positive and finite")
    samples = fraction * sample_rate / fmax
    stride = math.floor(math.nextafter(samples, math.inf))
    if stride < 1:
        raise ValueError("The requested stack sampling interval is shorter than one waveform sample")
    return stride / sample_rate


def scale_by_magnitude(mag, depth, fast=False):
    """
    Return a dictionary with every processing value that depends on
    magnitude or depth.  Each value can be overridden on the command line.

    Inputs:  mag, depth (km), fast (True for the quick-look mode)
    Output:  dictionary; see the comments at each entry.
    """
    par = {}

    # Search half-width, in km at the epicenter. Interpolate between the
    # tabulated magnitudes. A documented asymmetric extent is used for the
    # 2004 Sumatra–Andaman rupture, whose hypocenter is near its southern end.
    ladder = [
        (6.5, 75),
        (7.0, 105),
        (7.5, 175),
        (7.9, 315),
        (8.3, 375),
        (8.8, 525),
        (9.2, 675),
    ]
    half = ladder[-1][1]
    for (m0, w0), (m1, w1) in zip(ladder, ladder[1:]):
        if mag <= m1:
            half = w0 + max(0.0, mag - m0) * (w1 - w0) / (m1 - m0)
            break
    par["grid_hw"] = half / 111.195
    # A common 2 km interval along a meridian samples the array response.
    # The map extent grows with magnitude. Sumatra requires room north of 14 N.
    par["grid_step"] = 2.0 / 111.195
    # --- BP time span relative to the origin time (EarthScope ladder).
    par["t_start"] = T_START
    if mag >= 9.0:
        par["t_end"] = 600.0
    elif mag >= 8.5:
        par["t_end"] = 250.0
    elif mag >= 8.0:
        par["t_end"] = 180.0
    elif mag >= 7.5:
        par["t_end"] = 150.0
    elif mag >= 7.0:
        par["t_end"] = 100.0
    else:
        par["t_end"] = 60.0

    # Regional default. Each array records its own interval from its passband.
    par["dt_beam"] = beam_interval(BAND_HIGH[1], SAMPLE_RATE)

    # --- Frame averaging length (s) (EarthScope ladder; Koper used 20 s).
    #     Averaging damps the artifact that makes energy drift ("swim")
    #     toward the array.
    if mag >= 9.0:
        par["t_avg"] = 30.0
    elif mag >= 8.5:
        par["t_avg"] = 20.0
    elif mag >= 8.0:
        par["t_avg"] = 15.0
    else:
        par["t_avg"] = 10.0

    # --- Station distance range (deg).
    #     Chosen so that every grid point, not only the epicenter, sees
    #     direct P between about 28 and 98 deg: beyond the upper-mantle
    #     triplications and before the core shadow.
    par["dmin"], par["dmax"] = 30.0, 90.0

    # --- Rough rupture duration and the windows scaled with it.
    t_rup = rupture_duration(mag, depth)
    par["t_rup"] = t_rup
    # Cross-correlation windows: they cover the first coherent part of the
    # P wave, not the whole rupture, and are never longer than 20 s.
    par["xc_win_lo"] = clip(0.3 * t_rup, 10.0, 20.0)  # low band, pass 1
    par["xc_win_hi"] = clip(0.15 * t_rup, 5.0, 10.0)  # BP band, pass 2
    # Base width of the triangle used for the array response function.
    # 5 s is the EarthScope code value; it is reached near M 7.9.
    par["tri_width"] = clip(0.1 * t_rup, 1.0, 5.0)
    # Window in which each trace is normalized by its largest amplitude:
    # from 5 s before P to at most this many seconds after P (EarthScope:
    # fixed 120 s).  The actual end is chosen for each array from a stack of
    # its aligned P waves (bp_stack.normalization_window) and is never later
    # than this value.
    par["norm_win_end"] = min(300.0, max(30.0, 1.5 * t_rup))

    return par


# Ruptures that are longer than the map for their magnitude, according to the USGS finite faults.
# Day, longitudes of the epicenter, and the map: west, east, south, north of the hypocenter (km).
LONG_RUPTURES = (
    ("2004-12-26", (90, 100), (-480.0, 280.0, -240.0, 1320.0)),  # Sumatra
    ("2001-11-14", (88, 94), (-240.0, 480.0, -300.0, 300.0)),  # Kunlun, to the east
    ("2013-11-17", (-50, -42), (-300.0, 480.0, -330.0, 330.0)),  # Scotia Sea
    ("2025-03-28", (94, 98), (-300.0, 300.0, -560.0, 240.0)),  # Mandalay, to the south
)


def event_parameters(ev, fast=False):
    """Reserve search area and recording time for the full rupture.

    The reference-specific bounds reflect independent source dimensions. The
    2004 Sumatra rupture extended north roughly 1,300 km. The Tohoku recording
    window includes the late short-period radiation and a post-rupture margin.
    """
    par = scale_by_magnitude(ev["mag"], ev["depth"], fast)
    date = str(ev["time"])[:10]
    par["grid_bounds_km"] = None
    for day, (west, east), bounds in LONG_RUPTURES:
        if date == day and west < ev["lon"] < east:
            par["grid_bounds_km"] = bounds
    if date == "2011-03-11" and 140 < ev["lon"] < 145:
        par["t_end"] = 240.0
    return par


def event_filename(ev, base):
    """Prefix each result file with the earthquake's place name."""
    import re
    import unicodedata

    name = ev["place"].split(",")[0]
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    prefix = re.sub(r"[^A-Za-z0-9]+", "_", ascii_name).strip("_")
    return prefix + "_" + base


def catalog_file(name):
    """Locate the catalog shipped in a checkout or installed Python package."""
    from importlib.resources import files
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "catalog" / name
    return path if path.is_file() else files("rupture_imaging_catalog").joinpath(name)


def array_alignment_settings(event_name):
    """Read the reviewed first-P settings, keyed by receiving array for this earthquake."""
    import csv

    table = catalog_file("array_alignment.tsv")
    with table.open() as rows:
        return {
            row["array"]: {k: float(row[k]) for k in ("first_fraction", "broad_cc_min") if row[k]}
            for row in csv.DictReader(rows, delimiter="\t") if row["event"] == event_name
        }
