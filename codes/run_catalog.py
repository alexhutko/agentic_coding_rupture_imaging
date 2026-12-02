#!/usr/bin/env python3
"""Read the frozen earthquake catalog and prepare teleseismic P observations."""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess
import sys
import time
import shutil
import hashlib
import json
import tempfile
import traceback
import os
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / "data" / "backprojection"
EXTRA = {"us1000778i", "ak002e435qpj"}


def event(row):
    from obspy import UTCDateTime

    return dict(
        id=row["event_name"],
        time=UTCDateTime(row["utc"]),
        lat=float(row["lat"]),
        lon=float(row["lon"]),
        depth=float(row["depth_km"]),
        mag=float(row["mag"]),
    )


def prepare(job):
    import bp_data
    import bp_params
    import bp_stack
    from federated import exclusive

    row, stage, attempt = job
    ev = event(row)
    directory = CACHE / ev["id"]
    directory.mkdir(exist_ok=True, parents=True)
    finished = directory / "acquisition.tsv"
    previous = directory / "acquisition-attempt.tsv"
    if stage == "prepare" and finished.exists() and attempt == 1:
        fields = dict(
            line.split("\t", 1) for line in finished.read_text().splitlines()[1:]
        )
        if (
            fields.get("search_version") == "3"
            and fields.get("coverage") == "search complete"
        ):
            return True
    try:
        channels = ("HHZ", "BHZ")
        sta, _ = bp_data.find_stations(ev, 30, 90, True, channels, directory)
        print(ev["id"], len(sta["net"]), "stations identified", flush=True)
        if stage == "inventory":
            return True
        par = bp_params.event_parameters(ev)
        distance, tt = bp_stack.tt_table(ev["depth"], cache_dir=directory)
        # Failed providers get a second opportunity after all other events have
        # had their first attempt. A pending provider is reported separately.
        with exclusive(directory / "acquisition.lock"):
            totals, rounds = bp_data.acquire_observations(
                ev, 30, 90, channels, directory, (distance, tt), par["t_end"]
            )
        print(ev["id"], totals, flush=True)
        fields = {
            "utc": datetime.now(timezone.utc).isoformat(),
            "search_version": 3,
            "attempt": attempt,
            "waveforms_on_disk": len(list((directory / "waveforms").glob("*.mseed"))),
            "rounds": rounds,
            "coverage": "provider failures outstanding"
            if totals["unresolved_stations"]
            else "search complete",
            **totals,
        }
        status(previous, **fields)
        if not totals["unresolved_stations"] or attempt == 2:
            status(finished, **fields)
        return not totals["unresolved_stations"] or attempt == 2
    except Exception as err:
        traceback.print_exc()
        fields = dict(
            utc=datetime.now(timezone.utc).isoformat(),
            search_version=3,
            attempt=attempt,
            coverage="acquisition failed",
            reason=str(err).split("\n")[0][:240],
        )
        status(previous, **fields)
        if attempt == 2:
            status(finished, **fields)
        print("Acquisition incomplete", ev["id"], flush=True)
        return False


def status(path, **values):
    from federated import atomic

    atomic(
        path,
        ("field\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in values.items())).encode(),
    )


def image(job):
    from federated import exclusive

    row, cpus, mode = job
    case = row["event_name"]
    results = (
        ROOT.parent
        / "results"
        / ("qualification" if mode == "snapshot" else "backprojection")
    )
    results.mkdir(parents=True, exist_ok=True)
    catalog = results / "progress"
    catalog.mkdir(exist_ok=True)
    report = catalog / (case + ".tsv")
    src = CACHE / case
    with exclusive(catalog / (case + ".lock")):
        if mode != "snapshot" and not (src / "acquisition.tsv").exists():
            status(report, event=case, state="awaiting acquisition")
            return False
        if (
            mode != "snapshot"
            and "coverage\tacquisition failed" in (src / "acquisition.tsv").read_text()
        ):
            status(
                report,
                event=case,
                state="acquisition failed",
                reason="Federated inventory or waveform search failed after two attempts",
            )
            return False
        if mode == "snapshot":
            if not (src / "federated_channels.tsv").exists():
                return False
            # Freeze the available files once so active downloads cannot change
            # a development comparison midway through processing.
            target = ROOT.parent / "data" / "qualification" / case
            if not (target / "snapshot.tsv").exists():
                for name in ("waveforms", "stations"):
                    (target / name).mkdir(exist_ok=True, parents=True)
                for name in ("federated_channels.tsv", "routing_notes.txt"):
                    if (src / name).exists():
                        shutil.copy2(src / name, target / name)
                for wave in sorted((src / "waveforms").glob("*.mseed")):
                    xml = src / "stations" / (wave.stem + ".xml")
                    if not xml.exists() or not wave.stat().st_size:
                        continue
                    for name, path in [("waveforms", wave), ("stations", xml)]:
                        dest = target / name / path.name
                        if not dest.exists():
                            os.link(path, dest)
                status(
                    target / "snapshot.tsv",
                    utc=datetime.now(timezone.utc).isoformat(),
                    channels=len(list((target / "waveforms").glob("*.mseed"))),
                )
            base = target.parent
        else:
            base = CACHE
        stamp = hashlib.sha256()
        for name in (
            "bp_align.py",
            "bp_data.py",
            "bp_metrics.py",
            "bp_params.py",
            "bp_plots.py",
            "bp_stack.py",
            "run_BP.py",
        ):
            stamp.update((ROOT / "codes" / name).read_bytes())
        stamp.update(
            (
                base
                / case
                / ("snapshot.tsv" if mode == "snapshot" else "acquisition.tsv")
            ).read_bytes()
        )
        digest = stamp.hexdigest()
        if (
            report.exists()
            and ("signature\t" + digest + "\n") in report.read_text()
            and "state\timaged\n" in report.read_text()
        ):
            return True
        start = time.time()
        status(
            report,
            event=case,
            state="imaging",
            started_utc=datetime.now(timezone.utc).isoformat(),
            signature=digest,
        )
        with tempfile.TemporaryDirectory(dir=results, prefix=".work_") as scratch:
            dest = Path(scratch)
            command = [
                sys.executable,
                str(ROOT / "codes" / "run_BP.py"),
                "-id",
                case,
                "-lat",
                row["lat"],
                "-lon",
                row["lon"],
                "-depth",
                row["depth_km"],
                "-time",
                row["utc"],
                "-mag",
                row["mag"],
                "-ncpu",
                str(cpus),
                "-cachedir",
                str(base),
                "-outdir",
                str(dest),
                "-prepared",
            ]
            logpath = catalog / (case + ".log")
            with logpath.open("w") as log:
                runner = subprocess.run(
                    command,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    env={
                        **os.environ,
                        "OPENBLAS_NUM_THREADS": "1",
                        "OMP_NUM_THREADS": str(cpus),
                        "NUMBA_NUM_THREADS": str(cpus),
                    },
                )
            if runner.returncode:
                content = logpath.read_text(errors="replace")
                inadequate = any(
                    x in content
                    for x in (
                        "No array has sufficient",
                        "no array had enough usable",
                        "too few stations found",
                    )
                )
                state = "no usable array" if inadequate else "failed"
                description = next(
                    (v.strip() for v in reversed(content.splitlines()) if v.strip()),
                    "worker exited",
                )
            else:
                state = "imaged"
                description = "completed"
            event_dir = dest / case
            if event_dir.is_dir() and (not runner.returncode or inadequate):
                if (dest / "bp_catalog.csv").exists():
                    shutil.move(
                        dest / "bp_catalog.csv", event_dir / "array-results.csv"
                    )
                final = results / case
                prior = results / (case + ".previous")
                if prior.exists():
                    shutil.rmtree(prior)
                if final.exists():
                    final.rename(prior)
                event_dir.rename(final)
                if prior.exists():
                    shutil.rmtree(prior)
            settings = {}
            if state == "imaged":
                products = json.loads((results / case / "render-state.json").read_text())
                params = products["par"]
                settings = {"waveform_sample_hz": params["sample_rate"],
                            "trace_delay_method": params.get("sampling", "interpolated")}
                if "station_min_spacing_km" in params:
                    settings["station_min_spacing_km"] = params["station_min_spacing_km"]
                if "beam_period_fraction" in params:
                    settings["beam_period_fraction"] = params["beam_period_fraction"]
                    settings["regional_beam_interval_s"] = params["dt_beam"]
                    if "dt_beam_global" in params:
                        settings["global_beam_interval_s"] = params["dt_beam_global"]
            status(
                report,
                event=case,
                state=state,
                elapsed_s=round(time.time() - start, 1),
                **settings,
                cpus=cpus,
                signature=digest,
                reason=description,
                utc=datetime.now(timezone.utc).isoformat(),
            )
            print(case, state, round(time.time() - start, 1), "s", flush=True)
        return state in ("imaged", "no usable array")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--stage",
        choices=["inventory", "prepare", "backprojection", "snapshot"],
        default="prepare",
    )
    p.add_argument(
        "--set", choices=["reference", "all", "production"], default="reference"
    )
    p.add_argument("--event", help="substring of catalog event name or identifier")
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--cpus-per-event", type=int, default=1)
    p.add_argument(
        "--wait",
        action="store_true",
        help="start event imaging when its federated acquisition finishes",
    )
    p.add_argument("--guard-events", action="store_true",
                   help="on the shared reporting host, reserve CPU and RAM for each ready event")
    args = p.parse_args()
    if args.guard_events and args.stage != "backprojection":
        p.error("--guard-events applies to local backprojection")
    if min(args.workers, args.cpus_per_event) < 1 or (
        args.stage in ("backprojection", "snapshot")
        and args.workers * args.cpus_per_event > 50
    ):
        p.error("Choose a positive reservation within the 50 CPU project limit")
    with (ROOT / "catalog/events.csv").open() as src:
        rows = list(csv.DictReader(src))
    refs = [r for r in rows if r["reference"] or r["id"] in EXTRA]
    priority = (
        "2016-11-13T11:02",
        "2018-09-28T10:02",
        "2008-05-12T06:28",
        "2010-02-27T06:34",
        "2011-03-11T05:46",
    )
    refs.sort(
        key=lambda r: next(
            (i for i, t in enumerate(priority) if r["utc"].startswith(t)), len(priority)
        )
    )
    rows = (
        refs
        if args.set == "reference"
        else [r for r in rows if r not in refs]
        if args.set == "production"
        else rows
    )
    if args.event:
        rows = [
            r for r in rows if args.event.lower() in (r["event_name"] + r["id"]).lower()
        ]
    if not rows:
        p.error("No matching event")
    if args.guard_events:
        sys.path.insert(0, str(ROOT))
        from resource_monitoring.catalog_queue import run_ready_events

        success = run_ready_events(rows, CACHE, args.workers, args.cpus_per_event, args.wait)
        raise SystemExit(0 if success else 1)
    if (args.stage == "backprojection" and len(rows) == 1 and not args.wait
            and (CACHE / rows[0]["event_name"] / "acquisition.tsv").exists()):
        raise SystemExit(0 if image((rows[0], args.cpus_per_event, args.stage)) else 1)
    if args.stage in ("backprojection", "snapshot"):
        ok = []
        pending = rows[:]
        from concurrent.futures import wait, FIRST_COMPLETED

        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            running = {}
            while pending or running:
                ready = [
                    r
                    for r in pending
                    if args.stage == "snapshot"
                    or (CACHE / r["event_name"] / "acquisition.tsv").exists()
                ]
                for r in ready[: max(0, args.workers - len(running))]:
                    running[
                        pool.submit(image, (r, args.cpus_per_event, args.stage))
                    ] = r
                    pending.remove(r)
                if running:
                    done, _ = wait(running, timeout=15, return_when=FIRST_COMPLETED)
                    for future in done:
                        r = running.pop(future)
                        try:
                            ok.append(future.result())
                        except Exception:
                            traceback.print_exc()
                            ok.append(False)
                elif pending:
                    if not args.wait:
                        ok.append(False)
                        break
                    time.sleep(15)
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            ok = list(pool.map(prepare, [(r, args.stage, 1) for r in rows]))
            if args.stage == "prepare":
                retry = [(i, row) for i, row in enumerate(rows) if not ok[i]]
                for (i, _), complete in zip(
                    retry, pool.map(prepare, [(row, args.stage, 2) for _, row in retry])
                ):
                    ok[i] = complete
    raise SystemExit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
