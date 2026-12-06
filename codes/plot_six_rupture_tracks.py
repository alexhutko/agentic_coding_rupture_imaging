"""Compare the along-strike migration of P radiation and the times of long-period centroids.

Read the published one-second tracks. Use one geographic projection for all three
P methods and both arrays of each earthquake, including the different Illapel bands.
"""

from figure_titles import heading as figure_heading
import ast
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np

from compare_cmt_arrays import EVENTS, METHODS, REGIONS, rows, settings
from compare_imaging import REFERENCES
from cs_figures import AXES


# The same two arrays appear in the six-event paper and the full catalog.
PAPER_ARRAYS = {
    "Wenchuan": ("AK_az020", "EU_az320"), "Maule": ("ANT_az175", "NA_az345"),
    "Tohoku": ("EU_az330", "NA_az040"), "Wharton": ("AU_az120", "EU_az325"),
    "Gorkha": ("AK_az035", "EU_az315"), "Illapel": ("ANT_az170", "NA_az345"),
}

def catalog_tracks(root, tag):
    """Read the half-height centroids used for the published full-preset array tracks."""
    event = REFERENCES[tag][0]
    folder = root / "catalog_comparisons" / event[:4] / event / "full"
    arrays = []
    for name in PAPER_ARRAYS[tag]:
        path = folder / name
        cfg = settings(next(path.glob("*_settings.tsv")))
        if cfg["bp_stacking_root"] != "3" or float(cfg["spacing_km"]) != 2 or float(cfg["source_step_s"]) != 1:
            raise ValueError(f"{path} does not contain the full third-root result")
        roster = rows(next(path.glob("*_stations.tsv")))
        if len({s["station"] for s in roster if s["trial"] == "common"}) != int(cfg["accepted_stations"]):
            raise ValueError(f"Station count differs from the published roster in {path}")
        lobes = rows(next(path.glob("*_lobes.tsv")))
        series = {}
        for label, method in zip(METHODS, ("third_root_BP", "MUSIC", "CS"), strict=True):
            pts = [q for q in lobes if q["trial"] == "common" and q["method"] == method
                   and float(q["contour_fraction"]) == 0.5]
            series[label] = np.array([
                (float(q["source_time_s"]), float(q["east_km"]), float(q["north_km"]),
                 float(q["relative_height"]), float(q["relative_height"]) >= .05
                 and q["touches_boundary"] == "0" and float(q["rival_fraction"]) < .8)
                for q in pts])
        arrays.append((name, cfg, series))
    cmt = root / "validation/multi-cmt/events" / tag
    preferred = settings(cmt / "settings.tsv")["preferred"]
    centroids = [float(row["centroid_s"]) for row in rows(cmt / "centroids.tsv") if row["model"] == preferred]
    return arrays, centroids

def plot(root, relative=False):
    colors = {"BP": "#ae501e", "MUSIC": "#12688a", "CS": "#764599"}
    markers = {"BP": "o", "MUSIC": "^", "CS": "s"}
    fig, axes = plt.subplots(3, 4, figsize=(13.9, 8.1))
    fig.subplots_adjust(left=.064, right=.982, top=.847, bottom=.165, hspace=.55, wspace=.29)
    title = "P radiation relative to the first shared pulse" if relative else "Rupture migration and long-period centroid times"
    figure_heading(fig, title, y=.974,
                 fontsize=17, fontweight="bold")
    handles = [Line2D([], [], ls="", marker=markers[m], ms=5, color=colors[m], label="BP (N=3)" if m == "BP" else m) for m in METHODS]
    handles.append(Line2D([], [], ls="", marker="|", ms=11, color="#26303b", label="Long-period centroid time"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, .927), ncol=4, frameon=False)
    provenance = []
    for i, tag in enumerate(EVENTS):
        arrays, centroids = catalog_tracks(root, tag)
        angle = 320 if tag == "Illapel" else AXES[tag]
        radians = np.deg2rad(angle)
        pair = axes[i // 2, 2 * (i % 2):2 * (i % 2) + 2]
        distances = [np.array([0.])]
        last = max(centroids)
        for ax, (array, parameters, series) in zip(pair, arrays, strict=True):
            # Choose the strongest early pulse that passes every method's independent
            # spatial-resolution check. Both figures then use exactly the same samples.
            scores = []
            for t in range(31):
                rows = [d[d[:,0]==t] for d in series.values()]
                if all(len(row)==1 and row[0,4] for row in rows):
                    scores.append((min(row[0,3] for row in rows),t))
            anchor = max(scores)[1] if scores else None
            for method, d in series.items():
                keep = d[:, 4].astype(bool)
                along = d[keep, 1] * np.sin(radians) + d[keep, 2] * np.cos(radians)
                if relative:
                    if anchor is None:
                        continue
                    source = d[d[:,0]==anchor][0]
                    along -= source[1]*np.sin(radians) + source[2]*np.cos(radians)
                distances.append(along)
                ax.scatter(d[keep, 0], along, marker=markers[method], s=8, alpha=.83,
                           color=colors[method], edgecolors="none")
                last = max(last, d[:, 0].max())
            ax.plot(centroids, np.full(len(centroids), .966), transform=ax.get_xaxis_transform(),
                    ls="", marker="|", ms=8, mew=1.2, color="#26303b")
            name = "Wharton Basin" if tag == "Wharton" else tag
            count = parameters["accepted_stations"]
            event = parameters["event"]
            date = event[:10].replace("_", "-")
            magnitude = event.split("_", 4)[3]
            low, high = ast.literal_eval(parameters["band_Hz"])
            folder = root/"catalog_comparisons"/event[:4]/event/"full"/array
            provenance.append((event,array,count,low,high,parameters["bp_stacking_root"],
                               parameters["primary_travel_times"],
                               "https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/"+next(folder.glob("*_lobes.tsv")).relative_to(root).as_posix()))
            note = (f" · zero at {anchor} s" if anchor is not None else " · no shared early pulse") if relative else ""
            ax.set_title(f"{date} {magnitude} {name}\n{REGIONS[array.split('_')[0]]} (N={count}) · {low:g}–{high:g} Hz{note}", fontsize=8.4)
            ax.axhline(0, color=".76", lw=.55, zorder=0)
            ax.grid(color=".91", lw=.5)
            ax.set_axisbelow(True)
            ax.tick_params(labelsize=8)
            ax.xaxis.set_major_locator(MaxNLocator(5, integer=True))
            ax.yaxis.set_major_locator(MaxNLocator(5, integer=True))
        lo, hi = np.concatenate(distances).min(), np.concatenate(distances).max()
        margin = max(15., .15 * (hi - lo))
        for ax in pair:
            ax.set(xlim=(-10, last + 2), ylim=(lo - margin, hi + margin))
        pair[0].set_ylabel(f"Distance along {angle}° (km)", fontsize=9)
    fig.text(.52, .107, "Time after origin (s)", ha="center", fontsize=11)
    base = "Distances are relative to each method’s location at its labeled reference pulse." if relative else "Distances are measured from the catalog hypocenter."
    fig.text(.065, .029,
             f"Points locate the centroid of an isolated half-height P-wave lobe. {base} Both arrays use a common axis and limits.\n"
             "Gaps mark times that fail the amplitude, competing-source or map-edge test. All three methods use the same stations. Black ticks mark fitted long-period centroid times.",
             fontsize=8.3, linespacing=1.4)
    out = root / "paper/comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times"
    if not relative:
        with (out.parent/"figure1_arrays.tsv").open("w") as stream:
            writer=csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("event","array","stations","low_Hz","high_Hz","BP_root","P_travel_times","full_catalog_source"))
            writer.writerows(provenance)
    if relative:
        out=out.with_name("Six_earthquakes_migration_relative_to_first_pulse")
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    for relative in (False,True):
        plot(Path(__file__).resolve().parents[1],relative)
