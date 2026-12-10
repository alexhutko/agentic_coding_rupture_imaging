"""Compare CS peak tracks from two disjoint station sets at the same source times."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from assess_array_quality import repeats
from bp_stack import dist_az, KM_PER_DEG
from plot_paired_imaging import footer, save
from review_array_tracks import table


def draw(cases, out):
    """Each case gives the earthquake, the published array and two independent station halves."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for title, event, folder, halves in cases:
        for result in repeats(folder, halves):
            records.append(dict(earthquake_array=title, **result))
    with (out / "station_splits.tsv").open("w") as stream:
        writer = csv.DictWriter(stream, records[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    cs = {r["earthquake_array"]: r for r in records if r["method"] == "CS"}
    examples = [
        c
        for c in cases
        if any(
            s in c[0]
            for s in (
                "Kablalan",
                "Pacific (azimuth 215",
                "Wenchuan · Europe",
                "Tohoku",
                "Palu",
                "Illapel",
            )
        )
    ]
    fig, axs = plt.subplots(2, 3, figsize=(10.3, 7.7))
    fig.subplots_adjust(
        left=0.075, right=0.97, bottom=0.175, top=0.82, hspace=0.65, wspace=0.31
    )
    figure_heading(fig,
        "Can two sets of stations recover the same CS rupture?", y=0.966, size=14
    )
    fig.legend(
        [
            Line2D([], [], marker="o", ms=4, color=c, lw=0.8)
            for c in ("#287692", "#c16c35")
        ],
        ["First station half", "Second station half"],
        loc="upper center",
        bbox_to_anchor=(0.5, 0.93),
        ncol=2,
        fontsize=9,
    )
    for ax, (title, event, folder, halves) in zip(axs.flat, examples):
        rr = cs[title]
        tracks = []
        baseline = {
            float(r["source_time_s"])
            for r in table(folder, "peaks")
            if r["method"] == "CS"
            and float(r["source_time_s"]) >= 0
            and float(r["relative_height"]) >= 0.05
        }
        for half in halves:
            track = {}
            for r in table(half, "peaks"):
                t = float(r["source_time_s"])
                if (
                    r["method"] != "CS"
                    or t not in baseline
                    or float(r["relative_height"]) < 0.05
                    or r["isolated"] != "1"
                    or r["edge"] == "1"
                ):
                    continue
                km, az = dist_az(
                    float(event["lat"]),
                    float(event["lon"]),
                    float(r["latitude"]),
                    float(r["longitude"]),
                )
                track[t] = (
                    KM_PER_DEG
                    * km
                    * np.array([np.sin(np.radians(az)), np.cos(np.radians(az))])
                )
            tracks.append(track)
        for t in tracks[0].keys() & tracks[1].keys():
            a, b = tracks[0][t], tracks[1][t]
            ax.plot(*np.array([a, b]).T, color=".74", lw=0.45, zorder=1)
        for i, track in enumerate(tracks):
            if track:
                xy = np.array(list(track.values()))
                ax.scatter(
                    *xy.T,
                    color=("#287692", "#c16c35")[i],
                    s=9,
                    linewidths=0,
                    zorder=2,
                    alpha=0.8,
                )
        ax.plot(0, 0, "k*", ms=6)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(lw=0.35, color=".86")
        ax.set(xlabel="East (km)", ylabel="North (km)")
        ax.set_title(
            f"{event['utc'][:10]}  M{float(event['mag']):.1f}\n{title}\nN={rr['first_half']} + {rr['second_half']}  ·  {rr['within_half_power_contour']}/{rr['full_active_slices']} repeat",
            fontsize=8.7,
        )
    footer(
        fig,
        "Points mark isolated interior CS peaks above 5% on each station half. Gray segments join the two locations at the same second. Counts give seconds with agreement inside the full array’s half-power point-source contour divided by all active seconds of the full array. A long segment shows that the inferred source moved when the stations changed.",
    )
    save(fig, out, "Independent_station_halves_CS_tracks")
    lines = [
        "# Which CS rupture locations repeat on independent stations?", "", "**In short:** CS always finds sources, even in poor data. To see which are real, this test splits each array into two halves and asks whether both find the source in the same place. Good arrays mostly agree. Denali from the Pacific, with ten stations, never does.",
        "",
        "Each test divides the accepted stations into two geographically interleaved sets. Both use the published P shifts and polarities, frequency band, source grid and travel times. A reproducible location requires a compact, interior peak in both halves at the same second. Their separation must fall inside the full array’s half-power point-source contour.",
        "",
        "![CS source locations on independent station halves](Independent_station_halves_CS_tracks.png)",
        "",
        "| Earthquake and array | Stations in halves | Active seconds | Both peaks isolated | Agree within footprint | Median separation when both isolated |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for title, event, folder, _ in cases:
        v = cs[title]
        relative = folder.relative_to(out.parents[1])
        median = v["median_separation_km"]
        lines.append(
            f"| [{event['utc'][:10]} {title}](../../{relative.parent}/README.md) | {v['first_half']} + {v['second_half']} | {v['full_active_slices']} | {v['both_isolated']} | {v['within_half_power_contour']} | "
            + (f"{median:.0f} km" if np.isfinite(median) else "—")
            + " |"
        )

    def result(which):
        return next(v for k, v in cs.items() if which in k)

    denali, tohoku, wenchuan = (
        result(k) for k in ("Denali · Pacific", "Tohoku", "Wenchuan · Europe")
    )
    lines += [
        "",
        f"The Denali Pacific station halves contain {denali['first_half']} and {denali['second_half']} stations. At {denali['both_isolated']} seconds both locate an isolated peak. At {denali['within_half_power_contour']} of those seconds the positions agree within the point-source footprint. The median separation is {denali['median_separation_km']:.0f} km.",
        "",
        f"For Tohoku recorded in North America, {tohoku['within_half_power_contour']} of {tohoku['both_isolated']} jointly isolated seconds agree, with a median separation of {tohoku['median_separation_km']:.0f} km. Wenchuan recorded in Europe gives agreement in {wenchuan['within_half_power_contour']} of {wenchuan['both_isolated']} jointly isolated seconds. These numbers support those parts of the track. They do not establish the rupture extent during the remaining seconds.",
        "",
        "**Reading the table.** A small count in the fourth column means the two station sets seldom resolve a peak at the same time. A large drop between the fourth and fifth columns means both produce compact peaks, but place them in different locations. A broad footprint makes agreement easier. Contour clipping, array size and the time interval with repeatable locations matter when interpreting a rupture velocity.",
        "",
        "Use the other arrays, the original seismograms and the point-source response alongside this check. A source can radiate preferentially toward one array. A low score flags the result for review. It does not remove the array from the catalog.",
        "",
        "[BP, MUSIC and CS measurements by array](station_splits.tsv) · [Full-size figure](Independent_station_halves_CS_tracks.pdf)",
    ]
    (out / "README.md").write_text("\n".join(lines) + "\n")
