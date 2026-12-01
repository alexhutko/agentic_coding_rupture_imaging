"""Install completed event products while the caller holds the event's run lock."""
import os
from pathlib import Path

DATA_FIGURES = ["figures/stations.png", "figures/waveforms.png", "figures/stations.csv"]


def link_overviews(figures):
    for filename in ("records.png", "rupture.png"):
        (figures / filename).symlink_to(Path("..") / filename)


def product_bytes(work):
    return sum(p.stat().st_size for p in work.rglob("*") if not p.is_symlink() and p.is_file())


def install_products(work, output):
    # Keep older callers' top-level paths and install the summary completion marker last.
    files = [p for p in work.rglob("*") if p.is_symlink() or p.is_file()]
    for p in sorted(files, key=lambda f: (f.name == "summary.json", f)):
        destination = output / p.relative_to(work)
        destination.parent.mkdir(parents=True, exist_ok=True)
        os.replace(p, destination)
