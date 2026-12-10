#!/usr/bin/env python3
"""Prepare the catalog's direct-P tables locally while other events await observations.

Direct P in iasp91 depends on focal depth and epicentral distance. Events at
the same catalog depth use the same travel time at every tabulated distance.
Link existing tables where the depths match exactly. Compute each new depth
once with the ordinary backprojection routine. This stage makes no HTTP calls.
"""

import argparse
import csv
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import bp_stack

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / "data/backprojection"


def prepare_depth(group):
    depth, names = group
    filename = f"tt_direct_P_iasp91_depth{depth:.4f}km.txt"
    targets = [CACHE / name / filename for name in names]
    source = next((path for path in targets if path.is_file()), None)
    calculated = source is None
    if calculated:
        source = targets[0]
        bp_stack.tt_table(depth, cache_dir=source.parent)
    added = 0
    for path in targets:
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(source, path)
            added += 1
        except FileExistsError:
            # A catalog acquisition may have finished the same table.
            pass
    return int(calculated), added


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Choose a positive number of workers")
    groups = defaultdict(list)
    with (ROOT / "catalog/events.csv").open() as src:
        for row in csv.DictReader(src):
            groups[float(row["depth_km"])].append(row["event_name"])
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        counts = list(pool.map(prepare_depth, groups.items()))
    print(
        f"{len(groups)} exact focal depths, {sum(c for c, _ in counts)} newly calculated, "
        f"{sum(n for _, n in counts)} reused for other events"
    )
