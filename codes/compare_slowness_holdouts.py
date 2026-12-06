"""Measure the location error for earthquakes left out of each array's slowness fit."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from plot_paired_imaging import footer, save

CASES = [
    ("Gorkha", "Bharatpur", "EU_az315", "Europe"),
    ("Sumatra–Andaman", "Sumatra_Andaman", "EU_az325", "Europe"),
    ("Tohoku", "Tohoku", "EU_az330", "Europe"),
    ("Tohoku", "Tohoku", "NA_az040", "North America"),
    ("Wenchuan", "Wenchuan", "EU_az320", "Europe"),
    ("Wenchuan", "Wenchuan", "AK_az020", "Alaska"),
]


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def report(repo):
    out = repo / "validation/sebp"
    data = []
    lines = []
    fig, axes = plt.subplots(2, 3, figsize=(10.3, 6.6), sharey=True)
    fig.subplots_adjust(
        left=0.075, right=0.975, top=0.83, bottom=0.20, wspace=0.20, hspace=0.55
    )
    figure_heading(fig,
        "Do calibrated P times locate nearby earthquakes more accurately?",
        size=13,
        y=0.958,
    )
    for ax, (title, tag, array, region) in zip(axes.ravel(), CASES):
        event = next((repo / "catalog_comparisons").glob("*/*" + tag + "*"))
        full = event / "full"
        checks = full / "aftershock_checks"
        n = sum(
            r["trial"] == "common"
            for r in rows(next((full / array).glob("*_stations.tsv")))
        )
        loc = checks / array / "locations.tsv"
        src = (
            checks / array / "withheld.tsv"
            if tag != "Bharatpur"
            else out / "Gorkha_Europe_withheld.tsv"
        )
        date = event.name[:10].replace("_", "-")
        ax.set_title(f"{date}   {title}\n{region} (mainshock N={n})", size=9)
        ax.set_xticks([0, 1], ["Ordinary P", "Calibrated P"], size=8)
        ax.set_xlim(-0.25, 1.25)
        ax.grid(axis="y", lw=0.4, color=".84")
        if not src.is_file():
            v = rows(loc) if loc.is_file() else []
            for q in v:
                ax.plot(
                    0, float(q["uncorrected_offset_km"]), "o", ms=5, color="#476c80"
                )
            ax.text(
                0.67,
                0.63,
                "Three locations\nFour required",
                transform=ax.transAxes,
                ha="center",
                va="center",
                size=8,
            )
            contrast = f"{len(v)} measured locations. Insufficient geometry for a withheld test."
            result = [tag, array, n, len(v), "unavailable", "unavailable", "unavailable"]
        else:
            v = rows(src)
            before = np.array([float(q["uncorrected_offset_km"]) for q in v])
            after = np.array([float(q["withheld_corrected_offset_km"]) for q in v])
            for old, new in zip(before, after):
                ax.plot([0, 1], [old, new], color=".60", lw=0.8, zorder=1)
            ax.plot(np.zeros(len(v)), before, "o", ms=4, color="#476c80")
            ax.plot(np.ones(len(v)), after, "o", ms=4, color="#b25c34")
            improved = int(sum(after < before))
            contrast = f"{improved}/{len(v)} improved. Median error {np.median(before):.1f} → {np.median(after):.1f} km."
            ax.text(
                0.50,
                0.97,
                f"{improved}/{len(v)} improve",
                transform=ax.transAxes,
                va="top",
                ha="center",
                size=8,
            )
            result = [
                tag,
                array,
                n,
                len(v),
                improved,
                np.median(before),
                np.median(after),
            ]
        data.append(result)
        href = (src if src.is_file() else loc).relative_to(repo)
        lines.append(
            f"| {date} {title} · {region} (N={n}) | {contrast} | [Earthquake locations](../../{href}) |"
        )
    for ax in axes[:, 0]:
        ax.set_ylabel("Error from catalog epicenter (km)")
    axes[0, 0].set_ylim(bottom=0)
    footer(
        fig,
        "Each line is one nearby earthquake. The slowness fit omits that earthquake before predicting its location. The Gorkha test uses the published European backprojection picks. The other panels use P picks from this project. Wenchuan has only three usable calibration locations per array.",
    )
    save(fig, out, "Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations")
    with (out / "four_event_withheld_summary.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "earthquake",
                "array",
                "mainshock_stations",
                "locations",
                "improved",
                "median_ordinary_km",
                "median_corrected_km",
            )
        )
        w.writerows(data)
    page = out / "README.md"
    s = page.read_text()
    a = s.find("## Four mainshocks")
    if a != -1:
        s = s[:a] + s[s.index("## Withholding published locations", a) :]
    pos = s.index("## Withholding published locations")
    body = [
        "## Four mainshocks",
        "",
        "![Location errors for Gorkha, Sumatra–Andaman, Tohoku and Wenchuan](Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations.png)",
        "",
        "| Mainshock and array | Withheld location errors | Measurements |",
        "|---|---|---|",
        *lines,
        "",
        "At Sumatra and Tohoku the median error decreases, although individual earthquakes can move farther from their catalog epicenters. Wenchuan Europe and Alaska retain ordinary P times. Three usable locations cannot constrain and independently test a two-dimensional correction. The distance of the first mainshock peak from its hypocenter is a separate measurement.",
        "",
        "[Full-size figure](Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations.pdf) · [Summary table](four_event_withheld_summary.tsv)",
        "",
    ]
    page.write_text(s[:pos] + "\n".join(body) + "\n" + s[pos:])


if __name__ == "__main__":
    report(Path(__file__).resolve().parents[1])
