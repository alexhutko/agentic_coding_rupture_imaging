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
                ax.annotate(f"{label or row['event'].split('_',4)[-1].split('_')[0]} {residual:+.2f}",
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
        "Kanamori and Rivera introduced the W-phase inversion for rapid estimates of seismic moment. Duputel and colleagues tested it systematically on large earthquakes. This independent Python implementation fits one deviatoric moment tensor to three-component displacement using QSSP Green functions in PREM. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)",
        "",
        "Choose **20, 30 or 45 minutes after origin**. The earlier solution uses closer stations whose W-phase windows have already ended. Each cutoff is applied to raw counts before response removal. Cached data allow all three estimates to be made without waiting for another earthquake.",
        "",
        "| Data through | Accepted / checked | Poor fit or azimuth coverage | Too few records | Archive unavailable |",
        "|---|---:|---:|---:|---:|",
    ]
    accuracy = [
        "| Data through | Comparisons with USGS Mw | Within ±0.4 | Within ±0.2 | Median ΔMw | Median stations |",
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
        "The accuracy percentages use only qualifying fits with a USGS moment magnitude. The USGS W-phase solution may use some of the same seismograms.",
        "",
        "Event pages also give the catalog W-phase magnitude (Mww) beside each calculation. ComCat identifies the contributing agency. [Published W-phase magnitudes and sources](wphase/usgs_wphase.tsv)",
        "",
        "![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)",
        "",
        "Use the 45-minute qualifying fit for the calculated Mw in comparison movie titles. The USGS catalog magnitude remains in the earthquake heading. The file below gives every event, station count, azimuthal gap, distance range, centroid delay, variance reduction and magnitude type.",
        "",
        "[Station maps and waveform fits by earthquake](wphase/events/README.md) · [All catalog events and data windows](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)",
        "",
        "## Choosing a deadline",
        "",
        "The time contours depend on epicentral distance and source depth in PREM, independent of azimuth. They mark the end of P + 15 s per degree plus a 100 s filter margin, up to 90°. The inversion separately requires eight distinct stations, a largest azimuthal gap of 200° or less and positive overall variance reduction. Any public network with suitable three-component LH records can contribute. Variance reduction is 100 × (1 − residual energy / observed energy), using the weighted displacements across all stations and components. A perfect fit gives 100%. A positive value means the fitted tensor explains some energy. The positive cutoff is permissive. Lata qualified at 0.8% and its +45 min Mw was 0.72 above the catalog value. Inspect the station fits before using a low-variance-reduction magnitude.",
        "",
        "![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)",
        "",
        "[Station windows and SNR](wphase/station_windows.tsv) · [Recording networks, dataset DOIs and FDSN records](wphase/recording_networks.tsv)",
        "",
        "## Calculate a magnitude",
        "",
        "`run_rupture_imaging --method wphase --event Tohoku --minutes 30`",
        "",
        "Fast requests +20 min and full requests +45 min. To measure all three, add `--minutes 20 30 45`. A later update retains earlier estimates and requests the missing part of an already downloaded channel.",
        "",
        "From a checkout, `python -m resource_monitoring.wphase_catalog --jobs 4` runs all three windows for the catalog and resumes completed events. Add `--offline` to use downloaded records.",
        "",
        "Records span 20°–90°. Fit P to P + 15 seconds per degree in the 100–500 s band. The search varies centroid time and duration at the catalog hypocenter, with the triangular source constrained to start at or after the origin. At least eight stations, positive variance reduction and an azimuthal gap no larger than 200° are required for a reported magnitude. Inspect the station coverage for one-sided geometries. A single centroid can underestimate long or complex ruptures.",
        "",
        "[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)",
    ]
    if set(large_aftershocks) == {"Lebu", "Lata"}:
        lebu, lata = (large_aftershocks[k] for k in ("Lebu", "Lata"))
        pos = lines.index("## Choosing a deadline")
        lines[pos:pos] = [
            f"Two aftershocks give large errors. At +45 min Lebu gave Mw {float(lebu['Mw']):.2f} "
            f"(USGS {float(lebu['USGS_magnitude']):.1f}), 87 min after the Mw 8.8 Maule mainshock. "
            f"Lata gave Mw {float(lata['Mw']):.2f} (USGS {float(lata['USGS_magnitude']):.1f}), "
            "11 min after the Mw 8.0 Santa Cruz mainshock. The two fits explain only "
            f"{100 * float(lebu['variance_reduction']):.0f}% and {100 * float(lata['variance_reduction']):.1f}% "
            "of the waveform variance. Long-period motion from the preceding earthquakes may contribute. "
            "[USGS Lebu](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h7sq) · "
            "[USGS Lata](https://earthquake.usgs.gov/earthquakes/eventpage/usc000f1se)",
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
            "Wall time starts with the records on disk and ends after response removal, filtering and fitting the tensor. Each row counts qualifying earthquakes with a saved timing. Half finished within the third column and nine out of ten within the fourth. The first earthquake at a new Green-function depth also pays the cost of calculating those synthetics.",
            "",
            "| Records through | Earthquakes timed | Wall time for 50% | Wall time for 90% |",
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
