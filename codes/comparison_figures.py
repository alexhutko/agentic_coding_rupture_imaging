"""Rupture extent, migration and resolving power on the common BP and MUSIC grid."""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import bp_params
import bp_plots
import matplotlib.pyplot as plt
from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME
import numpy as np
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
from plot_paired_imaging import footer, save
from scipy.signal import find_peaks

LABELS = {"CS": "Compressive sensing", "third_root_BP": "Third-root BP (N = 3)", "MUSIC": "MUSIC"}
SHORT = {"CS": "CS", "third_root_BP": "BP", "MUSIC": "MUSIC"}


def panel(ax, grid, ev, field, valid, az, scale=False, bounds=None):
    """Draw all maps of a comparison on the same geographical axes."""
    shape = (len(grid["lat_vec"]), len(grid["lon_vec"]))
    im = bp_plots.draw_image(
        ax, np.ma.array(field.reshape(shape), mask=~valid.reshape(shape)), grid
    )
    bp_plots.draw_base(ax, grid, ev, ticks=True, scale=scale, bounds=bounds)
    if np.isfinite(az):
        bp_plots.array_arrow(ax, az, "")
    ax.xaxis.set_major_locator(MaxNLocator(3))
    ax.yaxis.set_major_locator(MaxNLocator(3))
    ax.tick_params(labelsize=7, pad=2)
    ax.set(xlabel="", ylabel="")
    return im


def relative(x):
    return x / max(float(np.max(x)), np.finfo(float).tiny)


def report(
    out,
    prefix,
    title,
    ev,
    geometry,
    valid,
    az,
    band,
    times,
    fields,
    positions,
    footprint,
    labels,
    filenames,
    movie,
    paired_name,
    snapshots=True,
    zoom_padding=.5,
):
    """One summary and movie per solution, plus a common-axis movie for two solutions.

    A solution can be a method or a processing choice for one method. MUSIC fields
    must already have the theoretical background removed. All colors and thresholds
    derive from the displayed fields, before rendering.
    """
    _, _, lat, lon = geometry
    grid = dict(lat_vec=lat, lon_vec=lon)
    peaks = [f.max(axis=1) for f in fields]
    kernels = [relative(np.where(valid, f, 0)) for f in footprint]
    sums = [relative(f.sum(axis=0)) for f in fields]
    selected = [(pk[1] >= 0.05) & pk[2] & ~pk[3] for pk in positions]
    shown = times[np.logical_or.reduce(selected)]
    norm_time = Normalize(
        float(shown.min()) if len(shown) > 1 else 0,
        max(1, float(shown.max()) if len(shown) else times[-1]),
    )
    for i, label in enumerate(labels):
        fig, (ax, curve) = plt.subplots(
            1, 2, figsize=(8.0, 4.4), gridspec_kw={"width_ratios": [1.05, 1]}
        )
        fig.subplots_adjust(left=0.07, right=0.97, bottom=0.31, top=0.79, wspace=0.32)
        figure_heading(fig, title + "\n" + label, fontsize=12, y=0.97)
        im = panel(ax, grid, ev, sums[i], valid, az, True)
        oval = label.startswith("Third-root BP")
        if oval:
            bp_plots.arf_oval(ax, lon, lat, kernels[i].reshape(len(lat), len(lon)))
        pk = positions[i]
        glat, glon = geometry[:2]
        mask = selected[i]
        dots = ax.scatter(
            glon[pk[0][mask]],
            glat[pk[0][mask]],
            c=times[mask],
            cmap=SOURCE_TIME,
            norm=norm_time,
            s=DOT_AREA * (10 + 22 * pk[1][mask]),
            **DOT_EDGE,
            zorder=10,
        )
        ax.set_title("Time-integrated radiation", fontsize=10)
        curve.plot(times, relative(peaks[i]), color="#262c35", lw=1.3)
        curve.scatter(
            times[mask], pk[1][mask], c=times[mask], cmap=SOURCE_TIME, norm=norm_time, s=14, zorder=3
        )
        curve.set(
            xlim=(times[0], max(1, times[-1])),
            ylim=(0, 1.05),
            xlabel="Time after origin (s)",
            ylabel=("Relative sparse-source power" if label == "Compressive sensing" else "Relative peak height" if "MUSIC" in label else "Relative peak beam power"),
        )
        curve.set_title("Peak through time", fontsize=10)
        for artist, left, text in (
            (im, 0.10, "Relative time integral"),
            (dots, 0.57, "Time after origin (s)"),
        ):
            cb = fig.colorbar(
                artist, cax=fig.add_axes([left, 0.205, 0.30, 0.022]), orientation="horizontal"
            )
            cb.ax.tick_params(labelsize=7)
            cb.set_label(text, fontsize=8)
        footer(
            fig,
            f"{title}. {band[0]:g}–{band[1]:g} Hz. Each map is scaled by its own largest time integral. Colored circles mark isolated interior maxima above 5% of the event peak. MUSIC height is measured above its noise-subspace background."
            + (" Red oval: 25% of the peak of the array response function (ARF), the BP image of a synthetic point source at the star." if oval else ""),
        )
        save(fig, out, prefix + "_" + filenames[i] + "_fig2_summary")
        if snapshots:
            idx, _ = find_peaks(peaks[i])
            rank = sorted(
                set(idx) | {int(peaks[i].argmax())}, key=lambda j: peaks[i][j], reverse=True
            )
            chosen = sorted(rank[:2])
            fig, axs = plt.subplots(
                1, 1 + len(chosen), figsize=(3.15 * (1 + len(chosen)), 4.3), squeeze=False
            )
            fig.subplots_adjust(left=0.075, right=0.975, top=0.76, bottom=0.29, wspace=0.25)
            figure_heading(fig, title + "\n" + label, fontsize=12, y=0.97)
            maps = [kernels[i], *[relative(fields[i][j]) for j in chosen]]
            titles = [
                "Array response function (ARF)",
                *[f"{times[j]:g} s  ·  {relative(peaks[i])[j]:.0%} of peak" for j in chosen],
            ]
            for k, (a, v, t) in enumerate(zip(axs.flat, maps, titles, strict=True)):
                im = panel(a, grid, ev, v, valid, az, k == len(maps) - 1)
                a.set_title(t, fontsize=9)
                if k == 0:
                    bp_plots.arf_oval(a, lon, lat, kernels[i].reshape(len(lat), len(lon)))
            cb = fig.colorbar(
                im, cax=fig.add_axes([0.30, 0.195, 0.40, 0.018]), orientation="horizontal"
            )
            cb.set_label("Fraction of each map maximum", fontsize=8)
            cb.ax.tick_params(labelsize=7)
            footer(
                fig,
                f"{title}. The first map shows the array response function (ARF): the third-root BP image of a synthetic point source, summed over time, with the same stations and weights. Its red contour is at 25% of its peak power. Observed snapshots show the strongest pulse and, when present, the next strongest local peak. Each snapshot uses its own maximum.",
            )
            save(fig, out, prefix + "_" + filenames[i] + "_fig4_resolution")
    if movie:
        for i, label in enumerate(labels):
            animate(
                out / (prefix + "_" + filenames[i] + ".mp4"),
                title,
                ev,
                grid,
                valid,
                az,
                band,
                times,
                [fields[i]],
                [positions[i]],
                [sums[i]],
                [label],
            )
        if len(labels) > 1:
            for zoom, velocity, suffix in ((False,False,""),(False,True,"_velocity"),
                                            (True,False,"_zoom"),(True,True,"_zoom_velocity")):
                animate(out/(prefix+"_"+paired_name+suffix+".mp4"),title,ev,grid,valid,az,
                        band,times,fields,positions,sums,labels,velocity=velocity,
                        zoom_padding=zoom_padding if zoom else None)


def track_bounds(ev, grid, xy, padding):
    """Include the epicenter and all drawn peaks, up to the original array grid."""
    if not np.isfinite(padding) or padding < 0:
        raise ValueError("Movie zoom padding must be finite and nonnegative")
    limits = []
    for name, center, coords in (("lon_vec", ev["lon"], xy[0]), ("lat_vec", ev["lat"], xy[1])):
        axis = np.asarray(grid[name], dtype=float)
        points = np.asarray(coords, dtype=float)
        points = points[np.isfinite(points)]
        if name == "lon_vec":
            axis = np.degrees(np.unwrap(np.radians(axis)))
            center += 360 * round((axis.mean() - center) / 360)
            points = center + ((points - center + 180) % 360 - 180)
        cell = float(np.median(np.diff(axis)))
        full = (axis[0] - cell / 2, axis[-1] + cell / 2)
        if len(points):
            radius = max(4 * cell, np.max(abs(points - center)) + cell / 2) * (1 + padding)
            limits.append((max(full[0], center - radius), min(full[1], center + radius)))
        else:
            limits.append(full)
    return limits


def calculated_magnitude(event):
    """Read the independent 45-minute, single-centroid W-phase fit for this earthquake."""
    name=event.get("id","")
    root=Path(__file__).resolve().parents[1]
    tables=[root/"guides/wphase/catalog.tsv"]
    if event.get("wphase_table"):tables.insert(0,Path(event["wphase_table"]))
    if not any(t.is_file() for t in tables):
        try:
            from importlib.resources import files
            tables.append(Path(str(files("rupture_imaging_wphase").joinpath("catalog.tsv"))))
        except ModuleNotFoundError:pass
    for table in tables:
        if not table.is_file():continue
        with table.open() as f:
            row=next((r for r in csv.DictReader(f,delimiter="\t")
                      if r["event"]==name and r["minutes"]=="45"),{})
        if row:
            return f"{float(row['Mw']):.2f} (45 min)" if row.get("status") == "fit" else "unavailable"
    return "unavailable"


def animate(path, title, ev, grid, valid, az, band, times, fields, positions, integrals, labels,
            option_caption="", *, velocity=False, zoom_padding=None):
    """Draw the observed source distribution on the same map and time axis for each method."""
    from movie_frames import BeamMovieWriter
    from rupture_velocity import distance_km, draw as velocity_panel
    n=len(labels)
    if velocity:
        fig,(axs,curves)=plt.subplots(2,n,figsize=(max(5.6,4*n),7.0),dpi=100,squeeze=False,
                                      gridspec_kw={"height_ratios":(1.5,1.)})
        fig.subplots_adjust(left=.075,right=.96,top=.765,bottom=.215,wspace=.29,hspace=.34)
    else:
        fig,axes=plt.subplots(1,n,figsize=(max(5.6,4*n),5.2),dpi=100,squeeze=False)
        axs=axes[0]
        fig.subplots_adjust(left=.075,right=.96,top=.72,bottom=.25,wspace=.25)
    first,dot,rest=title.partition("·")
    heading=first.strip()+"\n"+rest.strip() if dot else title
    heading+="  ·  Calculated W-phase Mw = "+calculated_magnitude(ev)
    bottom = figure_heading(fig, heading, fontsize=12, y=.933).y0
    clock=fig.text(.5,bottom-.015,"",ha="center",va="top",fontsize=10)
    samples=[]
    for loc,amp,isolated,edge in positions:
        keep=(times>=0)&(amp>=.05)&isolated&~edge
        iy,ix=np.unravel_index(loc[keep],(len(grid["lat_vec"]),len(grid["lon_vec"])))
        lon,lat=grid["lon_vec"][ix],grid["lat_vec"][iy]
        samples.append((times[keep],lon,lat,distance_km(ev,lat,lon)))
    xy=[np.concatenate([sample[i] for sample in samples]) for i in (1,2)]
    limits=track_bounds(ev,grid,xy,zoom_padding) if zoom_padding is not None else None
    xmax=max([10]+[float(t.max())*1.05 for t,*_ in samples if len(t)])
    ymax=max([15]+[float(d.max())*1.15 for *_,d in samples if len(d)])
    cursors=[]
    images = []
    marks, trails = [], []
    maxt = max((float(times[(pos[1] >= .05) & pos[2] & ~pos[3] & (times >= 0)].max(initial=0)) for pos in positions), default=0)
    clock_norm = Normalize(0, max(maxt, 1))
    maxima = [float(f.max()) for f in fields]
    for i, ax in enumerate(axs.flat):
        bounds=(*limits[0],*limits[1]) if limits is not None else None
        images.append(panel(ax, grid, ev, integrals[i], valid, az, i == n - 1, bounds=bounds))
        if velocity:
            t,_,_,d=samples[i]
            velocity_panel(curves[i],t,d,clock_norm,xmax,ymax,label=i==0)
            cursors.append(curves[i].axvline(0,color=".35",lw=.7,visible=False))
        ax.set_title(labels[i], fontsize=9)
        marks.append(ax.plot([], [], "o", ms=6, mec="black", zorder=10)[0])
        loc, amp, clean, edge = positions[i]
        ok = (times >= 0) & (amp >= .05) & clean & ~edge
        iy, ix = np.unravel_index(loc[ok], (len(grid["lat_vec"]), len(grid["lon_vec"])))
        trails.append(ax.scatter(grid["lon_vec"][ix], grid["lat_vec"][iy], c=times[ok],
                                 cmap=SOURCE_TIME, norm=clock_norm, s=DOT_AREA * 14, zorder=9, **DOT_EDGE))
    cb = fig.colorbar(
        images[0], cax=fig.add_axes([0.11, .125 if velocity else .183, 0.31, 0.014]), orientation="horizontal"
    )
    cb.set_label("Fraction of event maximum", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    color_time = fig.colorbar(trails[0], cax=fig.add_axes([.56,.125 if velocity else .183,.31,.014]), orientation="horizontal")
    color_time.set_label("Time after origin (s)", fontsize=8)
    color_time.ax.tick_params(labelsize=7)
    cs_note=""
    if "Compressive sensing" in labels:
        _,height,isolated,edge=positions[labels.index("Compressive sensing")]
        active=(times>=0)&(height>=.05)
        cs_note=f" CS has an isolated interior maximum in {np.count_nonzero(active & isolated & ~edge)}/{active.sum()} active slices."
    footer(
        fig,
        f"{band[0]:g}–{band[1]:g} Hz. Integrated maps show the path of isolated peaks above 5%, colored by time. Circles mark these peaks in each time slice; dots mark other maxima.{cs_note} {option_caption}", left_axis=axs.flat[0],
    )
    # The writer draws static geography separately from the moving power maps.
    placeholder = fig.text(0, 0, "")
    writer = BeamMovieWriter(
        maps=images,
        markers=[*trails, *marks, *cursors],
        time_label=clock,
        cursor=placeholder,
        legend=placeholder,
        metadata={"title": heading.replace("\n", " · ")},
        fps=4,
        codec="libx264",
        extra_args=[
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
        ],
    )
    shape = (len(grid["lat_vec"]), len(grid["lon_vec"]))
    try:
        with writer.saving(fig, str(path), 100):
            for j in [None, *range(len(times)), None]:
                clock.set_text(
                    "Time-integrated image" if j is None else f"{times[j]:g} s after origin"
                )
                for cursor in cursors:
                    cursor.set_visible(j is not None)
                    if j is not None:cursor.set_xdata([times[j],times[j]])
                for k, im in enumerate(images):
                    v = integrals[k] if j is None else fields[k][j] / max(maxima[k], 1e-30)
                    im.set_data(np.ma.array(v.reshape(shape), mask=~valid.reshape(shape)))
                    trails[k].set_visible(j is None)
                    dot = marks[k]
                    dot.set_visible(j is not None and positions[k][1][j] > 0)
                    if dot.get_visible():
                        loc, amp, clean, edge = positions[k]
                        y, x = np.unravel_index(loc[j], shape)
                        good = amp[j] >= 0.05 and clean[j] and not edge[j]
                        dot.set_data([grid["lon_vec"][x]], [grid["lat_vec"][y]])
                        dot.set_markersize(6 if good else 2.6)
                        dot.set_markerfacecolor("none" if good else "black")
                writer.grab_frame()
    finally:
        plt.close(fig)


def option_pair(
    out,
    slug,
    ev,
    array,
    method,
    geometry,
    valid,
    band,
    times,
    treatments,
    station_count,
    movie=True,
):
    """Two processing choices on exactly the same channels, source grid and clock."""
    glat, glon, lat, lon = geometry
    grid = dict(lat_vec=lat, lon_vec=lon)
    if slug.endswith("_station_weights"):
        experiment = "Effect of station weighting by N neighbors"
        explanation = "The MUSIC authors use equal weights. The BP default here weights each station by 1/(1 + number of neighbors within 250 km)."
    elif slug.endswith("_trace_policy"):
        experiment = "BP and MUSIC trace treatments"
        explanation = "BP scales traces by the early P peak and weights by neighbors. MUSIC scales by the first 30 s standard deviation and uses equal weights."
    else:
        experiment = "Effect of the slowness correction"
        explanation = "Both panels use the same traces and station weights. The right panel applies station corrections derived from nearby earthquakes."
    title = f"{str(ev['time'])[:10]}  M{ev['mag']:.1f} {ev['place']}  ·  {bp_plots.array_name(array)} (N={station_count})  ·  {LABELS[method]}\n{experiment}"
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 7.8), height_ratios=(1.25, 1))
    fig.subplots_adjust(left=0.10, right=0.96, top=0.87, bottom=0.265, hspace=0.46, wspace=0.30)
    figure_heading(fig,
        title, fontsize=12, y=0.975
    )
    labels, fields, positions, sums = [], [], [], []
    histories = []
    azimuth = np.nan
    for i, (label, field, position, lobes, azimuth) in enumerate(treatments):
        labels.append(label)
        fields.append(field)
        positions.append(position)
        sums.append(relative(field.sum(axis=0)))
        a = axes[0, i]
        im = panel(a, grid, ev, sums[i], valid, azimuth, scale=i == 1)
        a.set_title(label, fontsize=11)
        index, amplitude, isolated, boundary = position
        include = (amplitude >= 0.05) & isolated & ~boundary
        histories.append((index, include))
        t, x, y, h, ok = lobes
        color = ("#13667b", "#ae4828")[i]
        axes[1, 0].plot(
            np.where(ok, x, np.nan),
            np.where(ok, y, np.nan),
            ".-",
            lw=1.1,
            ms=4,
            color=color,
            label=label,
        )
        axes[1, 1].plot(t, h, ("-", "--")[i], lw=1.3, color=color, label=label)
    shown = times[histories[0][1] | histories[1][1]]
    clock = Normalize(
        float(shown[0]) if len(shown) > 1 else 0,
        max(1, float(shown[-1]) if len(shown) else times[-1]),
    )
    for a, (idx, ok) in zip(axes[0], histories, strict=True):
        pos = a.scatter(
            glon[idx[ok]],
            glat[idx[ok]],
            c=times[ok],
            cmap=SOURCE_TIME,
            norm=clock,
            s=DOT_AREA * 13,
            **DOT_EDGE,
            zorder=10,
        )
    axes[1, 0].plot(0, 0, "k*", ms=8)
    axes[1, 0].set(
        aspect="equal",
        xlabel="East of hypocenter (km)",
        ylabel="North of hypocenter (km)",
        title="Trajectory of the half-height lobe",
    )
    axes[1, 1].set(
        xlabel="Time after origin (s)",
        ylabel="Relative MUSIC height" if method == "MUSIC" else "Relative beam power",
        title="Peak through time",
        ylim=(0, 1.05),
    )
    axes[1, 1].legend(frameon=False, fontsize=8)
    for artist, left, label in [
        (im, 0.13, "Relative time integral"),
        (pos, 0.60, "Time after origin (s)"),
    ]:
        cb = fig.colorbar(
            artist, cax=fig.add_axes([left, 0.16, 0.27, 0.015]), orientation="horizontal"
        )
        cb.set_label(label, fontsize=8)
        cb.ax.tick_params(labelsize=7)
    footer(
        fig,
        f"Each map shows its own normalized time integral at {band[0]:g}–{band[1]:g} Hz. "
        "Dots mark isolated interior peaks above 5%. Tracks join consecutive half-height centroids when the next lobe is below 80% of the largest. "
        "Peak height is normalized separately. " + explanation,
    )
    save(fig, out, slug)
    if movie:
        animate(
            out / (slug + ".mp4"),
            title,
            ev,
            grid,
            valid,
            azimuth,
            band,
            times,
            fields,
            positions,
            sums,
            labels, option_caption=explanation,
        )


def event_station_figure(out, event, arrays):
    """Plot every accepted array on one undistorted map and wrap the legend to fit."""

    out = Path(out)
    name = bp_params.event_place(event["time"], event.get("place", event["id"]))
    fig, ax = plt.subplots(figsize=(8.4, 5.1))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.89, bottom=0.27)
    from station_maps import compact_key, event_station_map
    rosters = []
    for _, folder in arrays:
        with next(Path(folder).glob("*_stations.tsv")).open() as stream:
            rosters.append([row for row in csv.DictReader(stream, delimiter="\t") if row["trial"] == "common"])
    rejected = []
    if (out / "rejected_stations.tsv").is_file():
        with (out / "rejected_stations.tsv").open() as stream:
            rejected = list(csv.DictReader(stream, delimiter="\t"))
    handles = event_station_map(fig, ax, event, arrays, rosters, rejected)
    ratio=np.ptp(ax.get_xlim())/np.ptp(ax.get_ylim())
    fig.set_size_inches(np.clip(1.2+3.75*ratio,5.85,8.8),5.05)
    fig.subplots_adjust(left=.045,right=.955,top=.895,bottom=.258)
    map_title = "Station arrays" if len(rosters)>1 else f"{bp_plots.array_name(arrays[0][0])} (N={len(rosters[0])})"
    heading = fig.suptitle(f"{str(event['time'])[:10]}  M{event['mag']:.1f} {name}  ·  {map_title}", y=.95, fontsize=13)
    rendered_width = heading.get_window_extent(fig.canvas.get_renderer()).width
    if rendered_width > 0.94 * fig.bbox.width:
        heading.set_fontsize(max(10, 13 * 0.94 * fig.bbox.width / rendered_width))
        if heading.get_window_extent(fig.canvas.get_renderer()).width > 0.94 * fig.bbox.width:
            heading.set_text(f"{str(event['time'])[:10]}  M{event['mag']:.1f} {name}\n{map_title}")
            fig.subplots_adjust(top=.84)
    compact_key(fig, handles, y=.245)
    save(fig, out, event["id"] + "_station_arrays")
    return rosters


def by_station_count(arrays):
    """Use the largest accepted array first in both event-wide figures."""
    def key(item):
        name, folder = item
        with next(Path(folder).glob("*_settings.tsv")).open() as stream:
            info = {r["quantity"]:r["value"] for r in csv.DictReader(stream, delimiter="\t")}
        return -int(info["accepted_stations"]), name
    return sorted(arrays, key=key)


def write_rejected(out, arrays, kept, rejected):
    """List the stations with records that no published array uses.

    rejected: rows of array, station, latitude, longitude, reason from the station selection.
    """
    from station_maps import LEFT_OUT

    rows, used = {}, set()
    for name, folder in arrays:
        with next(Path(folder).glob("*_stations.tsv")).open() as stream:
            for r in csv.DictReader(stream, delimiter="\t"):
                if r["trial"] != "common":
                    continue
                if name in kept:
                    used.add(r["station"])
                elif name != "GLOBAL_LF":
                    rows[r["station"]] = dict(array=name, station=r["station"], latitude=r["latitude"],
                                              longitude=r["longitude"], reason=LEFT_OUT)
    for r in rejected:
        if r["array"] in kept and r["array"] != "GLOBAL_LF":
            rows.setdefault(r["station"], r)
    with (out / "rejected_stations.tsv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=("array", "station", "latitude", "longitude", "reason"),
                                delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(r for k, r in sorted(rows.items()) if k not in used)


def event_figures(out, event, arrays, methods, records=None, rejected=()):
    """Summarize the station aperture and rupture migration using the published tracks."""
    from matplotlib.lines import Line2D
    from review_array_tracks import event_velocity
    from station_maps import ARRAY_COLORS
    from plot_integrated_comparison import event_integrals
    out=Path(out)
    arrays=by_station_count(arrays)
    name=bp_params.event_place(event["time"],event.get("place",event["id"]))
    from assess_array_quality import combination
    grades, letter = None, {}
    if len(methods) == 3:
        from grades import grade_folder, keep_arrays
        grades = [grade_folder(folder, event, (records or {}).get(array)) for array, folder in arrays]
        kept = keep_arrays(grades)
        # The table also lists the arrays that are left out, and why.
        with (out / "array_grades.tsv").open("w") as stream:
            writer = csv.DictWriter(stream, fieldnames=["published", *grades[0]], delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows({"published": "yes" if r["array"] in kept else "no", **r} for r in grades)
        write_rejected(out, arrays, kept, rejected)
        arrays = [a for a in arrays if a[0] in kept]
        grades = [r for r in grades if r["array"] in kept]
        letter = {(r["array"], m): r[SHORT[m]] for r in grades for m in methods}
    event_integrals(out, dict(event, place=name), arrays, methods, letter)
    from plot_deconvolution import event_deconvolution
    event_deconvolution(out, dict(event, place=name), arrays, letter)
    rosters=event_station_figure(out,event,arrays)
    event_velocity(out,event,arrays)
    combination(out, event, arrays, grades=grades)
    for method in methods:
        fig, (ax, bx) = plt.subplots(
            1, 2, figsize=(8.8, 5.2), gridspec_kw={"width_ratios": (1, 1.12)}
        )
        fig.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.32, wspace=0.31)
        recorded = []
        for i, (array, folder) in enumerate(arrays):
            if letter.get((array, method)) == "D" and len(arrays) > 1:
                continue
            file = next(Path(folder).glob("*_lobes.tsv"))
            with file.open() as f:
                rows = [
                    r
                    for r in csv.DictReader(f, delimiter="\t")
                    if r["method"] == method
                    and r["trial"] == "common"
                    and float(r["contour_fraction"]) == 0.50
                ]
            t, x, y, h = np.array(
                [
                    [float(r[c]) for r in rows]
                    for c in ("source_time_s", "east_km", "north_km", "relative_height")
                ]
            )
            ok = np.array(
                [r["touches_boundary"] == "0" and float(r["rival_fraction"]) < 0.8 for r in rows]
            ) & (h >= 0.05)
            color = ARRAY_COLORS[i % len(ARRAY_COLORS)]
            ax.plot(np.where(ok, x, np.nan), np.where(ok, y, np.nan), ".-", ms=4, lw=1, color=color)
            bx.plot(t, h, color=color, lw=1.1)
            recorded.append(Line2D([], [], color=color, label=f"{bp_plots.array_name(array)} (N={len(rosters[i])})", lw=1.6))
        ax.plot(0, 0, "*", color="#24282c", ms=10)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set(
            xlabel="East of hypocenter (km)",
            ylabel="North of hypocenter (km)",
            title="Migration of coherent radiation",
        )
        bx.set(
            xlabel="Time after origin (s)",
            ylabel="Relative peak height",
            title="Peak through time",
            ylim=(0, 1.06),
        )
        figure_heading(fig, f"{str(event['time'])[:10]}  M{event['mag']:.1f} {name}   ·   {LABELS[method]}", fontsize=13)
        fig.legend(
            handles=recorded,
            loc="lower center",
            bbox_to_anchor=(0.5, 0.135),
            ncol=max(1, min(5, len(recorded))),
            fontsize=8,
        )
        footer(
            fig,
            "Figure 5. Each color identifies one array. Positions are the centroids of connected half-height lobes. A track breaks at map edges, below 5% height or when another lobe reaches 80% of the largest. Curves use each array’s own event maximum.",
        )
        save(fig, out, event["id"] + "_" + SHORT[method] + "_fig5_arrays")
