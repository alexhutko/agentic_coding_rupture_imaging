"""Run the two reference stacks for one of the staged EarthScope archive cases.

The first run discovers raw public data, records selected inventory and
waveforms, and freezes the exact set of service responses. The linear control
replays that inventory. Grid subsampling, when requested, affects both runs.
"""

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from .archive import stage
from .compare import compare
from .run_earthscope_reference import REVISION
from .fdsn import Cache
from .figures import collect_figures
from .paired_images import render_pair

ARCHIVE = "https://data.earthscope.org/archive/seismology/products/back_projections/events/"
CASES = {
    "palu": ("2018/es-dp-bp_eseid-10953070", "AU", "2018_09_28_M7.5_Palu_us1000h3p4"),
    "tohoku": (
        "2011/es-dp-bp_eseid-3279407",
        "NA",
        "2011_03_11_M9.1_Tohoku_official20110311054624120_30",
    ),
}
SOURCE = "https://github.com/iris-edu/backprojection.git"


def checkout(path):
    """Stage the pinned upstream commit atomically. Keep any existing checkout intact."""
    if path.is_dir():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        repo = Path(work) / "upstream"
        subprocess.run(["git", "clone", "--quiet", SOURCE, str(repo)], check=True)
        subprocess.run(
            ["git", "-C", str(repo), "checkout", "--quiet", "--detach", REVISION], check=True
        )
        try:
            repo.rename(path)
        except OSError:
            if not path.is_dir():
                raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument(
        "--array",
        choices=("AU", "EU", "NA", "GSN"),
        help="default: the reference array for the event",
    )
    p.add_argument("--data-dir", type=Path, default=Path("../data/restart"))
    p.add_argument(
        "--upstream", type=Path, default=Path("../data/upstream/earthscope-backprojection")
    )
    p.add_argument("--output", type=Path, help="a new directory; refuses to overwrite")
    p.add_argument("--grid-factor", type=int, default=1)
    p.add_argument("--replay", type=Path, help="use a frozen input manifest for both stacks")
    args = p.parse_args()
    if args.grid_factor < 1:
        p.error("Grid factor must be positive")
    event_path, default_array, event_directory = CASES[args.case]
    array = args.array or default_array
    output = args.output or Path("../results/restart") / event_directory / "bp" / array
    if output.exists():
        p.error(f"Output already exists: {output}")
    checkout(args.upstream)
    archive = args.data_dir / "reference" / args.case
    cache = args.data_dir / "fdsn"
    reference = stage(ARCHIVE + event_path, array, archive, Cache(cache))
    output.mkdir(parents=True, exist_ok=False)
    metadata = archive / "meta_data.json"
    for root, name in [(2, "root2"), (1, "linear")]:
        replay = args.replay if root == 2 else output / "root2" / "manifest.json"
        command = [
            sys.executable,
            "-m",
            "rupture_imaging.run_earthscope_reference",
            "--root",
            str(root),
            "--output",
            str(output / name),
            "--cache",
            str(cache),
            "--event-metadata",
            str(metadata),
            "--grid-factor",
            str(args.grid_factor),
            "--array",
            array,
            "--upstream",
            str(args.upstream),
        ]
        if root == 2:
            command.append("--movies")
        else:
            command.extend(("--linear-power-before-averaging", "--numeric-only"))
        if replay:
            command.extend(("--replay", str(replay)))
        subprocess.run(command, check=True)
        # Treat each native filtered, station-weighted synthetic as data to
        # verify the point-source response through the observed signal path.
        control = command.copy()
        if "--movies" in control:
            control.remove("--movies")
        if "--numeric-only" not in control:
            control.append("--numeric-only")
        control[control.index("--output") + 1] = str(output / (name + "-point-source"))
        if "--replay" in control:
            control[control.index("--replay") + 1] = str(output / "root2" / "manifest.json")
        else:
            control.extend(("--replay", str(output / "root2" / "manifest.json")))
        control.append("--weighted-point-source-control")
        subprocess.run(control, check=True)
    compare(output / "root2", metadata, reference, output / "comparison")
    render_pair(
        output / "root2",
        output / "linear",
        output / "root2-point-source",
        output / "linear-point-source",
        reference,
        output / "paired",
    )
    collect_figures(output, args.case + "-" + array.lower(), reference)


if __name__ == "__main__":
    main()
