#!/usr/bin/env python3
"""Run the published MUSICBP program and compare both source maps at every grid point.

Both solvers read one MAT file with aligned seismograms and station coordinates.
The upstream program and Python each filter, normalize, taper and transform the
traces and compute differential P travel times. Only the upstream program uses
the full station covariance matrix. No network access is required.
"""

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path

import numpy as np
from check_music_reference import distance
from music import source_maps, spectral_windows
from scipy import signal
from scipy.io import loadmat, savemat

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_SHA256 = "e2c46887d54f0e61ddd056b0cd02fae4df0872b13084229fd2341fbaabbc390c"


def palu(source):
    """The distributed workspace retains 50 aligned records from 49 named stations."""
    saved = loadmat(source / "movieBP.mat", simplify_cells=True, variable_names=["ret"])
    data = saved["ret"]
    # The archive omits the unfiltered aligned traces. Both solvers receive the
    # same available 0.5–1 Hz traces and reapply the stated filter.
    return {
        "xori": data["x"],
        "r": data["r"],
        "sr": 10.0,
        "parr": 61.0,
        "lat0": float(data["lat0"]),
        "lon0": float(data["lon0"]),
        "dep0": float(data["dep0"]),
        "begin": 0.0,
        "end": 20.0,
        "step": 1.0,
        "ps": 60.0,
        "qs": 60.0,
        "latrange": data["latrange"],
        "lonrange": data["lonrange"],
        "fl": 0.5,
        "fh": 1.0,
        "nm": [str(n).strip() for n in data["nm"]],
    }


def tohoku(source):
    """Recover the same 103 North American SAC records and published first-P shifts."""
    from obspy import read
    from run_MUSIC import reference_event

    ev, travel = reference_event("Tohoku")
    table = ROOT / "validation/music-reference/Tohoku_MUSIC_stations.tsv"
    with table.open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["reason"] == "accepted"]
    rate, p = 10.0, 40.0
    clock = (np.arange(1200) + 1) / rate - p  # sample p*rate is P in MATLAB's 1-based numbering
    waves = []
    for row in rows:
        tr = read(str(source / "TohokuTAData" / row["file"]), format="SAC")[0]
        pred = ev["time"] + np.interp(float(row["dist"]), *travel)
        aligned = pred + float(row["shift"])
        raw = signal.detrend(tr.data.astype(float))
        # Remove frequencies above the new Nyquist before interpolating at 10 Hz.
        sos = signal.butter(6, 4.0, fs=tr.stats.sampling_rate, output="sos")
        raw = signal.sosfiltfilt(sos, raw)
        native = (tr.stats.starttime - aligned) + np.arange(len(raw)) * tr.stats.delta
        if clock[0] < native[0] or clock[-1] > native[-1]:
            raise ValueError(f"{tr.id} does not span the common record")
        waves.append(np.interp(clock, native, raw))
    # Two-kilometre spacing in both directions around the archived onset and late pulse.
    dy = 2 / 111.195
    dx = dy / np.cos(np.radians(ev["lat"]))
    return {
        "xori": np.asarray(waves),
        "r": np.array([[float(r["lon"]), float(r["lat"])] for r in rows]),
        "sr": rate,
        "parr": p,
        "lat0": ev["lat"],
        "lon0": ev["lon"],
        "dep0": ev["depth"],
        "begin": 0.0,
        "end": 60.0,
        "step": 60.0,
        "ps": 61.0,
        "qs": 61.0,
        "latrange": np.array([-15, 45]) * dy,
        "lonrange": np.array([-30, 30]) * dx,
        "fl": 0.25,
        "fh": 1.0,
        "nm": [r["sid"] for r in rows],
    }


def run_reference(engine, source, work, par, runtime):
    """Run the original .m function unchanged, saving its native Pm and Pw fields."""
    (work / "Input").mkdir(parents=True, exist_ok=True)
    savemat(work / "aligned.mat", {"ret": par})
    quote = lambda path: "'" + str(path).replace("'", "''") + "'"
    statements = [f"addpath({quote(source)});"]
    if runtime == "octave":
        # Octave signal provides butter and tukeywin. Some distributions lack
        # dpss. For NW=0.5 cmtmall requests this taper, then replaces it with
        # tukeywin before touching any data. Supply the actual DPSS as well.
        length = int(par["sr"] * par["win"])
        taper, ratio = signal.windows.dpss(length, 0.5, 1, return_ratios=True)
        support = work / "octave_taper"
        support.mkdir(exist_ok=True)
        savemat(support / "taper.mat", {"E": taper.T, "V": ratio, "N": length})
        (support / "dpss.m").write_text(
            "function [E,V]=dpss(n,nw,k)\n"
            "d=load(fullfile(fileparts(mfilename('fullpath')),'taper.mat'));\n"
            "assert(n==d.N && nw==0.5 && k==1); E=d.E; V=d.V;\nend\n"
        )
        statements += [
            "if isempty(which('butter')), pkg load signal; end;",
            f"if isempty(which('dpss')), addpath({quote(support)}); end;",
            "save_default_options('-mat7-binary');",
        ]
    statements += [f"runteleBPmusic({quote(str(work) + '/')},{quote(work / 'aligned.mat')});"]
    # Record the published frequency-index arithmetic in the same interpreter.
    # At a half-bin corner, interp1 can round either way in floating point.
    statements += [
        f"v=load({quote(work / 'aligned.mat')}); sr=v.ret.sr; ns=sr*v.ret.win;",
        "s=linspace(0,sr-sr/ns,ns); il=round(interp1(s,1:ns,v.ret.fl));",
        "ih=round(interp1(s,1:ns,v.ret.fh)); used=s(il:v.ret.fs:ih);",
        f"save({quote(work / 'reference_bins.mat')},'used','-v7');",
    ]
    cli = (
        [engine, "--quiet", "--eval"]
        if runtime == "octave"
        else [engine, "-singleCompThread", "-batch"]
    )
    with (work / "upstream.log").open("w") as log:
        subprocess.run(
            cli + [" ".join(statements)], cwd=work, stdout=log, stderr=subprocess.STDOUT, check=True
        )


def python_fields(source, par, starts, reference_hz):
    """Independently filter and image the frozen traces using the project's MUSIC solver."""
    rate, p = int(par["sr"]), int(par["parr"])
    b, a = signal.butter(4, [par["fl"], par["fh"]], fs=rate, btype="bandpass")
    wave = signal.lfilter(b, a, par["xori"], axis=1)
    wave /= wave[:, p * rate - 1 : (p + 30) * rate].std(axis=1, ddof=1)[:, None]
    spectra, matched = [], []
    for start in starts:
        first = (p + start) * rate - 1
        window = wave[:, first : first + int(par["win"] * rate)]
        freq, x = spectral_windows(window, rate, (par["fl"], par["fh"]))
        spectra.append(x)
        all_freq, all_x = spectral_windows(window, rate, (0, rate / 2), frequency_stride=1)
        bins = [np.argmin(abs(all_freq - f)) for f in reference_hz]
        np.testing.assert_allclose(all_freq[bins], reference_hz, rtol=0, atol=1e-12)
        matched.append(all_x[bins])
    tab = loadmat(source / "Ptimesdepth.mat", simplify_cells=True)
    rr, dd = tab["dis"], tab["dep"]
    times = np.array([np.interp(par["dep0"], dd, t) for t in tab["Ptt"].T])
    lat = par["lat0"] + np.linspace(*par["latrange"], int(par["ps"]))
    lon = par["lon0"] + np.linspace(*par["lonrange"], int(par["qs"]))
    yy, xx = np.meshgrid(lat, lon, indexing="ij")
    slon, slat = par["r"].T
    d0 = distance(par["lat0"], par["lon0"], slat, slon)
    dist = distance(yy.ravel()[:, None], xx.ravel()[:, None], slat, slon)
    if not np.all((d0 >= 30) & (d0 <= 90)) or dist.min() < rr.min() or dist.max() > rr.max():
        raise ValueError("Station or trial source outside permitted travel-time range")
    delays = np.interp(dist, rr, times) - np.interp(d0, rr, times)
    native = source_maps(spectra, freq, delays)
    same = (
        native if np.array_equal(freq, reference_hz) else source_maps(matched, reference_hz, delays)
    )
    return (
        lat,
        lon,
        [("project_defaults", freq, native), ("matched_frequencies", reference_hz, same)],
    )


def compare(args):
    source, work = args.source.resolve(), args.work.resolve() / args.event
    work.mkdir(parents=True, exist_ok=True)
    if hashlib.sha256((source / "runteleBPmusic.m").read_bytes()).hexdigest() != UPSTREAM_SHA256:
        raise ValueError("Expected pinned MUSICBP revision 3c415db")
    par = (palu if args.event == "Palu" else tohoku)(source)
    par.update(win=10.0, Nw=0.5, fs=2.0, dirname="Reference")
    starts = np.arange(par["begin"], par["end"] + 1, par["step"], dtype=int)
    print(
        f"{args.event}: comparing {len(starts)} windows, {len(par['r'])} records, "
        f"{int(par['ps']) * int(par['qs'])} grid points per window",
        flush=True,
    )
    run_reference(args.engine, source, work, par, args.runtime)
    reference_hz = np.atleast_1d(loadmat(work / "reference_bins.mat", squeeze_me=True)["used"])
    lat, lon, trials = python_fields(source, par, starts, reference_hz)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for trial, freq, fields in trials:
        for i, start in enumerate(starts):
            reference = loadmat(work / "Input/Reference_MUSIC_Dir" / f"{start - starts[0]}smat")
            for name, field, key in zip(
                ("MUSIC", "conventional"), fields, ("Pm", "Pw"), strict=True
            ):
                ref = reference[key].real
                got = field[i].reshape(ref.shape)
                if not np.isfinite(ref).all() or not np.isfinite(got).all():
                    raise ValueError(f"Nonfinite {name} map at {start} s")
                yr, xr = np.unravel_index(np.argmax(ref), ref.shape)
                yp, xp = np.unravel_index(np.argmax(got), got.shape)
                error = (got - ref) / ref.max()
                rows.append(
                    (
                        args.event,
                        name,
                        int(start),
                        len(par["r"]),
                        len(set(par["nm"])),
                        ref.size,
                        ",".join(f"{f:g}" for f in freq),
                        lat[yr],
                        lon[xr],
                        lat[yp],
                        lon[xp],
                        111.195 * distance(lat[yr], lon[xr], lat[yp], lon[xp]),
                        ref.max(),
                        got.max(),
                        np.max(abs(error)),
                        np.sqrt(np.mean(error**2)),
                        np.max(abs(got / got.max() - ref / ref.max())),
                        trial,
                        ",".join(f"{f:g}" for f in reference_hz),
                    )
                )
    path = args.out / f"{args.event}_MUSICBP_grid_comparison.tsv"
    with path.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "event",
                "field",
                "window_start_s",
                "records",
                "stations",
                "grid_points",
                "frequencies_Hz",
                "reference_lat",
                "reference_lon",
                "python_lat",
                "python_lon",
                "peak_separation_km",
                "reference_max",
                "python_max",
                "max_error_over_ref_peak",
                "rms_error_over_ref_peak",
                "max_unit_peak_map_difference",
                "frequency_selection",
                "reference_frequencies_Hz",
            )
        )
        writer.writerows(rows)
    for trial, _, _ in trials:
        for name in ("MUSIC", "conventional"):
            sub = [r for r in rows if r[1] == name and r[-2] == trial]
            print(
                trial,
                name,
                "max peak shift (km)",
                max(r[11] for r in sub),
                "max absolute difference / reference peak",
                max(r[14] for r in sub),
                flush=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", choices=["Palu", "Tohoku"])
    parser.add_argument("source", type=Path, help="Pinned MUSICBP code directory")
    parser.add_argument("work", type=Path, help="Private scratch directory for native maps")
    parser.add_argument("out", type=Path, help="Directory for the public per-window text tables")
    parser.add_argument("--runtime", choices=["octave", "matlab"], default="octave")
    parser.add_argument("--engine", default="octave-cli", help="Command or absolute runtime path")
    compare(parser.parse_args())
