#!/usr/bin/env python3
"""Redraw an earthquake from its selected maps, peak histories and station seismograms."""

from argparse import ArgumentParser
from pathlib import Path
import json
import bp_metrics
import bp_plots


def draw(directory, movies=True, peak_files_only=False, array=None, figures=None):
    with (directory / "render-state.json").open() as source:
        state = json.load(source)
    ev, par, arrays = state["ev"], state["par"], state["arrays"]
    par["migration_axes"] = bp_plots.migration_limits(arrays)
    selected = [r for r in arrays if array is None or r["name"] == array]
    if array and not selected:
        raise ValueError(f"Array {array} is absent from {directory}")
    for res in selected:
        res["npz"] = str(directory / Path(res["npz"]).name)
        if not Path(res["npz"]).is_file() and figures and set(figures) == {1}:
            from p_wave_sections import catalog_records
            res["records"] = catalog_records(directory, res, ev, par)
        elif not Path(res["npz"]).is_file():
            raise FileNotFoundError(
                f"{directory.name}: the plotting files for {res['name']} are absent. "
                "The catalog retains the figures, movies and peak histories. "
                "For a new reduction, use run_BP.py with -prepared and a separate output directory."
            )
        if figures:
            if 1 in figures:
                bp_plots.fig_data(res, ev, par, [], {}, directory, True)
            if not any(n in figures for n in (2, 3, 4)):
                continue
            res = dict(res, static_plots=bp_plots.load_plot_data(res, par))
            for number, plot in [(2, bp_plots.fig_summary), (3, bp_plots.fig_velocity),
                                 (4, bp_plots.fig_arf)]:
                if number in figures:
                    plot(res, ev, par, directory, True)
            continue
        bp_metrics.export_peak_histories(directory, ev, res)
        if peak_files_only:
            continue
        bp_plots.fig_data(res, ev, par, [], {}, directory, True)
        res = dict(res, static_plots=bp_plots.load_plot_data(res, par))
        for figure in (
            bp_plots.fig_summary,
            bp_plots.fig_velocity,
            bp_plots.fig_arf,
        ):
            figure(res, ev, par, directory, True)
        if "m_lin" in res:
            bp_plots.fig_lin_vs_root(res, ev, par, directory, True)
        if movies:
            bp_plots.animation(res, ev, par, directory)
    if array or figures:
        return
    combined = state["combined"]
    if combined:
        bp_metrics.export_peak_histories(directory, ev, combined)
    if peak_files_only:
        return
    for res in arrays:
        res["npz"] = str(directory / Path(res["npz"]).name)
    bp_plots.station_map(arrays, ev, directory, True)
    if combined:
        combined["npz"] = str(directory / Path(combined["npz"]).name)
    if len(arrays) > 1:
        bp_plots.fig_arrays(arrays, combined, ev, par, directory, True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("event_directory", type=Path)
    p.add_argument("--no-movies", action="store_true")
    p.add_argument("--peak-files-only", action="store_true", help="Export native-power histories without drawing figures")
    p.add_argument("--array", help="Redraw one named array")
    p.add_argument("--figures", nargs="+", type=int, choices=[1, 2, 3, 4],
                   help="Redraw only these figures from an existing event archive")
    a = p.parse_args()
    if a.figures and a.peak_files_only:
        p.error("--figures and --peak-files-only select different outputs")
    draw(a.event_directory, not a.no_movies, a.peak_files_only, a.array, a.figures)
