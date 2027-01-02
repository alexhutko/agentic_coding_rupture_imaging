"""Figures and movie of a multi-CMT solution: sources, moment rate, and the test at left-out stations."""

from figure_titles import heading as figure_heading

import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import Affine2D
import numpy as np
from obspy.imaging.beachball import beach

import bp_params
from bp_plots import read_lines
from cmt_inversion import KM, Fit, moment, six
from source_time_colors import SOURCE_TIME

COLORS = ("#28618a", "#ba5427", "#5e874d", "#8e5288", "#b48b26", "#3b898e")
INK = "#253641"


def save(fig, out, stem):
    fig.savefig(out / (stem + ".png"), dpi=110, facecolor="white")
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


def bounds(positions, least=85):
    a = np.vstack(([0, 0], positions))
    mid = (a.min(axis=0) + a.max(axis=0)) / 2
    radius = max(least, np.ptp(a, axis=0).max() * 0.65)
    return (mid[0] - radius, mid[0] + radius, mid[1] - radius, mid[1] + radius)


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


def place_name(event):
    """The established name, or the place in the catalog name, as in 2016_12_08_M7.8_Kirakira_..."""
    parts = event["event_name"].split("_", 4)
    place = parts[4].removesuffix("_" + event["id"]).replace("_", " ") if len(parts) == 5 else event["event_name"]
    return bp_params.event_place(event["utc"], place)


def event_title(event):
    place = place_name(event)
    return f"{place}   ·   M{float(event['mag']):g}   ·   {event['utc'][:10]}"


def sensitive_positions(folder):
    """True for each source that moves more than half the allowed distance when the stations change."""
    def rows(name):
        with (folder / name).open() as f:
            return list(csv.DictReader(f, delimiter="\t"))

    allowed = next(float(r["value"]) for r in rows("settings.tsv") if r["field"] == "allowed_move_km")
    return np.array([float(r["shift_km"]) > allowed / 2 for r in rows("station_sensitivity.tsv")])


def time_colors(src):
    """One color scale for the map, the curves and the movie."""
    norm = Normalize(0, max(30.0, float(np.max(src[:, 2] + src[:, 4]))))
    return norm, SOURCE_TIME(norm(src[:, 2]))


def heading(fig, event, settings):
    count = int(settings["sources"])
    figure_heading(fig, event_title(event), fontsize=19, y=0.975, fontweight="bold")
    fig.text(0.5, 0.9, f"Multi-CMT grade {settings['grade']}   ·   {count} source{'s' if count > 1 else ''}"
             f"   ·   Mw {settings['Mw']}   ·   {settings['period_short_s']}–{settings['period_long_s']} s"
             f"   ·   {settings['stations']} stations", ha="center", fontsize=14)


def power_of_ten(values):
    exponent = int(np.floor(np.log10(np.max(values))))
    return 10.0**exponent, f"10$^{{{exponent}}}$ N m/s"


def source_figure(out, stem, event, models, best, settings, known):
    """Map of the sources, their moment rate, and the test that fixed their number."""
    model = models[best]
    src, share = model.all.sources, model.all.shares
    norm, colors = time_colors(src)
    others = [h.sources[:, :2] for h in model.halves]
    places = [src[:, :2], *others] + ([[[known["east"], known["north"]]]] if known else [])
    # A wider map for a larger earthquake, so that the coast helps to place it.
    ext = bounds(np.vstack(places), 100 * 10 ** (0.35 * (float(event["mag"]) - 7.5)))
    span = ext[1] - ext[0]
    fig = plt.figure(figsize=(13, 8.2))
    ax = fig.add_axes([0.075, 0.09, 0.485, 0.75])
    rate = fig.add_axes([0.66, 0.535, 0.32, 0.3])
    test = fig.add_axes([0.66, 0.09, 0.32, 0.3])
    heading(fig, event, settings)
    region(ax, float(event["lat"]), float(event["lon"]), ext)
    ax.set_xlabel("East of the hypocenter (km)", fontsize=13)
    ax.set_ylabel("North of the hypocenter (km)", fontsize=13)
    ax.tick_params(labelsize=12)
    for k, color in enumerate(colors):
        for other in others:
            ax.plot([src[k, 0], other[k, 0]], [src[k, 1], other[k, 1]], color="black", lw=1.4, zorder=7.5)
            ax.plot(*other[k], "o", ms=8, mfc="white", mec="black", mew=1.4, zorder=7.6)
    if known:
        ax.plot(known["east"], known["north"], "D", ms=10, mfc="none", mec="black", mew=1.8, zorder=8,
                label="Global CMT")
    ax.plot([], [], "o", ms=8, mfc="white", mec="black", mew=1.4, label="Same source, from each half of the stations")
    size = mechanism_symbols(ax, six(model.all.tensors), src[:, :2], colors)
    size_mechanisms(size, share / share.max(), 0.15 * span)
    text = centroid_labels(ax, src[:, :2], src[:, 2], [False] * len(src), share / share.max(), 0.15 * span, 13)
    if len(src) > 1:
        for label, part in zip(text, share, strict=True):
            label.set_text(f"{label.get_text()}, {100 * part:.0f}%")
    ax.legend(loc="lower left", fontsize=12, framealpha=0.95)

    t, _, rates = moment_curves(src, model.all.tensors)
    power, unit = power_of_ten(rates.sum(axis=0))
    for r, color in zip(rates, colors):
        rate.fill_between(t, r / power, color=color, alpha=0.85, lw=0)
    if len(rates) > 1:
        rate.plot(t, rates.sum(axis=0) / power, color=INK, lw=1.8)
    rate.set(xlim=(0, t[-1]), ylim=(0, None))
    rate.set_xlabel("Time after origin (s)", fontsize=13)
    rate.set_title(f"Moment rate ({unit})", fontsize=14, loc="left")

    for kind, color, label in (("shared", ".45", "One mechanism"), ("turned", "#c8501e", "Mechanisms may turn")):
        line = [m for name, m in models.items() if name.startswith(kind)]
        line = [models["shared_1"], *line] if kind == "turned" else line
        if len(line) > 1:
            test.plot([m.count for m in line], [100 * m.left_out for m in line], "-", color=color, lw=1.8, label=label)
        for m in line:
            steady = m.moved <= float(settings["allowed_move_km"]) and m.all.shares.min() >= 0.05
            test.plot(m.count, 100 * m.left_out, "o", ms=8, mec=color, mew=1.8, mfc=color if steady else "white")
    test.plot(model.count, 100 * model.left_out, "o", ms=19, mfc="none", mec="black", mew=2, label="Used here")
    test.plot([], [], "o", ms=8, mfc="white", mec=".45", mew=1.8, label="Not steady")
    low, high = test.get_ylim()
    if high - low < 8:  # a smaller difference should also look small
        low, high = (low + high) / 2 - 4, (low + high) / 2 + 4
    test.set(ylim=(low - 0.65 * (high - low), high + 0.1 * (high - low)),
             xlim=(0.6, max(m.count for m in models.values()) + 0.4))
    test.xaxis.set_major_locator(MaxNLocator(integer=True))
    test.set_xlabel("Number of sources", fontsize=13)
    test.set_title("Fit at stations left out (%)", fontsize=14, loc="left")
    test.legend(loc="lower right", fontsize=11, ncols=2, frameon=False, columnspacing=1, handletextpad=0.4)
    for a in (rate, test):
        a.tick_params(labelsize=12)
        a.spines[["top", "right"]].set_visible(False)
    save(fig, out, stem)


def left_out_predictions(event, records, green, model):
    """Fit and seismograms at every station, predicted from the other half of the stations."""
    from cmt_sources import halves

    group, rows = halves(records.az), []
    for h, solution in enumerate(model.halves):
        fit = Fit(event, records, green, np.flatnonzero(group != h))
        observed = fit.y / fit.w * 1000
        predicted = fit.design(solution.sources) @ solution.tensors.ravel() / fit.w * 1000
        for s in np.unique(fit.s):
            here = fit.s == s
            rest = np.sum((observed[here] - predicted[here]) ** 2) / np.sum(observed[here] ** 2)
            traces = [(fit.t[here & (fit.c == c)], observed[here & (fit.c == c)], predicted[here & (fit.c == c)])
                      for c in range(3)]
            rows.append((1 - rest, s, traces))
    return sorted(rows, key=lambda r: -r[0])


def station_figure(out, stem, event, records, green, model, settings):
    """Where the stations are, and how well each half predicts the other."""
    from bp_plots import station_projection
    from bp_stack import dist_az
    from cmt_sources import halves

    rows = left_out_predictions(event, records, green, model)
    with (out / "left_out_stations.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("station", "fit_from_the_other_half"))
        writer.writerows((records.ids[s], f"{fit:.3f}") for fit, s, _ in rows)
    fig = plt.figure(figsize=(13, 7.6))
    heading(fig, event, settings)
    ax = fig.add_axes([0.02, 0.12, 0.36, 0.66])
    station_projection(ax, dict(lat=float(event["lat"]), lon=float(event["lon"])))
    distance, azimuth = dist_az(float(event["lat"]), float(event["lon"]), records.sites[:, 0], records.sites[:, 1])[:2]
    azimuth, group = np.radians(azimuth), halves(records.az)
    for h, color in enumerate(("#2b7bba", "#e09a2b")):
        k = group == h
        ax.scatter((distance * np.sin(azimuth))[k], (distance * np.cos(azimuth))[k], s=60, marker="^", color=color,
                   edgecolor="black", lw=0.5, zorder=4, label=f"Half {h + 1}: {k.sum()}")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncols=2, fontsize=13, frameon=False)
    ax.set_title("Stations", fontsize=15)
    grid = fig.add_gridspec(3, 3, left=0.45, right=0.985, top=0.79, bottom=0.14, hspace=0.62, wspace=0.28)
    for i, (word, (fit, s, traces)) in enumerate(zip(("Best", "Middle", "Worst"),
                                                     (rows[0], rows[len(rows) // 2], rows[-1]))):
        for c, (t, observed, predicted) in enumerate(traces):
            a = fig.add_subplot(grid[i, c])
            a.plot(t / 60, observed, color="black", lw=1.5, label="Observed")
            a.plot(t / 60, predicted, color="#d4471c", lw=1.5, label="Predicted from the other half")
            a.set_xlim(t[0] / 60, t[-1] / 60)
            a.tick_params(labelsize=11)
            a.xaxis.set_major_locator(MaxNLocator(4))
            a.yaxis.set_major_locator(MaxNLocator(3))
            a.spines[["top", "right"]].set_visible(False)
            a.text(0.02, 0.97, ("Up", "North", "East")[c], transform=a.transAxes, fontsize=12.5, va="top",
                   fontweight="bold", bbox=dict(fc="white", ec="none", alpha=0.75, pad=1))
            if c == 0:
                a.set_title(f"{word}: {str(records.ids[s]).rstrip('.')}, {100 * fit:.0f}%", fontsize=13, loc="left")
            if i == 2:
                a.set_xlabel("Minutes after origin", fontsize=12)
    fig.text(0.396, 0.465, "Displacement (mm)", rotation=90, va="center", fontsize=13)
    handles, labels = a.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower right", bbox_to_anchor=(0.985, 0.0), ncols=2, fontsize=13, frameon=False)
    save(fig, out, stem)


def animation(out, stem, event, model, settings):
    """Moment release second by second. The area of a beachball is its moment rate."""
    src, share = model.all.sources, model.all.shares
    t, _, rates = moment_curves(src, model.all.tensors)
    power, unit = power_of_ten(rates.sum(axis=0))
    norm, colors = time_colors(src)
    fig, (ax, curve) = plt.subplots(1, 2, figsize=(10, 5.4))
    fig.subplots_adjust(left=0.09, right=0.975, bottom=0.12, top=0.75, wspace=0.28)
    figure_heading(fig, event_title(event), y=0.97, fontsize=16, fontweight="bold")
    ext = bounds(src[:, :2])
    region(ax, float(event["lat"]), float(event["lon"]), ext)
    text = fig.text(0.5, 0.83, "", ha="center", fontsize=14)
    symbols = mechanism_symbols(ax, six(model.all.tensors), src[:, :2], colors)
    width = 0.20 * (ext[1] - ext[0])
    labels = centroid_labels(ax, src[:, :2], src[:, 2], [False] * len(src), share / share.max(), width, 10)
    for r, color in zip(rates, colors):
        curve.fill_between(t, r / power, color=color, alpha=0.85, lw=0)
    curve.plot(t, rates.sum(axis=0) / power, color=INK, lw=1.6)
    cursor = curve.axvline(0, c="black", lw=1.4)
    curve.set(xlabel="Time after origin (s)", xlim=(0, t[-1]), ylim=(0, None))
    curve.set_title(f"Moment rate ({unit})", fontsize=12, loc="left")
    writer = FFMpegWriter(
        fps=8, codec="libx264",
        extra_args=["-threads", "1", "-pix_fmt", "yuv420p", "-crf", "21", "-movflags", "+faststart"],
        metadata={"title": event_title(event), "comment": "moment rate of each source; one second per frame"})
    fig.set_dpi(110)
    with writer.saving(fig, out / (stem + ".mp4"), dpi=110):
        # Cache axes, coastline and curves. Redraw just markers, label and time cursor.
        for art in (*[a for a, _ in symbols], *labels, text, cursor):
            art.set_animated(True)
        fig.canvas.draw()
        background = fig.canvas.copy_from_bbox(fig.bbox)
        for j in [None, *np.flatnonzero(t >= 0), None]:
            fig.canvas.restore_region(background)
            size_mechanisms(symbols, share / share.max() if j is None else rates[:, j] / rates.max(), width)
            for label, (symbol, _) in zip(labels, symbols, strict=True):
                label.set_visible(symbol.get_visible())
            text.set_text("All of the moment" if j is None else f"{t[j]:g} s after the origin time")
            cursor.set_visible(j is not None)
            if j is not None:
                cursor.set_xdata([t[j], t[j]])
            for art in (*[a for a, _ in symbols], *labels, text, cursor):
                if art.get_visible():
                    art.draw(fig.canvas.get_renderer())
            writer._proc.stdin.write(fig.canvas.buffer_rgba())
    plt.close(fig)


def render(out, event, records, green, models, best, facts, settings, known, movie=True):
    """Two figures, and a movie if there is more than one source."""
    stem = event["event_name"] + "_multi_cmt"
    source_figure(out, stem, event, models, best, settings, known)
    station_figure(out, stem + "_stations", event, records, green, models[best], settings)
    if movie and models[best].count > 1:
        animation(out, stem, event, models[best], settings)
