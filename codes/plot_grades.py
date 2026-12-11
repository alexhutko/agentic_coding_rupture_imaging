"""Figures for guides/grades.md and guides/combined-arrays.md, from the published catalog."""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize

from array_strip import draw_maps
from assess_array_quality import denali_fault
from grades import COMBINE, grade_folder
from review_array_tracks import combined, load_tracks
from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME

REPO = Path(__file__).resolve().parents[1]
COLOR = {"A": "#0f3d4c", "B": "#1b8a5a", "C": "#b87413", "D": "#b3301c"}
EXAMPLES = (
    ("A", "2007_11_14_M7.7_Tocopilla", "NA_az340", "2007 Tocopilla, Chile, M7.7, from North America", "830 stations, clutter 5%"),
    ("B", "2008_05_12_M7.9_Wenchuan", "AU_az115", "2008 Wenchuan, China, M7.9, from Australia", "16 stations: one letter"),
    ("C", "2009_09_29_M8.1_Samoa", "AU_az245", "2009 Samoa, M8.1, from Australia", "15 stations, and BP and MUSIC agree for only 2 s"),
    ("D", "2011_03_11_M9.1_Tohoku", "AS_az280", "2011 Tohoku, Japan, M9.1, from Asia", "Clutter 22%, and BP and MUSIC never agree: left out"),
)


def events():
    with (REPO / "catalog/events.csv").open() as stream:
        return {e["event_name"]: e for e in csv.DictReader(stream)}


def folder(catalog, start, array=""):
    name = next(n for n in catalog if n.startswith(start))
    return name, REPO / "catalog_comparisons" / name[:4] / name / "full" / array


def examples(catalog):
    fig = plt.figure(figsize=(10.5, 16.6))
    for i, (grade, start, array, title, reason) in enumerate(EXAMPLES):
        top = 0.986 - 0.2475 * i - (0.012 if i else 0)
        name, where = folder(catalog, start, array)
        axes = [fig.add_axes([0.05 + 0.295 * j, top - (0.214 if i else 0.222), 0.262, 0.172]) for j in range(3)]
        dots = draw_maps(axes, where, catalog[name], point_source=True, titles=i == 0)
        box = axes[2].get_position()
        bar = fig.colorbar(dots, cax=fig.add_axes([0.918, box.y0, 0.013, box.height]))
        bar.set_label("Time after origin (s)", fontsize=12)
        fig.text(0.05, top - 0.008, f" {grade} ", fontsize=23, fontweight="bold", color="white", va="center",
                 bbox=dict(facecolor=COLOR[grade], edgecolor="none", pad=4))
        fig.text(0.115, top - 0.0015, title, fontsize=15.5, fontweight="bold", va="center")
        fig.text(0.115, top - 0.0165, reason, fontsize=14, color=COLOR[grade], va="center")
    fig.savefig(REPO / "guides/grades/examples.png", dpi=80, facecolor="white")
    plt.close(fig)


def shares():
    """Share of arrays that see the source of the largest array, by grade."""
    with (REPO / "guides/grades/test.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9))
    for ax, method in zip(axes, ("BP", "MUSIC", "CS")):
        q = {r["grade"]: r for r in rows if r["method"] == method}
        bars = ax.bar(range(4), [float(q[g]["share"]) for g in "ABCD"], color=list(COLOR.values()), width=0.7)
        late = [float(q[g]["share_after_10_s"]) for g in "ABCD"]
        ax.hlines(late, [i - 0.35 for i in range(4)], [i + 0.35 for i in range(4)], color="white", lw=2.5)
        if method == "BP":
            ax.annotate("only seconds after 10 s", (0.35, late[0]), (0.55, 104), fontsize=11, color=".25",
                        arrowprops=dict(arrowstyle="-", color=".5", lw=1))
        ax.bar_label(bars, fmt="%.0f%%", fontsize=18, fontweight="bold", padding=3)
        ax.set_xticks(range(4), [f"{g}\nN={q[g]['arrays']}" for g in "ABCD"], fontsize=13)
        ax.set_title(method, fontsize=17, fontweight="bold")
        ax.set(ylim=(0, 115), yticks=[])
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(REPO / "guides/grades/test.png", dpi=85)
    plt.close(fig)


def denali(catalog, newer=None):
    """Combine the Denali arrays of grade A, and compare with the mapped surface rupture.

    newer: folder with the images of the same earthquake from a later set of stations.
    """
    name, where = folder(catalog, "2002_11_03_M7.9_Denali")
    e = dict(lat=float(catalog[name]["lat"]), lon=float(catalog[name]["lon"]))
    fault = denali_fault(e)
    panels, rows = [], []
    for place, label in ((where, "Grade A combined"), (newer, "With more stations")):
        if place is None:
            continue
        arrays = [(p.parent.name, p.parent) for p in sorted(Path(place).glob("*_az*/*_peaks.tsv"))]
        grade = {a: grade_folder(f, e)["BP"] for a, f in arrays}
        tracks = load_tracks(e, arrays)
        good = [t for t in tracks if grade[t["name"]] == COMBINE]
        if not panels:
            one = [t["methods"]["third_root_BP"] for t in tracks]
            panels.append((f"Each of {len(tracks)} arrays alone",
                           np.vstack([np.column_stack((m["t"], m["x"], m["y"]))[m["keep"]] for m in one])))
        positions, weights = combined(good, "third_root_BP")[:2]
        panels.append((f"{label}: {len(good)} arrays", positions[:, [0, 3, 4]]))
        rows += [(t["name"], len(t["ids"]), "A", np.sqrt(t["area"] / np.pi),
                  int(t["methods"]["third_root_BP"]["keep"].sum()),
                  int(t["methods"]["third_root_BP"]["signal"].sum()), w) for t, w in zip(good, weights)]
    fig, axes = plt.subplots(1, len(panels), figsize=(4.5 * len(panels), 4.5), sharex=True, sharey=True)
    for ax, (title, d) in zip(axes, panels):
        ax.plot(*fault.T, ".", ms=2.5, color="#795846", zorder=1)
        d = d[d[:, 0] <= 100]
        dots = ax.scatter(d[:, 1], d[:, 2], c=d[:, 0], s=DOT_AREA * 16, cmap=SOURCE_TIME, norm=Normalize(0, 100),
                          zorder=3, **DOT_EDGE)
        ax.plot(0, 0, "*", ms=13, mfc="white", mec="black", zorder=5)
        ax.set_title(title, fontsize=15, fontweight="bold")
        ax.set(xlim=(-90, 340), ylim=(-200, 110), aspect="equal", xticks=[0, 100, 200, 300], yticks=[-100, 0, 100])
        ax.tick_params(labelsize=12)
        ax.set_xlabel("East (km)", fontsize=13)
        ax.grid(color=".9")
        ax.set_axisbelow(True)
    axes[0].set_ylabel("North (km)", fontsize=13)
    fig.subplots_adjust(left=0.06, right=0.925, top=0.92, bottom=0.08, wspace=0.07)
    fig.canvas.draw()
    box = axes[-1].get_position()
    bar = fig.colorbar(dots, cax=fig.add_axes([0.937, box.y0, 0.012, box.height]))
    bar.set_label("Time after origin (s)", fontsize=13)
    fig.savefig(REPO / "guides/combined-arrays/denali.png", dpi=80, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    return rows


if __name__ == "__main__":
    catalog = events()
    examples(catalog)
    shares()
    # Optional argument: folder with newer images of the Denali earthquake.
    for row in denali(catalog, *sys.argv[1:2]):
        print(*row)
