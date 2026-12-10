"""Compare stacking roots on the six reference earthquakes, Haiti and the Venezuela doublet."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from bp_plots import array_name
from bp_stack import dist_az, KM_PER_DEG
from plot_paired_imaging import footer, save
from rupture_velocity import slope

REPO = Path(__file__).resolve().parents[1]
CASES = (
    ("Wenchuan", "usp000g650", "EU_az320"),
    ("Maule", "official20100227063411530_30", "NA_az345"),
    ("Tohoku", "official20110311054624120_30", "NA_az040"),
    ("Wharton Basin", "official20120411083836720_20", "EU_az325"),
    ("Gorkha", "us20002926", "EU_az315"),
    ("Illapel", "us20003k7a", "NA_az345"),
    ("Haiti", "usp000h60h", "EU_az045"),
    ("San Felipe, Venezuela", "us6000t7zc", "EU_az035"),
    ("Catia La Mar, Venezuela", "us6000t7zp", "NA_az000"),
)


def measurements(folder, event):
    """Use relative RMS beam amplitude and locations at jointly isolated N=2 and N=3 times."""
    file = next(folder.glob("*_BP_roots.tsv"))
    with file.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    series = []
    for n in (1, 2, 3):
        selected = [r for r in rows if int(r["root"]) == n]
        t, y, x, power, good = np.array(
            [
                [float(r[c]) for r in selected]
                for c in (
                    "time_s",
                    "latitude",
                    "longitude",
                    "relative_power",
                    "isolated_interior_above_5pct",
                )
            ]
        )
        radius = dist_az(float(event["lat"]), float(event["lon"]), y, x)[0] * KM_PER_DEG
        series.append((t, np.sqrt(power), good.astype(bool), radius, y, x))
    if not all(np.array_equal(series[0][0], s[0]) for s in series[1:]):
        raise ValueError(f"Stacking roots have different source times for {folder}")
    t = series[0][0]
    two, three = series[1:]
    joint = two[2] & three[2] & (t >= 0)
    separation = (
        dist_az(two[4][joint], two[5][joint], three[4][joint], three[5][joint])[0]
        * KM_PER_DEG
    )
    with next(folder.glob("*_BP_root_stations.tsv")).open() as stream:
        stations = sum(1 for _ in csv.DictReader(stream, delimiter="\t"))
    stats = dict(
        stations=stations,
        common_seconds=int(joint.sum()),
        median_position_change_km=np.median(separation) if len(separation) else np.nan,
    )
    for n, (_, amp, use, distance, _, _) in enumerate(series, 1):
        stats[f"peak_time_N{n}_s"] = t[np.argmax(amp)]
        stats[f"isolated_seconds_N{n}"] = int(use.sum())
        stats[f"radial_extent_p95_N{n}_km"] = (
            np.percentile(distance[use], 95) if use.any() else np.nan
        )
        if n > 1:
            fit = slope(t[joint], distance[joint])
            stats[f"common_radial_speed_N{n}_km_s"] = fit[0] if fit else np.nan
    return file, series, stats


def review():
    out = REPO / "validation/bp-roots"
    with (REPO / "catalog/events.csv").open() as stream:
        events = {r["id"]: r for r in csv.DictReader(stream)}
    fig, axes = plt.subplots(3, 3, figsize=(10.2, 7.4))
    fig.subplots_adjust(
        left=0.072, right=0.985, bottom=0.135, top=0.865, wspace=0.24, hspace=0.64
    )
    lines = []
    all_arrays = []
    for ax, (name, uid, array) in zip(axes.flat, CASES, strict=True):
        ev = events[uid]
        event = ev["event_name"]
        folder = out / "catalog" / event[:4] / event
        for directory in sorted(p for p in folder.iterdir() if p.is_dir()):
            file, series, stats = measurements(directory, ev)
            all_arrays.append(
                dict(
                    earthquake=name, date=ev["utc"][:10], array=directory.name, **stats
                )
            )
            if directory.name != array:
                continue
            for n, ((t, amp, *_), color) in enumerate(
                zip(series, ("#888888", "#007b83", "#96274d")), 1
            ):
                ax.plot(t, amp, color=color, lw=1.15, label=f"N={n}")
            ax.set(xlim=(t[0], t[-1]), ylim=(0, 1.05), yticks=(0, 0.5, 1))
            ax.tick_params(labelsize=8)
            ax.set_title(
                f"{ev['utc'][:10]}   M{ev['mag']} {name}\n{array_name(array)} (N={stats['stations']})",
                fontsize=8.5,
            )
            if ax.get_subplotspec().is_last_row():
                ax.set_xlabel("Time after origin (s)", fontsize=8)
            if ax.get_subplotspec().is_first_col():
                ax.set_ylabel("Relative peak amplitude", fontsize=8)
            path = file.relative_to(out).with_suffix("")

            def number(value):
                return f"{value:.1f}" if np.isfinite(value) else "—"

            lines.append(
                f"| {ev['utc'][:10]} {name} | {array_name(array)} ({stats['stations']}) | "
                f"{stats['isolated_seconds_N2']} / {stats['isolated_seconds_N3']} | {stats['common_seconds']} | "
                f"{number(stats['median_position_change_km'])} | "
                f"{number(stats['radial_extent_p95_N2_km'])} / {number(stats['radial_extent_p95_N3_km'])} | "
                f"[Maps & curves]({path}.pdf) · [Movie]({path}.mp4) |"
            )
    if len(lines) != len(CASES):
        raise ValueError("At least one reference earthquake or array is missing")
    figure_heading(fig,
        "Effect of stacking root on peak P-wave beam amplitude", fontsize=13, y=0.98
    )
    fig.legend(
        *axes.flat[0].get_legend_handles_labels(),
        loc="upper center",
        bbox_to_anchor=(0.5, 0.95),
        ncol=3,
        frameon=False,
    )
    footer(
        fig,
        "Each curve shows the square root of peak beam power at each second, divided by its own maximum. Both Venezuela origins are shown. They occurred 32 s apart and their P wave trains overlap.",
    )
    save(fig, out, "Reference_Haiti_Venezuela_peak_amplitudes")
    with (out / "stacking_root_measurements.tsv").open("w") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=all_arrays[0], delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        for row in all_arrays:
            writer.writerow(
                {
                    k: f"{v:.5g}" if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
            )
    page = out / "README.md"
    prior = page.read_text()
    # Preserve links to the independent 2004 Sumatra, Denali and Wenchuan Alaska examples.
    examples = prior[
        prior.index("| Earthquake and array |") : prior.index("\nThe top maps")
    ]
    body = [
        "# Effect of the BP stacking root", "", "**In short:** BP here stacks the cube roots of the traces (N = 3). This page compares that with ordinary stacking (N = 1) and square roots (N = 2), on the same seismograms. Higher roots weaken pulses that are seen at only part of the array. They do not change the times and places of strong pulses much.",
        "",
        "Production uses N=3. Each test below uses identical accepted P records, station weights, shifts, travel times and source grid. Take the signed Nth root of each station amplitude before summing, then restore the signed Nth power of the sum. The root controls the influence of arrivals that disagree across the array. [Muirhead and Datt (1976)](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x) · [Maule backprojection study](https://doi.org/10.1029/2011JB008576) · [EarthScope software](https://github.com/iris-edu/backprojection)",
        "",
        "![Peak amplitude histories for the six reference earthquakes, Haiti, and both Venezuela origins](Reference_Haiti_Venezuela_peak_amplitudes.png)",
        "",
        "[Print figure](Reference_Haiti_Venezuela_peak_amplitudes.pdf) · [Measurements for every array in these earthquakes](stacking_root_measurements.tsv)",
        "",
        "| Earthquake | Array (stations) | Isolated seconds N=2 / 3 | Seconds in common | Median shift (km) | 95th percentile distance N=2 / 3 (km) | All three roots |",
        "|---|---|---:|---:|---:|---:|---|",
        *lines,
        "",
        "Distances are measured from the hypocenter to isolated interior maxima above 5% of peak power. The same N=2 point-source contour is used for all three roots in this experiment. Position shifts use only seconds retained by both stacks. The distance percentile describes the imaged radiation and can depend on array direction. The table of measurements also gives the radial speed fitted after 10 s on the common times when sufficient peaks span at least 10 s.",
        "",
        "At Wharton the European array places a secondary pulse at 101 s with all three roots. Its relative amplitude falls from 0.82 (N=1) to 0.63 (N=2) and 0.52 (N=3). At Haiti the European N=2 and N=3 stacks have a median separation of 0 km on 16 shared seconds, yet their 95th percentile distances differ by 39 km. Agreement at the strongest pulses alone can conceal a difference in the inferred rupture extent.",
        "",
        "The M7.2 San Felipe and M7.5 Catia La Mar origins are 32 s apart. A late pulse timed from the first origin can include radiation from the second earthquake.",
        "",
        "## Additional array examples",
        "",
        examples.strip(),
        "",
        "The top maps integrate beam power through time. The middle panels plot radial migration. The lower panels give relative RMS peak beam amplitude. Movies zoom to the retained locations when at least two stacks have ten isolated peaks spanning 10 s.",
        "",
        "[All catalog earthquakes and arrays](catalog/README.md) · [BP guide](../../guides/backprojection.md)",
    ]
    page.write_text("\n".join(body) + "\n")


if __name__ == "__main__":
    review()
