"""Summarize real, elapsed-time W-phase fits and missing solutions for the whole catalog."""

import argparse
import csv
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wphase_magnitude import COLUMNS, MINUTES, SOURCE_MODEL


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
        writer.writerows(dict(row, reason=row.get("reason") or "—") for row in rows)
    tmp.replace(out / "catalog.tsv")
    results = []
    fig, axes = plt.subplots(3, 1, figsize=(8.7, 6.7), sharex=True)
    fig.subplots_adjust(left=0.105, right=0.97, top=0.86, bottom=0.15, hspace=0.27)
    offsets = {e["event_name"]: i + 1 for i, e in enumerate(events)}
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
                delta,
                s=10,
                color="#326079",
                edgecolors="none",
            )
        if poor:
            ax.scatter(
                [offsets[r["event"]] for r in poor],
                [float(r["Mw_minus_USGS"]) for r in poor],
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
        lim = max([0.62] + [abs(float(r["Mw_minus_USGS"])) + 0.05 for r in fits + poor])
        ax.set_ylim(-lim, lim)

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
    axes[-1].set(
        xlim=(-4, len(events) + 5), xlabel="Earthquakes in chronological catalog order"
    )
    fig.suptitle(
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
        "Each vertical position is a measured residual. Empty positions have no comparable solution. The station list grows with the available record.",
        ha="center",
        fontsize=7.6,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("W_phase_elapsed_time_residuals." + ext), dpi=190)
    plt.close(fig)
    guide = out.parent / "wphase.md"
    lines = [
        "# W-phase moment magnitude",
        "",
        "Kanamori and Rivera introduced the W-phase inversion for rapid estimates of seismic moment. Duputel and colleagues tested it systematically on large earthquakes. This independent Python implementation fits one deviatoric moment tensor to three-component displacement using QSSP Green functions in PREM. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)",
        "",
        "Choose **20, 30 or 45 minutes after origin**. The earlier solution uses closer stations whose W-phase windows have already ended. Each cutoff is applied to raw counts before response removal. Cached data allow all three estimates to be made without waiting for another earthquake.",
        "",
        "| Available data | Events checked | Accepted Mw comparisons | Weak fits | Too few records | Archive unavailable | Accepted / checked | Within ±0.4 | Within ±0.2 | Median ΔMw | Median N |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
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
            f"| +{m} min | {checked} | {n} | {weak} | {missing} | {unavailable} | {coverage} | {a} | {b} | {med} | {stations} |"
        )
    lines += [
        "",
        "Accepted / checked counts how often a usable comparison was available. The two accuracy percentages use only accepted fits with a USGS moment magnitude. Weak fits and unavailable records are counted separately. Coverage and accuracy must both be considered when choosing a time limit. A USGS W-phase magnitude can use some of the same observations.",
        "",
        "![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)",
        "",
        "Use the 45-minute qualifying fit for the calculated Mw in comparison movie titles. The USGS catalog magnitude remains in the earthquake heading. The file below gives every event, station count, azimuthal gap, distance range, centroid delay, variance reduction and magnitude type.",
        "",
        "[All catalog events and data windows](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)",
        "",
        "## Calculate a magnitude",
        "",
        "`run_rupture_imaging --method wphase --event Tohoku --minutes 30`",
        "",
        "Records span 20°–90°. Fit P to P + 15 seconds per degree in the 100–500 s band. The search varies centroid time and duration at the catalog hypocenter, with the triangular source constrained to start at or after the origin. At least eight stations, positive variance reduction and an azimuthal gap no larger than 200° are required for a reported magnitude. Inspect the station coverage for one-sided geometries. A single centroid can underestimate long or complex ruptures.",
        "",
        "[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)",
    ]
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
            "These timings start with downloaded records and include response removal, filtering and the tensor search. A missing Green-function depth has to be calculated once. The data window adds real-time latency.",
            "",
            "| Elapsed waveform data | Timed fits | Median | 90th percentile |",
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
