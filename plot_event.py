"""Redraw a completed earthquake from its saved grids and station seismograms."""

from argparse import ArgumentParser
from pathlib import Path
import json
import numpy as np
import bp_plots


def draw(directory, movies=True):
    with (directory / "render-state.json").open() as source:
        state = json.load(source)
    ev, par, arrays = state["ev"], state["par"], state["arrays"]
    par["migration_axes"] = bp_plots.migration_limits(arrays)
    for res in arrays:
        res["npz"] = str(directory / Path(res["npz"]).name)
        bp_plots.fig_data(res, ev, par, [], {}, directory, True)
        for figure in (
            bp_plots.fig_summary,
            bp_plots.fig_velocity,
            bp_plots.fig_arf,
            bp_plots.fig_lin_vs_root,
        ):
            figure(res, ev, par, directory, True)
        if movies:
            bp_plots.animation(res, ev, par, directory)
    bp_plots.station_map(arrays, ev, directory, True)
    combined = state["combined"]
    if combined:
        combined["npz"] = str(directory / Path(combined["npz"]).name)
    if len(arrays) > 1:
        bp_plots.fig_arrays(arrays, combined, ev, par, directory, True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("event_directory", type=Path)
    p.add_argument("--no-movies", action="store_true")
    a = p.parse_args()
    draw(a.event_directory, not a.no_movies)
