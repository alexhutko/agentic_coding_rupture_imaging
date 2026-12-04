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


def plot(root):
    colors = {"BP": "#ae501e", "MUSIC": "#12688a", "CS": "#764599"}
    markers = {"BP": "o", "MUSIC": "^", "CS": "s"}
    fig, axes = plt.subplots(3, 4, figsize=(13.9, 8.1))
    fig.subplots_adjust(left=.064, right=.982, top=.847, bottom=.165, hspace=.55, wspace=.29)
    fig.suptitle("Rupture migration from P waves and the time of moment release", y=.974,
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
        for ax, (array, _, series) in zip(pair, arrays, strict=True):
            for method, d in series.items():
                keep = d[:, 4].astype(bool)
                along = d[keep, 1] * np.sin(radians) + d[keep, 2] * np.cos(radians)
                distances.append(along)
                ax.scatter(d[keep, 0], along, marker=markers[method], s=8, alpha=.83,
                           color=colors[method], edgecolors="none")
                last = max(last, d[:, 0].max())
            ax.plot(sources[:, 2], np.full(len(sources), .966), transform=ax.get_xaxis_transform(),
                    ls="", marker="|", ms=8, mew=1.2, color="#26303b")
            name = "Wharton Basin" if tag == "Wharton" else tag
            ax.set_title(f"{name}  ·  {REGIONS[array.split('_')[0]]}", fontsize=10)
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
    fig.text(.065, .029,
             "Points locate the centroid of an isolated half-height P-wave lobe, projected from the hypocenter. Each earthquake uses a common axis and limits for both arrays.\n"
             "Gaps mark times that fail the amplitude, competing-source or map-edge test. Black ticks mark fitted centroid times. The distance scale applies to the P radiation.",
             fontsize=8.6, linespacing=1.4)
    out = root / "paper/comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times"
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    plot(Path(__file__).resolve().parents[1])
