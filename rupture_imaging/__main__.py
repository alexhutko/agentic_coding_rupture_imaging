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
from .earthscope import REVISION
from .fdsn import Cache

ARCHIVE = "https://data.earthscope.org/archive/seismology/products/back_projections/events/"
CASES = {
    "palu": ("2018/es-dp-bp_eseid-10953070", "AU"),
    "tohoku": ("2011/es-dp-bp_eseid-3279407", "NA"),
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
    event_path, default_array = CASES[args.case]
    array = args.array or default_array
    output = args.output or Path("../results/restart") / f"{args.case}-{array.lower()}-paired"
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
            "rupture_imaging.earthscope",
            "--root",
            str(root),
            "--movies",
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
        if replay:
            command.extend(("--replay", str(replay)))
        subprocess.run(command, check=True)
    compare(output / "root2", metadata, reference, output / "comparison")


if __name__ == "__main__":
    main()
