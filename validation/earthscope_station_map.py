"""Draw one archived EarthScope R2 array from its epoch-matched station coordinates."""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np

import bp_plots
from compare_earthscope import read_station_list, station_points


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path, help="EarthScope event meta_data.json")
    parser.add_argument("station_list", type=Path, help="Archived roster, with its .coordinates.tsv companion")
    parser.add_argument("array")
    parser.add_argument("place")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    origin = json.loads(args.metadata.read_text())["BackProjection"]["Event"]
    ev = dict(lat=float(origin["Latitude"]), lon=float(origin["Longitude"]), mag=float(origin["Magnitude"]),
              time=origin["Time"], place=args.place)
    stations = read_station_list(args.station_list)
    if not stations:
        raise ValueError("The archive file contains no final stations")
    fig, ax = plt.subplots(figsize=(6.0, 5.7))
    fig.subplots_adjust(top=0.87, bottom=0.04, right=0.97, left=0.03)
    bp_plots.station_projection(ax, ev)
    station_points(ax, ev, stations, stations.keys(), "^", "#bb3832", "EarthScope station")
    ax.set_title(f"EarthScope {args.array} · N stations = {len(stations)}", fontsize=10)
    fig.suptitle(f"{args.place} · M{ev['mag']:.1f} · {ev['time'][:10]}", fontsize=13)
    located = sum(np.isfinite(xy).all() for xy in stations.values())
    bp_plots.save_figure(fig, ev, args.output, "EarthScope_" + args.array + "_stations",
                         f"EarthScope {args.array} station coverage for the M{ev['mag']:.1f} {args.place} earthquake. "
                         f"Red triangles mark {located} stations with coordinates at the event epoch. "
                         "The star marks the epicenter. The dotted circles give epicentral distances of 30°, 60° and 90°. "
                         "Stations are counted once per network and station code.", True)
