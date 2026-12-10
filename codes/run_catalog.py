#!/usr/bin/env python3
"""Read the frozen earthquake catalog and prepare teleseismic P observations."""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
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


# Version 6 (December 9, 2026): response requests have their own size at each
# center, and times are sent without a trailing Z, which AusPass needs.
SEARCH_VERSION = 6
# Data centers known to stop answering when a download limit is reached.
LIMITED_CENTERS = ("earthscope", "auspass.edu.au")


def read_receipt(path):
    return dict(
        line.split("\t", 1) for line in Path(path).read_text().splitlines()[1:] if "\t" in line
    )


def receipt_version(fields):
    try:
        return int(fields.get("search_version", "0"))
    except ValueError:
        return 0


def needs_acquisition(directory):
    """True when an earthquake has no finished search, when its last search
    failed before requesting stations, when a data center stopped answering
    because its download limit was reached, or when a search under earlier rules
    left stations without an answer. Any other search under the current rules has
    already repeated passes until they stopped helping, so it is not repeated."""
    finished = Path(directory) / "acquisition.tsv"
    if not finished.is_file():
        return True
    fields = read_receipt(finished)
    coverage = fields.get("coverage", "").strip()
    if coverage == "acquisition failed":
        return True
    if coverage != "search complete" and fields.get("limit_reached_at", "none") != "none":
        return True
    return receipt_version(fields) < SEARCH_VERSION and coverage != "search complete"


def forget_auspass_no_data(directory):
    """Drop AusPass "no data" replies from before version 6. They answered a
    time format, not the request, and "no data" is otherwise final."""
    from federated import atomic, exclusive

    index = Path(directory) / "waveforms/index.txt"
    if not index.is_file():
        return 0
    with exclusive(Path(directory) / "index.lock"):
        lines = index.read_text().splitlines(keepends=True)
        keep = [l for l in lines
                if not (l.split()[3:4] == ["nodata"] and "auspass.edu.au" in l)]
        if len(keep) < len(lines):
            atomic(index, "".join(keep).encode())
    return len(lines) - len(keep)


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
    # Hold one event lock through publication. A waiting duplicate checks the
    # finished receipt before starting its own clock or contacting any center.
    with exclusive(directory / "acquisition.lock"):
        if stage == "prepare" and not needs_acquisition(directory):
            return True
        if (
            stage == "prepare"
            and not finished.is_file()
            and previous.is_file()
            and (directory / "selected_channels.tsv").is_file()
        ):
            prior = dict(
                line.split("\t", 1) for line in previous.read_text().splitlines()[1:]
            )
            if (
                prior.get("search_version") == "3"
                and int(prior.get("usable_stations") or 0) > 0
            ):
                status(
                    finished,
                    **prior,
                    release="completed previous search; outstanding providers recorded",
                )
                return True
        resumed = finished.is_file()
        if resumed and receipt_version(read_receipt(finished)) < SEARCH_VERSION:
            forget_auspass_no_data(directory)
        from download_queue import RequestQueue, DownloadRun
        from federated import Cache, wait_for_catalog_service

        queue = RequestQueue()
        # A catalog event waiting for a known IP block has not begun its acquisition.
        # Existing ready station sets above are released even while EarthScope is closed.
        campaign = os.environ.get("RUPTURE_DOWNLOAD_RUN")
        if queue.retired(campaign, "earthscope"):
            print(
                ev["id"],
                "pending: EarthScope returned 429 in this catalog run",
                flush=True,
            )
            return False
        while remaining := max(
            queue.waiting_time("earthscope"), queue.waiting_time("earthscope-preflight")
        ):
            time.sleep(min(remaining, 5.0))
        if not wait_for_catalog_service(
            ROOT.parent / "data/restart/fdsn", queue, campaign
        ):
            print(
                ev["id"],
                "pending: EarthScope is retired for this catalog run",
                flush=True,
            )
            return False

        def new_cache():
            return Cache(
                ROOT.parent / "data/restart/fdsn",
                event=ev["id"],
                run=DownloadRun(ev["id"], queue),
            )

        cache = new_cache()
        try:
            channels = ("HHZ", "BHZ")
            # Compute direct P before the network clock starts. A previously
            # unseen focal depth can take longer than the entire stall allowance.
            if stage == "prepare":
                par = bp_params.event_parameters(ev)
                distance, tt = bp_stack.tt_table(ev["depth"], cache_dir=directory)
            sta, _ = bp_data.find_stations(
                ev, 30, 90, True, channels, directory, cache=cache
            )
            print(ev["id"], len(sta["net"]), "stations identified", flush=True)
            if stage == "inventory":
                cache.write_receipts(directory)
                return True
            totals, _ = bp_data.acquire_in_passes(
                ev, 30, 90, channels, directory, (distance, tt), par["t_end"], new_cache
            )
            fields = dict(
                search_version=SEARCH_VERSION,
                attempt=attempt,
                resumed_after_time_limit=int(resumed),
                waveforms_on_disk=len(list((directory / "waveforms").glob("*.mseed"))),
                **totals,
            )
            # Centers that answered "too many requests" (HTTP 429), for example when
            # EarthScope's daily limit is used up. A later run asks them again.
            limited = [c for c in LIMITED_CENTERS if queue.retired(campaign, c)]
            fields["limit_reached_at"] = ", ".join(limited) or "none"
            if cache.routing_errors:
                fields["routing_notes"] = " | ".join(
                    dict.fromkeys(cache.routing_errors)
                )
            print(ev["id"], totals, flush=True)
        except Exception as err:
            traceback.print_exc()
            fields = dict(
                search_version=SEARCH_VERSION,
                attempt=attempt,
                coverage="acquisition failed",
                reason=str(err).splitlines()[0][:240],
                earthscope_preflight=cache.preflight or "no live request",
                **cache.run.receipt(),
            )
            cache.write_receipts(directory)
        fields["utc"] = datetime.now(timezone.utc).isoformat()
        status(previous, **fields)
        # A search that failed before requesting stations does not replace the
        # receipt of one that finished. needs_acquisition() still repeats it.
        failed = fields["coverage"] == "acquisition failed"
        if stage == "prepare" and not (
            failed and finished.is_file()
            and read_receipt(finished).get("coverage") != "acquisition failed"
        ):
            status(finished, **fields)
        return fields["coverage"] != "acquisition failed"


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
        coverage = {}
        if mode != "snapshot":
            with (src / "acquisition.tsv").open() as handle:
                coverage = {
                    r["field"]: r["value"]
                    for r in csv.DictReader(handle, delimiter="\t")
                }
            # A federated search can fail after a previous attempt left usable
            # P records on disk. The receipt describes that HTTP attempt. Give
            # locally matched waveform/response pairs to the ordinary QC code.
            download_failed = coverage.get("coverage") == "acquisition failed"
            reported_empty = coverage.get("usable_stations") == "0"
            cached_pair = (download_failed or reported_empty) and any(
                (src / "stations" / (trace.stem + ".xml")).is_file()
                for trace in (src / "waveforms").glob("*.mseed")
            )
            if download_failed and not cached_pair:
                status(
                    report,
                    event=case,
                    state="acquisition failed",
                    reason=coverage.get("reason", "See the event acquisition receipt."),
                )
                return False
            if (
                reported_empty and not cached_pair
                and coverage.get("coverage") == "provider failures outstanding"
            ):
                status(
                    report,
                    event=case,
                    state="provider-limited acquisition",
                    reason="No usable records in hand when the bounded search ended. See acquisition.tsv.",
                )
                return True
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
            "source_time_colors.py",
            "p_wave_sections.py",
            "movie_frames.py",
            "bp_stack.py",
            "imaging_options.py",
            "sebp.py",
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
        with (ROOT / "catalog/array_alignment.tsv").open() as rules:
            for rule in csv.DictReader(rules, delimiter="\t"):
                if rule["event"] == case:
                    stamp.update(repr(sorted(rule.items())).encode())
        if mode == "backprojection":
            # A newly tested station correction can change the source locations without
            # changing the mainshock seismograms. Include the measured or published
            # coefficients, tested passband and withheld-location evidence in the receipt.
            from sebp import EUROPEAN_TRANSFERS

            fitted = ROOT.parent / "data/calibrations" / case
            tables = sorted(fitted.glob("*/sebp.tsv"))
            inputs = [p for table in tables for p in (table, table.parent / "band.tsv", table.parent / "withheld.tsv")]
            for (name, array), study in EUROPEAN_TRANSFERS.items():
                if name == case:
                    folder = ROOT / "validation/sebp"
                    inputs.extend([folder / f"{study}_Europe_transfer_SEBP.tsv", folder / f"{study}_Europe_withheld.tsv"])
            for path in inputs:
                if path.is_file():
                    stamp.update(f"{path.parent.name}/{path.name}".encode())
                    stamp.update(path.read_bytes())
        digest = stamp.hexdigest()
        edition_start = ROOT / ".status/native-catalog-rerun"
        if (
            report.exists()
            and (mode == "snapshot" or not edition_start.exists()
                 or report.stat().st_mtime_ns >= edition_start.stat().st_mtime_ns)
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
            if mode == "backprojection":
                command.extend(["-discard-plot-files", "-narrays", "72", "--auto-sebp-dir", str(ROOT.parent / "data/calibrations")])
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
                if inadequate and coverage.get("coverage") in {"provider failures outstanding", "acquisition failed"}:
                    state = "provider-limited acquisition"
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
                products = json.loads(
                    (results / case / "render-state.json").read_text()
                )
                params = products["par"]
                settings = {
                    "bp_stacking_root": params["nroot"],
                    "waveform_sample_hz": params["sample_rate"],
                    "trace_delay_method": params.get("sampling", "interpolated"),
                }
                if "station_min_spacing_km" in params:
                    settings["station_min_spacing_km"] = params[
                        "station_min_spacing_km"
                    ]
                if "beam_period_fraction" in params:
                    settings["beam_period_fraction"] = params["beam_period_fraction"]
                    settings["regional_beam_interval_s"] = params["dt_beam"]
                    if "dt_beam_global" in params:
                        settings["global_beam_interval_s"] = params["dt_beam_global"]
            if mode != "snapshot" and cached_pair:
                settings["download_receipt"] = coverage.get("coverage", "")
                settings["waveform_source"] = "waveforms and responses present before this run"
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
        return state in ("imaged", "no usable array", "provider-limited acquisition")


def main():
    sys.path.insert(0, str(ROOT))
    from resource_monitoring.common import nice_catalog_work
    nice_catalog_work()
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
    p.add_argument(
        "--guard-events",
        action="store_true",
        help="on the shared reporting host, reserve CPU and RAM for each ready event",
    )
    p.add_argument(
        "--adaptive-cpus",
        action="store_true",
        help="give a ready BP event up to four CPUs when few earthquakes await imaging",
    )
    args = p.parse_args()
    if args.stage in ("inventory", "prepare"):
        from uuid import uuid4

        os.environ.setdefault("RUPTURE_DOWNLOAD_RUN", uuid4().hex)
    if args.adaptive_cpus and args.cpus_per_event > 4:
        p.error("Choose one to four CPUs per event with --adaptive-cpus")
    if args.adaptive_cpus and not args.guard_events:
        p.error("--adaptive-cpus requires --guard-events")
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

        success = run_ready_events(
            rows,
            CACHE,
            args.workers,
            args.cpus_per_event,
            args.wait,
            adaptive=args.adaptive_cpus,
        )
        raise SystemExit(0 if success else 1)
    if (
        args.stage == "backprojection"
        and len(rows) == 1
        and not args.wait
        and (CACHE / rows[0]["event_name"] / "acquisition.tsv").exists()
    ):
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
    elif args.workers == 1 or len(rows) == 1:
        ok = [prepare((row, args.stage, 1)) for row in rows]
    else:
        # A fresh process for each earthquake releases ObsPy memory and picks up
        # code updates without interrupting the other events' acquisition budgets.
        if args.stage == "prepare":
            # New earthquakes, and earthquakes whose last search ran out of time.
            rows = [row for row in rows if needs_acquisition(CACHE / row["event_name"])]

        def acquire_one(row):
            return (
                subprocess.run(
                    [
                        sys.executable,
                        __file__,
                        "--stage",
                        args.stage,
                        "--set",
                        "all",
                        "--event",
                        row["event_name"],
                    ]
                ).returncode
                == 0
            )

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            ok = list(pool.map(acquire_one, rows))
    raise SystemExit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
