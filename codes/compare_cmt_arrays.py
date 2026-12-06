"""Compare the six common earthquakes on geographic axes shared by four methods.

The P panels show the measured centers of compact patches on each independent
array. The last column gives global long-period centroids and their moment
rates. It uses a separate station set and keeps moment in N m.
"""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from source_time_colors import SOURCE_TIME
import numpy as np

from cmt_figures import COLORS, bounds, centroid_labels, event_title, region, sensitive_positions, mechanism_symbols, size_mechanisms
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


def passband(tag, array, method, policy):
    """Preserve the common-band control and use published bands where independently tested."""
    if policy == "method":
        if method == "MUSIC" and (tag, array) == ("Wharton", "EU_az325"):
            return "music-HF"
        if method == "CS":
            if (tag, array) == ("Tohoku", "NA_az040"):
                return "published-HF"
            if tag == "Illapel":
                return "LF"
    return "HF"


def observations(root, tag, p_results=None, cmt_results=None, policy="method"):
    arrays = []
    for folder in sorted(
        (p_results or root / "validation/compressive-sensing/events" / tag).glob("*/HF")
    ):
        par, series = {}, {}
        for key in METHODS:
            selected = folder.parent / passband(tag, folder.parent.name, key, policy)
            par[key] = settings(selected / "settings.tsv")
            tracks = rows(selected / "track.tsv")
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
                    "Mrr_Nm", "Mtt_Nm", "Mpp_Nm", "Mrt_Nm", "Mrp_Nm", "Mtp_Nm",
                )
            ]
            for r in sources
        ]
    )
    return arrays, meta, source


def figure(root, tag, out, movie=True, p_results=None, cmt_results=None, policy="method"):
    arrays, par, src = observations(root, tag, p_results, cmt_results, policy)
    event = catalog_event(par["catalog_id"])
    lat = float(event["lat"])
    lon = float(event["lon"])
    # Compare the two passband choices on the same map and color scale when both
    # sets of tracks are available. A fresh common-band run only needs its own data.
    scale_arrays = arrays.copy()
    control = "common" if policy == "method" else "method"
    p_root = p_results or root / "validation/compressive-sensing/events" / tag
    choices = {(name, passband(tag, name, m, control)) for name, _, _ in arrays for m in METHODS}
    if all((p_root / name / selected / "track.tsv").is_file() for name, selected in choices):
        other, _, _ = observations(root, tag, p_results, cmt_results, control)
        scale_arrays.extend(other)
    all_xy = [
        s[(s[:, 4] > 0) & np.isfinite(s[:, 1]), 1:3]
        for _, _, d in scale_arrays
        for s in d.values()
    ]
    ext = bounds(np.vstack([src[:, :2], *all_xy]))
    out.mkdir(parents=True, exist_ok=True)
    from compare_imaging import write_table
    measures = []
    for name, parameters, _ in arrays:
        accepted = {method: {r["station"] for r in rows(p_root / name / passband(tag, name, method, policy) / "stations.tsv")}
                    for method in METHODS}
        overlap = len(set.intersection(*accepted.values()))
        for method in METHODS:
            details = parameters[method]
            measures.append((name,method,details["band_Hz"],details["window_s"],len(accepted[method]),overlap))
    write_table(out / (tag + ("_common" if policy == "common" else "") + "_band_stations.tsv"),
                ("array","method","band_Hz","window_s","stations","stations_shared_by_all_three"),measures)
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
                                for _, _, d in scale_arrays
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
    cmap = SOURCE_TIME
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.8))
    fig.subplots_adjust(
        left=0.055, right=0.975, top=0.835, bottom=0.185, hspace=0.48, wspace=0.32
    )
    figure_heading(fig, event_title(event), fontsize=15, y=0.951, fontweight="bold")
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
        az = int(array.split("az")[-1])
        for j, key in enumerate(METHODS):
            ax = axes[i, j]
            region(ax, lat, lon, ext)
            name = f"BP (N = {a[key].get('bp_stacking_root', '2')})" if key == "BP" else key
            ax.set_title(f"{name}  ·  {REGIONS[array.split('_')[0]]} (N={a[key]['n_stations']})", fontsize=8.5)
            ax.tick_params(labelsize=7)
            ax.xaxis.label.set_fontsize(8)
            ax.yaxis.label.set_fontsize(8)
            if j > 0:
                ax.set_ylabel("")
            if i == 0:
                ax.set_xlabel("")
            band = "–".join(f"{float(v):g}" for v in a[key]["band_Hz"].split())
            ax.text(
                    0.02,
                    0.02,
                    f"{band} Hz",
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
    a.set(xlabel="", ylabel="", title=f"Multi-CMT  ·  Global (N={par['stations']})")
    a.title.set_fontsize(9)
    a.tick_params(labelsize=7)
    flagged = sensitive_positions(
        cmt_results or root / "validation/multi-cmt/events" / tag,
        src[:, :2],
        par["period_short_s"],
    )
    color = cmap(norm(src[:, 2]))
    mechanisms = mechanism_symbols(a, src[:, 5:], src[:, :2], color)
    width = .22 * (ext[1] - ext[0])
    size_mechanisms(mechanisms, src[:, 3] / src[:, 3].max(), width)
    labels = centroid_labels(a, src[:, :2], src[:, 2], flagged, src[:, 3] / src[:, 3].max(), width, 6.5)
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
    from plot_paired_imaging import footer
    footer(fig, "P-wave panels show centers of compact sources. Arrows point toward each array. Beachball area gives subevent moment on the integrated maps and moment rate in each time slice. A dagger marks a location sensitive to station selection.", left_axis=axes[0,0])
    stem = tag + "_four_methods" + ("_common_band" if policy == "common" else "")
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
            for item in [*static, *[a[0] for a in artists], phase, *[artist for artist, _ in mechanisms], *labels, cur]:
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
                size_mechanisms(mechanisms, src[:, 3] / src[:, 3].max() if k is None else rates[:, k] / rates.max(), width)
                for label, (artist, _) in zip(labels, mechanisms, strict=True):
                    if artist.get_visible():
                        artist.draw(renderer)
                        label.draw(renderer)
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
    p.add_argument("--band-policy", choices=("method", "common"), default="method")
    a = p.parse_args()
    figure(a.root, a.event, a.root / "paper/comparisons" / a.event, not a.no_movie, policy=a.band_policy)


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
    policy = args.band_policy or "method"
    if args.from_results:
        if any((args.max_sources, args.cmt_greens, args.cmt_records, args.cmt_window)):
            parser.error(
                "--from-results draws the measured source positions in the saved tables"
            )
        figure(args.from_results.resolve(), tag, out, args.movie, policy=policy)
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
    # Each new band repeats first-P selection on the original records.
    for array in CASES[tag][3]:
        for selected in sorted({passband(tag, array, key, policy) for key in METHODS} - {"HF"}):
            pa.cs_band = selected
            pa.array = array.split("_")[0]
            p_comparison(pa, parser)
    observations = args.cmt_records
    if not observations and args.cmt_window != "first-hour":
        observations = cmt_record(work, tag, args.offline)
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
        window=args.cmt_window,
    )
    figure(work, tag, out, args.movie, p_out, cmt, policy)
    print(out)
    return 0
