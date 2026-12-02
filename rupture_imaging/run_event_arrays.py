"""Acquire, align and image the public P-wave observations for one reference earthquake.

Each 45-degree receiving sector and the worldwide lower-frequency GSN get
separate images. If an array has too few continuous, coherent stations,
record the reason and continue with the other azimuths. Private caches can
be reused on a second run. Completed results keep their input and output.
"""

import argparse
import csv
import os
import tempfile
import time
from pathlib import Path

from .acquire_arrays import acquire
from .fdsn import Cache, exclusive
from .image_event import image_event, write_table
from .locate_competing_sources import competing_peaks
from .publish_reference_inputs import publish as input_ledger
from .plot_reference_event import render
from .prepare_seismograms import prepare
from .reference_events import CASES


def origin_for(case, catalog):
    with catalog.open() as f:
        row = next(r for r in csv.DictReader(f) if r["reference"] == case)
    event = {
        "Time": row["utc"],
        "Latitude": row["lat"],
        "Longitude": row["lon"],
        "Depth": row["depth_km"],
        "Region": CASES[case][0],
        "Magnitude": row["mag"],
        "ForeignId": row["id"],
    }
    # Match the archive origin for the two cases with public comparison tables.
    # The catalog ID and magnitude remain separate from this source-time clock.
    if case == "palu":
        event.update(
            Time="2018-09-28T10:02:43Z", Latitude="-0.1781", Longitude="119.8401", Depth="10"
        )
    if case == "tohoku":
        event.update(
            Time="2011-03-11T05:46:23Z", Latitude="38.3215", Longitude="142.3693", Depth="24.4"
        )
    return row["event_name"], event


def run(case, catalog, work, output, workers, sectors=None, staged=False):
    name, event = origin_for(case, catalog)
    requests = work / "sectors" / case
    cache = Cache(work / "fdsn", offline=staged)
    tables = work / "travel-times"
    if not staged:
        if not sectors or any(s != "GSN" for s in sectors):
            acquire(case, event, requests, cache, tables, sectors=sectors)
        if not sectors or "GSN" in sectors:
            acquire(case, event, requests, cache, tables, gsn=True)
    arrays = sectors or sorted(p.name for p in requests.iterdir() if p.is_dir())
    valid_sectors = {f"AZ{az:03d}" for az in range(0, 360, 45)} | {"GSN"}
    if any(a not in valid_sectors for a in arrays):
        raise ValueError("Sectors must be GSN or a 45-degree azimuth such as AZ090")
    completed = 0
    for array in arrays:
        folder = output / name / array
        folder.mkdir(exist_ok=True, parents=True)
        with exclusive(folder / ".array.lock"):
            try:
                manifest = requests / array / "manifest.json"
                if not manifest.is_file():
                    raise ValueError("No waveform receipt for this sector")
                # Stages become visible only after their last output is written.
                # On failure keep exclusions for diagnosis; a retry can proceed.
                for stage, marker in (
                    ("aligned", "aligned.npz"),
                    ("image", "run.txt"),
                    ("figures", "README.md"),
                ):
                    final = folder / stage
                    if (final / marker).is_file():
                        continue
                    with tempfile.TemporaryDirectory(dir=folder) as tmp:
                        workdir = Path(tmp) / stage
                        try:
                            if stage == "aligned":
                                prepare(
                                    event,
                                    array,
                                    [manifest],
                                    cache.root,
                                    tables,
                                    workdir,
                                    CASES[case][1][-1],
                                )
                            elif stage == "image":
                                image_event(
                                    case, folder / "aligned", workdir, workers, tables=tables
                                )
                                competing_peaks(workdir, workdir / "competing-peaks.tsv")
                            else:
                                workdir.mkdir(exist_ok=True)
                                input_ledger([manifest], cache.root, workdir)
                                render(case, folder / "image", folder / "aligned", workdir)
                        except Exception:
                            if workdir.is_dir():
                                workdir.rename(folder / f"{stage}-incomplete-{time.time_ns()}")
                            raise
                        if final.is_dir():
                            final.rename(folder / f"{stage}-incomplete-{time.time_ns()}")
                        workdir.rename(final)
                outcome = (array, "imaged", str((folder / "figures").relative_to(output)))
                completed += 1
            except (ValueError, OSError) as exc:
                outcome = (array, "incomplete", str(exc))
            summary = output / name / "array-outcomes.tsv"
            with exclusive(summary.with_suffix(".lock")):
                previous = {}
                if summary.is_file():
                    with summary.open() as handle:
                        rows = csv.reader(handle, delimiter="\t")
                        next(rows, None)
                        previous = {r[0]: r for r in rows}
                previous[array] = outcome
                staging = summary.with_suffix(".tmp")
                write_table(
                    staging,
                    ("array", "outcome", "figure_directory_or_reason"),
                    [previous[k] for k in sorted(previous)],
                )
                os.replace(staging, summary)
    if not completed:
        raise SystemExit("No array produced an image; see array-outcomes.tsv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("--catalog", type=Path, default=Path("catalog/events.csv"))
    p.add_argument("--work", type=Path, default=Path("../data/restart"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--sectors", nargs="+", help="e.g. AZ090 AZ135 GSN; default all sectors and GSN")
    p.add_argument("--staged", action="store_true", help="use previously downloaded public inputs")
    a = p.parse_args()
    run(a.case, a.catalog, a.work, a.output, a.workers, a.sectors, a.staged)
