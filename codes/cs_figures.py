"""Compare rupture extent and migration on the same stations, source grid and clock."""

import csv
import subprocess
from textwrap import fill

import matplotlib

matplotlib.use("Agg")
import bp_plots
import bp_stack
import matplotlib.pyplot as plt
import numpy as np
from compare_imaging import write_table
from comparison_figures import panel
from matplotlib.colors import Normalize
from music import source_maps
from run_CS import spectra
from scipy.ndimage import binary_erosion, gaussian_filter, label
from scipy.signal import resample_poly
from scipy.stats import spearmanr, theilslopes

METHODS = ("CS", "BP", "MUSIC")
LABELS = ("Compressive sensing", "Second-root BP", "MUSIC")
COLORS = ("#723e8a", "#9b4d19", "#176b88")
AXES = {
    "Tohoku": 195,
    "Illapel": 50,
    "Gorkha": 110,
    "Wharton": 315,
    "Wenchuan": 45,
    "Maule": 20,
}


def source_clock(field, p):
    """A window centered at u images source time u minus mean differential P time."""
    u = p["times"][:, None] + p["mean"][None, :]
    start = p["clock"][0]
    step = p["clock"][1] - start
    valid = (u >= start) & (u <= p["clock"][-1]) & p["valid"][None, :]
    pos = (u - start) / step
    left = np.clip(np.floor(pos).astype(int), 0, len(p["clock"]) - 2)
    frac = np.clip(pos - left, 0.0, 1.0)
    idx = np.arange(len(p["mean"]))
    values = (1 - frac) * field[left, idx] + frac * field[left + 1, idx]
    return np.where(valid, values, 0).astype("f4"), valid


def images(p, out):
    """Use the published sparse coefficients, the catalog BP stack and the project MUSIC solver."""
    ref = np.zeros((len(p["clock"]), len(p["mean"])), dtype="f4")
    with (out / "sources.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            j = round((float(r["aligned_P_s"]) - p["clock"][0]) / 2)
            k = int(r["grid_index"])
            ref[j, k] += float(r["real"]) ** 2 + float(r["imag"]) ** 2
    cs, valid = source_clock(ref, p)
    freq, _, _, observed = spectra(p)
    n = len(p["stations"])
    weight = np.ones(n)
    music, _ = source_maps(
        observed, freq, p["delay"], station_weights=weight, include_conventional=False
    )
    mu, _ = source_clock(np.maximum(music - len(freq), 0), p)
    # The production time-domain stack uses 50 Hz traces and an integer delay
    # in samples. Restore that time sampling once from our common 20 Hz records.
    bp_traces = resample_poly(p["trace"], 5, 2, axis=1).astype("f4")
    bp = bp_stack.stack(
        bp_traces,
        p["t0"],
        0.02,
        p["delay"],
        np.zeros(n),
        weight,
        0,
        p["times"][-1],
        0.26 / p["band"][1],
        p["times"][1] - p["times"][0],
        2,
        p["width"],
        0,
        sampling="nearest",
        root_only=True,
    )["root"].T
    # Use identical 6 km Gaussian smoothing for maps, contours and centroid measurements.
    # Absolute values have different units across the three estimators.
    shape = (len(p["times"]), len(p["lat_vec"]), len(p["lon_vec"]))
    mask = valid.reshape(shape)
    sigma = (0, 6 / p["spacing"][1], 6 / p["spacing"][0])
    den = gaussian_filter(mask.astype("f4"), sigma, mode="constant")
    cubes = []
    for field in (cs, bp, mu):
        filtered = gaussian_filter(
            np.where(valid, field, 0).reshape(shape).astype("f4"),
            sigma,
            mode="constant",
        )
        np.divide(filtered, den, out=filtered, where=den > 0)
        filtered[~mask] = 0
        cubes.append(filtered)
    return cubes, mask


def tracks(p, fields, mask, name):
    """Follow the centroid of the half-height lobe. Mark competing or truncated lobes."""
    ev = p["ev"]
    shape = mask.shape[1:]
    east, north = bp_stack.local_km(ev["lat"], ev["lon"], p["glat"], p["glon"])
    east = east.reshape(shape)
    north = north.reshape(shape)
    angle = 320 if name == "Illapel" and p["band"][1] < 1 else AXES[name]
    along = east * np.sin(np.deg2rad(angle)) + north * np.cos(np.deg2rad(angle))
    series = []
    measures = []
    extents = []
    for method, cube in zip(METHODS, fields, strict=True):
        highs = cube.max(axis=(1, 2))
        event_high = highs.max()
        rows = []
        for j, (t, frame, peak) in enumerate(zip(p["times"], cube, highs, strict=True)):
            rel = peak / event_high if event_high > 0 else 0.0
            if peak <= 0:
                rows.append(
                    (method, t, 0.0, np.nan, np.nan, np.nan, np.nan, 0, "no source")
                )
                continue
            lbl, _ = label((frame >= 0.5 * peak) & mask[j], structure=np.ones((3, 3)))
            loc = np.unravel_index(frame.argmax(), frame.shape)
            own = lbl == lbl[loc]
            weights = frame[own]
            x = np.average(east[own], weights=weights)
            y = np.average(north[own], weights=weights)
            second = frame[(lbl > 0) & ~own].max(initial=0) / peak
            dist = np.average(along[own], weights=weights)
            reason = (
                "below 5%"
                if rel < 0.05
                else "search edge"
                if (own & ~binary_erosion(mask[j])).any()
                else "competing lobe"
                if second >= 0.8
                else "accepted"
            )
            rows.append(
                (method, t, rel, x, y, dist, second, int(reason == "accepted"), reason)
            )
        series.append(rows)
        measures.extend(rows)
        total = cube.sum(axis=0)
        for cut in (0.2, 0.5, 0.8):
            ix = (total >= cut * total.max()) & (total > 0)
            if ix.any():
                extents.append(
                    (
                        method,
                        cut,
                        along[ix].min(),
                        along[ix].max(),
                        np.ptp(along[ix]),
                        int(ix.sum()) * np.prod(p["spacing"]),
                        int((ix & ~binary_erosion(mask.any(axis=0))).any()),
                    )
                )
            else:
                extents.append((method, cut, np.nan, np.nan, np.nan, 0, 0))
    return series, measures, extents, angle


def summarize(p, series, name):
    # Compare relative distances only where all three methods have an isolated,
    # interior lobe. Fit a signed speed only for a sustained monotonic segment.
    accepted = np.array([[r[7] for r in rows] for rows in series], bool)
    times = p["times"]
    common = accepted.all(axis=0) & (times >= 10)
    summary = []
    for method, rows in zip(METHODS, series, strict=True):
        pos = np.array([r[5] for r in rows])
        x = times[common]
        y = pos[common]
        span = np.ptp(y) if len(y) > 1 else np.nan
        width = np.diff(np.percentile(y, [10, 90]))[0] if len(y) > 1 else np.nan
        rho = speed = np.nan
        if len(x) >= 8 and np.ptp(x) >= 20 and np.ptp(y) > 0:
            rho = float(spearmanr(x, y).statistic)
            if abs(rho) >= 0.65 and name not in ("Wharton", "Maule", "Tohoku"):
                speed = float(theilslopes(y, x).slope)
        summary.append(
            (
                method,
                int(accepted[METHODS.index(method)].sum()),
                len(x),
                x[0] if len(x) else np.nan,
                x[-1] if len(x) else np.nan,
                span,
                width,
                rho,
                speed,
            )
        )
    return summary, common


def input_figure(name, arrays, project, cache, out):
    """Plot the input station geometry and a sample spanning the first-P correlations."""
    from cs_records import catalog_origin

    ev = catalog_origin(project, name)
    width = 10.2 if len(arrays) == 2 else 8
    fig = plt.figure(figsize=(width, 4.5))
    gs = fig.add_gridspec(
        1,
        1 + len(arrays),
        width_ratios=[1.5, *[0.85] * len(arrays)],
        left=0.035,
        right=0.935,
        bottom=0.21,
        top=0.80,
        wspace=0.52,
    )
    ax = fig.add_subplot(gs[0])
    bp_plots.station_projection(ax, ev)
    ax.set_title("Stations used", fontsize=10)
    labels = {
        "NA": "North America",
        "EU": "Europe",
        "AK": "Alaska",
        "ANT": "Antarctica",
        "AU": "Australia",
    }
    for j, (array, color) in enumerate(
        zip(arrays, ("#b33636", "#286f9e")[: len(arrays)], strict=True)
    ):
        folder = cache / name / array
        with (folder / "stations.tsv").open() as f:
            s = list(csv.DictReader(f, delimiter="\t"))
        with (folder / "input.tsv").open() as f:
            info = next(csv.DictReader(f, delimiter="\t"))
        slat, slon, sh = np.array(
            [[float(r[k]) for r in s] for k in ("latitude", "longitude", "shift_s")]
        )
        dist, az = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)
        az = np.radians(az)
        region = labels[array.split("_")[0]]
        ax.scatter(
            dist * np.sin(az),
            dist * np.cos(az),
            s=8,
            marker="^",
            color=color,
            edgecolor="white",
            linewidth=0.15,
            label=f"{region} ({len(s)})",
        )
        dt = float(info["dt_s"])
        records = bp_stack.bandpass(
            np.load(folder / "records.npy"), dt, 0.5, 1.0, poles=2
        )
        axis = float(info["start_s"]) + dt * np.arange(records.shape[1])
        t = np.arange(-5, 30 + dt / 2, dt)
        y = np.array(
            [
                np.interp(t + shift, axis, row)
                for shift, row in zip(sh, records, strict=True)
            ]
        )
        y /= np.maximum(abs(y).max(axis=1, keepdims=True), 1e-20)
        onset = (t >= 0) & (t <= 15)
        sums = y[:, onset].sum(axis=0)
        ccc = np.array([np.corrcoef(row, sums - row)[0, 1] for row in y[:, onset]])
        order = np.argsort(ccc)
        targets = np.linspace(ccc[order[0]], ccc[order[-1]], 10)
        selected = np.unique([np.argmin(abs(ccc - v)) for v in targets])
        selected = selected[np.argsort(ccc[selected])]
        a = fig.add_subplot(gs[j + 1])
        a.axvline(0, c=".7", lw=0.7)
        for k, i in enumerate(selected):
            a.plot(t, k + 0.6 * y[i], lw=0.65, c="#302e2e")
            a.text(
                30.8,
                k,
                f"{ccc[i]:.2f}",
                ha="left",
                va="center",
                fontsize=7,
                clip_on=False,
            )
        a.set(
            xlim=(-5, 30),
            ylim=(-0.8, len(selected) - 0.2),
            yticks=[],
            xlabel="Time from aligned P (s)",
        )
        a.set_title(region + "  ·  CCC", fontsize=10, color=color)
        a.tick_params(labelsize=8)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=2,
        frameon=False,
        fontsize=7,
    )
    fig.suptitle(
        f"{name}  ·  M{ev['mag']:.1f}  ·  Stations and aligned P seismograms",
        fontsize=14,
        y=0.96,
    )
    fig.text(
        0.04,
        0.015,
        fill(
            "Map centered on the epicenter (star), with rings at 30°, 60° and 90°. Each array supplies the same stations to all three methods. Each 0.5–1 Hz trace is scaled by its own peak. Traces sample the range of correlations with the other stations’ stack at 0–15 s.",
            144 if len(arrays) == 2 else 110,
        ),
        ha="left",
        fontsize=8,
    )
    save(fig, out, name + "_station_arrays_and_P")


def title(p, name, array):
    region = {
        "NA": "North America",
        "EU": "Europe",
        "AK": "Alaska",
        "ANT": "Antarctica",
        "AU": "Australia",
    }[array.split("_")[0]]
    return f"{name}  ·  M{p['ev']['mag']:.1f}  ·  {region}  ·  N stations = {len(p['stations'])}  ·  {p['band'][0]:g}–{p['band'][1]:g} Hz"


def save(fig, out, stem):
    fig.savefig(out / (stem + ".pdf"), bbox_inches="tight", pad_inches=0.12)
    fig.savefig(out / (stem + ".png"), dpi=160, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def draw_summary(p, out, name, array, fields, series, angle, common, tag):
    fig = plt.figure(figsize=(11.8, 8.1))
    gs = fig.add_gridspec(
        2,
        6,
        height_ratios=(1.4, 1),
        left=0.068,
        right=0.97,
        top=0.88,
        bottom=0.22,
        hspace=0.40,
        wspace=0.66,
    )
    ts = p["times"]
    maxt = max([r[1] for rows in series for r in rows if r[7]] or [ts[-1]])
    norm = Normalize(0, max(1, maxt))
    fig.suptitle(title(p, name, array), fontsize=15, y=0.975)
    for j, (cube, rows, method) in enumerate(zip(fields, series, LABELS, strict=True)):
        ax = fig.add_subplot(gs[0, 2 * j : 2 * j + 2])
        total = cube.sum(axis=0)
        normed = total / max(total.max(), 1e-30)
        im = panel(ax, p, p["ev"], normed.ravel(), p["valid"], p["az"], j == 2)
        ax.set_title(method, fontsize=12)
        if total.max() > 0:
            ax.contour(
                p["lon_vec"],
                p["lat_vec"],
                normed,
                [0.2, 0.5, 0.8],
                colors="#483f43",
                linewidths=(0.55, 0.8, 1.05),
                alpha=0.8,
            )
        rows = [r for r in rows if r[7]]
        if rows:
            t, x, y = np.array([[r[1], r[3], r[4]] for r in rows]).T
            lat, lon = bp_stack.point_at(
                p["ev"]["lat"],
                p["ev"]["lon"],
                np.hypot(x, y) / bp_stack.KM_PER_DEG,
                np.degrees(np.arctan2(x, y)),
            )
            ax.scatter(
                lon,
                lat,
                c=t,
                cmap="viridis",
                norm=norm,
                s=12,
                edgecolors="white",
                linewidths=0.3,
                zorder=6,
            )
    ax = fig.add_subplot(gs[1, :3])
    a2 = fig.add_subplot(gs[1, 3:])
    before = p["times"][common]
    for rows, method, color in zip(series, LABELS, COLORS, strict=True):
        z = np.array([r[5] if r[7] else np.nan for r in rows])
        ax.plot(ts, z, color=color, lw=1.0, marker=".", ms=3, label=method)
        a2.plot(ts, [r[2] for r in rows], lw=1.3, color=color, label=method)
    ax.axhline(0, color=".6", lw=0.6)
    ax.set(xlabel="Time after origin (s)", ylabel=f"Distance along {angle}° (km)")
    a2.set(
        xlabel="Time after origin (s)",
        ylabel="Relative peak strength",
        ylim=(-0.025, 1.04),
    )
    if len(before):
        ax.scatter(
            before,
            np.full(len(before), 0.02),
            transform=ax.get_xaxis_transform(),
            marker="|",
            s=18,
            color=".35",
        )
    for a in (ax, a2):
        a.set_xlim(ts[0], ts[-1])
        a.grid(axis="y", alpha=0.2)
        a.tick_params(labelsize=8)
    a2.legend(fontsize=8, loc="upper right", framealpha=0.8)
    bar = fig.colorbar(
        im, cax=fig.add_axes((0.12, 0.115, 0.29, 0.014)), orientation="horizontal"
    )
    bar.set_label("Relative time-integrated strength", fontsize=8)
    bar.ax.tick_params(labelsize=7)
    cb = fig.colorbar(
        plt.cm.ScalarMappable(norm=norm, cmap="viridis"),
        cax=fig.add_axes((0.63, 0.115, 0.25, 0.014)),
        orientation="horizontal",
    )
    cb.set_label("Time after origin (s)", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    fig.text(
        0.055,
        0.018,
        fill(
            "Contours enclose 20, 50 and 80% of each method’s maximum time integral. Colored circles follow isolated half-height lobes. The star is the epicenter and arrows point to the array. Lower ticks mark times accepted by all methods after 10 s. Each strength curve is scaled to its own maximum.",
            165,
        ),
        fontsize=8,
        va="bottom",
    )
    save(fig, out, tag + "_rupture")


def movie(p, out, name, array, fields, series, mask, tag):
    """Animate three simultaneous source maps, bookended by their time integrals."""
    fig, axs = plt.subplots(1, 3, figsize=(10.8, 4.8), dpi=100)
    fig.subplots_adjust(left=0.055, right=0.97, bottom=0.22, top=0.79, wspace=0.18)
    fig.suptitle(title(p, name, array), fontsize=13, y=0.965)
    heading = fig.text(0.5, 0.865, "", ha="center", fontsize=10)
    artists = []
    dots = []
    strength_labels = []
    integrated = [f.sum(axis=0) for f in fields]
    for k, (ax, field, labelname) in enumerate(
        zip(axs, integrated, LABELS, strict=True)
    ):
        im = panel(
            ax,
            p,
            p["ev"],
            field.ravel() / max(field.max(), 1e-30),
            p["valid"],
            p["az"],
            k == 2,
        )
        ax.set_title(labelname, fontsize=11)
        artists.append(im)
        (dot,) = ax.plot([], [], "o", ms=6, mec="black", mfc="none", mew=1)
        dots.append(dot)
        strength_labels.append(
            ax.text(
                0.5,
                0.035,
                "",
                transform=ax.transAxes,
                ha="center",
                va="bottom",
                fontsize=8,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.9,
                    "edgecolor": "none",
                    "pad": 2,
                },
                zorder=9,
            )
        )
    cax = fig.add_axes((0.35, 0.12, 0.3, 0.018))
    bar = fig.colorbar(artists[0], cax=cax, orientation="horizontal")
    bar.ax.tick_params(labelsize=7)
    bar.set_label("Strength relative to this panel and frame", fontsize=8)
    fig.text(
        0.5,
        0.018,
        "Star marks the epicenter. Circles mark isolated lobes. Small dots mark other nonzero maxima.",
        ha="center",
        fontsize=8,
    )
    w, h = fig.canvas.get_width_height()
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{w}x{h}",
        "-framerate",
        "6",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-crf",
        "21",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out / (tag + "_rupture.mp4")),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for j in [None, *range(len(p["times"])), None]:
            heading.set_text(
                "Time-integrated radiation"
                if j is None
                else f"Time after origin  {p['times'][j]:.0f} s"
            )
            for k, (im, dot) in enumerate(zip(artists, dots, strict=True)):
                v = integrated[k] if j is None else fields[k][j]
                maximum = v.max()
                support = p["valid"].reshape(v.shape) if j is None else mask[j]
                im.set_data(np.ma.array(v / max(maximum, 1e-30), mask=~support))
                strength_labels[k].set_text(
                    ""
                    if j is None
                    else (
                        "No source at this penalty"
                        if k == 0 and maximum <= 0
                        else f"{100 * series[k][j][2]:.1f}% of event peak"
                    )
                )
                if j is None or maximum <= 0:
                    dot.set_data([], [])
                    continue
                iy, ix = np.unravel_index(v.argmax(), v.shape)
                dot.set_data([p["lon_vec"][ix]], [p["lat_vec"][iy]])
                accept = series[k][j][7]
                dot.set_markersize(7 if accept else 2)
                dot.set_markerfacecolor("none" if accept else "#222222")
            fig.canvas.draw()
            proc.stdin.write(fig.canvas.buffer_rgba())
    finally:
        proc.stdin.close()
        code = proc.wait()
        plt.close(fig)
    if code:
        raise RuntimeError(f"ffmpeg exited with {code}")


def compare(p, out, name, array, write_movie=True):
    fields, mask = images(p, out)
    series, rows, extents, angle = tracks(p, fields, mask, name)
    summary, common = summarize(p, series, name)
    write_table(
        out / "track.tsv",
        (
            "method",
            "source_s",
            "relative_peak",
            "east_centroid_km",
            "north_centroid_km",
            "along_axis_km",
            "secondary_peak_ratio",
            "accepted",
            "assessment",
        ),
        rows,
    )
    write_table(
        out / "extent.tsv",
        (
            "method",
            "contour_fraction",
            "min_along_axis_km",
            "max_along_axis_km",
            "span_km",
            "area_km2",
            "touches_edge",
        ),
        extents,
    )
    write_table(
        out / "migration.tsv",
        (
            "method",
            "accepted_frames",
            "common_frames",
            "first_common_s",
            "last_common_s",
            "common_span_km",
            "common_10_90_span_km",
            "rank_correlation",
            "signed_speed_km_s",
        ),
        summary,
    )
    write_table(
        out / "coverage.tsv",
        ("source_s", "fraction_of_grid_observed"),
        zip(p["times"], mask.mean(axis=(1, 2)), strict=True),
    )
    tag = f"{name}_{array}_{'HF' if p['band'][1] == 1 else 'LF'}"
    draw_summary(p, out, name, array, fields, series, angle, common, tag)
    if write_movie:
        movie(p, out, name, array, fields, series, mask, tag)
