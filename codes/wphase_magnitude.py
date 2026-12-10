"""Estimate the W-phase moment magnitude at a specified time after the origin.

Truncate the original three-component counts before removing the response.
Use complete W-phase windows (P to P + 15 seconds per degree), ending at
least 100 seconds before the last sample. Fit five deviatoric tensor components
in physical displacement units, in two passes (wphase_source.py). The USGS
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
from cmt_inversion import Fit, Greens, read_records
from cmt_records import prepare
from run_multi_cmt import reference_event
import wphase_source as ws


MINUTES = (20, 30, 45)
SOURCE_MODEL = "two_pass_1"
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
    "first_pass_Mw",
    "shortest_period_s",
    "longest_period_s",
    "east_km",
    "north_km",
    "sources",
    "second_source_gain",
    "Mw",
    "USGS_magnitude",
    "USGS_type",
    "Mw_minus_USGS",
    "source_model",
    "processing_s",
    "reason",
)


def rows_for_event(event, raw_dirs, green_dir, out, cutoffs=MINUTES):
    """Retain earlier elapsed-time estimates when updating an earthquake."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "window-updates.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        return fit_windows(event, raw_dirs, green_dir, out, sorted(set(cutoffs)))


def fit_windows(event, raw_dirs, green_dir, out, cutoffs):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    depth = float(event["depth_km"])
    results = []
    for minutes in cutoffs:
        started = time.monotonic()
        rec = dict(
            event=event["event_name"],
            minutes=minutes,
            hypocentral_depth_km=depth,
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
                    response_periods=ws.FIRST_PERIODS,
                )
                first = read_records(source, event, ws.FIRST_PERIODS, "W", minimum_distance=20)
                bank = ws.green_depth(green_dir, depth)
                fit = Fit(event, first, Greens(green_dir, ws.FIRST_PERIODS), np.arange(len(first.ids)))
                first_mw = ws.magnitude(ws.at_position(fit, 0, 0, bank)[2])
                # Second pass. At longer or shorter periods a few stations can
                # fail the noise check, so select the stations again.
                periods = ws.second_periods(first_mw)
                try:
                    obs = read_records(source, event, periods, "W", minimum_distance=20)
                except ValueError:
                    obs, periods = first, ws.FIRST_PERIODS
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
            green = Greens(green_dir, periods)
            model = Fit(event, obs, green, obs_ids)
            best = ws.at_position(model, 0, 0, bank)
            if first_mw >= ws.MOVE_FROM:
                best = ws.move(model, best, ws.search_depths(green_dir, depth))
            sources, tensor = [best[1]], best[2]
            mw = ws.magnitude(tensor)
            if mw >= ws.TWO_SOURCES_FROM and len(obs_ids) >= 24 and gap <= 200:
                gain = ws.second_source_gain(event, obs, green, best[1], mw)
                rec["second_source_gain"] = f"{gain:.3f}"
                if gain >= ws.TWO_SOURCE_GAIN:
                    sources = ws.two_sources(model, best[1], mw)
                    tensor, _ = model.tensors(sources)
                    mw = ws.magnitude(tensor)
            variance = 1 - model.misfit(sources, tensor)
            if not np.isfinite(mw):
                raise ValueError("nonfinite fitted moment")
            # A second source is written after the first, separated by a slash.
            column = lambda k: "/".join(f"{source[k]:.6g}" for source in sources)
            rec.update(
                status="fit" if gap <= 200 and variance > 0 else "poor coverage or fit",
                first_pass_Mw=f"{first_mw:.2f}",
                shortest_period_s=periods[0],
                longest_period_s=periods[1],
                east_km=column(0),
                north_km=column(1),
                center_s=column(2),
                green_depth_km=column(3),
                half_duration_s=column(4),
                sources=len(sources),
                variance_reduction=f"{variance:.3f}",
                Mw=f"{mw:.2f}",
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
    table = out / "magnitudes.tsv"
    stored = {}
    if table.is_file():
        with table.open() as stream:
            stored = {
                int(r["minutes"]): r
                for r in csv.DictReader(stream, delimiter="\t")
                if r.get("source_model") == SOURCE_MODEL
            }
    stored.update((int(r["minutes"]), r) for r in results)
    tmp = out / "magnitudes.tmp"
    with tmp.open("w") as stream:
        writer = csv.DictWriter(stream, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(stored[m] for m in sorted(stored))
    tmp.replace(table)
    return results


def record_folders(work, name):
    """Seismograms of the GSN+ stations (gsn_plus.py)."""
    return [Path(work) / "data/wphase-gsn" / name]


def run_event(event, work, cutoffs, offline=False):
    """Use local long-period records where available and share the depth-specific QSSP bank."""
    from run_multi_cmt import source_checkout
    from cmt_greens import compile_qssp

    name = event["event_name"]
    raw = work / "data/wphase-gsn" / name
    candidates = record_folders(work, name)
    out = work / "results/wphase" / name
    out.mkdir(parents=True, exist_ok=True)
    if not offline:
        from requests import RequestException
        from federated import atomic
        from gsn_plus import download

        raw.mkdir(parents=True, exist_ok=True)
        with (raw / "download.lock").open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX)
            requested = 60 * max(cutoffs)
            marker = raw / "requested_through_s.txt"
            if not marker.exists() or int(marker.read_text()) < requested:
                try:
                    received = download(event, raw, requested)
                except RequestException as exc:
                    atomic(
                        out / "download-result.txt",
                        (type(exc).__name__ + ": waveform archive unavailable\n").encode(),
                    )
                else:
                    atomic(marker, f"{requested}\n".encode())
                    if received:
                        (out / "download-result.txt").unlink(missing_ok=True)
                    else:
                        atomic(out / "download-result.txt", b"No listed station returned records\n")
    green = work / "data/multicmt/greens"
    green.mkdir(exist_ok=True, parents=True)
    if not (green / "qssp").is_file() and not offline:
        compile_qssp(
            source_checkout(work / "data/multicmt/fomosto-qssp2017"), green / "qssp"
        )
    out = work / "results/wphase" / name
    rows_for_event(event, candidates, green, out, cutoffs)
    from wphase_station_fits import gallery
    with (out / "magnitudes.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    gallery(event, candidates, green, rows, out)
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
            f"{float(q['Mw']):.2f}" if q.get("Mw") else "",
            q.get("reason", ""),
            flush=True,
        )
