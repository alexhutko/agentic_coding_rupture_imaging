"""Compare rupture extent and migration on the same stations, source grid and clock."""

from figure_titles import heading as figure_heading

import csv
import subprocess
from textwrap import fill

import matplotlib

matplotlib.use("Agg")
import bp_params
import bp_plots
import bp_stack
import matplotlib.pyplot as plt
from source_time_colors import SOURCE_TIME
from station_colors import STATION_CMAP
import numpy as np
from compare_imaging import write_table
from comparison_figures import panel
from matplotlib.colors import Normalize
from music import source_maps
from run_CS import spectra
from scipy.ndimage import binary_erosion, gaussian_filter, label
from scipy.signal import resample_poly
from scipy.stats import spearmanr, theilslopes

METHODS = ("BP", "MUSIC", "CS")
LABELS = ("Third-root BP", "MUSIC", "Compressive sensing")
COLORS = ("#9b4d19", "#176b88", "#723e8a")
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
            j = round((float(r["aligned_P_s"]) - p["clock"][0]) / (p["clock"][1] - p["clock"][0]))
            k = int(r["grid_index"])
            ref[j, k] += float(r["real"]) ** 2 + float(r["imag"]) ** 2
    cs, valid = source_clock(ref, p)
    freq, _, _, observed = spectra(p)
    n = len(p["stations"])
    weight = p["weights"]
    music, _ = source_maps(
        observed, freq, p["delay"], station_weights=weight, include_conventional=False
    )
    mu, _ = source_clock(np.maximum(music - len(freq), 0), p)
    # The production time-domain stack uses 50 Hz traces and an integer delay
    # in samples. Restore that time sampling once from the common 20 Hz records.
    bp_traces = resample_poly(p["trace"], 5, 2, axis=1).astype("f4")
    bp = bp_stack.stack(
        bp_traces,
        p["t0"],
        0.02,
        p["delay"],
        np.zeros(n),
        weight,
        p["times"][0],
        p["times"][-1],
        bp_params.beam_interval(p["band"][1], 50),
        p["times"][1] - p["times"][0],
        bp_params.NROOT,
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
    for field in (bp, mu, cs):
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
        event_high = highs[p["times"] >= 0].max()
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
                "before origin" if t < 0 else "below 5%"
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
        total = cube[p["times"] >= 0].sum(axis=0)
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


def record_section(axis, data, region):
    """Draw only P seismograms that entered all three images, after their final MCCC shift."""
    from p_wave_sections import correlation_comb

    rows = data["stations"]
    coeff = np.array([float(r["first_P_CCC"]) for r in rows])
    shown = correlation_comb(coeff, 9)
    dt = data["dt"]
    seconds = data["t0"] + dt * np.arange(data["trace"].shape[1])
    window = (seconds >= -10) & (seconds <= 30)
    pc = data["selection_window"]
    axis.axvspan(*pc, color="#f0efeb", zorder=0)
    axis.axvline(0, color=".5", lw=.65)
    for rank, i in enumerate(shown):
        wave = data["trace"][i,window]
        axis.plot(seconds[window], rank + .79 * wave / max(abs(wave).max(),1e-30),
                  color="#252525", lw=.65)
        axis.text(1.025,rank,f"{coeff[i]:.2f}",transform=axis.get_yaxis_transform(),
                  va="center",fontsize=7)
    axis.set(yticks=range(len(shown)), xlim=(-10,30), ylim=(-1,len(shown)), xlabel="Time from aligned P (s)")
    axis.set_yticklabels([rows[i]["station"].split(".")[1] for i in shown],fontsize=6)
    axis.set_title(f"{region} (N={len(rows)})  ·  {data['band'][0]:g}–{data['band'][1]:g} Hz", fontsize=10)
    axis.text(1.025,1.005,"CCC",transform=axis.transAxes,fontsize=7)
    axis.tick_params(labelsize=7)


def input_figure(name, arrays, project, cache, out, band_name="HF", cases=None):
    """Plot the accepted stations and the same aligned records used in the inversion."""
    from run_CS import read_case

    if cases is None:
        cases = [read_case(project,cache,name,array,band_name) for array in arrays]
    ev=cases[0]["ev"]
    fig=plt.figure(figsize=(10.6 if len(arrays)>1 else 7.6,4.9))
    gs=fig.add_gridspec(1,len(arrays)+1,width_ratios=[1.45]+[.87]*len(arrays),
                        left=.04,right=.94,bottom=.21,top=.83,wspace=.62)
    ax=fig.add_subplot(gs[0])
    bp_plots.station_projection(ax,ev)
    ax.set_title("Stations used",fontsize=10)
    regions={"NA":"North America","EU":"Europe","AK":"Alaska","ANT":"Antarctica","AU":"Australia"}
    for j,(array,data) in enumerate(zip(arrays,cases,strict=True)):
        rows=data["stations"]
        y,x=np.array([[float(r["latitude"]),float(r["longitude"])] for r in rows]).T
        dist,az=bp_stack.dist_az(ev["lat"],ev["lon"],y,x)
        region=regions[array.split("_")[0]]
        mark = ax.scatter(dist*np.sin(np.deg2rad(az)),dist*np.cos(np.deg2rad(az)),s=10,marker="^",
                   **(dict(c=[float(r["first_P_CCC"]) for r in rows], cmap=STATION_CMAP,
                           vmin=min(.9999,min(float(r["first_P_CCC"]) for r in rows)), vmax=1)
                      if len(arrays)==1 else dict(color=("#b33636","#286f9e")[j])),
                   edgecolor="white",linewidth=.2,zorder=3,label=f"{region} (N={len(rows)})")
        if len(arrays)==1:
            bar=fig.colorbar(mark,ax=ax,orientation="horizontal",fraction=.044,pad=.12)
            bar.set_label("First-P correlation (CCC)",fontsize=7)
            bar.ax.tick_params(labelsize=7)
        record_section(fig.add_subplot(gs[j+1]),data,region)
    ax.legend(loc="lower center",bbox_to_anchor=(.5,-.15),ncol=len(arrays),frameon=False,fontsize=7)
    figure_heading(fig, f"{str(ev['time'])[:10]}  M{ev['mag']:.1f} {name}  ·  Stations and MCCC-shifted P seismograms",fontsize=13,y=.96)
    fig.text(.035,.028,fill("Triangles show stations used by BP, MUSIC and CS. Shading marks the first P used for correlation. Traces are normalized by peak amplitude and span the accepted correlations with the stack of the other stations.",151 if len(arrays)>1 else 105),fontsize=8)
    save(fig,out,name+"_station_arrays_and_P")

def title(p, name, array):
    region = {
        "NA": "North America",
        "EU": "Europe",
        "AK": "Alaska",
        "ANT": "Antarctica",
        "AU": "Australia",
    }[array.split("_")[0]]
    label = f"{str(p['ev']['time'])[:10]}  M{p['ev']['mag']:.1f} {name}  ·  {region} (N={len(p['stations'])})  ·  {p['band'][0]:g}–{p['band'][1]:g} Hz"
    if p.get("cs_penalty", 0.6) != 0.6:
        label += f"  ·  CS damping {p['cs_penalty']:g} × N"
    return label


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
        bottom=0.165,
        hspace=0.75,
        wspace=0.66,
    )
    ts = p["times"]
    maxt = max([r[1] for rows in series for r in rows if r[7]] or [ts[-1]])
    norm = Normalize(min(0, min((r[1] for rows in series for r in rows if r[7]), default=0)), max(1, maxt))
    figure_heading(fig, title(p, name, array), fontsize=15, y=0.975)
    for j, (cube, rows, method) in enumerate(zip(fields, series, LABELS, strict=True)):
        ax = fig.add_subplot(gs[0, 2 * j : 2 * j + 2])
        total = cube[p["times"] >= 0].sum(axis=0)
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
                cmap=SOURCE_TIME,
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
        ylim=(-0.025, 1.04 * max(1, max(r[2] for rows in series for r in rows))),
    )
    if len(before):
        # A separate strip prevents timing marks being read as an along-strike position.
        ticks = ax.inset_axes([0, 1.035, 1, .06])
        ticks.set_xlim(ts[0], ts[-1])
        ticks.set_axis_off()
        ticks.text(0.,1.04,"Detections shared by all methods",transform=ticks.transAxes,fontsize=7)
        ticks.scatter(
            before,
            np.full(len(before), 0.02),
            transform=ticks.get_xaxis_transform(),
            marker="|",
            s=18,
            color=".35",
        )
    for a in (ax, a2):
        a.axvspan(ts[0], 0, color=".93", zorder=-1)
        a.axvline(0, color=".6",lw=.7)
        a.set_xlim(ts[0], ts[-1])
        a.grid(axis="y", alpha=0.2)
        a.tick_params(labelsize=8)
    a2.legend(fontsize=8, loc="upper right", framealpha=0.8)
    bar = fig.colorbar(
        im, cax=fig.add_axes((0.12, 0.521, 0.29, 0.011)), orientation="horizontal"
    )
    bar.set_label("Relative time-integrated strength", fontsize=8)
    bar.ax.tick_params(labelsize=7)
    cb = fig.colorbar(
        plt.cm.ScalarMappable(norm=norm, cmap=SOURCE_TIME),
        cax=fig.add_axes((0.63, 0.521, 0.25, 0.011)),
        orientation="horizontal",
    )
    cb.set_label("Time after origin (s)", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    dist, _ = bp_stack.dist_az(p["ev"]["lat"],p["ev"]["lon"],
                               np.array([float(r["latitude"]) for r in p["stations"]]),
                               np.array([float(r["longitude"]) for r in p["stations"]]))
    fig.text(
        0.055,
        0.018,
        fill(
            "Contours enclose 20, 50 and 80% of each method’s maximum time integral. Colored circles follow isolated half-height lobes. Arrows point toward the array. The strip above the distance plot marks shared detections after 10 s. Each strength curve is scaled to its own maximum. "
            f"Epicentral distances are {dist.min():.1f}°–{dist.max():.1f}°.",
            165,
        ),
        fontsize=8,
        va="bottom",
    )
    save(fig, out, tag + "_rupture")


def movie(p, out, name, array, fields, series, mask, tag):
    """Animate three simultaneous source maps, bookended by their time integrals."""
    fig, axs = plt.subplots(1, 3, figsize=(10.8, 4.8), dpi=100)
    fig.subplots_adjust(left=0.055, right=0.97, bottom=0.23, top=0.75, wspace=0.18)
    from comparison_figures import calculated_magnitude
    figure_heading(fig, title(p, name, array)+"\nCalculated W-phase Mw = "+calculated_magnitude(p["ev"]), fontsize=12, y=0.944)
    heading = fig.text(0.5, 0.815, "", ha="center", fontsize=10)
    artists = []
    dots = []
    strength_labels, trails = [], []
    last = max([r[1] for rows in series for r in rows if r[7]] or [1])
    integrated = [f[p["times"] >= 0].sum(axis=0) for f in fields]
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
        keep = [r for r in series[k] if r[7]]
        x, y = np.array([r[3] for r in keep]), np.array([r[4] for r in keep])
        lat,lon = bp_stack.point_at(p["ev"]["lat"],p["ev"]["lon"],np.hypot(x,y)/bp_stack.KM_PER_DEG,np.degrees(np.arctan2(x,y)))
        trails.append(ax.scatter(lon,lat,c=[r[1] for r in keep],norm=Normalize(0,max(last,1)),cmap=SOURCE_TIME,
                                 s=14,edgecolors="white",linewidths=.35,zorder=7))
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
    cb = fig.colorbar(trails[0],cax=fig.add_axes((.58,.12,.28,.018)),orientation="horizontal")
    cb.ax.tick_params(labelsize=7)
    cb.set_label("Time after origin (s)",fontsize=8)
    cax = fig.add_axes((0.12, 0.12, 0.28, 0.018))
    bar = fig.colorbar(artists[0], cax=cax, orientation="horizontal")
    bar.ax.tick_params(labelsize=7)
    bar.set_label("Strength relative to this panel and frame", fontsize=8)
    from plot_paired_imaging import footer
    footer(fig, "Circles mark isolated lobes. Small dots mark other maxima. Integrated maps show the accepted path colored by time.", left_axis=axs[0])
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
                trails[k].set_visible(j is None)
                v = integrated[k] if j is None else fields[k][j]
                maximum = v.max()
                support = p["valid"].reshape(v.shape) if j is None else mask[j]
                im.set_data(np.ma.array(v / max(maximum, 1e-30), mask=~support))
                strength_labels[k].set_text(
                    ""
                    if j is None
                    else (
                        "No source at this penalty"
                        if METHODS[k] == "CS" and maximum <= 0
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
    # A plot can be made long after the inversion. Label the damping actually used.
    settings_file = out / "settings.tsv"
    if settings_file.is_file():
        with settings_file.open() as stream:
            settings = {r["parameter"]: r["value"] for r in csv.DictReader(stream, delimiter="\t")}
        p = {**p, "cs_penalty": float(settings.get("lambda_per_station", 0.6))}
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
    tag = f"{name}_{array}_{p['band_name']}"
    draw_summary(p, out, name, array, fields, series, angle, common, tag)
    if p["selection_window"]:
        input_figure(name, [array], None, None, out, cases=[p])
    if write_movie:
        movie(p, out, name, array, fields, series, mask, tag)
