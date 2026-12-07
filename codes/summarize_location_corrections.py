"""Summarize independent earthquake locations for the station-time and map corrections."""

import csv
from pathlib import Path
import argparse

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from calibrate_aftershocks import read_rows, table
from compare_location_corrections import local_offsets, training_set
from figure_titles import heading
from plot_location_corrections import LABELS, COLORS, MARKS, coordinates

EVENTS = (
    ("Gorkha", "Bharatpur", "EU_az315", "AU_az130"),
    ("Wenchuan", "Wenchuan", "EU_az320", "AK_az020"),
    ("Haiti", "Leogane", "EU_az045", "AK_az320"),
    ("Tohoku", "Tohoku", "EU_az330", "NA_az040"),
    ("Denali", "Denali", "EU_az020", "NA_az110"),
    ("Mandalay", "Mandalay", "EU_az320", "AK_az040"),
)
REGION = {"EU": "Europe", "AK": "Alaska", "NA": "N. America", "AU": "Australia"}
OPTIONS = ("station_time", "static", "smooth")


def width_errors(events, center):
    """Compare both smoothing lengths on the same omitted earthquakes and report coverage."""
    apparent, catalog = (
        coordinates(events, key, center) for key in ("apparent", "catalog")
    )
    output = []
    for i, row in enumerate(events):
        a, c = (
            apparent[np.arange(len(events)) != i],
            catalog[np.arange(len(events)) != i],
        )
        good = training_set(a, c)
        a, c = a[good], c[good]
        shifted = apparent[i] + np.array(
            [local_offsets(a, c - a, apparent[i], width)[0] for width in (50, 100)]
        )
        errors = np.linalg.norm(shifted - catalog[i], axis=1)
        output.append(
            dict(
                event=row["event"],
                ordinary_km=np.linalg.norm(apparent[i] - catalog[i]),
                error_50_km=errors[0] if np.isfinite(errors[0]) else "",
                error_100_km=errors[1] if np.isfinite(errors[1]) else "",
                supported_at_both_lengths=int(np.isfinite(errors).all()),
            )
        )
    return output



def compare_earthquake_spacing(original, denser, arrays, center, title,
                             sample_names=("Previously recorded", "With additional earthquakes")):
    """Compare the distance to the third training earthquake at each withheld location.

    The same neighbor test defines coverage in the 50 and 100 km offset maps.
    Each curve counts the held-out earthquakes supported at a given distance.
    """
    fig, axes = plt.subplots(1, len(arrays), figsize=(8.4, 4.9), sharey=True, squeeze=False)
    fig.subplots_adjust(left=.085, right=.975, top=.75, bottom=.32, wspace=.12)
    heading(fig, title + "\nSpacing of earthquakes used for location calibration", fontsize=14, y=.967)
    measurements = []
    colors = {"BP": "#244e86", "MUSIC": "#a44132"}
    series = ((original, sample_names[0], "--"), (denser, sample_names[1], "-"))
    xmax = 120.
    last_steps = []
    for ax, (array, label) in zip(axes.flat, arrays, strict=True):
        totals = {method: [] for method in colors}
        for directory, sample, linestyle in series:
            for method in colors:
                rows = read_rows(directory / array / (method + "_apparent.tsv"))
                totals[method].append(len(rows))
                points, known = [coordinates(rows, key, center) for key in ("apparent", "catalog")]
                distances = []
                for i, row in enumerate(rows):
                    mask = np.arange(len(rows)) != i
                    accepted = training_set(points[mask], known[mask])
                    train = points[mask][accepted]
                    if len(train) < 3:
                        continue
                    distance = np.sort(np.linalg.norm(train - points[i], axis=1))[2]
                    distances.append(distance)
                    measurements.append(dict(array=array, method=method, sample=sample,
                                             earthquake=row["event"], third_neighbor_km=round(distance, 2)))
                if distances:
                    ordered = np.sort(distances)
                    xmax = max(xmax, ordered[-1])
                    percent = np.arange(1, len(ordered) + 1) * 100 / len(rows)
                    ax.step(np.r_[0, ordered], np.r_[0, percent], where="post",
                            color=colors[method], ls=linestyle, lw=1.6)
                    last_steps.append((ax, ordered[-1], percent[-1], colors[method], linestyle))
        counts = " · ".join(f"{method} {old} → {new}" for method, (old, new) in totals.items())
        ax.set_title(f"{label}\nCalibration earthquakes   {counts}", fontsize=10)
        for km in (50, 100):
            ax.axvline(km, color=".65", lw=.8, ls=":", zorder=0)
        ax.set_xlabel("Distance to third calibration earthquake (km)", fontsize=9)
        ax.set_ylim(0, 103)
        ax.grid(axis="y", color=".9", linewidth=.6)
    xmax = 25 * np.ceil(xmax / 25)
    for ax, distance, percent, color, linestyle in last_steps:
        ax.plot([distance, xmax], [percent, percent], color=color, ls=linestyle, lw=1.6)
    for ax in axes.flat:
        ax.set_xlim(0, xmax)
    axes.flat[0].set_ylabel("Withheld earthquakes with coverage (%)", fontsize=9)
    handles = [Line2D([], [], color=color, label=method, lw=2) for method, color in colors.items()]
    handles.extend(Line2D([], [], color=".26", ls=style, label=sample)
                   for _, sample, style in series)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5,.12), ncol=4,
               fontsize=9, frameon=False, columnspacing=1.15)
    fig.text(.085,.035,"Dotted lines mark 50 and 100 km. The percentage at each line gives the fraction of earthquakes\n"
             "whose locations can be checked using three other earthquakes within that distance.", fontsize=9)
    name = denser / "earthquake_spacing"
    for ext in (".png", ".pdf"):
        fig.savefig(name.with_suffix(ext), dpi=190)
    plt.close(fig)
    if measurements:
        table(name.with_suffix(".tsv"), tuple(measurements[0]), measurements)


def compare_on_common_earthquakes(source):
    """Plot all four epicentral errors on the same held-out earthquakes in each array.

    A spatially varying shift is only defined where three other earthquakes
    lie nearby. Requiring all four locations prevents a denser subset from
    making one correction appear more accurate than another.
    """
    options = ("ordinary", "station_time", "static", "smooth")
    labels = ("Ordinary P", "Station\ntimes", "One shift", "Local\nshifts")
    records, arrays = [], []
    for event, _, *codes in EVENTS:
        for array in codes:
            folder = source / event / array
            for method in ("BP", "MUSIC"):
                path = folder / (method + "_withheld.tsv")
                if not path.is_file():
                    continue
                by_event = {}
                for row in read_rows(path):
                    if row["error_km"]:
                        by_event.setdefault(row["event"], {})[row["correction"]] = float(row["error_km"])
                complete = {ev: errors for ev, errors in by_event.items() if all(k in errors for k in options)}
                if not complete:
                    continue
                if (event, array) not in arrays:
                    arrays.append((event, array))
                for ev, errors in complete.items():
                    records.append(dict(mainshock=event, array=array, method=method, earthquake=ev,
                                        **{k: errors[k] for k in options}))
    if not arrays:
        return records
    cols = min(3, len(arrays))
    rows = (len(arrays) + cols - 1) // cols
    fig, panels = plt.subplots(rows, cols, figsize=(3.8 * cols + .55, 2.6 * rows + 1.7), squeeze=False)
    fig.subplots_adjust(left=.09, right=.975, top=1 - .91 / fig.get_figheight(),
                        bottom=.88 / fig.get_figheight(), wspace=.33, hspace=.60)
    heading(fig, "Epicentral errors on the same calibration earthquakes\nEach earthquake is withheld before estimating any correction",
            fontsize=14, y=.976)
    colors = {"BP": "#244e86", "MUSIC": "#ad4e35"}
    max_error = max(q[k] for q in records for k in options)
    upper_km = max(5, 5 * np.ceil(1.05 * max_error / 5))
    for axis, (event, array) in zip(panels.flat, arrays):
        folder = source / event / array
        first = (folder / "README.md").read_text().splitlines()[0].lstrip("# ")
        title, region = first.split(" · ", 1)
        axis.set_title(" ".join(title.split()) + "\n" + region.replace("N = ", "N="), fontsize=9)
        for method, offset in (("BP", -.08), ("MUSIC", .08)):
            accepted = [q for q in records if (q['mainshock'], q['array'], q['method']) == (event, array, method)]
            if not accepted:
                continue
            errors = np.array([[q[k] for k in options] for q in accepted])
            x = np.arange(len(options)) + offset
            axis.plot(x, errors.T, lw=.45, color=colors[method], alpha=.14)
            axis.plot(x, np.median(errors, axis=0), color=colors[method], marker="o",
                      ms=4, lw=1.9, label=f"{method} ({len(accepted)})")
        axis.set_xticks(range(4), labels, fontsize=8)
        axis.set_xlim(-.30,3.32)
        axis.set_ylim(0, upper_km)
        axis.set_ylabel("Epicentral error (km)", fontsize=8)
        axis.grid(axis="y", lw=.5, color=".9")
        axis.legend(loc="upper right", framealpha=.90, fontsize=8, borderpad=.2)
    for axis in list(panels.flat)[len(arrays):]:
        axis.set_axis_off()
    fig.text(.09, .025, "Thin lines show individual earthquakes. Thick lines give median errors for BP and MUSIC. "
             "Parentheses give the number\nof withheld earthquakes with all three corrections. N in each title gives the size of the mainshock array.", fontsize=8.4)
    for ext in ("png","pdf"):
        fig.savefig(source / ("same_earthquake_errors." + ext), dpi=190)
    plt.close(fig)
    table(source/"same_earthquake_errors.tsv", tuple(records[0]), records)
    return records

def summary(source, repo):
    fig, axes = plt.subplots(2, 3, figsize=(10.9, 6.5), sharex=True)
    fig.subplots_adjust(
        left=0.145, right=0.97, top=0.80, bottom=0.18, wspace=0.65, hspace=0.73
    )
    heading(
        fig,
        "Do nearby earthquakes improve the locations?\nChange in epicentral error when each calibration earthquake is withheld",
        fontsize=14,
        y=0.967,
    )
    records = []
    widths = []
    links = []
    labels = []
    with (repo / "catalog/events.csv").open() as f:
        catalog_rows = list(csv.DictReader(f))
    for ax, (label, tag, *arrays) in zip(axes.flat, EVENTS, strict=True):
        ev = next(v for v in catalog_rows if tag in v["event_name"])
        title = f"{ev['utc'][:10]} M{float(ev['mag']):.1f} {label}"
        labels.append(title)
        ax.set_title(title, fontsize=10)
        ax.axvline(0, color=".58", lw=0.8)
        case_links = []
        for k, array in enumerate(arrays):
            folder = source / label / array
            if not folder.is_dir():
                continue
            area = (
                repo
                / "catalog_comparisons"
                / ev["utc"][:4]
                / ev["event_name"]
                / "full"
                / array
            )
            nstations = sum(
                v["trial"] == "common"
                for v in read_rows(next(area.glob("*_stations.tsv")))
            )
            case_links.append(
                f"[{REGION[array[:2]]} (N={nstations})]({label}/{array}/README.md)"
            )
            for j, method in enumerate(("BP", "MUSIC")):
                index = k * 2 + j
                values = read_rows(folder / (method + "_withheld.tsv"))
                first = {
                    v["event"]: float(v["error_km"])
                    for v in values
                    if v["correction"] == "ordinary"
                }
                for offset, key in enumerate(OPTIONS):
                    v = [
                        float(q["error_km"]) - first[q["event"]]
                        for q in values
                        if q["correction"] == key and q["error_km"]
                    ]
                    if v:
                        median = float(np.median(v))
                        ax.scatter(
                            median,
                            index + (offset - 1) * 0.17,
                            s=37,
                            marker=MARKS[key],
                            c=COLORS[key],
                            edgecolor="white",
                            lw=0.4,
                            zorder=3,
                        )
                    else:
                        median = ""
                    records.append(
                        dict(
                            earthquake=label,
                            array=array,
                            method=method,
                            correction=key,
                            imaged_earthquakes=len(first),
                            independent_predictions=len(v),
                            median_change_km=median,
                            locations_improved=sum(float(x) < 0 for x in v),
                        )
                    )
                if not first:
                    ax.text(
                        0.04,
                        index,
                        "No coherent first P",
                        size=7,
                        va="center",
                        transform=ax.get_yaxis_transform(),
                        color=".4",
                    )
                for row in width_errors(
                    read_rows(folder / (method + "_apparent.tsv")),
                    (float(ev["lat"]), float(ev["lon"])),
                ):
                    widths.append(
                        dict(earthquake=label, array=array, method=method, **row)
                    )
        ax.set(
            yticks=range(4),
            yticklabels=[
                REGION[a[:2]] + " " + m for a in arrays for m in ("BP", "MUSIC")
            ],
            ylim=(3.55, -0.55),
        )
        ax.tick_params(labelsize=7.5)
        links.append("**" + title + "** · " + " / ".join(case_links))
    bound = max(
        3.0,
        1.15
        * max(
            (
                abs(float(v["median_change_km"]))
                for v in records
                if v["median_change_km"] != ""
            ),
            default=2,
        ),
    )
    for ax in axes.flat:
        ax.set_xlim(-bound, bound)
    for ax in axes[-1]:
        ax.set_xlabel("Change in error (km)", fontsize=9)
    fig.legend(
        handles=[
            Line2D([], [], marker=MARKS[k], ls="", color=COLORS[k], label=LABELS[k])
            for k in OPTIONS
        ],
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.08),
        frameon=False,
        fontsize=9,
    )
    fig.text(
        0.05,
        0.026,
        "A point left of zero means smaller errors. Each point is the median of paired differences for the same withheld earthquakes.\nA missing symbol means the remaining earthquakes could not constrain that correction.",
        fontsize=8.25,
    )
    for ext in ("pdf", "png"):
        fig.savefig(source / ("withheld_location_errors." + ext), dpi=175)
    plt.close(fig)
    table(source / "withheld_summary.tsv", tuple(records[0]), records)
    if widths:
        table(source / "smoothing_lengths.tsv", tuple(widths[0]), widths)
    fig, ax = plt.subplots(1, 2, figsize=(8.5, 4.3))
    fig.subplots_adjust(left=0.09, right=0.975, top=0.78, bottom=0.22, wspace=0.36)
    heading(
        fig,
        "How densely must nearby earthquakes sample the rupture?\nThree other earthquakes within 50 or 100 km of the omitted P location",
        fontsize=13,
        y=0.97,
    )
    descriptive = []
    density_max = max((float(v[k]) for v in widths if v["error_50_km"] != "" and v["error_100_km"] != "" for k in ("error_50_km","error_100_km")), default=1.)
    for axis, method in zip(ax, ("BP", "MUSIC"), strict=True):
        selected = [v for v in widths if v["method"] == method]
        sizes = [
            sum(v[k] != "" for v in selected) for k in ("error_50_km", "error_100_km")
        ]
        matched = [
            v for v in selected if v["error_50_km"] != "" and v["error_100_km"] != ""
        ]
        for v in matched:
            axis.plot(
                [0, 1],
                [v["error_50_km"], v["error_100_km"]],
                lw=0.65,
                color="#b5b1bc",
                zorder=1,
            )
        if matched:
            med = np.median(
                [[v["error_50_km"], v["error_100_km"]] for v in matched], axis=0
            )
            axis.plot(
                [0, 1],
                med,
                "o-",
                color="#5a397b",
                lw=2.2,
                ms=5,
                label="Median",
                zorder=2,
            )
            descriptive.append(
                f"{method} had {len(matched)} paired {'test' if len(matched)==1 else 'tests'}, with median errors of {med[0]:.1f} and {med[1]:.1f} km at 50 and 100 km."
            )
        else:
            axis.text(
                0.5,
                0.5,
                "No common withheld locations",
                ha="center",
                transform=axis.transAxes,
                fontsize=9,
            )
            descriptive.append(
                f"{method} had no withheld locations supported at both distances."
            )
        axis.set(
            xlim=(-0.25, 1.25),
            ylim=(0, None),
            xticks=[0, 1],
            xticklabels=[
                f"50 km\n{sizes[0]} supported",
                f"100 km\n{sizes[1]} supported",
            ],
            ylabel="Withheld epicentral error (km)",
        )
        axis.set_ylim(0, max(1., 1.15*density_max))
        axis.set_title(f"{method} · {len(matched)} paired {'comparison' if len(matched)==1 else 'comparisons'}", fontsize=10)
        axis.tick_params(labelsize=8)
    fig.text(
        0.09,
        0.035,
        "Each gray line follows the same omitted earthquake in one array. Counts below the axis include every supported prediction.\nA local correction is left blank where fewer than three observed earthquakes constrain it.",
        fontsize=8,
    )
    for ext in ("pdf", "png"):
        fig.savefig(source / ("calibration_earthquake_density." + ext), dpi=180)
    plt.close(fig)
    lines = [
        "# Correcting rupture locations with nearby earthquakes",
        "",
        "Each of the six mainshocks was tested with two arrays. Each calibration earthquake was removed in turn before fitting the corrections or identifying unusual locations. Its catalog epicenter provides an independent check.",
        "",
        "![Location errors for each earthquake, array and method](withheld_location_errors.png)",
        "",
        "Third-root BP and MUSIC image the first P from each nearby earthquake at its catalog depth. The station travel-time correction changes the predicted arrival at each station before the mainshock is imaged. A single map shift translates all ordinary source locations equally. A smoothed map lets the translation change along the rupture. A single shift preserves rupture extent and speed exactly. A spatially varying correction can change both. [Slowness-enhanced backprojection, Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)",
        "",
        "## Locations and mainshock rupture",
        "",
        *([f"- {v}" for v in links]),
        "",
        "## Earthquake spacing",
        "",
        "![Withheld earthquake errors for two spatial smoothing lengths](calibration_earthquake_density.png)",
        "",
        " ".join(descriptive)
        + " The plotted errors measure agreement with the catalog. A sparse array of calibration earthquakes gives little evidence about how path corrections vary along the rupture.",
        "",
        "The local map averages apparent-to-catalog displacement vectors with Gaussian weights. At least three other earthquakes must lie within the smoothing distance. The 50 or 100 km distance is chosen on the training earthquakes alone. With six or more training events, a vector is flagged if its disagreement with its three nearest neighbors exceeds both 10 km and the median disagreement plus three scaled median absolute deviations. The held-out earthquake never influences that decision. Measured offsets can include path structure, source complexity and catalog error.",
        "",
        "[Station travel-time correction](../sebp/README.md) · [Earthquake-by-earthquake measurements](withheld_summary.tsv) · [50 and 100 km tests](smoothing_lengths.tsv)",
    ]
    (source / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    summary(args.source, Path(__file__).resolve().parents[1])
