"""Compare the published and independently fitted centroids of three literature earthquakes."""

from figure_titles import heading as figure_heading

import argparse
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from compare_cmt_arrays import rows, settings
from cmt_figures import bounds, caption, region, save, sensitive_positions, mechanism_symbols, size_mechanisms


def draw_tensors(ax, records, fraction=0.17):
    """Plot the fitted deviatoric moment tensors, with area proportional to moment."""
    m = np.array([float(r["scalar_moment_Nm"]) for r in records])
    xy = [[float(r["east_km"]), float(r["north_km"])] for r in records]
    mt = [[float(r[k+"_Nm"]) for k in ("Mrr","Mtt","Mpp","Mrt","Mrp","Mtp")] for r in records]
    symbols = mechanism_symbols(ax, mt, xy, ["#255d84"] * len(m))
    size_mechanisms(symbols, m / m.max(), np.ptp(ax.get_xlim()) * fraction)


def draw(folder):
    fig, axes = plt.subplots(
        2, 3, figsize=(11.7, 7.8), gridspec_kw={"height_ratios": [1.4, 1]}
    )
    fig.subplots_adjust(
        left=0.08, right=0.975, top=0.875, bottom=0.21, wspace=0.34, hspace=0.43
    )
    figure_heading(fig,
        "Published and independently fitted sources",
        fontweight="bold",
        fontsize=16,
        y=0.96,
    )
    for col, (tag, label) in enumerate(
        (
            ("Wharton", "2012-04-11 Wharton Basin · M8.6"),
            ("Kaikoura", "2016-11-13 Kaikōura · M7.8"),
            ("Sumatra", "2004-12-26 Sumatra–Andaman · M9.1"),
        )
    ):
        result = folder / "events" / tag
        meta = settings(result / "settings.tsv")
        allrows = rows(result / "centroids.tsv")

        def values(key, allrows=allrows):
            return np.array(
                [
                    [
                        float(r[k])
                        for k in (
                            "east_km",
                            "north_km",
                            "centroid_s",
                            "half_duration_s",
                            "scalar_moment_Nm",
                        )
                    ]
                    for r in allrows
                    if r["model"] == key
                ]
            )

        own = values(meta["preferred"])
        ref = values(
            "published_double_couples"
            if tag != "Wharton"
            else "published_centroids_refit"
        )
        if tag == "Wharton":
            ref[:, 4] = [8e21, 3.7e21]
        flagged = sensitive_positions(result, own[:, :2], meta["period_short_s"])
        ax, line = axes[:, col]
        xy = np.vstack((own[:, :2], ref[:, :2]))
        region(
            ax,
            float(meta["origin_latitude"]),
            float(meta["origin_longitude"]),
            bounds(xy),
        )
        record_counts = {"Kaikoura": "60", "Sumatra": "81"}
        station_label = f"Our global stations (N={meta['stations']})"
        if tag in record_counts:
            station_label += f"  ·  published N={record_counts[tag]}"
        ax.set_title(label + "\n" + station_label, fontsize=9, fontweight="bold")
        if col:
            ax.set_ylabel("")
        ax.scatter(
            ref[:, 0],
            ref[:, 1],
            s=58,
            facecolors="none",
            edgecolors="#b24f22",
            linewidths=1.2,
            marker="s",
            zorder=5,
            label="Published centroids",
        )
        draw_tensors(ax, [r for r in allrows if r["model"] == meta["preferred"]])
        for i, r in enumerate(own):
            ax.annotate(
                f"{r[2]:.0f} s" + (" †" if flagged[i] else ""),
                r[:2],
                xytext=(-22, -10) if tag == "Wharton" and i == 0 else (3, 6),
                zorder=8,
                textcoords="offset points",
                fontsize=7,
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.6),
            )
        end = int(np.ceil(max(np.max(a[:, 2] + a[:, 3]) for a in (own, ref)))) + 10
        t = np.arange(-10, end + 1)
        curves = [
            np.sum(
                a[:, 4, None]
                / a[:, 3, None]
                * np.maximum(0, 1 - abs(t - a[:, 2, None]) / a[:, 3, None]),
                axis=0,
            )
            for a in (own, ref)
        ]
        exponent = int(np.floor(np.log10(np.max(curves))))
        line.plot(
            t,
            curves[1] / 10.0**exponent,
            color="#b24f22",
            ls="--",
            lw=1.5,
            label="Published source model",
        )
        line.plot(
            t, curves[0] / 10.0**exponent, color="#255d84", lw=1.7, label="This study"
        )
        line.set(
            xlabel="Time after origin (s)",
            ylabel=f"Moment rate ($10^{{{exponent}}}$ N m/s)",
            xlim=(t[0], t[-1]),
            ylim=(0, None),
        )
        line.grid(axis="y", color=".9")
        ax.tick_params(labelsize=8)
        line.tick_params(labelsize=8)
        if col == 0:
            handles, labels = line.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        ncols=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.115),
        frameon=False,
    )
    caption(
        fig,
        "Squares mark published positions. Beachballs show our fitted mechanisms with area proportional to moment. Labels give centroid time after origin. "
        "The curves retain absolute moment-rate units for each earthquake. Kaikōura half durations were estimated from the published moments. "
        "An independent station test accompanies each earthquake.",
    )
    save(fig, folder, "Wharton_Kaikoura_Sumatra_published_centroids")


def station_maps(folder):
    """Show the actual shift from repeating the same search with separate stations."""
    fig, axs = plt.subplots(2, 4, figsize=(13, 7.3))
    fig.subplots_adjust(
        left=0.07, right=0.966, top=0.85, bottom=0.18, hspace=0.55, wspace=0.33
    )
    figure_heading(fig,
        "Centroid locations from independent station sets",
        fontsize=16,
        fontweight="bold",
        y=0.97,
    )
    cases = (
        "Wharton",
        "Wenchuan",
        "Maule",
        "Tohoku",
        "Gorkha",
        "Illapel",
        "Kaikoura",
        "Sumatra",
    )
    from matplotlib.lines import Line2D

    for i, (tag, ax) in enumerate(zip(cases, axs.flat)):
        result = folder / "events" / tag
        cfg = settings(result / "settings.tsv")
        c = [
            r for r in rows(result / "centroids.tsv") if r["model"] == cfg["preferred"]
        ]
        subset = rows(result / "station_sensitivity.tsv")
        first = np.array([[float(r["east_km"]), float(r["north_km"])] for r in c])
        other = np.array(
            [
                [float(r["disjoint_east_km"]), float(r["disjoint_north_km"])]
                for r in subset
            ]
        )
        region(
            ax,
            float(cfg["origin_latitude"]),
            float(cfg["origin_longitude"]),
            bounds(np.vstack((first, other))),
        )
        for a, b in zip(first, other):
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#47545b", lw=1.3, zorder=3)
        draw_tensors(ax, c, .16)
        ax.scatter(
            *other.T,
            s=41,
            marker="s",
            facecolor="none",
            edgecolor="#b24f22",
            linewidth=1.3,
            zorder=6,
        )
        display = {
            "Kaikoura": "Kaikōura",
            "Wharton": "Wharton Basin",
            "Sumatra": "Sumatra–Andaman",
        }.get(tag, tag)
        limit = 20 if cfg["window"] == "orbits" else 30
        initial = min(int(cfg["fit_stations"]), limit)
        disjoint = min(int(cfg["selection_stations"]) + int(cfg["test_stations"]), limit)
        ax.set_title(
            f"{cfg['origin_utc'][:10]} M{cfg['magnitude']}\n{display}\nLocation search N={initial} / {disjoint}",
            fontsize=9,
            fontweight="bold",
        )
        ax.tick_params(labelsize=7)
        if i % 4:
            ax.set_ylabel("")
        if i < 4:
            ax.set_xlabel("")
    handles = [
        Line2D([], [], marker="o", color="#255d84", ls="none", label="Fitted mechanism"),
        Line2D(
            [],
            [],
            marker="s",
            mfc="none",
            mec="#b24f22",
            ls="none",
            label="Separate stations",
        ),
        Line2D(
            [], [], marker="*", mfc="white", mec="black", ls="none", label="Hypocenter"
        ),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.08),
        ncols=3,
        frameon=False,
    )
    caption(
        fig,
        "Lines join corresponding centroids in time order. Both station sets use the same source search, band, depth and number of centroids. Distances are in kilometres relative to the catalog hypocenter.",
    )
    save(
        fig,
        folder,
        "Wharton_Wenchuan_Maule_Tohoku_Gorkha_Illapel_Kaikoura_Sumatra_station_sensitivity",
    )
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    draw(a.folder)
    station_maps(a.folder)
