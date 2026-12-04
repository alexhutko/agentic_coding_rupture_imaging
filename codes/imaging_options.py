"""Common trace normalization, station weights and travel-time options for BP and MUSIC."""

import csv
from pathlib import Path

import numpy as np

import bp_params
import bp_stack


def add_options(parser, default):
    parser.add_argument(
        "--trace-policy",
        choices=("bp", "music"),
        default=default,
        help="bp: early-P peak and density weights; music: 0–30 s standard deviation and equal weights",
    )
    parser.add_argument(
        "--normalization", choices=("peak", "std"), help="override the preset trace divisor"
    )
    parser.add_argument(
        "--station-weights",
        choices=("equal", "density"),
        help="override the preset station weights",
    )
    parser.add_argument(
        "--weight-radius-km",
        type=float,
        default=bp_params.WEIGHT_DIST_KM,
        help="radius for counting neighboring stations (default 250 km)",
    )
    parser.add_argument(
        "--weight-file",
        type=Path,
        help="TSV columns: station, weight. Overrides the built-in weights",
    )
    parser.add_argument(
        "--sebp-table", type=Path, help="station slowness corrections from fit_sebp.py"
    )
    parser.add_argument("--measured-calibration-only", action="store_true",
                        help="use only station corrections fitted in the chosen catalog period")
    parser.add_argument("--auto-sebp-dir", type=Path,
                        help="look for a checked aftershock calibration for each accepted array")


def settings(args):
    """Resolve the two independent choices, preserving each method's native defaults."""
    if args.sebp_table and getattr(args, "auto_sebp_dir", None):
        raise ValueError("Choose one explicit correction table or automatic aftershock selection")
    if not np.isfinite(args.weight_radius_km) or args.weight_radius_km <= 0:
        raise ValueError("The neighbor radius must be positive and finite")
    for name in ("weight_file", "sebp_table"):
        path = getattr(args, name)
        if path is not None and not path.is_file():
            raise FileNotFoundError(path)
    if args.weight_file and args.station_weights:
        raise ValueError("Choose either a station-weight file or a built-in weighting scheme")
    return dict(
        trace_policy=args.trace_policy,
        measured_calibration_only=getattr(args,"measured_calibration_only",False),
        normalization=args.normalization or ("peak" if args.trace_policy == "bp" else "std"),
        station_weights="file"
        if args.weight_file
        else (args.station_weights or ("density" if args.trace_policy == "bp" else "equal")),
        weight_radius_km=args.weight_radius_km,
        weight_file=str(args.weight_file.resolve()) if args.weight_file else None,
        sebp_table=str(args.sebp_table.resolve()) if args.sebp_table else None,
        auto_sebp_dir=str(args.auto_sebp_dir.resolve()) if getattr(args, "auto_sebp_dir", None) else None,
    )


def weights_for(ids, lat, lon, scheme, radius=bp_params.WEIGHT_DIST_KM, filename=None):
    """Return unnormalized weights in exactly the order of the accepted station IDs."""
    if scheme == "equal":
        return np.ones(len(ids))
    if scheme == "density":
        return bp_stack.station_weights(lat, lon, radius)
    if scheme != "file" or filename is None:
        raise ValueError(f"Unknown station weighting: {scheme}")
    lookup = {}
    with Path(filename).open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            station, weight = row["station"], float(row["weight"])
            if station in lookup or not np.isfinite(weight) or weight <= 0:
                raise ValueError(f"Duplicate station or invalid positive weight for {station}")
            lookup[station] = weight
    missing = set(ids).difference(lookup)
    if missing:
        raise ValueError("Missing station weights for " + ", ".join(sorted(missing)[:8]))
    return np.array([lookup[s] for s in ids])


def scales(traces, t0, dt, shifts, start, end, method):
    """One divisor per trace. Time limits apply at each station's MCCC-shifted P."""
    if not np.isfinite([start, end, dt]).all() or end <= start or dt <= 0:
        raise ValueError(
            "The normalization window and sampling interval must be finite and positive"
        )
    if method not in ("peak", "std"):
        raise ValueError("Choose peak or std for trace normalization")
    shifts = np.asarray(shifts, dtype=float)
    if shifts.shape != (len(traces),) or not np.isfinite(shifts).all():
        raise ValueError("Supply one finite P shift per station")
    first = np.rint((start + shifts - t0) / dt).astype(int)
    last = np.rint((end + shifts - t0) / dt).astype(int)
    if min(first) < 0 or max(last) > traces.shape[1] or np.any(last <= first):
        raise ValueError("A station does not span the normalization interval")
    out = np.empty(len(traces))
    for i, (a, b) in enumerate(zip(first, last, strict=True)):
        segment = traces[i, a:b]
        out[i] = np.max(abs(segment)) if method == "peak" else np.std(segment)
    if not np.isfinite(out).all() or np.any(out <= 0):
        raise ValueError(
            "A retained trace has zero or invalid P amplitude in the normalization window"
        )
    return out
