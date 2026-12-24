"""Figures for guides/grades.md and guides/combined-arrays.md, from the published catalog.

usage: python codes/plot_grades.py [LEFT_OUT_FOLDER]
LEFT_OUT_FOLDER holds the images with grade D (one folder per earthquake and array). They are not published, so
without it the example of grade D is not drawn. All grades, station counts and reasons are read from the catalog.
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from scipy.spatial import cKDTree

from array_strip import draw_maps
from assess_array_quality import denali_fault
from bp_plots import array_name
from grades import COMBINE
from review_array_tracks import combined, load_tracks
from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME

REPO = Path(__file__).resolve().parents[1]
COLOR = {"A": "#0f3d4c", "B": "#1b8a5a", "C": "#b87413", "D": "#b3301c"}
EXAMPLES = (  # start of the event name, array, name in the title
    ("2007_11_14_M7.7_Tocopilla", "NA_az340", "2007 Tocopilla, Chile, M7.7"),
    ("2010_02_27_M8.8_Maule", "AF_az095", "2010 Maule, Chile, M8.8"),
    ("2015_09_16_M8.3_Illapel", "SA_az056", "2015 Illapel, Chile, M8.3"),
    ("2010_02_27_M8.8_Maule", "PAC_az230", "2010 Maule, Chile, M8.8"),
)


def events():
    with (REPO / "catalog/events.csv").open() as stream:
        return {e["event_name"]: e for e in csv.DictReader(stream)}


def folder(catalog, start, array=""):
    name = next(n for n in catalog if n.startswith(start))
    return name, REPO / "catalog_comparisons" / name[:4] / name / "full" / array


def grade_rows(where):
    """The published grades of one earthquake, by array."""
    with (where / "array_grades.tsv").open() as stream:
        return {r["array"]: r for r in csv.DictReader(stream, delimiter="\t")}


def examples(catalog, left_out=None):
    fig = plt.figure(figsize=(10.5, 16.6))
    for i, (start, array, title) in enumerate(EXAMPLES):
        name, where = folder(catalog, start)
        row = grade_rows(where)[array]
        place = where / array if row["published"] == "yes" else Path(left_out or "") / name / array
        if not place.is_dir():
            print(f"{title}, {array}: images with grade {row['BP']} are not published; example not drawn")
            continue
        reason = row["BP_reasons"].replace("none", f"{row['stations']} stations, clutter {float(row['clutter_percent']):.0f}%")
        grade = row["BP"]
        reason += {"A": ": no letter lost", "D": ": left out"}.get(grade, "")
        top = 0.986 - 0.2475 * i - (0.012 if i else 0)
        axes = [fig.add_axes([0.05 + 0.295 * j, top - (0.214 if i else 0.222), 0.262, 0.172]) for j in range(3)]
        dots = draw_maps(axes, place, catalog[name], point_source=True, titles=i == 0)
        box = axes[2].get_position()
        bar = fig.colorbar(dots, cax=fig.add_axes([0.918, box.y0, 0.013, box.height]))
        bar.set_label("Time after origin (s)", fontsize=12)
        fig.text(0.05, top - 0.008, f" {grade} ", fontsize=23, fontweight="bold", color="white", va="center",
                 bbox=dict(facecolor=COLOR[grade], edgecolor="none", pad=4))
        fig.text(0.115, top - 0.0015, f"{title}, from {array_name(array)}", fontsize=15.5, fontweight="bold", va="center")
        fig.text(0.115, top - 0.0165, reason[0].upper() + reason[1:], fontsize=13.5, color=COLOR[grade], va="center")
    fig.savefig(REPO / "guides/grades/examples.png", dpi=80, facecolor="white")
    plt.close(fig)


def shares():
    """Share of arrays that see the source of the largest array, by grade: all seconds, and far from the epicenter."""
    with (REPO / "guides/grades/test.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    fig, axes = plt.subplots(2, 3, figsize=(12.5, 7.6))
    for row, (share, count, words) in enumerate((
            ("share", "arrays", "All seconds"),
            ("far_agree", "arrays_far", "Source over 50 km from epicenter"))):
        for ax, method in zip(axes[row], ("BP", "MUSIC", "CS")):
            q = {r["grade"]: r for r in rows if r["method"] == method}
            bars = ax.bar(range(4), [float(q[g][share]) for g in "ABCD"], color=list(COLOR.values()), width=0.7)
            if row == 0:
                still = [float(q[g]["epicenter_share"]) for g in "ABCD"]
                ax.hlines(still, [i - 0.45 for i in range(4)], [i + 0.45 for i in range(4)], color="black", lw=2.2, ls=(0, (3, 1.5)))
                ax.set_title(method, fontsize=17, fontweight="bold")
            for i, bar in enumerate(bars):
                ax.text(i, 4, f"{bar.get_height():.0f}%", ha="center", fontsize=17, fontweight="bold", color="white")
            ax.set_xticks(range(4), [f"{g}\nN={q[g][count]}" for g in "ABCD"], fontsize=13)
            ax.set(ylim=(0, 100), yticks=[0, 50, 100])
            ax.tick_params(axis="y", labelsize=11)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        axes[row][0].set_ylabel(words + "\nArrays that agree (%)", fontsize=12)
    fig.text(0.5, 0.005, "Dashed: an image that puts every source at the epicenter. In the lower row it would score 0%.",
             ha="center", fontsize=13)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(REPO / "guides/grades/test.png", dpi=85)
    plt.close(fig)


def denali(catalog):
    """Combine the Denali arrays of grade A, and compare with the mapped surface rupture."""
    name, where = folder(catalog, "2002_11_03_M7.9_Denali")
    e = dict(lat=float(catalog[name]["lat"]), lon=float(catalog[name]["lon"]))
    fault = denali_fault(e)
    distance = cKDTree(fault)
    grade = {a: r["BP"] for a, r in grade_rows(where).items()}
    tracks = load_tracks(e, [(p.parent.name, p.parent) for p in sorted(where.glob("*_az*/*_peaks.tsv"))])
    good = [t for t in tracks if grade[t["name"]] == COMBINE]
    alone = [np.column_stack((m["t"], m["x"], m["y"]))[m["keep"]] for m in (t["methods"]["third_root_BP"] for t in tracks)]
    everyone = combined(tracks, "third_root_BP")[0]
    positions, weights = combined(good, "third_root_BP")[:2]
    for label, n, d in (("each array alone", len(tracks), np.vstack(alone)),
                        ("equal votes, all arrays", len(tracks), everyone[:, [0, 1, 2]]),
                        ("weighted, grade A", len(good), positions[:, [0, 3, 4]])):
        d = d[d[:, 0] <= 100]
        km = distance.query(d[:, 1:3])[0]
        print(f"{label}: {n} arrays, {len(d)} positions in the first 100 s, distance from the mapped rupture: "
              f"median {np.median(km):.0f} km, worst tenth at least {np.percentile(km, 90):.0f} km")
    panels = [(f"Each of {len(tracks)} arrays alone", np.vstack(alone)),
              (f"Grade A combined: {len(good)} arrays", positions[:, [0, 3, 4]])]
    rows = [(array_name(t["name"]), len(t["ids"]), f"{np.sqrt(t['area'] / np.pi):.0f} km",
             f"{int(t['methods']['third_root_BP']['keep'].sum())} of {int(t['methods']['third_root_BP']['signal'].sum())}",
             f"{100 * w / sum(weights):.0f}%") for t, w in zip(good, weights)]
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
    examples(catalog, *sys.argv[1:2])
    shares()
    for row in denali(catalog):
        print(*row, sep=" | ")
    print("guides/grades/examples.png, guides/grades/test.png and guides/combined-arrays/denali.png finished")
