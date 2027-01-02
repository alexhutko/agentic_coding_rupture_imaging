#!/usr/bin/env python3
"""Backproject teleseismic P seismograms for one earthquake.

The catalog hypocenter and origin time define the travel-time reference.
Query the federated inventory, read a vertical seismogram and instrument
response at each station, and group stations by source-to-station azimuth.
Within each array measure static corrections from the first P arrivals,
thin unusually dense clusters, then form the signed Nth-root beam.
Compute the response of the same array to a point source at the hypocenter.
Save station lists, corrections, peak histories, selected maps and illustrated results.
See guides/backprojection.md for units and interpretation.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

# If this script is started with a Python that has no ObsPy, and the
# project's own environment exists, start again with that Python.  This is
# what makes "./run_BP.py ..." work without activating anything.
try:
    import obspy  # noqa: F401
except ImportError:
    venv_python = os.path.join(HERE, "env", "bin", "python")
    if os.path.exists(venv_python) and not sys.prefix.startswith(
        os.path.join(HERE, "env")
    ):
        os.execv(venv_python, [venv_python] + sys.argv)
    raise SystemExit("STOP: ObsPy is not installed (see README.md for the setup).")

# Process arrays independently. Numba uses the assigned thread count for the
# source grid. Restrict unrelated library threads to preserve the CPU budget.
for name in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ.setdefault(name, "1")

import argparse  # noqa: E402
import glob  # noqa: E402
import multiprocessing  # noqa: E402
import resource  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
from obspy import UTCDateTime  # noqa: E402

import bp_align  # noqa: E402
import bp_data  # noqa: E402
import bp_metrics  # noqa: E402
import bp_params  # noqa: E402
import bp_stack  # noqa: E402
import grades  # noqa: E402
import imaging_options
import sebp


def read_command_line():
    """Define and read the command-line options."""
    p = argparse.ArgumentParser(
        description="Teleseismic P-wave backprojection with signed Nth-root stacking.",
        epilog="Example: ./run_BP.py -lat -36.122 -lon -72.898 -depth 22.9 "
        "-time 2010-02-27T06:34:11.53 -mag 8.8",
    )
    p.add_argument("-lat", type=float, required=True, help="hypocenter latitude (deg)")
    p.add_argument("-lon", type=float, required=True, help="hypocenter longitude (deg)")
    p.add_argument("-depth", type=float, required=True, help="hypocenter depth (km)")
    p.add_argument(
        "-time",
        type=str,
        required=True,
        help="origin time, UTC, e.g. 2010-02-27T06:34:11.53",
    )
    p.add_argument(
        "-mag",
        type=float,
        default=None,
        help="magnitude used for scaling (default: looked up at USGS ComCat, else 7.5)",
    )
    p.add_argument(
        "-id", type=str, default=None, help="label for output directory and files"
    )
    p.add_argument(
        "-fast",
        action="store_true",
        help="quick look: one regional array, no global "
        "low-frequency run, fewer figures, PNG only",
    )
    p.add_argument(
        "-arrays",
        type=str,
        default="auto",
        help="auto, NA/EU/AU azimuth windows, Alaska (stations within 1,500 km of central Alaska), JK, TW, CAR, SEA, WA, or none",
    )
    p.add_argument("-azimuth", type=float, help="center of the array in degrees clockwise from source north")
    p.add_argument("-station-list", help="restrict selection to the station column of this TSV")
    p.add_argument("-only-array", metavar="ARRAY", help="process one named array after the usual selection")
    p.add_argument(
        "-narrays",
        type=int,
        default=None,
        help="maximum number of azimuthal arrays (8 by default)",
    )
    p.add_argument(
        "-azwidth",
        type=float,
        default=bp_params.AZ_HALFWIDTH,
        help="half-width of the azimuth window of an array (deg)",
    )
    p.add_argument(
        "-minarr",
        type=int,
        default=bp_params.MIN_ARRAY_STA,
        help="fewest stations to form an array",
    )
    p.add_argument(
        "-dmin", type=float, default=None, help="smallest station distance (deg)"
    )
    p.add_argument(
        "-dmax", type=float, default=None, help="largest station distance (deg)"
    )
    p.add_argument(
        "-peakfraction",
        type=float,
        default=0.05,
        help="minimum fraction of the event peak for an isolated source dot",
    )
    p.add_argument(
        "-prepared",
        action="store_true",
        help="use the previously acquired federated inputs for this event",
    )
    p.add_argument(
        "-discard-plot-files", action="store_true",
        help="remove intermediate array plotting files once the figures and movies are complete",
    )
    p.add_argument(
        "-localdir",
        type=str,
        default=None,
        help="directory with extra waveform and StationXML files",
    )
    p.add_argument(
        "-nofdsn", action="store_true", help="use only the files in -localdir"
    )
    p.add_argument(
        "-fmin",
        type=float,
        default=bp_params.BAND_HIGH[0],
        help="BP band, low corner (Hz)",
    )
    p.add_argument(
        "-fmax",
        type=float,
        default=bp_params.BAND_HIGH[1],
        help="BP band, high corner (Hz)",
    )
    p.add_argument("-samplerate", type=float, default=50.,
                   help="waveform sampling rate in Hz (default 50)")
    p.add_argument("-beamfraction", type=float, default=bp_params.BEAM_PERIOD_FRACTION,
                   help="stack sampling interval as a fraction of the shortest period in each array's band (default %(default)g)")
    p.add_argument("-delay", choices=("nearest", "interpolated"), default="nearest",
                   help="read the closest sample or interpolate between adjacent samples")
    p.add_argument("-gsn-polarity", choices=("allow","recorded"), default="allow",
                   help="Allow opposite first-P signs in the global array, or retain recorded signs")
    p.add_argument("-gsn-max-lag",type=float,help="Maximum first-pass GSN correlation shift in seconds")
    p.add_argument(
        "-nolf", action="store_true", help="skip the global low-frequency run"
    )
    p.add_argument(
        "-lfmin",
        type=float,
        default=bp_params.BAND_LOW[0],
        help="global run, low corner (Hz)",
    )
    p.add_argument(
        "-lfmax",
        type=float,
        default=bp_params.BAND_LOW[1],
        help="global run, high corner (Hz)",
    )
    p.add_argument(
        "-nroot",
        type=int, choices=(1, 2, 3),
        default=bp_params.NROOT,
        help="stacking root N for the data and array response (default %(default)s)",
    )
    p.add_argument(
        "-twin",
        type=float,
        default=None,
        help="beam power window (s); default 2.5 periods",
    )
    p.add_argument(
        "-tavg", type=float, default=None, help="frame averaging (s); 0 turns it off"
    )
    p.add_argument(
        "-tstart",
        type=float,
        default=None,
        help="BP start time (s after origin; default -30)",
    )
    p.add_argument(
        "-tend", type=float, default=None, help="BP end time (s after origin)"
    )
    p.add_argument(
        "-gridhw", type=float, default=None, help="grid half-width (deg of latitude)"
    )
    p.add_argument(
        "-gridstep", type=float, default=None, help="grid step (deg of latitude)"
    )
    p.add_argument(
        "-ttmodel",
        type=str,
        default=bp_params.TT_MODEL,
        help="TauP model for travel times",
    )
    p.add_argument(
        "-xcwin",
        type=float,
        default=None,
        help="length of the low-band alignment window (s)",
    )
    p.add_argument(
        "-firsthighpass",
        type=float,
        help="first-pass high-pass corner (Hz); 0.025 for the Kaikōura Antarctic test",
    )
    p.add_argument(
        "-firstfraction",
        type=float,
        help="require this fraction of peak signed low-frequency stack amplitude in the P window",
    )
    p.add_argument(
        "-xcmaxlag",
        type=float,
        default=None,
        help="largest alignment shift (s)",
    )
    p.add_argument(
        "-ccmin",
        type=float,
        default=None,
        help="correlation threshold (default 0.55; 0.45 global)",
    )
    p.add_argument(
        "-snrmin",
        type=float,
        default=bp_params.SNR_MIN,
        help="signal-to-noise threshold",
    )
    p.add_argument("-minspacing", "--station-spacing-km", dest="minspacing", type=float,
                   default=None, metavar="KM",
                   help=f"minimum retained station spacing in km (default {bp_params.MIN_STATION_SPACING_KM:g}); zero disables thinning")
    p.add_argument("-stack-distance", type=float, nargs=2, metavar=("MIN_DEG", "MAX_DEG"),
                   help="restrict imaging distances after estimating MCCC delays on the complete array")
    p.add_argument("-save-spacing-input", action="store_true",
                   help="save full filtered records for a spacing experiment with -minspacing 0")
    p.add_argument(
        "-norefine",
        action="store_true",
        help="skip the second (BP band) alignment pass",
    )
    p.add_argument(
        "-tri", type=float, default=None, help="ARF triangle base width (s); 0 = spike"
    )
    p.add_argument(
        "-normwin",
        type=float,
        default=None,
        help="end of the trace normalization window (s after P). Default: chosen for each "
        "array from a stack of its aligned P waves",
    )
    p.add_argument(
        "-ncpu",
        type=int,
        default=None,
        help="total CPU budget across arrays and grid calculations (default 1)",
    )
    p.add_argument(
        "-outdir",
        type=str,
        default=os.path.join(HERE, "..", "results", "backprojection"),
        help="results directory",
    )
    p.add_argument(
        "-cachedir",
        type=str,
        default=os.path.join(HERE, "..", "data", "backprojection"),
        help="data cache directory",
    )
    p.add_argument("-align-only", action="store_true", help="Write the selected stations and P corrections for MUSIC or a matched comparison, then finish")
    p.add_argument("-noanim", action="store_true", help="skip the animation")
    imaging_options.add_options(p, "bp")
    return p.parse_args()


def lookup_magnitude(ev,cache):
    """
    Largest magnitude in the USGS ComCat catalog within 60 s and 100 km of
    the given hypocenter.  Returns (magnitude, text describing the source),
    or (None, reason) if the lookup fails.
    """
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    try:
        payload = cache.fetch(
            url,
            params=dict(
                format="text",
                starttime=str(ev["time"] - 60),
                endtime=str(ev["time"] + 60),
                latitude=ev["lat"],
                longitude=ev["lon"],
                maxradiuskm=100,
                orderby="magnitude",
                limit=1,
            ),
            kind="event",
        )
        lines = payload.decode().strip().splitlines()
        cells = lines[-1].split("|")
        return float(cells[10]), "USGS ComCat %s %s" % (cells[0], cells[9])
    except Exception as err:
        return None, "ComCat lookup failed (earthquake.usgs.gov): %s" % str(err).split(
            "\n"
        )[0]


def dir_size_mb(path):
    """Total size of all files under path, in MB."""
    total = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total / 1.0e6


def prepare_array(job):
    """Read, align and select one array. Return station data for beamforming and plots.

    Independent arrays can prepare their seismograms in separate processes.
    No grid-by-time fields cross that process boundary.
    """
    bp_params.SAMPLE_RATE = job["par"].get("sample_rate", 25.0)
    t_begin = time.time()
    name = job["name"]
    ev = job["ev"]
    par = job["par"]
    sta_all = job["sta"]
    idx = job["idx"]
    fmin, fmax = job["fmin"], job["fmax"]
    is_global = job["kind"] == "global"
    dt_beam = par.get("dt_beam_global", par["dt_beam"]) if is_global else par["dt_beam"]
    # The mixed Antarctic/South American Kaikōura paths need a longer
    # period first pass. Keep this reference-specific setting explicit.
    antarctic = (
        str(ev["time"]).startswith("2016-11-13T11:02")
        and not is_global
        and np.count_nonzero(sta_all["lat"][idx] < -60) >= 3
    )
    lower = par.get("first_highpass") or (0.025 if antarctic else 0.05)
    fraction = par.get("first_fraction")
    reviewed = par.get("array_alignment", {}).get(name, {})
    if fraction is None and "first_fraction" in reviewed:
        fraction = reviewed["first_fraction"]
    if fraction is None and antarctic:
        fraction = 0.25
    lag = par.get("first_lag_override") or (7.5 if antarctic else par["xc_maxlag"])
    if is_global:
        lag = par.get("gsn_max_lag") or 5.0
    allow_flip = is_global and par.get("gsn_polarity","allow")=="allow"
    if not 0.018 <= lower < 0.25:
        raise ValueError(
            "The first-pass high-pass corner must be between 0.018 and 0.25 Hz"
        )
    timing = {}
    res = {
        "name": name,
        "kind": job["kind"],
        "overlaps": job.get("overlaps", False),
        "az_center": job["az_center"],
        "fmin": fmin,
        "fmax": fmax,
        "dt_beam": dt_beam,
        "nroot": par["nroot"],
        "dropped": False,
        "n_assigned": len(idx),
        "min_sep": job["min_sep"],
    }

    # ------------------------------------------------------------------
    # Step 6. Pre-processing: gaps, response, the common time sampling, bands, SNR.
    # ------------------------------------------------------------------
    t1 = time.time()
    # The response code inside ObsPy (the C library evalresp) prints many
    # harmless lines such as "WARNING: FIR normalized" straight to the
    # terminal.  While pre-processing runs, the error output of this
    # process is sent to a log file so that the terminal stays readable.
    log = open(os.path.join(job["out_dir"], "preprocess_%s.log" % name), "w")
    sys.stderr.flush()
    saved_stderr = os.dup(2)
    os.dup2(log.fileno(), 2)
    try:
        tr_lo, tr_bp, tr_bb, t0, dt, keep, reason, snr, n_no_response = (
            bp_data.preprocess(
                sta_all,
                idx,
                ev,
                job["cache_dir"],
                par["t_end"],
                fmin,
                fmax,
                par["snrmin"],
                first_band=(lower, 0.25),
            )
        )
    finally:
        sys.stderr.flush()
        os.dup2(saved_stderr, 2)
        os.close(saved_stderr)
        log.close()
    timing["preprocess"] = time.time() - t1
    sta = bp_data.subset(sta_all, idx)  # station table of this array only
    n_sta = len(idx)
    sta["snr"] = snr
    res["n_after_preprocess"] = int(keep.sum())

    # ------------------------------------------------------------------
    # Step 7. Alignment by cross-correlation (bp_align.py).
    # ------------------------------------------------------------------
    t1 = time.time()
    apar = {
        "xc_win_lo": par["xc_win_lo"],
        "xc_win_hi": par["xc_win_hi"],
        "xc_maxlag": par["xc_maxlag"],
        "ccmin": par["ccmin_global"] if is_global else par["ccmin"],
        "fmin": fmin,
        "fmax": fmax,
    }
    apar["xc_maxlag"] = lag
    core = None
    if not is_global:
        # Evenly spread stations decide what the P wave looks like. Every station is
        # then compared with their stack, so no dense network dominates the choice.
        core, res["core_km"] = bp_align.core_stations(sta["lat"], sta["lon"], snr, keep, par["core_km"])
        res["n_core"] = int(core.sum())
        apar["core_cc"] = par["core_cc"]
        ali = bp_align.align_to_core(tr_lo, tr_bp, t0, dt, keep, apar, core, refine=not par["norefine"])
        first_window_end = apar["xc_win_lo"] - bp_align.WIN_LEAD_LO
    elif fraction is None:
        ali = bp_align.align_array(
            tr_lo,
            tr_bp,
            t0,
            dt,
            keep,
            apar,
            allow_flip=allow_flip,
            refine=not par["norefine"],
        )
        first_window_end = apar["xc_win_lo"] - bp_align.WIN_LEAD_LO
    else:
        ali, window = bp_align.coarse_alignment(
            tr_lo,
            tr_bp,
            t0,
            dt,
            keep,
            apar,
            allow_flip,
            not par["norefine"],
            fraction,
            par["t_end"],
        )
        first_window_end = window["end_s"]
        res["first_fraction_target"], res["first_fraction_achieved"] = (
            fraction,
            window["fraction_achieved"],
        )
        if not window["passed"]:
            ali["reason"][ali["keep"]] = (
                "first P window below requested stack amplitude"
            )
            ali["keep"][:] = False
    res["first_highpass_Hz"], res["first_max_lag_s"], res["first_window_end_s"] = (
        lower,
        lag,
        first_window_end,
    )
    timing["align"] = time.time() - t1
    for k in range(n_sta):
        if reason[k] == "" and ali["reason"][k] != "":
            reason[k] = ali["reason"][k]
    late_vote = None if core is None else np.where(core, 1.0, 1e-9)
    # Check the initial P motion independently in two broadband windows.
    initial = ali["keep"].copy()
    ali["shift"], keep, checks, onset = bp_align.check_first_arrivals(
        tr_bb, t0, dt, ali["shift"], ali["pol"], initial, is_global, late_vote
    )
    reason[initial & ~keep] = "ambiguous first P arrival"
    sta["onset_cc"] = checks[:, 2]
    # Correlate the corrected first P with the other stations before testing
    # interstation spacing. An incoherent close neighbor cannot remove a good record.
    stack_cc = bp_align.correlation_with_p_stack(
        tr_bp, t0, dt, ali["shift"], ali["pol"], keep, onset, is_global, late_vote
    )
    coherent = np.isfinite(stack_cc) & (stack_cc >= apar["ccmin"])
    reason[keep & ~coherent] = "low correlation with aligned P stack"
    keep &= coherent
    if "broad_cc_min" in reviewed and keep.any():
        # Some verticals agree at 0.25–1 Hz but have opposite or poorly timed
        # early P motion at longer periods. Test the first P before thinning.
        from scipy import signal

        sos = signal.butter(4, 1.0, btype="lowpass", fs=1/dt, output="sos")
        ids = np.flatnonzero(keep)
        first_p = signal.sosfiltfilt(sos, tr_bb[ids], axis=-1)
        cc_broad = bp_align.correlation_with_p_stack(
            first_p, t0, dt, ali["shift"][ids], ali["pol"][ids],
            np.ones(len(ids), bool), onset, is_global,
        )
        threshold = reviewed["broad_cc_min"]
        reject = ids[~np.isfinite(cc_broad) | (cc_broad < threshold)]
        reason[reject] = f"0.02–1 Hz first-P stack CCC below {threshold:.2f}"
        keep[reject] = False
        res["first_P_broad_cc_min"] = threshold
    if par.get("stack_distance") is not None:
        lo, hi = par["stack_distance"]
        inside = (sta["dist"] >= lo) & (sta["dist"] <= hi)
        reason[keep & ~inside] = "outside requested post-alignment distance interval"
        keep &= inside
    station_ids = np.array([bp_data.station_id(sta, i) for i in range(n_sta)])
    res["n_after_stack_cc"] = int(keep.sum())
    radius = par["station_min_spacing_km"]
    retained = bp_data.spaced_stations(sta["lat"], sta["lon"], station_ids, keep,
                                       stack_cc, snr, radius)
    reason[keep & ~retained] = "within %.4g km of a better-ranked station" % radius
    keep = retained
    res["station_min_spacing_km"] = res["density_radius_km"] = radius
    res["first_P_s"] = float(onset)
    with open(os.path.join(job["out_dir"], "onsets_" + name + ".tsv"), "w") as log:
        print(
            "station\tearly_lag_s\textended_lag_s\tearly_cc\textended_cc\tcc_margin\taccepted\tstack_cc\tsnr",
            file=log,
        )
        for i in np.flatnonzero(initial):
            print(
                bp_data.station_id(sta, i),
                *["%.4f" % v for v in checks[i]],
                int(keep[i]),
                "%.5f" % stack_cc[i],
                "%.3f" % snr[i],
                sep="\t",
                file=log,
            )
    sta["shift"], sta["pol"] = ali["shift"], ali["pol"]
    sta["cc_lo"], sta["cc_hi"] = ali["cc_lo"], ali["cc_hi"]
    sta["keep"], sta["reason"] = keep, reason
    used = np.where(keep)[0]
    n_used = len(used)
    res["n_used"] = n_used
    # The station roster for this historical Tohoku identifier has been
    # checked individually. Preserve the identifier used by its peak files.
    if name == "AK_az000" and str(ev["time"]).startswith("2011-03-11T05:46") and n_used and np.all(
        (sta["lat"][used] > 58) & (sta["lon"][used] > -105) & (sta["lon"][used] < -10)
    ):
        res["region"] = "Greenland and Arctic Canada"
    if (
        not is_global
        and n_used
        and (sta["lat"][used] < -60).sum() >= 3
        and (
            (sta["lat"][used] > -60)
            & (sta["lat"][used] < -25)
            & (sta["lon"][used] < -40)
            & (sta["lon"][used] > -85)
        ).sum()
        >= 3
    ):
        res["region"] = "Antarctica and southern South America"
    # How many stations were lost for each reason.
    res["culls"] = {}
    for k in range(n_sta):
        if reason[k] != "":
            res["culls"][reason[k]] = res["culls"].get(reason[k], 0) + 1
    res["pass2"] = ali["pass2"]
    res["n_pass2_ok"] = ali["n_pass2_ok"]
    res["n_flipped"] = ali["n_flipped"]

    # ------------------------------------------------------------------
    # Step 8. Normalize the traces and weight the stations.
    # ------------------------------------------------------------------
    sta["weight"] = np.zeros(n_sta)
    station_file = os.path.join(job["out_dir"], "stations_%s.txt" % name)
    if n_used < bp_params.MIN_ARRAY_STA_AFTER_CULL:
        bp_metrics.write_stations(station_file, sta)
        res["dropped"] = True
        res["message"] = "only %d usable stations (fewer than %d): array dropped" % (
            n_used,
            bp_params.MIN_ARRAY_STA_AFTER_CULL,
        )
        return res, None, None
    shift = sta["shift"][used]
    tr_use = (
        tr_bp[used] * sta["pol"][used][:, None]
    )  # polarity flips (global array only)
    if par["save_spacing_input"]:
        np.savez(os.path.join(job["out_dir"], f"spacing_input_{name}.npz"),
                 traces=tr_use.astype(np.float32), t0=t0, dt=dt, shifts=shift,
                 lat=sta["lat"][used], lon=sta["lon"][used], station=station_ids[used],
                 stack_cc=stack_cc[used], snr=snr[used],
                 distance=sta["dist"][used], azimuth=sta["az"][used])
    # Normalization window: from 5 s before P to an end chosen from a stack
    # of the aligned P waves, just after the first large arrival and at a
    # place where the scale factors do not depend on the exact end.
    t_win = (
        par["twin"] if par["twin"] is not None else bp_params.power_window(fmin, fmax)
    )
    method = par.get("normalization", "peak")
    if method == "peak" and par["normwin"] is None:
        norm_end, ninfo = bp_stack.normalization_window(
            tr_use, t0, dt, shift, -5.0, par["norm_win_end"], t_win
        )
        res["norm_win_auto"] = True
        res["norm_t_peak"], res["norm_frac_unstable"] = (
            ninfo["t_peak"],
            ninfo["frac_unstable"],
        )
        norm_t, norm_stack = ninfo["t"], ninfo["stack"]
    else:
        norm_end = par["normwin"] if par["normwin"] is not None else 30.0
        res["norm_win_auto"] = False
        res["norm_t_peak"], res["norm_frac_unstable"] = float("nan"), float("nan")
        norm_t, norm_stack = np.zeros(0), np.zeros(0)
    res["norm_win_end"] = norm_end
    start = -5.0 if method == "peak" else 0.0
    if method == "peak":
        tr_norm, divisors = bp_stack.normalize_traces(
            tr_use, t0, dt, shift, start, norm_end, return_divisors=True
        )
    else:
        divisors = imaging_options.scales(tr_use, t0, dt, shift, start, norm_end, method)
        tr_norm = np.asarray(tr_use / divisors[:, None], dtype=np.float32)
    scheme = par.get("station_weights", "density")
    weight = imaging_options.weights_for(
        station_ids[used],
        sta["lat"][used],
        sta["lon"][used],
        scheme,
        par.get("weight_radius_km", bp_params.WEIGHT_DIST_KM),
        par.get("weight_file"),
    )
    res.update(normalization=method, norm_win_start=start, station_weights=scheme)
    with open(os.path.join(job["out_dir"], f"trace_weights_{name}.tsv"), "w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "station",
                "normalization",
                "start_s",
                "end_s",
                "amplitude_divisor",
                "weighting",
                "weight",
                "fraction_of_array_weight",
            )
        )
        fractions = bp_stack.weight_fractions(weight)
        for sid, scale, w, p in zip(station_ids[used], divisors, weight, fractions, strict=True):
            writer.writerow((sid, method, start, norm_end, scale, scheme, w, p))
    sta["weight"][used] = weight
    bp_metrics.write_stations(station_file, sta)

    res["phase_delay"], res["frac_contaminated"] = {}, {}

    # Array geometry for the quality grade.
    rel_az = (sta["az"][used] - job["az_center"] + 180.0) % 360.0 - 180.0
    if is_global:
        az_sorted = np.sort(sta["az"][used])
        gaps = np.diff(np.concatenate([az_sorted, [az_sorted[0] + 360.0]]))
        az_spread = 360.0 - gaps.max()
    else:
        az_spread = rel_az.max() - rel_az.min()
    if is_global:
        res["az_range"] = [0.0, 360.0]
    else:
        # from the most counterclockwise to the most clockwise station
        res["az_range"] = [
            float((job["az_center"] + rel_az.min()) % 360.0),
            float((job["az_center"] + rel_az.max()) % 360.0),
        ]
    res["az_spread"] = float(az_spread)
    res["dist_range"] = [float(sta["dist"][used].min()), float(sta["dist"][used].max())]
    res["mean_cc_lo"] = float(np.mean(sta["cc_lo"][used]))
    res["mean_cc_hi"] = (
        float(np.nanmean(sta["cc_hi"][used]))
        if np.any(np.isfinite(sta["cc_hi"][used]))
        else float("nan")
    )
    res["rms_shift"] = float(np.sqrt(np.mean(shift**2)))
    res["n_no_response"] = n_no_response
    sta_info = {
        "n_used": n_used,
        "mean_cc_lo": res["mean_cc_lo"],
        "az_spread": res["az_spread"],
        "dist_spread": res["dist_range"][1] - res["dist_range"][0],
        "pass2": res["pass2"],
        "frac_contaminated": res["frac_contaminated"],
        "n_no_response": n_no_response,
    }
    res["t_win"] = t_win
    j1 = int(round((-30.0 - t0) / dt))
    j2 = int(round((min(par["t_end"], 200.0) + 20.0 - t0) / dt))
    wave = dict(
        tr_t0=t0 + j1 * dt,
        tr_dt=dt,
        tr_bp=tr_use[:, j1:j2],
        tr_bb=tr_bb[used][:, j1:j2] * sta["pol"][used][:, None],
        used_shift=shift,
        used_dist=sta["dist"][used],
        used_az=sta["az"][used],
        used_cc=sta["cc_lo"][used],
        used_stack_cc=stack_cc[used],
        used_snr=snr[used],
        used_id=station_ids[used],
        used_lat=sta["lat"][used],
        used_lon=sta["lon"][used],
        norm_t=norm_t,
        norm_stack=norm_stack,
        all_lat=sta["lat"],
        all_lon=sta["lon"],
        all_dist=sta["dist"],
        all_az=sta["az"],
        all_keep=keep,
        beam_t0=t0,
        beam_traces=tr_norm,
        beam_weight=weight,
        tt_dist=job["tab_dist"],
        tt_seconds=job["tab_time"],
    )
    timing["prepare"] = time.time() - t_begin
    res["timing"] = timing
    return res, wave, sta_info


def image_array(job, res, wave, sta_info):
    """Form both observed beams and point-source responses on the same grid.

    Save the text results, selected snapshot maps and aligned station data.
    Return the time-dependent fields for the movie and regional sum; the
    caller releases them before imaging the next array.
    """
    t_begin = time.time()
    ev, par, name = job["ev"], job["par"], res["name"]
    shift, weight = wave["used_shift"], wave["beam_weight"]
    tr_norm, t0, dt = wave["beam_traces"], wave["beam_t0"], wave["tr_dt"]
    fmin, fmax, t_win, dt_beam = res["fmin"], res["fmax"], res["t_win"], res["dt_beam"]
    timing = res["timing"]
    t1 = time.time()
    glat, glon, lat_vec, lon_vec = bp_stack.make_grid(
        ev["lat"],
        ev["lon"],
        par["grid_hw"],
        par["grid_step"],
        par.get("grid_bounds_km"),
    )
    dT, d_near, d_far = bp_stack.time_shifts(
        glat,
        glon,
        wave["used_lat"],
        wave["used_lon"],
        ev["lat"],
        ev["lon"],
        job["tab_dist"],
        job["tab_time"],
    )
    hypocenter_delays = np.zeros(len(shift))
    table = par.get("sebp_table")
    assessment = "Explicit station calibration" if table else "Ordinary 1-D P times"
    if par.get("auto_sebp_dir"):
        table, assessment = sebp.tested_table(ev["id"], name, wave["used_id"], (fmin, fmax),
                                              par["auto_sebp_dir"], par["ttmodel"],
                                              allow_transfer=not par.get("measured_calibration_only",False))
    if table:
        # Store the small station table with the plotting inputs so another
        # workstation can rebuild the corrected travel times and point source.
        center, coeff = sebp.coefficients(table, ev["id"], name, wave["used_id"])
        wave.update(calibration_center=center, calibration_coefficients=coeff)
        hypocenter_delays = sebp.apply_coefficients(dT, glat, glon, ev, center, coeff)
    res["travel_times"] = "SEBP" if table else "1-D"
    res["calibration_assessment"] = assessment
    res["calibration_file"] = os.path.basename(table) if table else "none"
    res["grid_sta_dist"] = [float(d_near), float(d_far)]
    observed_start = time.time()
    timing["grid_delays"] = observed_start - t1

    # ------------------------------------------------------------------
    # Step 10. Stack: linear and Nth-root beams, beam power, frame averaging.
    # ------------------------------------------------------------------
    res["t_win"] = t_win
    cube = bp_stack.stack(
        tr_norm,
        t0,
        dt,
        dT,
        shift,
        weight,
        par["t_start"],
        par["t_end"],
        dt_beam,
        bp_params.DT_OUT,
        par["nroot"],
        t_win,
        par["t_avg"],
        sampling=par["sampling"], root_only=True,
    )
    tau = cube["tau"]
    res["grid_without_direct_p"] = int((~cube["direct_p"]).sum())

    # ------------------------------------------------------------------
    # Step 11. Array response: the same stack with a synthetic pulse on
    #          every station (no alignment shifts).
    # ------------------------------------------------------------------
    response_start = time.time()
    timing["observed_beams"] = response_start - observed_start
    shared_pulse = par["sampling"] == "nearest"
    arf_tr = bp_stack.arf_traces(
        1 if shared_pulse else len(shift), tr_norm.shape[1], t0, dt, par["tri_width"], fmin, fmax
    )
    arf = bp_stack.stack(
        arf_tr,
        t0,
        dt,
        dT,
        -hypocenter_delays,
        weight,
        par["t_start"],
        par["t_end"],
        dt_beam,
        bp_params.DT_OUT,
        par["nroot"],
        t_win,
        par["t_avg"],
        sampling=par["sampling"],
        point_source=shared_pulse, root_only=True,
    )
    timing["point_source_beams"] = time.time() - response_start
    timing["stack"] = time.time() - t1

    # ------------------------------------------------------------------
    # Step 12. Peaks, rupture metrics, quality grade.
    # ------------------------------------------------------------------
    n_lat, n_lon = len(lat_vec), len(lon_vec)
    observed_peak = bp_metrics.peaks(cube["root"], tau, glat, glon, cube["direct_p"])
    clean, shape = bp_metrics.isolated_power_peaks(
        cube["root"], arf["root"], (n_lat, n_lon), par["peak_fraction"], cube["direct_p"]
    )
    observed_peak["clean"], observed_peak["threshold"] = clean, par["peak_fraction"]
    with open(
        os.path.join(job["out_dir"], "peak-shape_" + name + "_root.tsv"), "w"
    ) as log:
        print(
            "time_s\tn_half_power_lobes\tmain_lobe_cells\tfraction_inside_array_response\tassessment",
            file=log,
        )
        for t, vals in zip(tau, shape):
            print(
                "%g" % t,
                vals[0],
                vals[1],
                "%.4f" % vals[2],
                vals[3],
                sep="\t",
                file=log,
            )
    point_peak = bp_metrics.peaks(arf["root"], tau, glat, glon, cube["direct_p"])
    bp_metrics.write_peak_history(job["out_dir"], ev, name, "root", observed_peak, point_peak)
    res["arf_root"] = bp_metrics.arf_metrics(
        arf["root"], tau, glat, glon, lat_vec, lon_vec, ev["lat"], ev["lon"]
    )
    res["m_root"] = bp_metrics.rupture_metrics(
        observed_peak, ev["lat"], ev["lon"], n_lat, n_lon, res["arf_root"]
    )
    bp_metrics.write_peaks(
        os.path.join(job["out_dir"], "peaks_%s.txt" % name),
        tau,
        None,
        observed_peak,
        None,
        point_peak,
        par["nroot"],
    )

    m = res["m_root"]
    m["clutter"] = bp_metrics.map_clutter(cube["root"], cube["direct_p"])

    res["grade"], res["reasons"], res["warnings"] = bp_metrics.quality(m, sta_info, par)

    # Only the selected static maps and the station data needed to rebuild
    # a movie go to disk. Observed and point-source power fields stay in RAM.
    import bp_plots

    fields = dict(
        tau=tau,
        glat=glat,
        glon=glon,
        lat_vec=lat_vec,
        lon_vec=lon_vec,
        direct_p=cube["direct_p"],
        root=cube["root"],
        arf_root=arf["root"],
    )
    histories = {"root": observed_peak, "arf_root": point_peak}
    res["npz"] = os.path.join(job["out_dir"], "plot_" + name + ".npz")
    compact_start = time.time()
    np.savez(
        res["npz"],
        **wave,
        tau=tau,
        lat_vec=lat_vec,
        lon_vec=lon_vec,
        direct_p=cube["direct_p"],
        **bp_plots.static_maps(fields, par, histories),
    )
    timing["plot_data"] = time.time() - compact_start
    timing["total"] = timing["prepare"] + time.time() - t_begin
    return fields


def prepared_arrays(jobs, n_cpu):
    """Prepare at most one batch of station arrays in advance of the grid calculation."""
    if n_cpu == 1:
        for job in jobs:
            yield job, prepare_array(job)
    else:
        with multiprocessing.get_context("spawn").Pool(n_cpu) as pool:
            for i in range(0, len(jobs), n_cpu):
                batch = jobs[i : i + n_cpu]
                yield from zip(batch, pool.map(prepare_array, batch))


def main():
    t_wall = time.time()
    stage_time = {}
    args = read_command_line()
    # Print every line at once, also when the output goes to a file or a pipe.
    sys.stdout.reconfigure(line_buffering=True)

    # ==================================================================
    # Step 1. Event and magnitude.
    # ==================================================================
    ev = {
        "lat": args.lat,
        "lon": args.lon,
        "depth": args.depth,
        "time": UTCDateTime(args.time),
    }
    download_cache = bp_data.archive_cache(args.id or str(ev["time"]))
    if args.mag is not None:
        mag, mag_source = args.mag, "given"
    else:
        mag, mag_source = lookup_magnitude(ev, download_cache)
        if mag is None:
            print("WARNING: %s" % mag_source)
            mag, mag_source = 7.5, "not known; M 7.5 assumed for scaling"
    ev["mag"] = mag
    ev_id = (
        args.id if args.id else "%s_M%.1f" % (ev["time"].strftime("%Y%m%dT%H%M%S"), mag)
    )
    ev["id"] = ev_id
    from pathlib import Path

    with bp_params.catalog_file("events.csv").open() as cat:
        row = next((r for r in csv.DictReader(cat) if r["event_name"] == ev_id), None)
    ev["place"] = ev_id.replace("_", " ")
    # An earthquake outside the catalog, named like 2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5
    parts = ev_id.split("_")
    if not row and len(parts) > 5 and parts[0].isdigit() and parts[3].startswith("M"):
        ev["place"] = " ".join(parts[4:-1])
    if row:
        ev["place"] = " ".join(ev_id.removesuffix("_" + row["id"]).split("_")[4:])
    # Familiar earthquake names can differ from the closest town in ComCat.
    ev["place"] = bp_params.event_place(ev["time"], ev["place"])
    out_dir = os.path.join(args.outdir, ev_id)
    cache_dir = os.path.join(args.cachedir, ev_id)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(cache_dir, exist_ok=True)
    # matplotlib keeps a font cache; keep it inside the project too.
    os.environ.setdefault("MPLCONFIGDIR", os.path.join(args.cachedir, "mpl"))
    os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)
    import bp_plots  # imported here, after MPLCONFIGDIR is set

    print("Backprojection of event %s" % ev_id)
    print(
        "  hypocenter %.4f %.4f, depth %.1f km, origin %s, M %.1f (%s)"
        % (ev["lat"], ev["lon"], ev["depth"], ev["time"], mag, mag_source)
    )

    # ==================================================================
    # Step 2. Processing values from magnitude and depth; command-line
    #         values replace the defaults.
    # ==================================================================
    par = bp_params.event_parameters(ev, args.fast)
    # Only event/array pairs with a published station-selection comparison
    # have additional settings. Other arrays use the magnitude-scaled windows.
    par.update(imaging_options.settings(args))
    par["array_alignment"] = bp_params.array_alignment_settings(ev_id)
    par["mag"], par["mag_source"], par["fast"] = mag, mag_source, args.fast
    for key, value in [
        ("grid_hw", args.gridhw),
        ("grid_step", args.gridstep),
        ("t_start", args.tstart),
        ("t_end", args.tend),
        ("t_avg", args.tavg),
        ("dmin", args.dmin),
        ("dmax", args.dmax),
        ("xc_win_lo", args.xcwin),
        ("tri_width", args.tri),
    ]:
        if value is not None:
            par[key] = value
    if not 30 <= par["dmin"] <= par["dmax"] <= 90:
        raise ValueError(
            "Station distances are restricted to the 30–90 degree direct-P aperture"
        )
    if not 0 < args.peakfraction <= 1:
        raise ValueError("Peak fraction must lie in (0,1]")
    if args.fmax > 1 and (args.fmax > 2 or (args.arrays != "Alaska" and args.azwidth > 15)):
        raise ValueError(
            "Passbands above 1 Hz require a narrow array (half-width ≤15 degrees, high corner ≤2 Hz)"
        )
    high_corner = args.fmax if args.nolf or args.fast else max(args.fmax, args.lfmax)
    if not np.isfinite(args.samplerate) or args.samplerate < 25 * max(1., high_corner):
        raise ValueError("Use at least 25 waveform samples per shortest period")
    par["beam_period_fraction"] = args.beamfraction
    par["dt_beam"] = bp_params.beam_interval(args.fmax, args.samplerate, args.beamfraction)
    if not (args.nolf or args.fast):
        par["dt_beam_global"] = bp_params.beam_interval(args.lfmax, args.samplerate, args.beamfraction)
    bp_params.SAMPLE_RATE = par["sample_rate"] = args.samplerate
    par["sampling"] = args.delay
    par["peak_fraction"] = args.peakfraction
    if args.gridhw is not None:
        par["grid_bounds_km"] = None
    par["twin"] = args.twin
    par["nroot"] = args.nroot
    par["fmin"], par["fmax"] = args.fmin, args.fmax
    par["lfmin"], par["lfmax"] = args.lfmin, args.lfmax
    par["xc_maxlag"] = (
        args.xcmaxlag if args.xcmaxlag is not None else bp_params.XC_MAX_LAG
    )
    par["first_lag_override"] = args.xcmaxlag
    if args.gsn_max_lag is not None and not 0<args.gsn_max_lag<=20:
        raise SystemExit("GSN maximum lag must be positive and no larger than 20 s")
    par["gsn_max_lag"] = args.gsn_max_lag
    par["gsn_polarity"] = args.gsn_polarity
    par["first_highpass"], par["first_fraction"] = (
        args.firsthighpass,
        args.firstfraction,
    )
    par["ccmin"] = args.ccmin if args.ccmin is not None else bp_params.CC_MIN_REGIONAL
    par["core_km"] = bp_params.CORE_SPACING_KM
    par["core_cc"] = args.ccmin if args.ccmin is not None else bp_params.CC_MIN_CORE
    par["ccmin_global"] = (
        args.ccmin if args.ccmin is not None else bp_params.CC_MIN_GLOBAL
    )
    if args.minspacing is None:
        args.minspacing = bp_params.MIN_STATION_SPACING_KM
    if not np.isfinite(args.minspacing) or not 0 <= args.minspacing <= np.pi * 6371.:
        raise ValueError("Station spacing must be a finite great-circle distance in km")
    if args.save_spacing_input and args.minspacing != 0.:
        raise ValueError("Use -minspacing 0 to save the unthinned spacing control")
    par["station_min_spacing_km"] = args.minspacing
    par["save_spacing_input"] = args.save_spacing_input
    if args.stack_distance and not par["dmin"] <= args.stack_distance[0] <= args.stack_distance[1] <= par["dmax"]:
        raise ValueError("Post-alignment distances must lie within the station search interval")
    par["stack_distance"] = args.stack_distance
    par["snrmin"] = args.snrmin
    par["norefine"] = args.norefine
    par["normwin"] = args.normwin
    par["root_only"] = True
    par["ttmodel"] = args.ttmodel
    par["azwidth"] = args.azwidth
    par["narrays"] = (
        args.narrays
        if args.narrays is not None
        else (1 if args.fast else bp_params.N_ARRAYS)
    )
    chans = ("HHZ", "BHZ")
    clients = [] if args.nofdsn else ["EarthScope federation and EIDA routing"]
    do_global = not (args.nolf or args.fast)
    make_pdf = not args.fast
    print(
        "  rough rupture duration %.0f s; trial-source interval %.2f km; latitude half-width %.1f deg; BP time %.0f to %.0f s; "
        "frame averaging %.0f s; stations %.0f-%.0f deg"
        % (
            par["t_rup"],
            par["grid_step"] * bp_stack.KM_PER_DEG,
            par["grid_hw"],
            par["t_start"],
            par["t_end"],
            par["t_avg"],
            par["dmin"],
            par["dmax"],
        )
    )
    if mag < bp_params.MAG_DESIGN_MIN:
        print(
            "  NOTE: M %.1f is below the M %.1f design range; expect an unresolved source."
            % (mag, bp_params.MAG_DESIGN_MIN)
        )

    # ==================================================================
    # Step 3. Station search.
    # ==================================================================
    t1 = time.time()
    if (
        args.prepared
        and clients
        and not (Path(cache_dir) / "federated_channels.tsv").is_file()
    ):
        raise FileNotFoundError(
            "Prepared event is missing its federated channel inventory"
        )
    # Finish local TauP work before using the network stall allowance for routing.
    travel_start = time.monotonic()
    tab_dist, tab_time = bp_stack.tt_table(ev["depth"], par["ttmodel"], cache_dir)
    stage_time["travel-time tables"] = time.monotonic() - travel_start
    t1 = time.time()
    sta, messages = bp_data.find_stations(
        ev, par["dmin"], par["dmax"], clients, chans, cache_dir, cache=download_cache
    )
    for text in messages:
        print("  WARNING: %s" % text)
    n_found_fdsn = len(sta["net"])
    sta_local = None
    if args.localdir:
        sta_local = bp_data.read_local(args.localdir, cache_dir)
        if sta_local is not None:
            sta_local = bp_data.add_dist_az(sta_local, ev)
            # Local stations must also lie in the distance range for direct P.
            inside = (sta_local["dist"] >= par["dmin"]) & (
                sta_local["dist"] <= par["dmax"]
            )
            sta_local = bp_data.subset(sta_local, np.where(inside)[0])
            sta = bp_data.merge_tables(sta_local, sta)
            print(
                "  %d stations from local directory %s (%d outside %.0f-%.0f deg dropped)"
                % (
                    len(sta_local["net"]),
                    args.localdir,
                    int((~inside).sum()),
                    par["dmin"],
                    par["dmax"],
                )
            )
    n_found = len(sta["net"])
    stage_time["station search"] = time.time() - t1
    print("  stations found: %d (%.0f s)" % (n_found, stage_time["station search"]))
    if n_found < bp_params.MIN_ARRAY_STA_AFTER_CULL:
        raise SystemExit("STOP: too few stations found.")

    # Predicted P travel time to every station (also used for the download windows).
    sta["tt_p"] = np.interp(sta["dist"], tab_dist, tab_time)
    phase_dist = np.arange(par["dmin"], par["dmax"] + 2.5, 2.5)
    phase_delay = {}

    # ==================================================================
    # All routed channels are considered before waveform quality checks.
    # An unavailable HHZ channel permits a second request for BHZ.
    t1 = time.time()
    counts = dict(wanted=0, in_cache=0, requested=0, received=0, no_data=0, provider_error=0,
                  not_requested_time_budget=0)
    n_rounds = 0
    if not args.prepared and clients:
        # Download in passes: each pass has its own network time and a host-wide
        # download turn. Receipts from every pass are written to cache_dir.
        counts, passes = bp_data.acquire_in_passes(
            ev,
            par["dmin"],
            par["dmax"],
            chans,
            cache_dir,
            (tab_dist, tab_time),
            par["t_end"],
            lambda: bp_data.archive_cache(args.id or str(ev["time"])),
        )
        n_rounds = counts["rounds"]
    if clients:
        sta, _ = bp_data.find_stations(
            ev, par["dmin"], par["dmax"], clients, chans, cache_dir, available_only=True
        )
        if sta_local is not None:
            sta = bp_data.merge_tables(sta_local, sta)
        sta["tt_p"] = np.interp(sta["dist"], tab_dist, tab_time)
    has_data = np.array(
        [
            os.path.isfile(
                os.path.join(
                    cache_dir,
                    "local" if provider == "LOCAL" else "waveforms",
                    bp_data.station_id(sta, i) + ".mseed",
                )
            )
            for i, provider in enumerate(sta["client"])
        ],
        dtype=bool,
    )
    if args.station_list:
        with Path(args.station_list).open() as f:
            allowed = {row["station"] for row in csv.DictReader(f, delimiter="\t")}
        has_data &= np.array([bp_data.station_id(sta, i) in allowed for i in range(len(has_data))])
    n_thinned = int(has_data.sum())
    if args.azimuth is not None:
        if not 0 <= args.azimuth <= 360 or not 0 < par["azwidth"] <= 180:
            raise SystemExit("Choose an azimuth in 0–360° and a half-width in (0, 180]°.")
        arrays = bp_data.azimuth_array(sta, has_data, args.azimuth % 360, par["azwidth"], args.minarr)
    elif args.arrays == "Alaska":
        arrays = bp_data.alaska_array(sta, has_data, args.minarr, args.fmax)
    elif args.arrays == "auto":
        arrays = bp_data.choose_arrays(
            sta, has_data, par["azwidth"], par["narrays"], args.minarr
        )
        covered = {tuple(group["idx"]) for group in arrays}
        occupied = set().union(*(set(group["idx"]) for group in arrays))
        regional = bp_data.geographic_arrays(sta, has_data, bp_data.REGIONAL_FOOTPRINTS,
                                             par["azwidth"], args.minarr)
        # At Tohoku the continental US and Alaska lie along nearly the same
        # great-circle bearing. Examine Alaska's shorter, coherent aperture separately.
        if str(ev["time"]).startswith("2011-03-11T05:46"):
            regional.extend(bp_data.alaska_array(sta, has_data, args.minarr, args.fmax))
        for group in regional:
            idx = tuple(group["idx"])
            if idx in covered:
                continue
            group["overlaps"] = bool(occupied.intersection(idx))
            covered.add(idx)
            if not group["overlaps"]:
                occupied.update(idx)
            arrays.append(group)
    elif args.arrays in bp_data.REGIONAL_FOOTPRINTS and args.arrays not in bp_params.FIXED_ARRAY_CENTERS:
        arrays = bp_data.geographic_arrays(sta, has_data, [args.arrays], par["azwidth"], args.minarr)
    elif args.arrays == "none":
        arrays = []
    else:
        arrays = bp_data.fixed_arrays(
            sta, has_data, ev, args.arrays.split(","), par["azwidth"], args.minarr
        )
    jobs = []
    listing = []
    for arr in arrays:
        groups = [(arr["name"], arr["idx"])]
        south = sta["lat"][arr["idx"]] < -60
        if south.sum() >= args.minarr and (~south).sum() >= args.minarr:
            groups = [
                ("Antarctica_" + arr["name"].split("_")[-1], arr["idx"][south]),
                (
                    bp_data.region_name(
                        sta["lat"][arr["idx"][~south]], sta["lon"][arr["idx"][~south]]
                    )
                    + "_"
                    + arr["name"].split("_")[-1],
                    arr["idx"][~south],
                ),
            ]
        for name, idx in groups:
            az = float(
                np.degrees(np.angle(np.mean(np.exp(1j * np.radians(sta["az"][idx])))))
                % 360.0
            )
            jobs.append(
                dict(
                    name=name,
                    overlaps=arr.get("overlaps", False),
                    kind="regional",
                    az_center=az,
                    idx=idx,
                    fmin=par["fmin"],
                    fmax=par["fmax"],
                    min_sep=0.0,
                )
            )
    if do_global:
        gsn = np.flatnonzero(has_data & np.isin(sta["net"], ["II", "IU", "IC"]))
        if len(gsn) >= args.minarr:
            jobs.append(
                dict(
                    name="GLOBAL_LF",
                    kind="global",
                    az_center=0.0,
                    idx=gsn,
                    fmin=par["lfmin"],
                    fmax=par["lfmax"],
                    min_sep=0.0,
                )
            )
    jobs = bp_data.distinct_array_names(jobs)
    if args.only_array:
        jobs = [job for job in jobs if job["name"] == args.only_array]
    if not jobs:
        raise SystemExit("No array has sufficient archived waveforms for an image.")
    for job in jobs:
        listing.append(
            "    %s: %d stations with seismograms before SNR and onset checks"
            % (job["name"], len(job["idx"]))
        )
    counts["rounds"] = n_rounds
    stage_time["selection and download"] = time.time() - t1
    for line in listing:
        print(line)
    print(
        "  stations: %d candidates, %d already on disk, %d requested in %d round(s), %d received, "
        "%d no data, %d provider errors, %d not requested before the time limit (%.0f s)"
        % (
            counts["wanted"],
            counts["in_cache"],
            counts["requested"],
            n_rounds,
            counts["received"],
            counts.get("no_data", counts.get("nodata", 0)),
            counts.get("provider_error", counts.get("errors", 0)),
            counts.get("not_requested_time_budget", 0),
            stage_time["selection and download"],
        )
    )
    # ==================================================================
    # Steps 6-13. Process every array, one process per array.
    # ==================================================================
    t1 = time.time()
    for job in jobs:
        job.update(
            {
                "sta": sta,
                "ev": ev,
                "par": par,
                "cache_dir": cache_dir,
                "out_dir": out_dir,
                "tab_dist": tab_dist,
                "tab_time": tab_time,
                "phase_dist": phase_dist,
                "phase_delay": phase_delay,
            }
        )
    budget = max(1, args.ncpu or 1)
    from numba import config as numba_config, set_num_threads
    from tempfile import TemporaryDirectory

    n_cpu = min(len(jobs), budget, 2 if ev["mag"] >= 8.5 else 4)
    grid_threads = min(budget, numba_config.NUMBA_NUM_THREADS)
    set_num_threads(grid_threads)
    results, total = [], {}
    multiple_regional = sum(job["kind"] == "regional" for job in jobs) >= 2
    # Encode each movie while its array is resident. Deliver completed MP4s
    # after the static figures, without writing a numeric grid at every second.
    if args.align_only:
        # Station preparation already measured both MCCC passes and wrote the roster.
        # The frequency-domain solver reads the original records with these corrections.
        aligned = []
        for job, (res, wave, _) in prepared_arrays(jobs, n_cpu):
            if not res["dropped"]:
                res["mccc_shifts_s"] = dict(zip(wave["used_id"], map(float, wave["used_shift"]), strict=True))
                aligned.append(res)
        if not aligned:
            raise SystemExit("No array passed first-P selection. See stations_*.txt in " + out_dir)
        bp_metrics.write_json(os.path.join(out_dir, "alignment.json"), {
            "ev": {**ev, "time": str(ev["time"])}, "par": par, "arrays": aligned})
        print("Aligned station lists: " + ", ".join(a["name"] for a in aligned))
        return
    movie_dir = TemporaryDirectory(prefix=".movies-", dir=out_dir)
    movie_seconds = 0.0
    for job, (res, wave, sta_info) in prepared_arrays(jobs, n_cpu):
        results.append(res)
        if not res["dropped"]:
            fields = image_array(job, res, wave, sta_info)
            if (
                multiple_regional
                and res["kind"] == "regional" and not res["overlaps"]
                and res["grade"] == grades.COMBINE
            ):
                bp_metrics.add_regional_power(total, fields)
            if not args.noanim:
                start = time.time()
                bp_plots.animation(res, ev, par, movie_dir.name, fields)
                movie_seconds += time.time() - start
            del fields
        del wave
    stage_time["pre-process, align, stack"] = time.time() - t1 - movie_seconds
    for res in results:
        if res["dropped"]:
            print("  array %s: %s" % (res["name"], res["message"]))
        else:
            print(
                "  array %-10s %3d of %3d stations used, grade %s, %s (%.0f s)"
                % (
                    res["name"],
                    res["n_used"],
                    res["n_assigned"],
                    res["grade"],
                    "resolved" if res["m_root"]["resolved"] else "NOT RESOLVED",
                    res["timing"]["total"],
                )
            )
    # Files of arrays that are not part of this run: left by an earlier run
    # with the same -id whose station selection gave other arrays.  They
    # are not touched, only reported.
    names_now = [res["name"] for res in results] + ["COMBINED"]
    stale = sorted(
        set(
            [
                os.path.basename(f)[6:-4]
                for f in glob.glob(os.path.join(out_dir, "peaks_*.txt"))
            ]
        )
        - set(names_now)
    )
    if len(stale) > 0:
        print(
            "  NOTE: %s also holds files of an earlier run for arrays that are not part of this run: %s"
            % (out_dir, ", ".join(stale))
        )
    good = [res for res in results if not res["dropped"]]
    if len(good) == 0:
        raise SystemExit(
            "STOP: no array had enough usable stations and a clear enough image. See stations_*.txt in %s"
            % out_dir
        )
    par["migration_axes"] = bp_plots.migration_limits(good)
    regional = [res for res in good if res["kind"] == "regional"]

    # Combined image of two or more regional arrays: the sum of the
    # normalized power cubes.  Each array was aligned on its own, so this is
    # an incoherent sum of images, not a joint stack.  Only arrays with
    # quality grade A take part: every array has the same say in the sum,
    # and one noisy image would spoil it.
    combined = None
    members = [res for res in regional if res["grade"] == grades.COMBINE and not res["overlaps"]]
    left_out = [res["name"] for res in regional if res["grade"] != grades.COMBINE or res["overlaps"]]
    if len(members) >= 2:
        combined = bp_metrics.finish_combined(total, members, ev, out_dir, par)
        combined["left_out"] = left_out
        print(
            "  combined image: %s%s"
            % (
                ", ".join(combined["members"]),
                ("; left out (overlap, or grade below A): " + ", ".join(left_out))
                if left_out
                else "",
            )
        )

    total.clear()

    # Differences between arrays.
    between = {}
    if len(regional) >= 2:
        d25 = [res["m_root"]["dur25"] for res in regional]
        between["dur25_min"], between["dur25_max"] = (
            float(np.nanmin(d25)),
            float(np.nanmax(d25)),
        )
        az = [
            res["m_root"]["axis_az"]
            for res in regional
            if res["m_root"]["resolved"]
            and res["m_root"]["axis_az"] == res["m_root"]["axis_az"]
        ]
        between["axis_az"] = az
        between["warning"] = ""
        for a in range(len(az)):
            for b in range(a + 1, len(az)):
                # A rupture axis has no direction sign problem here: the
                # positive side is defined by power, so compare full azimuths.
                if bp_data.az_difference(az[a], az[b]) > 45.0:
                    between["warning"] = (
                        "rupture azimuths of two arrays differ by more than 45 deg"
                    )

    # ==================================================================
    # Step 14. Text files, figures, animation.
    # ==================================================================
    run = {
        "command": " ".join(sys.argv),
        "ev_id": ev_id,
        "out_dir": out_dir,
        "cache_dir": cache_dir,
        "n_found": n_found,
        "n_found_fdsn": n_found_fdsn,
        "n_thinned": n_thinned,
        "download": counts,
        "clients": clients,
        "chans": chans,
        "messages": messages,
        "cpu_budget": budget,
        "stack_threads_per_array": grid_threads,
        "n_cpu_used": n_cpu,
        "station_preparation_workers": n_cpu,
        "n_cpu_available": os.cpu_count(),
        "stage_time": stage_time,
        "between": between,
        "combined": combined,
        "do_global": do_global,
        "stale_arrays": stale,
    }
    try:
        run["git_commit"] = subprocess.run(
            ["git", "-C", HERE, "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout.strip()
    except Exception:
        run["git_commit"] = "unknown"

    def write_text_outputs():
        # Peak memory: this process, and the largest of the worker processes.
        run["ram_parent_mb"] = (
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        )
        run["ram_child_mb"] = (
            resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024.0
        )
        run["storage_cache_mb"] = dir_size_mb(cache_dir)
        run["storage_results_mb"] = dir_size_mb(out_dir)
        run["wall_s"] = time.time() - t_wall
        # CPU time (user + system) of this process and of all finished
        # child processes (array workers, animation workers, ffmpeg).
        use_self = resource.getrusage(resource.RUSAGE_SELF)
        use_kids = resource.getrusage(resource.RUSAGE_CHILDREN)
        run["cpu_s"] = (
            use_self.ru_utime
            + use_self.ru_stime
            + use_kids.ru_utime
            + use_kids.ru_stime
        )
        bp_metrics.write_summary(
            os.path.join(out_dir, "summary_%s.txt" % ev_id), ev, par, run, results
        )
        bp_plots.summary_pdf(
            os.path.join(out_dir, "summary_%s.txt" % ev_id),
            os.path.join(out_dir, "summary_%s.pdf" % ev_id),
        )
        bp_metrics.write_json(
            os.path.join(out_dir, "event_%s.json" % ev_id),
            {
                "event": {k: str(v) if k == "time" else v for k, v in ev.items()},
                "parameters": par,
                "run": run,
                "arrays": [
                    dict(
                        res,
                        m_root=bp_metrics.hide_unresolved(res["m_root"]),
                    )
                    if not res["dropped"]
                    else res
                    for res in results
                ],
            },
        )

    # Record the array parameters and unrounded measurements. A later redraw
    # uses the saved maps or rebuilds a movie from the saved station traces.
    import json

    with open(os.path.join(out_dir, "render-state.json"), "w") as file:
        json.dump(
            dict(
                ev={**ev, "time": str(ev["time"])},
                par=par,
                arrays=good,
                combined=combined,
                plot_files_retained=not args.discard_plot_files,
            ),
            file,
            default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x),
        )
    write_text_outputs()
    print(
        "Text files written: %s (and .pdf)"
        % os.path.join(out_dir, "summary_%s.txt" % ev_id)
    )

    t1 = time.time()
    for res in good:
        bp_plots.fig_data(res, ev, par, phase_dist, phase_delay, out_dir, make_pdf)
        res = dict(res, static_plots=bp_plots.load_plot_data(res, par))
        bp_plots.fig_summary(res, ev, par, out_dir, make_pdf)
        bp_plots.fig_velocity(res, ev, par, out_dir, make_pdf)
        bp_plots.fig_arf(res, ev, par, out_dir, make_pdf)
    bp_plots.station_map(good, ev, out_dir, make_pdf)
    if len(good) >= 2:
        bp_plots.fig_arrays(good, combined, ev, par, out_dir, make_pdf)
    stage_time["figures"] = time.time() - t1

    if not args.noanim:
        for movie_file in sorted(Path(movie_dir.name).iterdir()):
            os.replace(movie_file, Path(out_dir) / movie_file.name)
            if movie_file.suffix in (".mp4", ".gif"):
                print("Animation written: %s" % (Path(out_dir) / movie_file.name))
        stage_time["animation"] = movie_seconds
    movie_dir.cleanup()

    if args.discard_plot_files:
        # Each array (and the combined image) has finished using its maps and
        # filtered traces. The station lists, peak histories and media are final.
        for result in good:
            Path(result["npz"]).unlink()
        if combined:
            Path(combined["npz"]).unlink()

    # Final bookkeeping: summary again (now with figure and animation
    # times and the final wall clock) and the cross-event catalog.
    write_text_outputs()
    rows = []
    for res in good:
        m = bp_metrics.hide_unresolved(res["m_root"])
        arf = res["arf_root"]
        rows.append(
            {
                "id": ev_id,
                "time": str(ev["time"]),
                "lat": ev["lat"],
                "lon": ev["lon"],
                "depth": ev["depth"],
                "mag": mag,
                "array": res["name"],
                "n_sta": res["n_used"],
                "band": "%g-%g" % (res["fmin"], res["fmax"]),
                "nroot": res["nroot"],
                "duration_10": m["dur10"],
                "duration_25": m["dur25"],
                "t_max": m["t_max"],
                "length": m["length"],
                "az": m["axis_az"],
                "unilateral_pct": m["unilateral_pct"],
                "speed": m["speed"],
                "speed_err": m["speed_err"],
                "arf_major": arf["major_km"],
                "arf_minor": arf["minor_km"],
                "grade": res["grade"],
                "resolved": 1 if m["resolved"] else 0,
                "wall_s": run["wall_s"],
            }
        )
    bp_metrics.append_catalog(os.path.join(args.outdir, "bp_catalog.csv"), rows)
    print("Done in %.0f s. Results are in %s" % (time.time() - t_wall, out_dir))


if __name__ == "__main__":
    main()
