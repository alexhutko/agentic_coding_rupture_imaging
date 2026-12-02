"""Run an earthquake backprojection, or reproduce the EarthScope reference for comparison."""

import runpy
import sys

COMMANDS = {
    "power-grids": (
        "publish_power_grids",
        "Export the full observed and injected power cubes as checked, compressed text.",
    ),
    "competing-peaks": (
        "locate_competing_sources",
        "Describe a competing source maximum and its relative power at every time.",
    ),
    "input-ledger": (
        "publish_reference_inputs",
        "Write provider URLs, input checksums and actual recorded UTC intervals.",
    ),
    "event": (
        "run_event_arrays",
        "Run acquisition through figures for multiple receiving arrays of one earthquake.",
    ),
    "acquire": (
        "acquire_arrays",
        "Find BHZ/HHZ stations in every azimuthal sector and fetch the P waveforms.",
    ),
    "prepare": (
        "prepare_seismograms",
        "Remove responses, screen noise, measure relative P delays and thin dense arrays.",
    ),
    "image": (
        "image_event",
        "Backproject one receiver array and test two sources at known positions and times.",
    ),
    "plot": (
        "plot_reference_event",
        "Draw the rupture history, station map, waveforms and source recovery.",
    ),
    "movie": ("animate_source_maps", "Compare receiver arrays on the same source map and clock."),
    "benchmark": (
        "benchmark_backprojection",
        "Time the same source grid with the requested number of CPU workers.",
    ),
    "earthscope-reference": (
        "reproduce_archive_product",
        "Run the published program on frozen inputs for an independent comparison.",
    ),
}


def main():
    if len(sys.argv) == 1 or sys.argv[1] in ("--help", "-h"):
        print(__doc__ + "\n\nUsage: python -m rupture_imaging COMMAND --help\n")
        for command, (_, description) in COMMANDS.items():
            print(f"  {command:22s} {description}")
        return
    command = sys.argv[1]
    if command in COMMANDS:
        sys.argv.pop(1)
        runpy.run_module("rupture_imaging." + COMMANDS[command][0], run_name="__main__")
    elif command in ("palu", "tohoku"):
        # Preserve the two historical archive replay invocations.
        from .reproduce_archive_product import main as reproduce

        reproduce()
    else:
        raise SystemExit(f"Unknown command {command!r}. Run python -m rupture_imaging --help.")


if __name__ == "__main__":
    main()
