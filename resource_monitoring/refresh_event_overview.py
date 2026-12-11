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
from comparison_figures import by_station_count, event_station_figure
from review_array_tracks import event_velocity


def combination_links(folder):
    image = next(folder.glob("*_equal_and_quality_weighted_arrays.png"), None)
    if image is None:
        return "A combined location requires simultaneous isolated peaks on at least two usable arrays."
    prefix = image.name.removesuffix("_equal_and_quality_weighted_arrays.png")
    return (
        f"![Rupture locations from equal and quality-weighted arrays]({image.name})\n\n"
        f"[Combined tracks]({prefix}_combined_tracks.tsv) · [Array weights]({prefix}_array_support.tsv) · "
        f"[Movie]({prefix}_combined_arrays.mp4) · [Movie with rupture velocity]({prefix}_combined_arrays_velocity.mp4)"
    )


def lead_with_rupture_images(text, name):
    """Put the measured time integrals and migration directly under the event title."""
    suffixes = ("time_integrated.png", "rupture_velocity.png")
    prints = f"[Time-integrated maps (PDF)]({name}_time_integrated.pdf) · [Rupture migration (PDF)]({name}_rupture_velocity.pdf)"
    paragraphs = [p for p in text.strip().split("\n\n") if p != prints
                  and not (p.startswith("![") and any(p.endswith(name+"_"+s+")") for s in suffixes))]
    paragraphs[1:1] = [f"![{label}]({name}_{suffix})" for label, suffix in zip(
        ("Time-integrated rupture images and isolated peaks", "Rupture migration by array"), suffixes)]
    paragraphs.insert(3, prints)
    return "\n\n".join(paragraphs) + "\n"


def published(row):
    """Folder, description and arrays of a published earthquake."""
    name = row["event_name"]
    out = REPO / "catalog_comparisons" / name[:4] / name / "full"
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
    return out, event, by_station_count([(f.parent.name, f.parent) for f in out.glob("*/*_stations.tsv")])


def maps(row, destination=None):
    """Redraw only the maps of all arrays, from the published images and tables."""
    from plot_integrated_comparison import event_integrals

    out, event, arrays = published(row)
    if arrays:
        with next(arrays[0][1].glob("*_settings.tsv")).open() as stream:
            info = {r["quantity"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}
        event_integrals(destination or out, event, arrays, tuple(info["methods"].split(", ")))
    return len(arrays)


def overview(row):
    out, event, arrays = published(row)
    name, place, page = row["event_name"], event["place"], out / "README.md"
    if arrays:
        maps(row)
        event_station_figure(out, event, arrays)
        event_velocity(out, event, arrays)
        from assess_array_quality import combination

        combination(out, event, arrays)
    if page.is_file():
        _, remainder = page.read_text().split("\n", 1)
        text = f"# {row['utc'][:10]} · M{event['mag']:.1f} {place}\n" + remainder
        if arrays:
            text = lead_with_rupture_images(text, name)
        if "## Combined arrays" not in text and len(arrays) >= 2:
            text += "\n## Combined arrays\n\n" + combination_links(out) + "\n"
        wphase = "../../../../guides/wphase/events/" + name + "/README.md"
        if wphase not in text:
            text += (
                f"\n[W-phase magnitude, station coverage and waveform fits]({wphase})\n"
            )
        write(page, text, 0o644)
    return len(arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", nargs="?", help="Frozen catalog ID or directory name")
    parser.add_argument("--maps-only", action="store_true", help="redraw only the maps of all arrays")
    parser.add_argument("--all", action="store_true", help="every published earthquake (with --maps-only)")
    parser.add_argument("--cpus", type=int, default=1)
    args = parser.parse_args()
    if bool(args.event) == args.all or (args.all and not args.maps_only):
        parser.error("Choose one earthquake, or --all --maps-only")
    if args.all:
        from multiprocessing import Pool

        with (REPO / "catalog/events.csv").open() as source, Pool(args.cpus, maxtasksperchild=8) as pool:
            print(sum(n > 0 for n in pool.imap_unordered(maps, list(csv.DictReader(source)))), "earthquakes redrawn")
        sys.exit()
    with (REPO / "catalog/events.csv").open() as source:
        event = next(
            row
            for row in csv.DictReader(source)
            if args.event in (row["event_name"], row["id"])
        )
    print(event["id"], (maps if args.maps_only else overview)(event), flush=True)
