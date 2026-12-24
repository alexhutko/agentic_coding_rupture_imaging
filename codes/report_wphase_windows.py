"""Summarize real, elapsed-time W-phase fits and missing solutions for the whole catalog."""

from figure_titles import heading as figure_heading

import argparse
import csv
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wphase_magnitude import COLUMNS, MINUTES, SOURCE_MODEL


def distance_coverage(rows, checks, out):
    """Show which epicentral distances have a complete W-phase window by each deadline."""
    from collections import defaultdict
    from network_credits import DATASET_FIELDS, network_datasets, registry_index

    windows = []
    networks = defaultdict(set)
    registry = registry_index()
    distances, ready = [], []
    for row in rows:
        if row["status"] not in ("fit", "poor coverage or fit"):
            continue
        name = row["event"]
        roster = checks / name / (str(row["minutes"]) + "min_stations.tsv")
        if not roster.is_file():
            raise FileNotFoundError(roster)
        codes = defaultdict(set)
        with roster.open() as stream:
            for obs in csv.DictReader(stream, delimiter="\t"):
                windows.append(
                    (
                        name,
                        row["minutes"],
                        *(
                            obs[k]
                            for k in (
                                "station",
                                "distance_deg",
                                "azimuth_deg",
                                "P_s",
                                "W_end_s",
                                "SNR",
                            )
                        ),
                    )
                )
                net, station = obs["station"].split(".")[:2]
                codes[net].add(station)
                if int(row["minutes"]) == 45:
                    distances.append(float(obs["distance_deg"]))
                    ready.append((float(obs["W_end_s"]) + 100) / 60)
        for net, _, title, doi, url in network_datasets(
            codes, name[:10].replace("_", "-"), registry
        ):
            networks[(net, title, doi, url)].update(codes[net])
    with (out / "station_windows.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "event",
                "minutes",
                "station",
                "distance_deg",
                "azimuth_deg",
                "P_s",
                "W_end_s",
                "SNR",
            )
        )
        writer.writerows(windows)
    with (out / "recording_networks.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(DATASET_FIELDS)
        for (net, title, doi, url), sites in sorted(networks.items()):
            writer.writerow((net, len(sites), title, doi, url))

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.6, 3.8), width_ratios=(1.18, 1))
    fig.subplots_adjust(left=0.095, right=0.97, top=0.80, bottom=0.26, wspace=0.35)
    figure_heading(fig,
        "When can a station contribute to a W-phase magnitude?", y=0.96, fontsize=13
    )
    ax.scatter(
        distances,
        ready,
        s=2.4,
        color="#375d73",
        alpha=0.23,
        edgecolor="none",
        rasterized=True,
    )
    for m in MINUTES:
        ax.axhline(m, linewidth=0.7, ls="--", color="#9b693f")
        ax.text(21, m + 0.55, f"{m} min", fontsize=7, color="#865832")
    ax.set(
        xlabel="Epicentral distance (°)",
        ylabel="Minutes after origin",
        xlim=(20, 91),
        ylim=(9, 47.3),
    )
    ax.set_title("End of the W-phase window + 100 s", fontsize=9)
    for y, m in enumerate(MINUTES):
        subset = [r for r in rows if int(r["minutes"]) == m and r["status"] == "fit"]
        if not subset:
            continue
        far = np.array([float(r["maximum_distance_deg"]) for r in subset])
        lo, med, hi = np.percentile(far, [10, 50, 90])
        bx.plot([lo, hi], [y, y], lw=3.2, color="#94b8c5", solid_capstyle="round")
        bx.plot(med, y, "o", color="#295a6e", ms=6)
        bx.annotate(
            f"{med:.0f}°",
            (med, y),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )
    bx.set(
        xlim=(20, 91),
        ylim=(-0.4, 2.65),
        yticks=range(3),
        yticklabels=["+20 min", "+30 min", "+45 min"],
        xlabel="Epicentral distance (°)",
    )
    bx.set_title("Farthest station in each accepted fit", fontsize=9)
    fig.text(
        0.5,
        0.055,
        "Left: station–earthquake pairs in the 45-minute inversions. Right: median and 10th–90th percentiles across earthquakes.",
        ha="center",
        fontsize=8,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("W_phase_data_by_distance." + ext), dpi=180)
    plt.close(fig)


def summarize(catalog, checks, out):
    out.mkdir(parents=True, exist_ok=True)
    with catalog.open() as f:
        events = list(csv.DictReader(f))
    rows = []
    for event in events:
        check = checks / event["event_name"] / "magnitudes.tsv"
        current = []
        if check.is_file():
            with check.open() as f:
                current = [
                    r
                    for r in csv.DictReader(f, delimiter="\t")
                    if r.get("source_model") == SOURCE_MODEL
                ]
        if current:
            interruption = check.parent / "download-result.txt"
            if interruption.is_file() and all(
                r["status"] == "insufficient records"
                and not int(r.get("stations") or 0)
                for r in current
            ):
                for row in current:
                    row.update(
                        status="archive unavailable",
                        reason="Archive request stopped before usable records arrived",
                    )
            rows.extend(current)
        else:
            for m in MINUTES:
                rows.append(
                    dict(
                        event=event["event_name"],
                        minutes=str(m),
                        status="pending",
                        source_model=SOURCE_MODEL,
                        USGS_type=event["mag_type"],
                        USGS_magnitude=event["mag"],
                    )
                )
    tmp = out / "catalog.part"
    with tmp.open("w") as f:
        writer = csv.DictWriter(f, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(dict(row, Mw=f"{float(row['Mw']):.2f}" if row.get("Mw") else "",
                              reason=row.get("reason") or "—") for row in rows)
    tmp.replace(out / "catalog.tsv")
    results = []
    fig, axes = plt.subplots(3, 1, figsize=(8.7, 6.7), sharex=True)
    fig.subplots_adjust(left=0.105, right=0.97, top=0.86, bottom=0.15, hspace=0.27)
    ordered = sorted(events, key=lambda e: (float(e["mag"]),e["utc"]))
    offsets = {e["event_name"]: i+1 for i,e in enumerate(ordered)}
    limit = .8
    aftershocks = {"usp000h7sq": "Lebu", "usc000f1se": "Lata"}
    large_aftershocks = {}
    for m, ax in zip(MINUTES, axes, strict=True):
        window = [r for r in rows if int(r["minutes"]) == m]
        fits = [
            r
            for r in window
            if r["status"] == "fit" and r["USGS_type"].lower().startswith("mw")
        ]
        poor = [
            r
            for r in window
            if r["status"] == "poor coverage or fit"
            and r.get("Mw_minus_USGS")
            and r["USGS_type"].lower().startswith("mw")
        ]
        delta = np.array([float(r["Mw_minus_USGS"]) for r in fits])
        counts = Counter(r["status"] for r in window)
        ax.axhspan(-0.4, 0.4, color="#f5efdf")
        ax.axhspan(-0.2, 0.2, color="#e4eddf")
        ax.axhline(0, color=".3", lw=0.65)
        if fits:
            ax.scatter(
                [offsets[r["event"]] for r in fits],
                np.clip(delta,-limit,limit),
                s=10,
                color="#326079",
                edgecolors="none",
            )
        if poor:
            ax.scatter(
                [offsets[r["event"]] for r in poor],
                np.clip([float(r["Mw_minus_USGS"]) for r in poor],-limit,limit),
                s=19,
                marker="x",
                lw=0.8,
                color="#b76423",
            )
        m24 = [r for r in window if r["status"] != "pending"]
        ax.set_title(
            f"{m} min after origin   ·   {len(fits)} accepted Mw comparisons of {len(m24)} events checked",
            loc="left",
            fontsize=9,
        )
        ax.set_ylabel("ΔMw", fontsize=9)
        ax.set_ylim(-limit, limit)
        ax.set_yticks([-.8,-.4,0,.4,.8])
        for row in [*fits,*poor]:
            label = aftershocks.get(row["event"].rsplit("_",1)[-1])
            residual = float(row["Mw_minus_USGS"])
            if label and m==45:
                large_aftershocks[label] = row
            if abs(residual)>limit:
                x = offsets[row["event"]]
                y = np.copysign(limit,residual)
                ax.plot(x,y,"^" if y>0 else "v",color="#294453",ms=5,clip_on=False)
                ax.annotate(f"{label or ' '.join(row['event'].split('_',4)[-1].split('_')[:2])} {residual:+.2f}",
                            (x,y),xytext=(4,-9 if y>0 else 8),textcoords="offset points",fontsize=7,
                            bbox=dict(fc="white",alpha=.86,ec="none",pad=.5))
        unavailable = [
            offsets[r["event"]]
            for r in window
            if r["status"] in ("insufficient records", "archive unavailable")
        ]
        ax.plot(
            unavailable,
            np.full(len(unavailable), 0.018),
            "|",
            color=".49",
            ms=3.2,
            transform=ax.get_xaxis_transform(),
            clip_on=True,
        )

        def pct(e):
            return f"{(abs(delta) <= e).mean():.0%}" if len(delta) else "—"

        results.append(
            (
                m,
                len(m24),
                len(fits),
                counts["poor coverage or fit"],
                counts["insufficient records"],
                counts["archive unavailable"],
                f"{len(fits) / len(m24):.0%}" if m24 else "—",
                pct(0.4),
                pct(0.2),
                f"{np.median(delta):+.2f}" if len(delta) else "—",
                f"{np.median([int(r['stations']) for r in fits]):.0f}" if fits else "—",
            )
        )
    mags=np.array([float(e["mag"]) for e in ordered])
    ticks=[m for m in (7.0,7.1,7.2,7.3,7.4,7.5,7.7,8.0,9.1) if np.any(mags==m)]
    # Equal horizontal spacing per event. Tick labels show the magnitude at that rank.
    idx=[int(np.median(np.flatnonzero(mags==m)))+1 for m in ticks]
    shown=[]
    for i in reversed(range(len(idx))):
        if not shown or idx[shown[-1]]-idx[i]>=18:shown.append(i)
    shown=shown[::-1]
    axes[-1].set(xlim=(-4,len(events)+5), xticks=[idx[i] for i in shown],
                 xticklabels=[str(ticks[i]) for i in shown], xlabel="USGS magnitude (earthquakes ordered from smallest to largest)")
    figure_heading(fig,
        "Calculated W-phase Mw minus the USGS moment magnitude", fontsize=14, y=0.97
    )
    fig.text(
        0.5,
        0.90,
        "Blue: accepted fits     Orange ×: poor coverage or fit     Bands: ±0.2 and ±0.4 magnitude units",
        ha="center",
        fontsize=8.5,
    )
    fig.text(
        0.5,
        0.038,
        "Each horizontal position is one earthquake. Gray ticks mark insufficient records. Triangles at the limits give the measured residual.",
        ha="center",
        fontsize=7.6,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("W_phase_elapsed_time_residuals." + ext), dpi=190)
    plt.close(fig)
    distance_coverage(rows, checks, out)
    guide = out.parent / "wphase.md"
    lines = [
        "# W-phase moment magnitude",
        "",
        "The W phase is a long-period wave that arrives soon after P. It gives a quick and stable estimate of the moment of a large earthquake. The program here fits one moment tensor, with no volume change, to ground displacement on three components. Kanamori and Rivera introduced the method, and Duputel and colleagues tested it on many large earthquakes. The program was written for this project and uses the PREM Earth model and Wang's program QSSP. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)",
        "",
        "## Two passes",
        "",
        "1. **First pass.** The source stays at the hypocenter. Periods of 100–500 s give a first Mw.",
        "2. **Second pass.** The periods depend on the first Mw. Larger earthquakes last longer, so they need longer periods. The table is from Duputel et al. (2012).",
        "",
        "| First Mw | Periods in the second pass | May the source move? |",
        "|---|---|---|",
        "| 8.0 or more | 200–1000 s | Yes |",
        "| 7.5 to 8.0 | 150–500 s | Yes |",
        "| 7.0 to 7.5 | 120–500 s | No |",
        "| Below 7.0 | 100–250 s | No |",
        "",
        "The stations are always the same 100, called GSN+ here. They were chosen once for good long-period records and even spacing. [Why the source may move, and the largest earthquakes](#why-the-source-may-move)",
        "",
        "## Results",
        "",
        "**How soon do you need the magnitude?** Choose 20, 30 or 45 minutes after the origin time. An earlier estimate can use only the closer stations, because the W phase has not yet ended at the others. To imitate a real earthquake, the raw records are cut at that time before any processing.",
        "",
        "| Data through | Earthquakes with a magnitude | Poor fit or poor azimuth coverage | Too few records | Data center not available |",
        "|---|---:|---:|---:|---:|",
    ]
    accuracy = [
        "| Data through | Earthquakes compared with USGS Mw | Within ±0.4 | Within ±0.2 | Median difference (this project − USGS) | Median number of stations |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for (
        m,
        checked,
        n,
        weak,
        missing,
        unavailable,
        coverage,
        a,
        b,
        med,
        stations,
    ) in results:
        lines.append(
            f"| +{m} min | {n}/{checked} ({coverage}) | {weak} | {missing} | {unavailable} |"
        )
        accuracy.append(f"| +{m} min | {n} | {a} | {b} | {med} | {stations} |")
    lines += ["", *accuracy]
    lines += [
        "",
        "The second table includes only earthquakes with a magnitude reported here. The comparison is not fully independent, because the USGS may have used some of the same seismograms.",
        "",
        "The earthquake pages also show the published W-phase magnitude (Mww) next to the one calculated here, and the agency that calculated it. [Published W-phase magnitudes and sources](wphase/usgs_wphase.tsv)",
        "",
        "![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)",
        "",
        "Movie titles that show a calculated Mw use the 45-minute value. **Movies and figures made before December 10, 2026 show the value of the earlier one-pass method.** Page headings use the USGS catalog magnitude. The catalog table below gives, for every earthquake, the number of stations, the largest azimuth gap, the distance range, the position and time of the source, the periods, the variance reduction and the type of magnitude.",
        "",
        "[Station maps and waveform fits by earthquake](wphase/events/README.md) · [Catalog table](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)",
        "",
        "## How long to wait",
        "",
        "The figure below shows how long you must wait for a station at each distance. The curves mark the end of the W phase (P plus 15 s per degree) plus 100 s for the filter.\n\nA magnitude is reported only if there are at least eight stations, the largest gap in azimuth is 200° or less, and the variance reduction is above zero.\n\n**Variance reduction** says how much of the recorded motion the solution explains: 100% is a perfect fit, and 0% means it explains nothing. The earthquake pages also give it in words:\n\n| Fit quality | Variance reduction |\n|---|---|\n| Good | 60% or more |\n| Decent | 40 to 60% |\n| Poor | Below 40% |\n\nThese limits are those of Clinton et al. (2006) for moment tensors in southern California. Look at the waveform fits before you use a magnitude with a poor fit. [Clinton et al. (2006)](https://doi.org/10.1785/0120050241)",
        "",
        "![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)",
        "",
        "For every station in every fit, [one table](wphase/station_windows.tsv) gives the distance, azimuth, P time, end of the W phase and signal-to-noise ratio. [Another table](wphase/recording_networks.tsv) lists the recording networks and their DOIs.",
        "",
        "## Calculate a magnitude",
        "",
        "`run_rupture_imaging --method wphase --event Tohoku --minutes 30`",
        "",
        "The fast settings use 20 minutes and the full settings 45 minutes. For all three, add `--minutes 20 30 45`. If you run it again with a later time, it keeps the earlier estimates and downloads only the missing part of the records.",
        "",
        "To calculate all three for the whole catalog, run `python -m resource_monitoring.wphase_catalog --jobs 4` in your copy of this repository. It skips earthquakes that are already done. Add `--offline` to use only records on your disk.",
        "",
        "The program uses stations at 20°–90°. It searches for the best center time and duration, and the source may not start before the origin time. Be careful when most stations are on one side of the earthquake.",
        "",
        "## Why the source may move",
        "",
        "The hypocenter is where the rupture starts. The W phase sees the middle of the whole rupture, which can be more than 100 km away. Duputel et al. (2012) search for this position too.",
        "",
        "- The search starts at the hypocenter. It can go up to 450 km sideways, and 25 km or 30% of the depth up or down, whichever is more. The depth stays at 12 km or more.",
        "- **No published position is used,** so the method works in real time.",
        "- For M8.0 and larger, the result is closer to the [Global CMT](https://doi.org/10.1016/j.pepi.2012.04.002) position than the hypocenter is. Below M7.5 it is not, so the source stays fixed there.",
        "",
        "![Distance from the Global CMT position, with the source fixed and free](wphase/W_phase_source_position.png)",
        "",
        "## The largest earthquakes",
        "",
        "![Magnitudes of all earthquakes of M8.0 and larger](wphase/W_phase_M8_and_larger.png)",
        "",
        "*Gray: source fixed, 100–500 s, the earlier method. Orange: one source, free to move, 200–1000 s. Green: two sources. Green rows: the second source helps, by the percentage points shown.*",
        "",
        "From Mw 8.5, two sources are tried. The second is kept only if it predicts stations left out of the fit at least 2 percentage points better. This limit was set after seeing these results.",
        "",
        "[Nealy and Hayes (2015)](https://doi.org/10.1016/j.pepi.2015.09.005) choose between one and two sources with the Akaike test. It was tried here, based on the abstract of their paper. It chose two sources for 26 of 28 earthquakes, also where the left-out stations showed no gain. The likely reason is that most of the misfit here comes from the simple Earth model and is not random, as the test assumes.",
        "",
        "## Number of stations",
        "",
        "| Stations in the list | Mw off by more than 0.15 (of 190 earthquakes) |",
        "|---:|---:|",
        "| 50 | 25 |",
        "| **100** | **22** |",
        "| 150 | 21 |",
        "| 200 | 21 |",
        "",
        "This test used the more difficult earthquakes on purpose. The source was free to move. The table counts the 190 earthquakes that had, with every list, at least 8 usable stations and no gap in direction larger than 200°.",
        "",
        "[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)",
    ]
    if set(large_aftershocks) == {"Lebu", "Lata"}:
        lebu, lata = (large_aftershocks[k] for k in ("Lebu", "Lata"))
        pos = lines.index("## How long to wait")
        lines[pos:pos] = [
            f"**Two aftershocks give large errors.** At +45 min Lebu gave Mw {float(lebu['Mw']):.2f} "
            f"(USGS {float(lebu['USGS_magnitude']):.1f}), 87 min after the Mw 8.8 Maule mainshock. "
            f"Lata gave Mw {float(lata['Mw']):.2f} (USGS {float(lata['USGS_magnitude']):.1f}), "
            "11 min after the Mw 8.0 Santa Cruz mainshock. The two fits explain only "
            f"{100 * float(lebu['variance_reduction']):.0f}% and {100 * float(lata['variance_reduction']):.1f}% "
            "of the waveform variance. Long-period waves from the mainshocks may still have been present. "
            "[USGS Lebu](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h7sq) · "
            "[USGS Lata](https://earthquake.usgs.gov/earthquakes/eventpage/usc000f1se)",
            "",
            "The 2021 M7.5 South Sandwich Islands earthquake is also far too large here (Mw 8.13 at +45 min), probably because an M8.1 followed within three minutes.",
            "",
        ]
    fits = {
        m: {
            r["event"]: float(r["Mw"])
            for r in rows
            if int(r["minutes"]) == m and r["status"] == "fit"
        }
        for m in MINUTES
    }
    where = lines.index("![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)")
    for earlier, later in ((20,30),(30,45)):
        shared = fits[earlier].keys() & fits[later].keys()
        if not shared:continue
        change = [abs(fits[later][e]-fits[earlier][e]) for e in shared]
        added = len(fits[later].keys()-fits[earlier].keys())
        lost = len(fits[earlier].keys()-fits[later].keys())
        text = (f"From +{earlier} to +{later} min, {added} additional earthquakes qualified"
                + (f" and {lost} earlier estimates no longer qualified" if lost else "") + ". "
                + f"For the {len(shared)} earthquakes with both estimates, the median absolute change in Mw was {np.median(change):.2f} and the 90th percentile was {np.percentile(change,90):.2f}.")
        lines[where:where] = [text,""]
        where += 2
    time_rows = []
    for m in MINUTES:
        measure = [
            float(r["processing_s"])
            for r in rows
            if int(r["minutes"]) == m and r.get("processing_s") and r["status"] == "fit"
        ]
        if measure:
            time_rows.append(
                f"| +{m} min | {len(measure)} | {np.median(measure):.1f} s | {np.percentile(measure, 90):.1f} s |"
            )
    if time_rows:
        pos = lines.index("## Calculate a magnitude")
        lines[pos:pos] = [
            "### Processing time on one CPU",
            "",
            "The time covers removing the instrument response, filtering and fitting, starting with the records on disk. Half of the earthquakes took less than the time in the third column, and nine out of ten less than the fourth. The first earthquake at a new depth takes longer, because its Green functions must be calculated.",
            "",
            "| Data through | Earthquakes timed | Half took less than | Nine in ten took less than |",
            "|---|---:|---:|---:|",
            *time_rows,
            "",
        ]
    guide.write_text("\n".join(lines) + "\n")
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("catalog", "checks", "out"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    summarize(a.catalog, a.checks, a.out)
