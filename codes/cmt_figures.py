"""Plot the centroid mechanisms, absolute moment rate and predictions at withheld stations."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import Affine2D
import numpy as np
from obspy.imaging.beachball import beach

import bp_params
from bp_plots import read_lines
from cmt_inversion import KM, UNIT_MOMENT, moment, six

COLORS = ("#28618a", "#ba5427", "#5e874d", "#8e5288", "#b48b26", "#3b898e")
INK = "#253641"


def caption(fig, text):
    fig.text(
        0.065,
        0.026,
        textwrap.fill(text, 122),
        fontsize=7.8,
        va="bottom",
        ha="left",
        color=INK,
    )


def save(fig, out, stem):
    fig.savefig(out / (stem + ".png"), dpi=190, facecolor="white")
    fig.savefig(out / (stem + ".pdf"), facecolor="white")
    plt.close(fig)


def region(ax, lat, lon, limits):
    """Local east and north axes at the hypocenter, with geographic coastline and a distance scale."""
    x1, x2, y1, y2 = limits
    coast_x, coast_y = read_lines("coast_10m.txt")
    x = (
        (np.mod(coast_x - lon + 180, 360) - 180)
        * KM
        * np.cos(np.radians((coast_y + lat) / 2))
    )
    y = (coast_y - lat) * KM
    near = (x > x1 - 100) & (x < x2 + 100) & (y > y1 - 100) & (y < y2 + 100)
    ax.plot(
        np.where(near, x, np.nan),
        np.where(near, y, np.nan),
        color=".55",
        lw=0.65,
        zorder=0,
    )
    tx, ty = read_lines("global_trenches_AV.txt")
    xx = (np.mod(tx - lon + 180, 360) - 180) * KM * np.cos(np.radians((ty + lat) / 2))
    yy = (ty - lat) * KM
    near = (xx > x1 - 100) & (xx < x2 + 100) & (yy > y1 - 100) & (yy < y2 + 100)
    ax.plot(
        np.where(near, xx, np.nan),
        np.where(near, yy, np.nan),
        "--",
        color="#78909c",
        lw=0.65,
        zorder=0,
    )
    towns = [
        ("Kathmandu", 27.717, 85.324),
        ("Pokhara", 28.209, 83.986),
        ("Chengdu", 30.573, 104.067),
        ("Beichuan", 31.83, 104.45),
        ("Kaikōura", -42.40, 173.68),
    ]
    for town, yl, xl in towns:
        ex = (xl - lon) * KM * np.cos(np.radians((yl + lat) / 2))
        ny = (yl - lat) * KM
        if x1 + 0.06 * (x2 - x1) < ex < x2 - 0.14 * (x2 - x1) and y1 + 0.05 * (
            y2 - y1
        ) < ny < y2 - 0.07 * (y2 - y1):
            ax.plot(ex, ny, ".", ms=3, color=".4")
            ax.annotate(
                town,
                (ex, ny),
                xytext=(3, -7),
                textcoords="offset points",
                fontsize=6,
                color=".35",
            )
    ax.set(
        xlim=(x1, x2),
        ylim=(y1, y2),
        xlabel="East of hypocenter (km)",
        ylabel="North of hypocenter (km)",
        aspect="equal",
    )
    ax.plot(0, 0, marker="*", ms=11, mfc="white", mec="black", zorder=5)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MaxNLocator(5))
    ax.grid(color=".9", lw=0.4, zorder=-1)


def bounds(positions):
    a = np.vstack(([0, 0], positions))
    mid = (a.min(axis=0) + a.max(axis=0)) / 2
    radius = max(85, np.ptp(a, axis=0).max() * 0.65)
    return (mid[0] - radius, mid[0] + radius, mid[1] - radius, mid[1] + radius)


def ball(ax, tensor, xy, width, color):
    artist = beach(
        six(tensor),
        xy=xy,
        width=width,
        linewidth=0.65,
        facecolor=color,
        edgecolor=INK,
        zorder=3,
    )
    ax.add_collection(artist)


def mechanism_symbols(ax, tensors, centers, colors):
    """Build lower-hemisphere focal mechanisms once. Scale their area on each movie frame."""
    symbols = []
    for mt, xy, color in zip(tensors, centers, colors, strict=True):
        mt = np.asarray(mt, dtype=float)
        artist = beach(mt / np.max(np.abs(mt)), xy=(0, 0), width=1, linewidth=0.7,
                       facecolor=color, bgcolor="white", edgecolor=INK, zorder=7)
        ax.add_collection(artist, autolim=False)
        scale = Affine2D()
        artist.set_transform(scale + Affine2D().translate(*xy) + ax.transData)
        symbols.append((artist, scale))
    return symbols


def size_mechanisms(symbols, area, max_width):
    """Area is scalar moment or moment rate divided by its largest value on the map series."""
    for (artist, scale), value in zip(symbols, area, strict=True):
        artist.set_visible(value > 0)
        scale.clear().scale(max_width * np.sqrt(max(value, 0.)))


def centroid_labels(ax, centers, times, flagged, relative_area, max_width, fontsize):
    """Place a centroid time outside its beachball, keeping the label inside the map."""
    west, east = ax.get_xlim()
    south, north = ax.get_ylim()
    span = east - west
    labels = []
    occupied = []
    for (x, y), t, flag, area in zip(centers, times, flagged, relative_area, strict=True):
        title = f"{t:.0f} s" + (" †" if flag else "")
        radius = .5 * max_width * np.sqrt(area)
        right = 1 if x < west + .62 * span else -1
        up = 1 if y < south + .7 * (north - south) else -1
        # Try each diagonal. A longer label needs room between its tip and the map edge.
        for dx, dy in ((right, up), (-right, up), (right, -up), (-right, -up)):
            lx = x + dx * (.77 * radius + .014 * span)
            ly = y + dy * (.77 * radius + .015 * span)
            end = lx + dx * len(title) * .023 * span
            box = (min(lx, end), max(lx, end), ly - .025 * span, ly + .025 * span)
            if (west < box[0] and box[1] < east and south < box[2] and box[3] < north
                    and all(box[1] < a or box[0] > b or box[3] < c or box[2] > d
                            for a, b, c, d in occupied)):
                break
        occupied.append(box)
        labels.append(ax.text(lx, ly, title, ha="left" if dx > 0 else "right", va="center",
                              fontsize=fontsize, zorder=9,
                              bbox=dict(fc="white", ec="none", alpha=.88, pad=.5)))
    return labels


def moment_curves(src, tensors):
    start = min(-10, int(np.floor(np.min(src[:, 2] - src[:, 4]))))
    end = max(30, int(np.ceil(np.max(src[:, 2] + src[:, 4]))) + 5)
    t = np.arange(start, end + 1)
    m = moment(tensors)
    rates = (
        m[:, None]
        / src[:, 4, None]
        * np.maximum(0, 1 - abs(t - src[:, 2, None]) / src[:, 4, None])
    )
    return t, m, rates


def event_title(event):
    place = bp_params.event_place(event["utc"], event["event_name"])
    return f"{place}   ·   M{float(event['mag']):g}   ·   {event['utc'][:10]}"


def sensitive_positions(out, xy, shortest_period):
    """Flag a centroid that moves appreciably in a fit to disjoint stations.

    Compare the displacement with half the nearest centroid separation and
    one quarter wavelength at 4 km/s. The flag is a display diagnostic.
    """
    with (out / "station_sensitivity.tsv").open() as f:
        shifts = [float(r["shift_km"]) for r in csv.DictReader(f, delimiter="\t")]
    flagged = np.zeros(len(xy), dtype=bool)
    for i, shift in enumerate(shifts):
        separation = np.linalg.norm(xy - xy[i], axis=1)
        separation[i] = np.inf
        limit = min(float(shortest_period), np.min(separation) / 2)
        flagged[i] = shift > limit
    return flagged


def source_figure(out, models, params, event):
    tag = params["event"]
    preferred = params["preferred"]
    src, x, error, ratio = models[preferred]
    t, m, rates = moment_curves(src, x)
    power = 10.0 ** int(np.floor(np.log10(rates.sum(axis=0).max())))
    exponent = int(np.log10(power))
    refs = [
        k
        for k in ("published_centroids_refit", "GCMT", "GCMT_at_test_depth")
        if k in models
    ]
    ext = bounds(np.vstack([src[:, :2], *[models[k][0][:, :2] for k in refs]]))
    fig = plt.figure(figsize=(10, 7.3))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1])
    ax = fig.add_subplot(gs[:, 0])
    rate = fig.add_subplot(gs[0, 1])
    order = fig.add_subplot(gs[1, 1])
    fig.subplots_adjust(
        left=0.085, right=0.965, top=0.85, bottom=0.16, wspace=0.31, hspace=0.49
    )
    figure_heading(fig, event_title(event), fontsize=15, y=0.975, fontweight="bold")
    fig.text(
        0.5,
        0.918,
        f"Long-period moment release   ·   {params['period_short_s']}–{params['period_long_s']} s   ·   N stations = {params['stations']}",
        ha="center",
    )
    region(ax, float(event["lat"]), float(event["lon"]), ext)
    ax.set_title("Centroid locations and mechanisms")
    width = ext[1] - ext[0]
    for k, key in enumerate(refs):
        a = models[key][0]
        label = "Published centroids" if key.startswith("published") else "Global CMT"
        ax.scatter(
            a[:, 0],
            a[:, 1],
            marker="s" if k == 0 and len(a) > 1 else "D",
            facecolors="none",
            edgecolors=".25",
            s=38,
            lw=1.1,
            label=label,
            zorder=4,
        )
    flagged = sensitive_positions(out, src[:, :2], params["period_short_s"])
    for j, (s, v) in enumerate(zip(src, x)):
        ball(
            ax,
            v,
            s[:2],
            width * 0.15 * np.sqrt(m[j] / m.max()),
            COLORS[j % len(COLORS)],
        )
        ax.annotate(
            f"{s[2]:.0f} s" + (" †" if flagged[j] else ""),
            s[:2],
            xytext=(5, 8 if j % 2 == 0 else -14),
            textcoords="offset points",
            fontsize=8,
            bbox=dict(fc="white", ec="none", alpha=0.87, pad=1),
            zorder=6,
        )
    ax.plot(
        [],
        [],
        marker="*",
        mfc="white",
        mec="black",
        linestyle="none",
        label="Hypocenter",
    )
    if refs:
        ax.legend(loc="lower left", fontsize=7, framealpha=0.93)
    for j, r in enumerate(rates):
        rate.plot(
            t,
            r / power,
            color=COLORS[j % len(COLORS)],
            lw=1.8,
            label=f"{src[j, 2]:.0f} s",
        )
    if len(rates) > 1:
        rate.plot(t, rates.sum(axis=0) / power, color=INK, lw=1.3, ls="--", label="Sum")
    rate.set(
        xlabel="Time after origin (s)",
        ylabel=f"Moment rate ($10^{{{exponent}}}$ N m/s)",
        title="Moment rate at each centroid",
        ylim=(0, None),
    )
    rate.legend(fontsize=7, frameon=False, ncols=2)
    rate.grid(axis="y", color=".9")
    orders = [k for k in models if k.startswith("free_")]
    for i, (label, color, marker) in enumerate(
        (
            ("Fit stations", ".55", "o"),
            ("Selection", COLORS[0], "s"),
            ("Independent test", COLORS[1], "^"),
        )
    ):
        xx = [len(models[k][0]) for k in orders]
        order.plot(
            xx,
            [models[k][2][i] for k in orders],
            color=color,
            marker=marker,
            label=label,
            lw=1.2,
            ms=5,
        )
    order.axvline(len(src), color=".65", ls=":", zorder=0)
    order.set(
        title="How many centroids?",
        xlabel="Number of centroids",
        ylabel="Residual / observed energy",
        xticks=xx,
        ylim=(0, None),
    )
    order.legend(fontsize=7, frameon=False)
    order.grid(axis="y", color=".9")
    caption(
        fig,
        "Beachball area scales with scalar moment. A dagger marks a location that changes with the station set. "
        "Station groups are independent. A value of 1 on the lower right is the error from predicting zero displacement.",
    )
    save(fig, out, tag + "_centroids_and_moment")


def waveform_figure(out, models, fits, data, params, event):
    src, x, *_ = models[params["preferred"]]
    fit = fits[2]
    single, first, *_ = models["free_1"]
    observed = fit.y / fit.w * 1000
    pred = fit.design(src) @ x.ravel() / fit.w * 1000
    baseline = fit.design(single) @ first.ravel() / fit.w * 1000
    scores = []
    for i in np.unique(fit.s):
        mask = fit.s == i
        obs = observed[mask]
        sim = pred[mask]
        b = baseline[mask]
        scores.append(
            (
                i,
                np.sum((obs - sim) ** 2) / np.sum(obs**2),
                np.sum((obs - b) ** 2) / np.sum(obs**2),
                np.corrcoef(obs, sim)[0, 1],
            )
        )
    scores.sort(key=lambda r: r[1])
    with (out / "independent_stations.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "station",
                "selected_model_residual_energy",
                "single_residual_energy",
                "three_component_correlation",
            )
        )
        for i, e, b, c in scores:
            w.writerow([data.ids[i], f"{e:.5f}", f"{b:.5f}", f"{c:.5f}"])
    with (out / "test_displacement.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "station",
                "component",
                "time_after_origin_s",
                "observed_mm",
                "one_centroid_mm",
                "selected_model_mm",
            )
        )
        for i, c, t, a, b, v in zip(fit.s, fit.c, fit.t, observed, baseline, pred):
            w.writerow(
                (data.ids[i], "ZNE"[c], f"{t:g}", f"{a:.5g}", f"{b:.5g}", f"{v:.5g}")
            )
    plot_displacement(out, params, event)


def plot_displacement(out, params, event):
    """Plot observed and predicted displacement from the released station and waveform tables."""
    def table(name):
        with (out / name).open() as f:
            return list(csv.DictReader(f, delimiter="\t"))

    stations = table("stations.tsv")
    scores = table("independent_stations.tsv")  # ordered by increasing residual energy
    selected = [scores[i]["station"] for i in (0, len(scores) // 2, -1)]
    components = {(sid, c): [] for sid in selected for c in "ZNE"}
    for row in table("test_displacement.tsv"):
        key = (row["station"], row["component"])
        if key in components:
            components[key].append([float(row[k]) for k in
                                    ("time_after_origin_s", "observed_mm", "one_centroid_mm", "selected_model_mm")])
    fig = plt.figure(figsize=(10.3, 8.6))
    gs = fig.add_gridspec(4, 3, height_ratios=[1.7, 1, 1, 1])
    fig.subplots_adjust(
        left=0.09, right=0.97, bottom=0.17, top=0.89, hspace=0.80, wspace=0.32
    )
    figure_heading(fig, event_title(event), fontweight="bold", fontsize=15, y=0.975)
    station = fig.add_subplot(gs[0, :2])
    coast_x, coast_y = read_lines("coast_110m.txt")
    from bp_plots import distance_rings
    distance_rings(station, {k:float(event[k]) for k in ("lat","lon")}, 0., (-180,180), (-88,88))
    station.plot(coast_x, coast_y, color=".65", lw=0.5, zorder=.7)
    station.set(
        xlim=(-180, 180),
        ylim=(-88, 88),
        aspect="equal",
        xlabel="Longitude (°)",
        ylabel="Latitude (°)",
    )
    station.set_title(f"Long-period stations   ·   N = {len(stations)}", fontsize=10)
    for role, color, label, symbol in (
        ("fit", "#aebbc1", "Fit", "v"),
        ("selection", COLORS[0], "Select model", "o"),
        ("test", COLORS[1], "Test", "^"),
    ):
        chosen = [r for r in stations if r["role"] == role]
        station.scatter(
            [float(r["longitude"]) for r in chosen], [float(r["latitude"]) for r in chosen],
            s=15,
            c=color,
            marker=symbol,
            lw=0.25,
            edgecolors=INK,
            label=label, zorder=3,
        )
    station.scatter(
        float(event["lon"]), float(event["lat"]), s=55, c="black", marker="*"
    )
    info = fig.add_subplot(gs[0, 2])
    info.axis("off")
    handles, labels = station.get_legend_handles_labels()
    info.legend(handles, labels, loc="upper left", fontsize=8, frameon=False)
    info.text(
        0.02,
        0.19,
        f"{params['period_short_s']}–{params['period_long_s']} s displacement\nN test stations = {len(scores)}",
        fontsize=8,
        transform=info.transAxes,
    )
    for row, sid in enumerate(selected):
        for c in range(3):
            a = fig.add_subplot(gs[row + 1, c])
            t, observed, baseline, pred = np.array(components[sid, "ZNE"[c]]).T
            a.plot(t, observed, color="black", lw=0.9, label="Observed")
            if params["preferred"] != "free_1":
                a.plot(
                    t,
                    baseline,
                    color="#929ca7",
                    ls="--",
                    lw=0.9,
                    label="One centroid",
                )
            a.plot(t, pred, color=COLORS[1], lw=0.95, label="Selected model")
            a.set_title(
                f"{sid.rstrip('.')}   ·   {'ZNE'[c]}", fontsize=8.5, pad=3
            )
            if c == 0:
                a.set_ylabel("Displacement (mm)", fontsize=7.5)
            if row == 2:
                a.set_xlabel("Time after origin (s)", fontsize=8)
            a.tick_params(labelsize=7)
            a.xaxis.set_major_locator(MaxNLocator(4))
            a.set_xlim(t[0], t[-1])
            if row == 0 and c == 2:
                hand, lab = a.get_legend_handles_labels()
    fig.legend(
        hand,
        lab,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.071),
        ncols=3,
        fontsize=8,
        frameon=False,
    )
    caption(
        fig,
        "Observed and predicted vertical, north and east displacement at independent stations. From top to bottom the three rows "
        "have the lowest, median and highest residual energy among test stations. All curves in a panel share the same millimetre scale.",
    )
    save(fig, out, params["event"] + "_stations_and_displacement")


def animation(out, models, params, event, from_tables=False):
    tag = params["event"]
    src, x, *_ = models[params["preferred"]]
    t, m, rates = moment_curves(src, x)
    if from_tables:
        with (out / "moment_rate.tsv").open() as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        t = np.array([int(row["time_after_origin_s"]) for row in rows])
        rates = np.array([[float(row[f"centroid_{k+1}_Nm_s"]) for row in rows] for k in range(len(src))])
    else:
        with (out / "moment_rate.tsv").open("w") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(
                [
                    "time_after_origin_s",
                    *[f"centroid_{i + 1}_Nm_s" for i in range(len(src))],
                    "sum_Nm_s",
                ]
            )
            for ti, r in zip(t, rates.T):
                w.writerow([ti, *[f"{a:.8e}" for a in r], f"{r.sum():.8e}"])
    power = 10.0 ** int(np.floor(np.log10(rates.sum(axis=0).max())))
    fig, (ax, curve) = plt.subplots(1, 2, figsize=(8, 4.4))
    fig.subplots_adjust(left=0.1, right=0.97, bottom=0.23, top=0.76, wspace=0.34)
    figure_heading(fig, event_title(event) + f"  ·  Global (N={params['stations']})", y=0.97, fontsize=13, fontweight="bold")
    ext = bounds(src[:, :2])
    region(ax, float(event["lat"]), float(event["lon"]), ext)
    ax.set_title("Centroid locations", fontsize=10)
    curve.set_title("Moment rate", fontsize=10)
    text = fig.text(0.5, 0.85, "", ha="center", fontsize=10)
    color = [COLORS[i % len(COLORS)] for i in range(len(src))]
    flagged = sensitive_positions(out, src[:, :2], params["period_short_s"])
    symbols = mechanism_symbols(ax, six(x), src[:, :2], color)
    width = 0.20 * (ext[1] - ext[0])
    labels = centroid_labels(ax, src[:, :2], src[:, 2], flagged, m / m.max(), width, 7)
    for r, c in zip(rates, color):
        curve.plot(t, r / power, color=c, lw=1.3)
    if len(src) > 1:
        curve.plot(t, rates.sum(axis=0) / power, color=INK, lw=1.1, ls="--")
    cursor = curve.axvline(0, c="black", lw=0.9)
    curve.set(
        xlabel="Time after origin (s)",
        ylabel=f"Moment rate ($10^{{{int(np.log10(power))}}}$ N m/s)",
        xlim=(t[0], t[-1]),
        ylim=(0, None),
    )
    fig.text(
        0.5,
        0.055,
        "Beachball area scales with moment rate, or with moment on the opening and closing maps. † Location sensitive to station selection.",
        ha="center",
        fontsize=7.4,
    )
    writer = FFMpegWriter(
        fps=8,
        codec="libx264",
        extra_args=[
            "-threads",
            "1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "21",
            "-movflags",
            "+faststart",
        ],
        metadata={
            "title": event_title(event),
            "comment": "centroid moment rate; source time step 1 second",
        },
    )
    fig.set_dpi(110)
    with writer.saving(fig, out / (tag + "_moment_release.mp4"), dpi=110):
        # Cache axes, coastline and curves. Redraw just markers, label and time cursor.
        for art in (*[a for a, _ in symbols], *labels, text, cursor):
            art.set_animated(True)
        fig.canvas.draw()
        bg = fig.canvas.copy_from_bbox(fig.bbox)
        for j in [None, *range(len(t)), None]:
            fig.canvas.restore_region(bg)
            size_mechanisms(symbols, m / m.max() if j is None else rates[:, j] / rates.max(), width)
            for label, (symbol, _) in zip(labels, symbols, strict=True):
                label.set_visible(symbol.get_visible())
            text.set_text(
                "Integrated seismic moment"
                if j is None
                else f"Time after origin  {t[j]:g} s"
            )
            cursor.set_visible(j is not None)
            if j is not None:
                cursor.set_xdata([t[j], t[j]])
            for art in (*[a for a, _ in symbols], *labels, text, cursor):
                if art.get_visible():
                    art.draw(fig.canvas.get_renderer())
            writer._proc.stdin.write(fig.canvas.buffer_rgba())
    plt.close(fig)


def render(out, data, models, fits, params, event, movie=True):
    source_figure(out, models, params, event)
    waveform_figure(out, models, fits, data, params, event)
    if movie:
        animation(out, models, params, event)


def redraw_source(result, event, movie=True):
    """Redraw centroids and the movie from the published moment tensors."""

    def rows(name):
        with (result / name).open() as f:
            return list(csv.DictReader(f, delimiter="\t"))

    params = {r["field"]: r["value"] for r in rows("settings.tsv")}
    sources = rows("centroids.tsv")
    models = {}
    for row in rows("models.tsv"):
        key = row["model"]
        items = [s for s in sources if s["model"] == key]
        src = np.array(
            [
                [
                    float(s[k])
                    for k in (
                        "east_km",
                        "north_km",
                        "centroid_s",
                        "depth_km",
                        "half_duration_s",
                    )
                ]
                for s in items
            ]
        )
        x = np.array(
            [
                [
                    float(s[k + "_Nm"]) / UNIT_MOMENT
                    for k in ("Mrr", "Mtt", "Mrt", "Mrp", "Mtp")
                ]
                for s in items
            ]
        )
        error = np.array(
            [
                float(row[k + "_residual_energy"])
                for k in ("training", "selection", "test")
            ]
        )
        models[key] = (src, x, error, float(row["moment_sum_over_net"]))
    source_figure(result, models, params, event)
    if movie:
        animation(result, models, params, event, from_tables=True)


if __name__ == "__main__":
    import argparse
    from run_multi_cmt import reference_event

    p = argparse.ArgumentParser(
        description="Redraw the moment tensors and movie from their text tables."
    )
    p.add_argument("event")
    p.add_argument("result", type=Path)
    a = p.parse_args()
    redraw_source(a.result, reference_event(a.event))
