"""Redraw the station map and radial migration chart from a published event's tables.

This is a presentation change. All three rupture tracks, accepted stations and
measured amplitudes come from the event's archived full-preset comparison.
"""

import argparse
import csv
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, write

sys.path.insert(0, str(REPO / "codes"))
from bp_params import event_place
from comparison_figures import event_station_figure
from review_array_tracks import event_velocity


def overview(row):
    name = row["event_name"]
    out = REPO / "catalog_comparisons" / name[:4] / name / "full"
    page = out / "README.md"
    place = event_place(
        row["utc"],
        name.split("_", 4)[4].removesuffix("_" + row["id"]).replace("_", " "),
    )
    event = dict(
        id=name,
        time=row["utc"],
        place=place,
        mag=float(row["mag"]),
        lat=float(row["lat"]),
        lon=float(row["lon"]),
    )
    arrays = sorted((f.parent.name, f.parent) for f in out.glob("*/*_stations.tsv"))
    if arrays:
        event_station_figure(out, event, arrays)
        event_velocity(out, event, arrays)
    if page.is_file():
        _, remainder = page.read_text().split("\n", 1)
        text = f"# {row['utc'][:10]} · M{event['mag']:.1f} {place}\n" + remainder
        image = f"{name}_rupture_velocity.png"
        if arrays and image not in text:
            location = text.index("\n", text.index("_station_arrays.png)"))
            text = (
                text[:location]
                + f"\n\n![Radial migration for each array and method]({image})"
                + text[location:]
            )
        write(page, text, 0o644)
    return len(arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", help="Frozen catalog ID or directory name")
    args = parser.parse_args()
    with (REPO / "catalog/events.csv").open() as source:
        event = next(
            row
            for row in csv.DictReader(source)
            if args.event in (row["event_name"], row["id"])
        )
    print(event["id"], overview(event), flush=True)
