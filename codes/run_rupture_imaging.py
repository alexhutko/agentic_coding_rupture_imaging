#!/usr/bin/env python3
"""Image one earthquake from public P seismograms. See guides/README.md."""

import math
import argparse
import csv
from datetime import datetime, timezone
from importlib.resources import files
import os
from pathlib import Path
import re
import subprocess
import sys

import bp_params

HERE = Path(__file__).resolve().parent
ALIASES = {
    "gorkha": "us20002926",
    "wharton": "official20120411083836720_20",
    "noto": "us6000m0xl",
    "tohoku": "official20110311054624120_30",
}
# These two tables transfer published aftershock picks to specific European arrays.
CALIBRATIONS = {"us20002926": "Gorkha", "us6000m0xl": "Noto"}


def distributed_file(directory, package, filename):
    path = HERE.parent / directory / filename
    return path if path.is_file() else Path(str(files(package).joinpath(filename)))


def catalog_event(query):
    """Resolve an event ID, unique place name or reviewed reference name."""
    key = {"nias–simeulue": "official20050328160936530_30", "nias-simeulue":"official20050328160936530_30", "kaikōura":"us1000778i", "kaikoura":"us1000778i"}.get(query.casefold(), ALIASES.get(query.casefold(), query)).casefold()
    with bp_params.catalog_file("events.csv").open() as f:
        events = list(csv.DictReader(f))
    for row in events:
        if key and key in {
            row["id"].casefold(),
            row["event_name"].casefold(),
            row["reference"].casefold(),
            *row["aliases"].casefold().split("|"),
        }:
            return row
    matches = [
        r
        for r in events
        if key
        and (
            key in r["event_name"].casefold()
            or key in r["title"].casefold()
            or key in bp_params.event_place(r["utc"],r["title"]).casefold()
        )
    ]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise ValueError(
            "No match in the bundled catalog. Supply --time, --lat, --lon, --depth and --mag."
        )
    choices = ", ".join(f"{r['utc'][:10]} {r['id']}" for r in matches[:8])
    raise ValueError(
        f"{len(matches)} earthquakes match {query!r}. Choose a catalog ID: {choices}"
    )


def calibration_stations(table, name, array, azimuth):
    """Select just the calibrated array. Keep every measured full channel ID."""
    with table.open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["event_id"] == name]
    labels = {r["array"] for r in rows}
    if azimuth is not None:
        labels = {
            s
            for s in labels
            if re.search(r"_az([0-9.]+)$", s)
            and float(s.rsplit("_az", 1)[1]) == azimuth % 360
        }
    elif array:
        labels = {s for s in labels if s == array or s.startswith(array + "_az")}
    if len(labels) != 1:
        raise ValueError(
            f"Choose one calibrated array for {name}. Available: "
            + (", ".join(sorted({r["array"] for r in rows})) or "none in this table")
        )
    label = labels.pop()
    stations = sorted(r["station"] for r in rows if r["array"] == label)
    if len(stations) != len(set(stations)):
        raise ValueError("Duplicate channel in the calibration table")
    return label, stations


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Image rupture with P-wave arrays or long-period moment tensors.",
        epilog="Example: run_rupture_imaging --method MUSIC --example",
    )
    parser.add_argument(
        "--method",
        type=str.lower,
        choices=("bp", "music", "compare", "cs", "multi-cmt", "wphase"),
        required=True,
        help="BP (N=3), MUSIC, their comparison, CS on the six reference earthquakes, multiple long-period CMTs, or a W-phase magnitude",
    )
    parser.add_argument("--movie", action=argparse.BooleanOptionalAction, default=True,
                        help="write a movie for each method and array (use --no-movie for static figures)")
    parser.add_argument("--preset", choices=("fast", "full"), default="full")
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--example", action="store_true", help="Vanuatu recorded in northeast China, or the published Tohoku array for CS"
    )
    source.add_argument(
        "--event", help="unique catalog ID or name, e.g. Palu, Gorkha or usp000g650"
    )
    parser.add_argument(
        "--name", help="optional output label for a manually entered earthquake"
    )
    parser.add_argument(
        "--time", "-time", "--origin", dest="origin", help="UTC origin time"
    )
    parser.add_argument(
        "--lat",
        "-lat",
        "--latitude",
        dest="latitude",
        type=float,
        help="latitude, north positive",
    )
    parser.add_argument(
        "--lon",
        "-lon",
        "--longitude",
        dest="longitude",
        type=float,
        help="longitude, east positive",
    )
    parser.add_argument("--depth", "-depth", type=float, help="focal depth in km")
    parser.add_argument(
        "--mag",
        "-mag",
        "--magnitude",
        dest="magnitude",
        type=float,
        help="earthquake magnitude",
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument(
        "--array",
        type=lambda s: {"alaska": "Alaska"}.get(s.lower(), s.upper()),
        choices=("NA", "EU", "AU", "Alaska", "JK", "TW", "CAR", "SEA", "WA", "EA", "SA"),
        help="named station region",
    )
    choice.add_argument(
        "--azimuth",
        "-azimuth",
        type=float,
        help="bearing from source to stations, clockwise from north",
    )
    parser.add_argument(
        "--azimuth-width",
        type=float,
        default=25.0,
        help="half-width on either side of the bearing (degrees)",
    )
    parser.add_argument(
        "--corrections",
        choices=("auto", "none", "slowness"),
        help="fast uses ordinary P times. Full automatically uses tested aftershock corrections where available",
    )
    parser.add_argument(
        "--slowness-table",
        "--sebp-table",
        dest="sebp_table",
        type=Path,
        help="station-specific correction TSV; built in for Gorkha and Noto, Europe",
    )
    parser.add_argument(
        "--work", type=Path, default=Path("work"), help="local observations and results"
    )
    parser.add_argument("--maximum-calibrators", type=int, default=12, help="Nearby earthquakes to try for each calibration")
    parser.add_argument("--calibration-stations", type=int, default=100, help="Maximum stations used to locate one calibration earthquake")
    parser.add_argument("--calibrators", choices=("prior","after","both"), default="both",
                        help="search before the mainshock, after it, or both (full preset)")
    parser.add_argument("--calibration-dir", type=Path,
                        help="event and array folders containing measured aftershock calibrations (default WORK/calibrations)")
    parser.add_argument(
        "--out", type=Path, help="write this run into an explicit result directory"
    )
    parser.add_argument(
        "--matrix",
        action="store_true",
        help="compare normalization, density weights and first-P correlation on the same earthquake",
    )
    parser.add_argument("--cpus", type=int, default=1)
    parser.add_argument("--option-media", action="store_true",
                        help="with --matrix, draw paired figures and movies for trace policy, station weights and calibration")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="reuse local observations without a network request",
    )
    parser.add_argument(
        "--end", type=float, help="last source time after origin in seconds"
    )
    parser.add_argument(
        "--trace-policy",
        choices=("bp", "music"),
        help="peak/density or standard-deviation/equal",
    )
    parser.add_argument("--station-weights", choices=("equal", "density"))
    parser.add_argument("--p-band", nargs=2, type=float, metavar=("LOW_HZ", "HIGH_HZ"),
                        help="regional P passband for waveform selection and imaging; global GSN keeps its low band")
    cs_bands = {band.lower(): band for band in ("HF", "LF", "wide", "published-HF", "published-LF")}
    parser.add_argument(
        "--cs-band", choices=cs_bands.values(), type=lambda text: cs_bands.get(text.lower(), text),
        help="Regional comparison band (HF), lower frequencies (LF), or published CS reference band",
    )
    parser.add_argument(
        "--cs-penalty", type=float,
        help="CS damping divided by station count (published value 0.6)",
    )
    parser.add_argument("--cmt-window", choices=("event", "first-hour"),
                        help="use the event benchmark window or stop raw data one hour after origin and fit W phase")
    parser.add_argument(
        "--max-sources",
        type=int,
        metavar="N",
        help="largest number of subevents to test (multi-CMT)",
    )
    parser.add_argument(
        "--cmt-greens",
        type=Path,
        help="PREM displacement Green functions for multi-CMT",
    )
    parser.add_argument(
        "--cmt-records",
        type=Path,
        help="prepared three-component displacement records for multi-CMT",
    )
    parser.add_argument("--band-policy", choices=("method", "common"),
                        help="reference comparison: study and array passbands, or the same band for all three P methods")
    parser.add_argument(
        "--all-methods",
        action="store_true",
        help="compare BP, MUSIC, CS and multi-CMT on one of the six common earthquakes",
    )
    parser.add_argument(
        "--from-results",
        type=Path,
        help="redraw the four-method comparison from a downloaded reference checkout",
    )
    parser.add_argument("--gsn-polarity",choices=("allow","recorded"),default="allow",help="Allow reversed first P or retain recorded GSN signs")
    parser.add_argument("--gsn-max-lag",type=float,help="Maximum first-pass GSN shift in seconds")
    parser.add_argument("--bp-root-comparison",action="store_true",help="Compare roots 1, 2 and 3 on the selected station sets")
    parser.add_argument("--minutes", type=int, choices=(20,30,45), nargs="+", help="Elapsed data windows for the W-phase magnitude")
    parser.add_argument("--movie-zoom-padding", type=float, default=.5, help="Fractional margin around the observed source tracks")
    args = parser.parse_args(argv)
    if not math.isfinite(args.movie_zoom_padding) or args.movie_zoom_padding < 0:
        parser.error("Choose a finite, nonnegative fractional movie margin")
    if args.bp_root_comparison and args.method!="compare":
        parser.error("Use --method compare with --bp-root-comparison")
    if args.minutes and args.method!="wphase":
        parser.error("--minutes specifies a W-phase data window")
    if args.method=="wphase":
        from wphase_magnitude import run_event
        if not (args.event or args.example):
            parser.error("Supply an event name or ID, or use --example")
        event=catalog_event(args.event or "Tohoku")
        cutoffs = args.minutes or ((20,) if args.preset == "fast" else (45,))
        dest=run_event(event,args.work.resolve(),cutoffs,args.offline)
        print(dest/"magnitudes.tsv")
        return
    if args.p_band and (not 0 < args.p_band[0] < args.p_band[1] or args.method == "multi-cmt" or args.all_methods):
        parser.error("Choose two increasing positive corners for a regional P-array run")
    if args.band_policy and not args.all_methods:
        parser.error("Use --band-policy with --method compare --all-methods")
    if args.from_results and not args.all_methods:
        parser.error("Use --from-results with --method compare --all-methods")
    if args.all_methods:
        if args.method != "compare":
            parser.error("Use --all-methods with --method compare")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = str(args.cpus)
        from compare_cmt_arrays import suite_command

        return suite_command(args, parser)
    if args.method != "multi-cmt" and (
        args.max_sources or args.cmt_greens or args.cmt_records or args.cmt_window
    ):
        parser.error("Use CMT options with --method multi-cmt")
    if args.method == "multi-cmt":
        if args.cpus < 1:
            parser.error("Choose at least one CPU")
        if any(
            (
                args.array,
                args.azimuth is not None,
                args.corrections,
                args.sebp_table,
                args.matrix,
                args.option_media,
                args.station_weights,
                args.trace_policy,
                args.cs_band,
                args.cs_penalty is not None,
                args.end is not None,
            )
        ):
            parser.error(
                "Multi-CMT fits three-component long-period displacement from stations around the earthquake. Use P-array options with BP, MUSIC or CS."
            )
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = str(args.cpus)
        from run_multi_cmt import execute, reference_event

        coordinates = (
            args.origin,
            args.latitude,
            args.longitude,
            args.depth,
            args.magnitude,
        )
        if args.example or args.event:
            if any(k is not None for k in coordinates) or args.name:
                parser.error("Choose a catalog event or enter an origin")
            try:
                event = reference_event("Wharton" if args.example else args.event)
            except ValueError as exc:
                parser.error(str(exc))
        else:
            if any(k is None for k in coordinates):
                parser.error(
                    "Supply --event, --example, or the origin, latitude, longitude, depth and magnitude"
                )
            from obspy import UTCDateTime

            try:
                origin = UTCDateTime(args.origin)
            except (ValueError, TypeError) as exc:
                parser.error(str(exc))
            if not (
                -89 < args.latitude < 89
                and -180 <= args.longitude <= 180
                and 0 <= args.depth <= 700
                and 0 < args.magnitude < 11
            ):
                parser.error("Check latitude, longitude, depth and magnitude")
            name = args.name or origin.strftime("%Y%m%dT%H%M%S")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
                parser.error("Choose a plain event name")
            event = dict(
                id=name,
                event_name=name,
                utc=str(origin),
                lat=args.latitude,
                lon=args.longitude,
                depth_km=args.depth,
                mag=args.magnitude,
            )
        dest = (
            args.out
            or args.work / "results" / event["event_name"] / args.preset / "multi-cmt"
        )
        if args.cmt_window == "first-hour" and not args.out:
            dest /= "first-hour"
        execute(
            event,
            args.work,
            dest,
            args.preset,
            args.max_sources,
            args.movie,
            args.offline,
            args.cmt_greens,
            args.cmt_records,
            window=args.cmt_window,
        )
        print(dest)
        return 0
    if args.method == "cs":
        if args.cpus < 1:
            parser.error("Choose at least one CPU")
        for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
            os.environ[name] = str(args.cpus)
        from run_CS import suite_command
        from cs_records import CASES

        reference = None
        if args.event:
            try:
                event_id = catalog_event(args.event)["event_name"]
                reference = next((tag for tag, case in CASES.items() if case[0] == event_id), None)
            except ValueError:
                pass  # Let the ordinary catalog lookup report an ambiguous or unknown event.
        if args.example:
            reference = "Tohoku"
        archived_array = reference and (not args.array or any(
            a.split("_")[0] == {"Alaska": "AK"}.get(args.array, args.array) for a in CASES[reference][3]))
        if (archived_array and not args.p_band and args.corrections in (None, "none", "auto")
                and not args.sebp_table
                and (args.azimuth is None or args.cs_band)):
            return suite_command(args, parser)
        if args.example:
            args.example, args.event = False, "Tohoku"
    if args.cs_band:
        parser.error("Named study bands use the CS reference arrays. Use --p-band LOW HIGH for other arrays.")
    if args.cs_penalty is not None and (args.method not in ("cs", "compare") or not 0 < args.cs_penalty < 1):
        parser.error("Use a CS penalty between zero and one with CS or Compare")
    if args.matrix and args.method != "compare":
        parser.error("Use --matrix with --method compare.")
    if args.option_media and (not args.matrix or args.trace_policy == "music" or args.station_weights == "equal"):
        parser.error("Use --option-media with --method compare --matrix --trace-policy bp.")
    params = (args.origin, args.latitude, args.longitude, args.depth, args.magnitude)
    if (args.example or args.event) and (
        any(x is not None for x in params) or args.name
    ):
        parser.error("Choose --example, --event, or your own source parameters.")
    row = None
    if args.example:
        name, time, lat, lon, depth, mag = (
            "Vanuatu",
            "2009-10-07T22:03:14.47",
            -13.006,
            166.510,
            45.0,
            7.7,
        )
    elif args.event:
        try:
            row = catalog_event(args.event)
        except ValueError as exc:
            parser.error(str(exc))
        name, time = row["event_name"], row["utc"]
        lat, lon, depth, mag = (
            float(row[key]) for key in ("lat", "lon", "depth_km", "mag")
        )
    else:
        if any(x is None for x in params):
            parser.error(
                "Give --example, --event, or --time --lat --lon --depth --mag."
            )
        time, lat, lon, depth, mag = params
        try:
            utc = datetime.fromisoformat(time)
            utc = (
                utc.replace(tzinfo=timezone.utc)
                if utc.tzinfo is None
                else utc.astimezone(timezone.utc)
            )
        except ValueError:
            parser.error("Use an ISO origin time such as 2008-05-12T06:28:01.57Z.")
        time = utc.isoformat()
        name = args.name or utc.strftime("%Y%m%dT%H%M%S") + f"_M{mag:g}"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
        parser.error("Use letters, numbers, hyphens or underscores in the event name")
    if not (
        -80 <= lat <= 80 and -180 <= lon <= 180 and 0 <= depth <= 700 and 0 < mag < 11
    ):
        parser.error("Check latitude, longitude, focal depth (km) and magnitude")
    if args.cpus < 1 or args.end is not None and args.end <= 0:
        parser.error("CPU count and duration must be positive")
    if (
        args.azimuth is not None
        and not 0 <= args.azimuth <= 360
        or not 0 < args.azimuth_width <= 180
    ):
        parser.error(
            "Azimuth is 0–360°, with a half-width greater than 0° and at most 180°."
        )
    fast = args.preset == "fast"
    if fast and (args.corrections in {"auto", "slowness"} or args.sebp_table):
        parser.error("Aftershock calibration requires --preset full. Fast always uses ordinary P times.")
    if args.sebp_table and args.corrections == "auto":
        parser.error("Choose --slowness-table for one array or --corrections auto for all arrays.")
    automatic = not fast and not args.sebp_table and args.corrections in (None, "auto")
    calibration_dir = (args.calibration_dir or args.work / "calibrations").resolve()
    if args.calibrators != "both":
        if not automatic:
            parser.error("Use --calibrators with full automatic calibration")
        calibration_dir /= args.calibrators
    corrected = args.corrections == "slowness" or (
        args.corrections is None and bool(args.sebp_table)
    )
    table = args.sebp_table
    if corrected and not table:
        builtin = CALIBRATIONS.get(row["id"] if row else None)
        if not builtin:
            parser.error(
                "Supply --slowness-table with aftershock coefficients for this earthquake and array."
            )
        table = distributed_file(
            "validation/sebp",
            "rupture_imaging_calibrations",
            builtin + "_Europe_transfer_SEBP.tsv",
        )
    calibrated = []
    if table:
        if not table.is_file():
            parser.error(f"Missing slowness table: {table}")
        try:
            label, calibrated = calibration_stations(
                table, name, args.array, args.azimuth
            )
        except (ValueError, KeyError) as exc:
            parser.error(str(exc))
        if "_az" in label:
            args.azimuth = float(label.rsplit("_az", 1)[1])
            args.array = None
        elif label in {"NA", "EU", "AU", "Alaska", "JK", "TW", "CAR", "SEA", "WA", "EA", "SA"}:
            args.array = label
        else:
            parser.error(
                "The calibration array must name a supported region or use REGION_azNNN."
            )
    cache = args.work.resolve() / "data/backprojection" / name
    dest = args.work.resolve() / "results" / name / args.preset / args.method
    if args.azimuth is not None:
        dest /= f"az{args.azimuth % 360:g}_width{args.azimuth_width:g}"
    elif args.array:
        dest /= args.array
    if table:
        dest /= "slowness" if corrected else "uncorrected-matched"
    elif not fast and args.corrections == "none":
        dest /= "uncorrected"
    if args.trace_policy or args.station_weights:
        dest /= "-".join(x for x in (args.trace_policy, args.station_weights) if x)
    if args.p_band:
        dest /= f"{args.p_band[0]:g}-{args.p_band[1]:g}Hz"
    if args.cs_penalty is not None:
        dest /= f"cs-penalty-{args.cs_penalty:g}"
    if args.matrix:
        dest /= "station-treatments"
    if args.out:
        dest = args.out.resolve()
    dest.mkdir(exist_ok=True, parents=True)
    cache.mkdir(exist_ok=True, parents=True)
    # A frozen federated roster makes the tutorial reproducible across dates. For a
    # new earthquake run_BP always queries the full 30–90 degree annulus.
    identity = cache / "input-event.tsv"
    values = (
        "\t".join(
            map(
                str,
                (
                    time,
                    lat,
                    lon,
                    depth,
                    mag,
                    "tutorial" if args.example else "federated",
                ),
            )
        )
        + "\n"
    )
    from federated import exclusive, atomic
    with exclusive(cache / "input-event.lock"):
        if identity.is_file() and identity.read_text() != values:
            parser.error("This label already has a different origin or roster in --work")
        if not identity.is_file():
            atomic(identity, values.encode())
    if args.example:
        routes = distributed_file(
            "examples", "rupture_imaging_examples", "Vanuatu_routes.tsv"
        ).read_bytes()
        atomic(cache / "federated_channels.tsv", routes)
        # The frozen route table contains all routes advertised for the tutorial sites.
        atomic(cache / "alternative_routes.tsv", routes.splitlines(keepends=True)[0])
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        NUMBA_NUM_THREADS=str(args.cpus),
    )
    policy = args.trace_policy or "bp"
    shared = ["--trace-policy", policy]
    if args.calibrators != "both":
        shared.append("--measured-calibration-only")
    if args.station_weights:
        shared += ["--station-weights", args.station_weights]
    if corrected:
        shared += ["--sebp-table", str(table.resolve())]
    elif automatic:
        shared += ["--auto-sebp-dir", str(calibration_dir)]
    bp = [
        sys.executable,
        str(HERE / "run_BP.py"),
        "-time",
        time,
        "-lat",
        str(lat),
        "-lon",
        str(lon),
        "-depth",
        str(depth),
        "-mag",
        str(mag),
        "-id",
        name,
        "-cachedir",
        str(cache.parent),
        "-outdir",
        str(dest),
        "-ncpu",
        str(args.cpus),
        "-arrays",
        args.array or "auto",
        "-gsn-polarity",args.gsn_polarity,
        "-narrays",
        "72",  # one possible center per 5 degrees, stopping after the candidates are exhausted
        "-discard-plot-files",
        "-gridstep",
        str((4 if fast else 2) / 111.195),
        "-beamfraction",
        "0.26",
        *shared,
    ]
    if args.p_band:
        bp += ["-fmin", str(args.p_band[0]), "-fmax", str(args.p_band[1])]
    bp += ["-azwidth", str(args.azimuth_width)]
    if args.gsn_max_lag is not None:
        bp.extend(["-gsn-max-lag",str(args.gsn_max_lag)])
    if args.azimuth is not None:
        bp += ["-azimuth", str(args.azimuth)]
    if calibrated:
        roster = dest / "calibration_stations.tsv"
        roster.write_text("station\n" + "\n".join(calibrated) + "\n")
        bp += ["-station-list", str(roster)]
    if args.end:
        bp += ["-tend", str(args.end)]
    if args.offline:
        bp.append("-prepared")
    if args.array or args.azimuth is not None or calibrated:
        bp.append("-nolf")
    if not args.movie:
        bp.append("-noanim")
    if args.method != "bp" or automatic:
        bp.append("-align-only")
    result = subprocess.run(bp, env=env)
    if result.returncode:
        raise SystemExit(result.returncode)
    if automatic:
        calibrate = [sys.executable, str(HERE / "calibrate_aftershocks.py"), str(dest / name),
                     "--out", str(calibration_dir), "--data-cache", str(args.work.resolve() / "data/restart/fdsn")]
        calibrate += ["--calibrators", args.calibrators, "--maximum-events", str(args.maximum_calibrators),
                      "--maximum-stations", str(args.calibration_stations)]
        if args.offline:
            calibrate.append("--offline")
        subprocess.run(calibrate, env=env, check=True)
        if args.method == "bp":
            # The first pass supplies the accepted channels before selecting a calibration.
            # Reuse the same records and MCCC settings for the full native BP figures.
            science = [part for part in bp if part != "-align-only"]
            if "-prepared" not in science:
                science.append("-prepared")
            subprocess.run(science, env=env, check=True)
    if args.method != "bp":
        scan = [
            sys.executable,
            str(HERE / "compare_imaging.py"),
            name,
            "all",
            "--event-dir",
            str(dest / name),
            "--data-dir",
            str(cache),
            "--out",
            str(dest),
            "--spacing-km",
            "4" if fast else "2",
            "--ref-step",
            "1",
            "--step",
            "1",
            *shared,
        ]
        if args.end:
            scan += ["--end", str(args.end)]
        if args.matrix:
            scan.append("--matrix")
        if args.option_media:
            scan.append("--option-media")
        local_magnitude=args.work.resolve()/"results/wphase"/name/"magnitudes.tsv"
        if local_magnitude.is_file():scan.extend(["--wphase-table",str(local_magnitude)])
        if args.bp_root_comparison:scan.append("--bp-root-comparison")
        scan.extend(["--movie-zoom-padding",str(args.movie_zoom_padding)])
        if not args.movie:
            scan.append("--no-movie")
        if args.method == "music":
            scan.append("--spectral-only")
        elif args.method in ("compare", "cs"):
            scan.append("--include-cs")
            if args.cs_penalty is not None:
                scan += ["--cs-penalty", str(args.cs_penalty)]
        result = subprocess.run(scan, env=env)
        if result.returncode:
            raise SystemExit(result.returncode)
    print(
        "Open the figures and station tables in",
        dest / name if args.method == "bp" else dest,
    )


if __name__ == "__main__":
    main()
