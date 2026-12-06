"""Estimate single-centroid W-phase Mw at a specified time after the origin.

Truncate the original three-component counts before removing the response.
Use complete W-phase windows (P to P + 15 seconds per degree), ending at
least 100 seconds before the last sample. Fit five deviatoric tensor components
in physical displacement units at the catalog hypocenter and depth. The USGS
magnitude enters only the final comparison.
"""

import argparse
import csv
from pathlib import Path
import fcntl
import re
import tempfile
import time
import numpy as np
from cmt_greens import build
from cmt_inversion import Fit, Greens, moment, read_records
from cmt_records import prepare
from run_multi_cmt import reference_event


PERIODS = (100, 500)
MINUTES = (20, 30, 45)
SOURCE_MODEL = "causal_triangle_1"
COLUMNS = (
    "event",
    "minutes",
    "status",
    "stations",
    "minimum_distance_deg",
    "maximum_distance_deg",
    "azimuth_gap_deg",
    "hypocentral_depth_km",
    "green_depth_km",
    "center_s",
    "half_duration_s",
    "variance_reduction",
    "Mw",
    "USGS_magnitude",
    "USGS_type",
    "Mw_minus_USGS",
    "source_model",
    "processing_s",
    "reason",
)


def rows_for_event(event, raw_dirs, green_dir, out, cutoffs=MINUTES):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    depth = float(event["depth_km"])
    # Green functions are shared by nearby depths. Keep the depth used in each result.
    step = 5 if depth < 70 else 10
    bank_depth = max(5, step * round(depth / step))
    known = [float(p.stem[5:-2]) for p in Path(green_dir).glob("PREM_*km.npz")]
    if known and min(abs(x - depth) for x in known) < abs(bank_depth - depth):
        bank_depth = min(known, key=lambda x: abs(depth - x))
    results = []
    for minutes in cutoffs:
        started = time.monotonic()
        rec = dict(
            event=event["event_name"],
            minutes=minutes,
            hypocentral_depth_km=depth,
            green_depth_km=bank_depth,
            source_model=SOURCE_MODEL,
            USGS_magnitude=event["mag"],
            USGS_type=event["mag_type"],
        )
        try:
            with tempfile.TemporaryDirectory(dir=out) as temp:
                source = Path(temp) / "displacement.npz"
                prepare(
                    event,
                    raw_dirs,
                    source,
                    record_end_s=60 * minutes,
                    response_periods=PERIODS,
                )
                obs = read_records(source, event, PERIODS, "W", minimum_distance=20)
            with (Path(green_dir) / f"PREM_{bank_depth:g}km.lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                build(Path(green_dir) / "qssp", green_dir, bank_depth)
            obs_ids = np.arange(len(obs.ids))
            with (out / f"{minutes}min_stations.tsv").open("w") as f:
                f.write("station\tdistance_deg\tazimuth_deg\tP_s\tW_end_s\tSNR\n")
                for i in obs_ids:
                    f.write(
                        f"{obs.ids[i]}\t{obs.delta[i]:.2f}\t{obs.az[i]:.2f}\t{obs.p[i]:.2f}\t{obs.ends[i]:.2f}\t{obs.snr[i]:.2f}\n"
                    )
            gap = float(np.diff(np.r_[np.sort(obs.az), min(obs.az) + 360]).max())
            rec.update(
                stations=len(obs_ids),
                minimum_distance_deg=f"{min(obs.delta):.1f}",
                maximum_distance_deg=f"{max(obs.delta):.1f}",
                azimuth_gap_deg=f"{gap:.1f}",
            )
            model = Fit(event, obs, Greens(green_dir, PERIODS), obs_ids)
            best = None
            for half in (4, 12, 24, 48, 80, 128, 200, 280):
                # Test source times without supplying a magnitude or a published centroid.
                for center in (4, 12, 24, 40, 60, 90, 125, 165, 220, 285, 335):
                    if center < half:
                        continue  # A triangular pulse cannot start before the earthquake.
                    source = (0, 0, center, bank_depth, half)
                    tensor, error = model.tensors([source])
                    if best is None or error < best[0]:
                        best = (error, source, tensor)
            _, source, tensor = best
            mw = (2 / 3) * (np.log10(float(moment(tensor[0]))) - 9.1)
            variance = 1 - model.misfit([source], tensor)
            if not np.isfinite(mw):
                raise ValueError("nonfinite fitted moment")
            rec.update(
                status="fit" if gap <= 200 and variance > 0 else "poor coverage or fit",
                center_s=source[2],
                half_duration_s=source[4],
                variance_reduction=f"{variance:.3f}",
                Mw=f"{mw:.3f}",
                Mw_minus_USGS=f"{mw - float(event['mag']):.3f}",
            )
        except ValueError as exc:
            # Record genuine coverage failures. A bad fit, missing executable or
            # broken Green-function file must reach the operator for repair.
            count = re.match(
                r"Only (\d+) (?:usable three-component records|stations passed)",
                str(exc),
            )
            if not count:
                raise
            rec.update(
                status="insufficient records",
                reason=str(exc)[:170],
                stations=int(count.group(1)),
            )
        rec["processing_s"] = round(time.monotonic() - started, 3)
        results.append(rec)
    tmp = out / "magnitudes.tmp"
    with tmp.open("w") as f:
        w = csv.DictWriter(f, COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    tmp.replace(out / "magnitudes.tsv")
    return results


def run_event(event, work, cutoffs, offline=False):
    """Use local long-period records where available and share the depth-specific QSSP bank."""
    from cmt_records import download
    from run_multi_cmt import source_checkout
    from cmt_greens import compile_qssp

    name = event["event_name"]
    raw = work / "data/wphase" / name
    candidates = [
        work / "data/multicmt/records" / name / "FDSN",
        work / "data/multicmt/independent" / name / "FDSN",
        work / "data/longperiod" / name,
        raw,
    ]
    if not offline and not any(
        any(p.glob("*.mseed")) and any(p.glob("*.xml")) for p in candidates
    ):
        download(event, raw, count=55, record_end_s=60 * max(cutoffs))
    green = work / "data/multicmt/greens"
    green.mkdir(exist_ok=True, parents=True)
    if not (green / "qssp").is_file() and not offline:
        compile_qssp(
            source_checkout(work / "data/multicmt/fomosto-qssp2017"), green / "qssp"
        )
    out = work / "results/wphase" / name
    rows_for_event(event, candidates, green, out, cutoffs)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument(
        "--raw",
        type=Path,
        nargs="+",
        required=True,
        help="Directories containing MiniSEED and response XML",
    )
    p.add_argument("--greens", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--minutes", type=int, choices=MINUTES, nargs="+", default=MINUTES)
    a = p.parse_args()
    for q in rows_for_event(
        reference_event(a.event), a.raw, a.greens, a.out, a.minutes
    ):
        print(
            q["minutes"],
            q["status"],
            q.get("stations", ""),
            q.get("Mw", ""),
            q.get("reason", ""),
            flush=True,
        )
