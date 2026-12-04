"""Compare the six common earthquakes on geographic axes shared by four methods.

The P panels show the measured centers of compact patches on each independent
array. The last column gives global long-period centroids and their moment
rates. It uses a separate station set and keeps moment in N m.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import numpy as np

from cmt_figures import COLORS, bounds, event_title, region, sensitive_positions
from run_multi_cmt import catalog_event

EVENTS = ("Tohoku", "Illapel", "Gorkha", "Wharton", "Wenchuan", "Maule")
METHODS = ("BP", "MUSIC", "CS")
REGIONS = {
    "NA": "North America",
    "EU": "Europe",
    "AK": "Alaska",
    "AU": "Australia",
    "ANT": "Antarctica",
}


def rows(file):
    with file.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def settings(file):
    return {list(r.values())[0]: list(r.values())[1] for r in rows(file)}


def observations(root, tag, p_results=None, cmt_results=None):
    arrays = []
    for folder in sorted(
        (p_results or root / "validation/compressive-sensing/events" / tag).glob("*/HF")
    ):
        par = settings(folder / "settings.tsv")
        tracks = rows(folder / "track.tsv")
        series = {}
        for key in METHODS:
            subset = [r for r in tracks if r["method"] == key]
            series[key] = np.array(
                [
                    [
                        float(r[f])
                        for f in (
                            "source_s",
                            "east_centroid_km",
                            "north_centroid_km",
                            "relative_peak",
                            "accepted",
                        )
                    ]
                    for r in subset
                ]
            )
            if not np.all(np.diff(series[key][:, 0]) == 1):
                raise ValueError(f"Nonuniform time in {folder}")
        arrays.append((folder.parent.name, par, series))
    if len(arrays) != 2:
        raise ValueError(tag + " needs both reference arrays")
    cmt = cmt_results or root / "validation/multi-cmt/events" / tag
    meta = settings(cmt / "settings.tsv")
    sources = [
        r for r in rows(cmt / "centroids.tsv") if r["model"] == meta["preferred"]
    ]
    source = np.array(
        [
            [
                float(r[k])
                for k in (
                    "east_km",
                    "north_km",
                    "centroid_s",
                    "scalar_moment_Nm",
                    "half_duration_s",
                )
            ]
            for r in sources
        ]
    )
    return arrays, meta, source


def figure(root, tag, out, movie=True, p_results=None, cmt_results=None):
    arrays, par, src = observations(root, tag, p_results, cmt_results)
    event = catalog_event(par["catalog_id"])
    lat = float(event["lat"])
    lon = float(event["lon"])
    all_xy = [
        s[(s[:, 4] > 0) & np.isfinite(s[:, 1]), 1:3]
        for _, _, d in arrays
        for s in d.values()
    ]
    ext = bounds(np.vstack([src[:, :2], *all_xy]))
    out.mkdir(parents=True, exist_ok=True)
    # All accepted positions are included. The movie and still use the same scales.
    start = min(
        -10, int(min(d[key][:, 0].min() for _, _, d in arrays for key in METHODS))
    )
    cmt_folder = cmt_results or root / "validation/multi-cmt/events" / tag
    model = rows(cmt_folder / "moment_rate.tsv")
    model_times = np.array([int(r["time_after_origin_s"]) for r in model])
    if not np.all(np.diff(model_times) == 1):
        raise ValueError(f"Missing one-second moment-rate samples in {cmt_folder}")
    end = max(
        model_times[-1],
        int(max(d[key][:, 0].max() for _, _, d in arrays for key in METHODS)),
    )
    times = np.arange(min(start, model_times[0]), end + 1)
    rates = np.zeros((len(src), len(times)))
    for k in range(len(src)):
        rates[k, model_times - times[0]] = [
            float(r[f"centroid_{k + 1}_Nm_s"]) for r in model
        ]

    norm = Normalize(
        0,
        max(
            10,
            int(
                np.ceil(
                    max(
                        [
                            src[:, 2].max(),
                            *[
                                s[s[:, 4] > 0, 0].max()
                                for _, _, d in arrays
                                for s in d.values()
                                if np.any(s[:, 4] > 0)
                            ],
                        ]
                    )
                    / 10
                )
                * 10
            ),
        ),
    )
    cmap = plt.get_cmap("viridis")
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.8))
    fig.subplots_adjust(
        left=0.055, right=0.975, top=0.835, bottom=0.185, hspace=0.48, wspace=0.32
    )
    fig.suptitle(event_title(event), fontsize=16, y=0.978, fontweight="bold")
    phase = fig.text(
        0.5,
        0.90,
        "Compact P sources through time and long-period centroid moments",
        ha="center",
        fontsize=11,
    )
    artists = []
    static = []
    for i, (array, a, d) in enumerate(arrays):
        band = "–".join(f"{float(v):g}" for v in a["band_Hz"].split())
        az = int(array.split("az")[-1])
        for j, key in enumerate(METHODS):
            ax = axes[i, j]
            region(ax, lat, lon, ext)
            name = "BP (N = 2)" if key == "BP" else key
            ax.set_title(name + "   ·   " + REGIONS[array.split("_")[0]], fontsize=9)
            ax.tick_params(labelsize=7)
            ax.xaxis.label.set_fontsize(8)
            ax.yaxis.label.set_fontsize(8)
            if j > 0:
                ax.set_ylabel("")
            if i == 0:
                ax.set_xlabel("")
            if j == 0:
                ax.text(
                    0.02,
                    0.02,
                    f"{band} Hz  ·  N = {a['n_stations']}",
                    fontsize=7,
                    transform=ax.transAxes,
                    bbox=dict(fc="white", ec="none", alpha=0.9, pad=1),
                )
            s = d[key]
            good = (s[:, 4] > 0) & np.isfinite(s[:, 1])
            trail = ax.scatter(
                s[good, 1],
                s[good, 2],
                s=12,
                c=s[good, 0],
                cmap=cmap,
                norm=norm,
                linewidths=0.18,
                edgecolors=".2",
                zorder=4,
            )
            static.append(trail)
            dot = ax.scatter(
                [], [], s=70, c="white", edgecolors="black", lw=1.1, zorder=8
            )
            artists.append((dot, s))
            phi = np.radians(az)
            ax.annotate(
                "",
                xy=(0.86 + 0.10 * np.sin(phi), 0.82 + 0.10 * np.cos(phi)),
                xytext=(0.86, 0.82),
                xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=".26", lw=1),
            )
    a = axes[0, 3]
    region(a, lat, lon, ext)
    a.set(xlabel="", ylabel="", title="Multi-CMT   ·   global")
    a.title.set_fontsize(9)
    a.tick_params(labelsize=7)
    flagged = sensitive_positions(
        cmt_results or root / "validation/multi-cmt/events" / tag,
        src[:, :2],
        par["period_short_s"],
    )
    color = cmap(norm(src[:, 2]))
    cmt = a.scatter(
        src[:, 0],
        src[:, 1],
        s=140 * src[:, 3] / src[:, 3].max(),
        facecolors=["none" if flag else c for flag, c in zip(flagged, color)],
        edgecolors=[c if flag else INK for flag, c in zip(flagged, color)],
        lw=1.2,
        zorder=7,
    )
    for j, source in enumerate(src):
        a.annotate(
            f"{source[2]:.0f} s" + (" †" if flagged[j] else ""),
            source[:2],
            xytext=(4, 6 if j % 2 == 0 else -10),
            textcoords="offset points",
            fontsize=6.5,
            bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.82),
        )
    a.text(
        0.02,
        0.02,
        f"{par['period_short_s']}–{par['period_long_s']} s  ·  N = {par['stations']}",
        fontsize=7,
        transform=a.transAxes,
        bbox=dict(fc="white", ec="none", alpha=0.9, pad=1),
    )
    curve = axes[1, 3]
    exponent = int(np.floor(np.log10(rates.sum(axis=0).max())))
    curve.plot(times, rates.sum(axis=0) / (10.0**exponent), color=INK, lw=1.25)
    curve.set(
        xlabel="Time after origin (s)",
        ylabel=f"$10^{{{exponent}}}$ N m/s",
        title="Summed moment rate",
        xlim=(start, end),
        ylim=(0, None),
        box_aspect=1,
    )
    curve.title.set_fontsize(9)
    curve.tick_params(labelsize=7)
    curve.xaxis.label.set_fontsize(8)
    curve.yaxis.label.set_fontsize(8)
    cur = curve.axvline(0, color=COLORS[1], lw=1.2, visible=False)
    cax = fig.add_axes([0.20, 0.113, 0.46, 0.015])
    cb = fig.colorbar(
        ScalarMappable(cmap=cmap, norm=norm), cax=cax, orientation="horizontal"
    )
    cb.set_label("Time after origin (s)", fontsize=8, labelpad=1)
    cb.ax.tick_params(labelsize=7)
    fig.text(
        0.5,
        0.025,
        "P-wave panels show centers of compact sources. Arrows point toward each array. The star marks the catalog hypocenter.\n"
        "CMT circle area gives subevent moment in the still and moment rate in the movie. Open circles (†) mark station-sensitive locations.",
        ha="center",
        fontsize=8,
    )
    stem = tag + "_four_methods"
    fig.savefig(out / (stem + ".pdf"))
    fig.savefig(out / (stem + ".png"), dpi=190)
    if movie:
        dpi = 100
        fig.set_dpi(dpi)
        writer = FFMpegWriter(
            fps=8,
            codec="libx264",
            extra_args=[
                "-threads",
                "1",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "20",
                "-movflags",
                "+faststart",
            ],
            metadata={
                "title": event_title(event),
                "comment": "One source-time second per interior frame; integrated bookends",
            },
        )
        with writer.saving(fig, out / (stem + ".mp4"), dpi=dpi):
            for item in [*static, *[a[0] for a in artists], phase, cmt, cur]:
                item.set_animated(True)
            fig.canvas.draw()
            bg = fig.canvas.copy_from_bbox(fig.bbox)
            renderer = fig.canvas.get_renderer()
            for k in [None, *range(len(times)), None]:
                fig.canvas.restore_region(bg)
                phase.set_text(
                    "Integrated source locations"
                    if k is None
                    else f"Time after origin   {times[k]} s"
                )
                phase.draw(renderer)
                if k is None:
                    for item in static:
                        item.draw(renderer)
                else:
                    for dot, s in artists:
                        idx = int(times[k] - s[0, 0])
                        if (
                            idx < 0
                            or idx >= len(s)
                            or not np.isfinite(s[idx, 1])
                            or s[idx, 3] <= 0
                        ):
                            continue
                        good = bool(s[idx, 4])
                        dot.set_offsets(s[idx, 1:3].reshape(1, 2))
                        dot.set_sizes([72 if good else 7])
                        dot.set_facecolor("none" if good else ".45")
                        dot.set_edgecolor(cmap(norm(times[k])) if good else ".45")
                        dot.set_linewidth(2.0 if good else 0.6)
                        dot.draw(renderer)
                cmt.set_sizes(
                    140
                    * (
                        src[:, 3] / src[:, 3].max()
                        if k is None
                        else rates[:, k] / rates.max()
                    )
                )
                cmt.draw(renderer)
                cur.set_visible(k is not None)
                if k is not None:
                    cur.set_xdata([times[k], times[k]])
                    cur.draw(renderer)
                writer._proc.stdin.write(fig.canvas.buffer_rgba())
        with (out / (stem + "_times.tsv")).open("w") as f:
            f.write("time_after_origin_s\n")
            f.writelines(f"{v}\n" for v in times)
    plt.close(fig)


INK = "#263641"
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", choices=EVENTS)
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--no-movie", action="store_true")
    a = p.parse_args()
    figure(a.root, a.event, a.root / "paper/comparisons" / a.event, not a.no_movie)


def suite_command(args, parser):
    """Run all four estimators, or redraw a completed reference comparison."""
    import copy
    from cs_records import CASES
    from reference_records import cmt_record
    from run_CS import suite_command as p_comparison
    from run_multi_cmt import execute

    if args.example:
        tag = "Wharton"
    elif args.event:
        tag = next((k for k in EVENTS if k.lower() == args.event.lower()), None)
        if tag is None:
            try:
                row = catalog_event(args.event)
                tag = next(
                    (k for k in EVENTS if CASES[k][0] == row["event_name"]), None
                )
            except ValueError as exc:
                parser.error(str(exc))
    else:
        parser.error(
            "Choose --example or one of the six comparison earthquakes with --event"
        )
    if tag not in EVENTS:
        parser.error("Available four-method comparisons: " + ", ".join(EVENTS))
    if any(
        (
            args.array,
            args.azimuth is not None,
            args.end is not None,
            args.origin,
            args.latitude is not None,
            args.longitude is not None,
            args.magnitude is not None,
            args.depth is not None,
            args.name,
            args.cs_band,
            args.cs_penalty is not None,
            args.matrix,
            args.option_media,
            args.trace_policy,
            args.station_weights,
            args.sebp_table,
            args.calibration_dir,
            args.corrections,
            args.calibrators != "both",
        )
    ):
        parser.error(
            "The four-method reference comparison uses both published arrays, their common records and the event's primary frequency bands"
        )
    if args.cpus < 1:
        parser.error("Choose a positive CPU count")
    work = args.work.resolve()
    out = (args.out or work / "results" / "four-methods" / tag / args.preset).resolve()
    if args.from_results:
        if any((args.max_sources, args.cmt_greens, args.cmt_records)):
            parser.error(
                "--from-results draws the measured source positions in the saved tables"
            )
        figure(args.from_results.resolve(), tag, out, args.movie)
        print(out)
        return 0
    event = catalog_event(CASES[tag][0])
    p_out = out / "P_arrays"
    cmt = out / "long_period"
    pa = copy.copy(args)
    pa.method = "cs"
    pa.example = False
    pa.event = tag
    pa.out = p_out
    p_comparison(pa, parser)
    observations = args.cmt_records or cmt_record(work, tag, args.offline)
    execute(
        event,
        work,
        cmt,
        args.preset,
        args.max_sources,
        args.movie,
        args.offline,
        args.cmt_greens,
        observations,
    )
    figure(work, tag, out, args.movie, p_out, cmt)
    print(out)
    return 0
