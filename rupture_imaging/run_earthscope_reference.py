"""Reproduce a published EarthScope image or export its aligned seismograms.

Read the event origin, select vertical channels in the requested receiver
array, and supply the original program with the waveform and instrument
response for each channel. EarthScope removes the response and aligns the
first P waves. At that point --export-aligned writes the actual station traces
on a common source-time clock and exits. Otherwise EarthScope calculates its
own image. The project's independent calculation is in backprojection.py.
"""

import argparse
import hashlib
import json
import runpy
import subprocess
import sys
import time
from contextlib import ExitStack, redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from .fdsn import Cache, Federation, atomic, read_fixed_inputs
from .observations import save_receivers
from .products import save_power, validate_products, validate_table
from .run_summary import process_usage, summary

REVISION = "f435643bb1be3387d273dae7b6e7ba22bca16eb2"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="a new directory for this run")
    parser.add_argument(
        "--event-metadata",
        required=True,
        type=Path,
        help="EarthScope product meta_data.json",
    )
    parser.add_argument("--array", choices=["AU", "EU", "NA", "GSN"], required=True)
    parser.add_argument(
        "--grid-factor",
        type=int,
        default=1,
        help="upstream default 1; larger gives a coarser diagnostic grid",
    )
    parser.add_argument("--root", type=int, choices=(1, 2), default=2)
    parser.add_argument(
        "--movies",
        action="store_true",
        help="upstream option enables movies and the point-source calculation together",
    )
    parser.add_argument(
        "--offline", action="store_true", help="use only cached native FDSN responses"
    )
    parser.add_argument(
        "--replay",
        type=Path,
        help="replay the exact HTTP outcomes recorded by an earlier run",
    )
    parser.add_argument(
        "--weighted-point-source-control",
        action="store_true",
        help="pass each receiver's own native synthetic to the observed-data arm; run separately from data",
    )
    parser.add_argument(
        "--native-witness",
        action="store_true",
        help="independent observed-data check: execute upstream with no scientific-function wrappers",
    )
    parser.add_argument(
        "--max-mccc-seconds",
        type=float,
        help="controlled onset test: cap the native candidate window lengths at this duration",
    )
    parser.add_argument(
        "--exclude-receiver",
        metavar="NET.STA.LOC.CHA",
        help="withhold this one receiver after waveform QC, before solving MCCC and station weights",
    )
    parser.add_argument(
        "--linear-power-before-averaging",
        action="store_true",
        help="linear control: square the coherent sum before Hann averaging, retaining beam power",
    )
    parser.add_argument(
        "--numeric-only",
        action="store_true",
        help="finish after the native peak table and cube, before upstream graphics",
    )
    parser.add_argument(
        "--export-aligned",
        action="store_true",
        help="save the weighted P-aligned samples immediately before native stacking",
    )
    args = parser.parse_args()
    if args.export_aligned and (
        args.movies or args.native_witness or args.weighted_point_source_control
    ):
        parser.error("Export the observed aligned records in a separate run")
    if args.linear_power_before_averaging and args.root != 1:
        parser.error("Linear beam power requires root 1")
    if args.numeric_only and (args.movies or args.native_witness):
        parser.error("Numeric-only runs produce diagnostic grids without native movies")
    if args.max_mccc_seconds is not None and not 0 < args.max_mccc_seconds:
        parser.error("The maximum MCCC window must be positive")
    if args.native_witness and (
        args.movies
        or args.weighted_point_source_control
        or args.exclude_receiver
        or args.max_mccc_seconds
        or args.linear_power_before_averaging
    ):
        parser.error("Run the independent native witness on observed data without synthetics")
    if args.weighted_point_source_control and args.movies:
        parser.error("The weighted point-source control is a numeric sensitivity test")
    if args.grid_factor < 1:
        parser.error("grid factor must be a positive integer")
    upstream = args.upstream.resolve()
    rev = subprocess.check_output(
        ["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True
    ).strip()
    dirty = subprocess.check_output(
        ["git", "-C", str(upstream), "status", "--porcelain", "--untracked-files=no"],
        text=True,
    )
    if rev != REVISION or dirty:
        raise ValueError("Use a clean upstream checkout at " + REVISION)
    event = json.loads(args.event_metadata.read_text())["BackProjection"]["Event"]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path[:0] = [str(upstream / "param"), str(upstream / "lib")]
    import back_projection_param as parameters

    snapshot = read_fixed_inputs(args.replay) if args.replay else None
    cache = Cache(args.cache.resolve(), args.offline or snapshot is not None, snapshot)
    federation = Federation(cache)
    for name in ("image", "log", "video", "data", "scratch", "metadata", "xml"):
        path = output / name
        path.mkdir()
        setattr(parameters, name + "_dir", str(path))
    parameters.eq_max_radius = 90.0
    parameters.eq_min_radius = 30.0
    parameters.stacking_root = float(args.root)
    if args.max_mccc_seconds is not None:
        parameters.xcorr_window = sorted(
            {min(x, args.max_mccc_seconds) for x in parameters.xcorr_window}
        )
    parameters.channel_order = {"BHZ": 1, "HHZ": 2}
    parameters.request_channel = "BHZ,HHZ"
    # The library imports this dictionary by reference at module initialization.
    from importlib.metadata import version

    import back_projection_lib as science

    script = upstream / "src" / "back_projection_r2.py"
    argv = [
        str(script),
        "-l",
        "-n",
        args.array,
        "-m",
        event["Magnitude"],
        "-x",
        event["Longitude"],
        "-y",
        event["Latitude"],
        "-z",
        event["Depth"],
        "-t",
        event["Time"],
        "-f",
        str(args.grid_factor),
        "-s",
        "true",
        "-a",
        str(args.movies).lower(),
    ]
    started = time.monotonic()
    manifest = dict(
        upstream=rev,
        driver_files_sha256={
            name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
            for name in (
                "run_earthscope_reference.py",
                "fdsn.py",
                "observations.py",
                "products.py",
                "figures.py",
            )
        },
        event=event,
        array=args.array,
        root=args.root,
        grid_factor=args.grid_factor,
        mccc_candidates_s=parameters.xcorr_window,
        excluded_receiver_before_mccc=args.exclude_receiver,
        movies=args.movies,
        numeric_only=args.numeric_only,
        power_order="square_then_average" if args.linear_power_before_averaging else "native",
        native_witness=args.native_witness,
        input_type="weighted_point_source" if args.weighted_point_source_control else "observed",
        channels=["BHZ", "HHZ"],
        distance_deg=[30, 90],
        event_metadata_sha256=hashlib.sha256(args.event_metadata.read_bytes()).hexdigest(),
        started_utc=datetime.now(UTC).isoformat(),
    )
    # Run their CLI in this interpreter so its ObsPy network calls can use paced
    # bulk data and epoch-matched responses. Keep the scientific source unmodified.
    manifest["packages"] = {
        name: version(name)
        for name in (
            "obspy",
            "numpy",
            "scipy",
            "matplotlib",
            "basemap",
            "basemap-data-hires",
        )
    }
    import matplotlib as mpl
    from matplotlib.axes import Axes

    native_trim = science.trace_trimmer
    originals = {}

    def observed_trim(trace, *args, **kwargs):
        trimmed = native_trim(trace, *args, **kwargs)
        originals[id(trimmed)] = trace
        return trimmed

    # The pinned script takes the Nth power, smooths twice, and finally
    # squares the smoothed beams. Only the last operation yields beam power.
    native_hann, native_root = science.hann, science.stack_root
    last_smoothing_finished = False

    def observed_hann(*args, **kwargs):
        nonlocal last_smoothing_finished
        result = native_hann(*args, **kwargs)
        last_smoothing_finished = "resamp" in kwargs
        return result

    def observed_root(data, synthetic, exponent, **kwargs):
        # In the optional linear-power control, form b(t)^2 from the signed
        # coherent sum b(t) before averaging. The second call is identity:
        # the two native Hann averages already return power. Do not square it again.
        if args.linear_power_before_averaging:
            exponent = 1 if last_smoothing_finished else 2
        result = native_root(data, synthetic, exponent, **kwargs)
        if last_smoothing_finished:
            save_power(output, *result)
        return result

    native_stack = science.stacker

    native_mccc = science.find_optimal_mccc_window

    def mccc_without_receiver(origin, traces, *values, **options):
        # Replay the same raw inputs and preceding QC. Remove one specified
        # channel, then let EarthScope solve the alignment and density weights
        # again. The upstream final roster therefore records the actual subset.
        kept = {key: r for key, r in traces.items() if r["tr_filter"].id != args.exclude_receiver}
        if len(kept) != len(traces) - 1:
            raise ValueError(f"Expected exactly one QC-passing receiver {args.exclude_receiver}")
        return native_mccc(origin, kept, *values, **options)

    def observed_stack(traces, network, offset, average, origin, *values, **options):
        # The upstream supplies response-corrected, aligned traces with final
        # weights here. Record evidence before the first trial grid point.
        if args.export_aligned:
            from .prepare_seismograms import export_earthscope_records

            count = export_earthscope_records(output, traces, originals, origin, event, network)
            manifest["products"] = {"accepted_stations": count}
            raise NumericProductsReady
        save_receivers(output, traces, origin, event, network, originals)
        if args.weighted_point_source_control:
            # Native gen_synthetics encodes each receiver's actual weight in its
            # pulse. Passing those pulses through the observed-data arm provides
            # an independent check of the array-response arm of this revision.
            pulses = science.gen_synthetics(traces, origin, network, create_synthetics=True)
            traces = {k: {**row, "tr_filter": pulses[k]} for k, row in traces.items()}
        return native_stack(traces, network, offset, average, origin, *values, **options)

    class NumericProductsReady(Exception):
        pass

    import matplotlib.pyplot as plt

    native_figure = plt.figure

    def stop_at_native_graphics(*values, **options):
        # The pinned main program closes its peak table before plotting. Stop
        # at its figure boundary only for an explicitly numeric calibration run.
        # This avoids running an observed-event graphic QC on a synthetic pulse.
        if (output / "data" / "beam-power.npz").is_file() and any(
            (output / "data").glob("*PeakAmps*.txt")
        ):
            raise NumericProductsReady
        return native_figure(*values, **options)

    native_scatter = Axes.scatter

    def scatter(ax, *values, **style):
        # The 2023 upstream calls supply both aliases at four map-marker sites.
        # Matplotlib 3.10 raises on that combination. Preserve the explicit 1 pt outline.
        if "linewidth" in style and "linewidths" in style:
            style.pop("linewidths")
        return native_scatter(ax, *values, **style)

    try:
        with (
            (output / "upstream.log").open("w", buffering=1) as log,
            redirect_stdout(log),
            mpl.rc_context({"lines.scale_dashes": False}),
            ExitStack() as observers,
            patch.object(science, "get_fedcatalog_stations", federation.catalog),
            patch.object(science, "get_dc_dataselect_url", federation.service),
            patch("obspy.clients.fdsn.Client", federation.client),
            patch.object(Axes, "scatter", scatter),
            patch.object(sys, "argv", argv),
        ):
            if args.numeric_only:
                observers.enter_context(patch.object(plt, "figure", stop_at_native_graphics))
            if args.exclude_receiver:
                observers.enter_context(
                    patch.object(science, "find_optimal_mccc_window", mccc_without_receiver)
                )
            if not args.native_witness:
                for name, observer in (
                    ("stacker", observed_stack),
                    ("trace_trimmer", observed_trim),
                    ("hann", observed_hann),
                    ("stack_root", observed_root),
                ):
                    observers.enter_context(patch.object(science, name, observer))
            try:
                runpy.run_path(str(script), run_name="__main__")
            except NumericProductsReady:
                pass
            except SystemExit as exc:
                if exc.code not in (None, 0):
                    raise RuntimeError(f"EarthScope exited {exc.code}; see upstream.log") from exc
        if cache.missing:
            raise RuntimeError(
                f"Incomplete cache replay with {len(cache.missing)} unavailable inputs"
            )
        if args.export_aligned:
            if not (output / "aligned.npz").is_file():
                raise ValueError("No array passed EarthScope waveform selection; see upstream.log")
        elif args.native_witness:
            table = validate_table(output, False)
            manifest["products"] = {
                "peak_frames": len(table),
                "witness": "native data table and native final station file",
            }
        else:
            manifest["products"] = validate_products(
                output, args.movies, native_image=not args.numeric_only
            )
        manifest["status"] = "completed"
    except BaseException as exc:
        manifest["status"] = "failed"
        manifest["error"] = str(exc)
        raise
    finally:
        manifest.update(
            seconds=round(time.monotonic() - started, 3),
            inputs=cache.inputs,
            acquisition_notes=federation.failures,
            control_checks=cache.probes,
        )
        manifest["local_usage"] = process_usage()
        atomic(output / "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode())
        summary(output, manifest, manifest["local_usage"])
    print(output)


if __name__ == "__main__":
    main()
