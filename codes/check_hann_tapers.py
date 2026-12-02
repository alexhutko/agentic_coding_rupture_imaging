"""Test Hann truncation on the 100- and 25-station Wenchuan arrays.

Reuse the full-length aligned seismograms and travel times prepared by
check_beam_interval.py. All trials share the actual station sums, the 0.26 s
beam clock, and the 2 km grid. Only the two running power averages vary.
Form the point-source response with the identical tapers and station weights.
Keep the observed second-root maps locally for comparison with the movies.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import bp_metrics
import bp_stack as bp
import numpy as np
from scipy import signal

STATION_SETS = ("EU100", "EU25", "AK100", "AK25")
CUTOFFS = (10, 20, 30, 50)
STEP = 0.26
STATION_ROSTERS = Path(__file__).resolve().parents[1] / "validation" / "beam-interval"


def cases():
    yield "full", 0, 0
    for pct in CUTOFFS:
        yield f"power-{pct}", pct, 0
        yield f"frame-{pct}", 0, pct
        yield f"both-{pct}", pct, pct


def truncate(taper, pct):
    """Keep the contiguous central weights above pct of the original peak.

    Treat a value equal to the cutoff to floating-point precision as equal.
    Restore unit sum so a constant squared beam retains the same power.
    """
    if pct == 0:
        return taper.astype(np.float32)
    keep = taper / taper.max() > pct / 100.0 + 1e-12
    kept = taper[keep]
    if not np.array_equal(keep, keep[::-1]) or not len(kept):
        raise ValueError("Asymmetric or empty taper")
    return (kept / kept.sum()).astype(np.float32)


def save_beams(args):
    inputs, work, name = args
    source, dest = inputs / name, work / name
    dest.mkdir(parents=True, exist_ok=True)
    p = json.loads((source / "settings.json").read_text())
    tau = bp.beam_axis(p["t_start"], p["t_end"], STEP, p["t_win"], p["t_avg"])
    delays = np.load(source / "delays.npy", mmap_mode="r")
    valid = np.isfinite(delays).all(axis=1)
    np.save(dest / "direct_p.npy", valid)
    with np.load(source / "traces.npz") as data:
        t0, dt = float(data["t0"]), float(data["dt"])
        weights, shift = data["weights"], data["shift"]
        for prefix, traces, corrections in (
            ("", data["tr"], shift),
            ("arf_", data["pulse"], np.zeros_like(shift)),
        ):
            prepared = bp.prepare_stack_traces(
                traces, dt, weights, tau, p["nroot"], "nearest"
            )
            extent = None
            if prefix:
                nonzero = np.flatnonzero(traces[0])
                extent = (nonzero[0], nonzero[-1])
            fields = [
                np.lib.format.open_memmap(
                    dest / (prefix + k + "_beam.npy"),
                    mode="w+",
                    dtype="f4",
                    shape=(len(delays), len(tau)),
                )
                for k in ("lin", "root")
            ]
            for start in range(0, len(delays), 256):
                part = slice(start, start + 256)
                d = np.where(valid[part, None], delays[part], 0)
                beams = bp.beams_on_grid(
                    prepared, t0, dt, d, corrections, tau, p["nroot"], "nearest", extent
                )
                for output, b in zip(fields, beams):
                    b[~valid[part]] = 0
                    output[part] = b
            for output in fields:
                output.flush()
    print(name, "station sums complete", flush=True)


def power_maps(beams, tau, seconds, h_power, h_frame):
    """Apply the two centered catalog convolutions and sample at output seconds."""
    pos = (seconds - tau[0]) / (tau[1] - tau[0])
    left = np.floor(pos).astype(int)
    frac = (pos - left).astype("f4")
    result = np.empty((len(beams), len(seconds)), dtype="f4")
    for start in range(0, len(beams), 256):
        part = slice(start, start + 256)
        power = beams[part] ** 2
        for h in (h_power, h_frame):
            power = signal.fftconvolve(power, h[None, :], mode="same", axes=1).clip(
                min=0
            )
        result[part] = power[:, left] + frac * (power[:, left + 1] - power[:, left])
    return result


def scan(args):
    inputs, work, name, case, power_pct, frame_pct = args
    source, dest = inputs / name, work / name
    p = json.loads((source / "settings.json").read_text())
    tau = bp.beam_axis(p["t_start"], p["t_end"], STEP, p["t_win"], p["t_avg"])
    seconds = np.arange(p["t_start"], p["t_end"] + 1)
    dt = tau[1] - tau[0]
    tapers = [
        truncate(bp.hann_weights(length, dt), pct)
        for length, pct in ((p["t_win"], power_pct), (p["t_avg"], frame_pct))
    ]
    with np.load(source / "traces.npz") as d:
        lat, lon = d["lat"], d["lon"]
    glat, glon = np.repeat(lat, len(lon)), np.tile(lon, len(lat))
    valid = np.load(dest / "direct_p.npy")
    summary = {"time": seconds}
    for k in ("root", "lin"):
        obs, arf = [
            power_maps(
                np.load(dest / (prefix + k + "_beam.npy"), mmap_mode="r"),
                tau,
                seconds,
                *tapers,
            )
            for prefix in ("", "arf_")
        ]
        pk = bp_metrics.peaks(obs, seconds, glat, glon, valid)
        clean, _ = bp_metrics.isolated_power_peaks(
            obs, arf, (len(lat), len(lon)), 0.05, valid
        )
        res = bp_metrics.arf_metrics(
            arf, seconds, glat, glon, lat, lon, p["latitude"], p["longitude"]
        )
        for key in ("lat", "lon", "pow", "median", "idx"):
            summary[k + "_" + key] = pk[key]
        summary[k + "_clean"] = clean
        for key in ("major_km", "minor_km", "major_az", "dur25", "clipped"):
            summary[k + "_arf_" + key] = res[key]
        if k == "root":
            # Save by time so reading an animation frame is contiguous.
            np.save(dest / (case + "_maps.npy"), obs.T.copy())
            if case == "full":
                # Register this half-power footprint on the control maximum in each frame.
                arf_map = arf[:, int(arf.max(axis=0).argmax())].reshape(
                    len(lat), len(lon)
                )
                np.save(dest / "full_arf_map.npy", arf_map)
        if case == "full":
            with np.load(source / "scan-026-00.npz") as archive:
                for key in ("lat", "lon", "pow", "median", "clean"):
                    field = k + "_" + key
                    np.testing.assert_array_equal(summary[field], archive[field])
    np.savez(dest / (case + "_history.npz"), **summary)
    print(name, case, "one-second maps complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        list(pool.map(save_beams, [(args.inputs, args.work, n) for n in STATION_SETS]))
        jobs = [
            (args.inputs, args.work, n, case, a, b)
            for case, a, b in cases()
            for n in STATION_SETS
        ]
        list(pool.map(scan, jobs))
