"""Compare the along-strike migration of P radiation and the times of long-period centroids.

Read the published one-second tracks. Use one geographic projection for all three
P methods and both arrays of each earthquake, including the different Illapel bands.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np

from compare_cmt_arrays import EVENTS, METHODS, REGIONS, observations
from cs_figures import AXES


def plot(root, relative=False):
    colors = {"BP": "#ae501e", "MUSIC": "#12688a", "CS": "#764599"}
    markers = {"BP": "o", "MUSIC": "^", "CS": "s"}
    fig, axes = plt.subplots(3, 4, figsize=(13.9, 8.1))
    fig.subplots_adjust(left=.064, right=.982, top=.847, bottom=.165, hspace=.55, wspace=.29)
    title = "P radiation relative to the first shared pulse" if relative else "Rupture migration from P waves and the time of moment release"
    fig.suptitle(title, y=.974,
                 fontsize=17, fontweight="bold")
    handles = [Line2D([], [], ls="", marker=markers[m], ms=5, color=colors[m], label=m) for m in METHODS]
    handles.append(Line2D([], [], ls="", marker="|", ms=11, color="#26303b", label="Long-period centroid time"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, .927), ncol=4, frameon=False)
    for i, tag in enumerate(EVENTS):
        arrays, meta, sources = observations(root, tag)
        angle = 320 if tag == "Illapel" else AXES[tag]
        radians = np.deg2rad(angle)
        pair = axes[i // 2, 2 * (i % 2):2 * (i % 2) + 2]
        distances = [np.array([0.])]
        last = max(sources[:, 2])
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
            ax.plot(sources[:, 2], np.full(len(sources), .966), transform=ax.get_xaxis_transform(),
                    ls="", marker="|", ms=8, mew=1.2, color="#26303b")
            name = "Wharton Basin" if tag == "Wharton" else tag
            n = [parameters[m]["n_stations"] for m in METHODS]
            count = n[0] if len(set(n)) == 1 else "/".join(n)
            date = parameters["BP"]["event"][:10].replace("_","-")
            note = (f" · zero at {anchor} s" if anchor is not None else " · no shared early pulse") if relative else ""
            ax.set_title(f"{date} {name}\n{REGIONS[array.split('_')[0]]} (N={count}){note}", fontsize=8.7)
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
             "Gaps mark times that fail the amplitude, competing-source or map-edge test. Counts are in BP/MUSIC/CS order where they differ. Black ticks mark fitted centroid times. The distance scale applies to the P radiation.",
             fontsize=8.3, linespacing=1.4)
    out = root / "paper/comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times"
    if relative:
        out=out.with_name("Six_earthquakes_migration_relative_to_first_pulse")
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    for relative in (False,True):
        plot(Path(__file__).resolve().parents[1],relative)
