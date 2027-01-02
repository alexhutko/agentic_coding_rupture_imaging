"""Maps, P seismograms and source-time movie for a common-station comparison."""

from figure_titles import heading as figure_heading

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
from station_colors import STATION_CMAP
import numpy as np
from scipy.stats import rankdata

import bp_plots
import bp_stack
from p_wave_sections import correlation_comb


def footer(fig, caption, left_axis=None):
    """Reserve space below axes, tick labels and color bars at their printed sizes."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    left = left_axis.get_position().x0 if left_axis is not None else .045
    right = .97 if left_axis is not None else .955
    # Wrap using the actual font width. This also leaves the caption readable on narrow panels.
    text = fig.text(left if left_axis is not None else .5, .105/fig.get_figheight(), "",
                    fontsize=7.6, va="bottom", ha="left" if left_axis is not None else "center")
    lines, line = [], ""
    for word in caption.split():
        trial = (line+" "+word).strip()
        text.set_text(trial)
        if line and text.get_window_extent(renderer).width > (right-left)*fig.bbox.width:
            lines.append(line)
            line = word
        else:
            line = trial
    text.set_text("\n".join([*lines, line]))
    floor = text.get_window_extent(renderer).transformed(inv).y1 + .085/fig.get_figheight()
    for _ in range(3):
        boxes = [ax.get_tightbbox(renderer) for ax in fig.axes if ax.get_visible()]
        bottom = min((box.transformed(inv).y0 for box in boxes if box is not None), default=1.)
        if bottom >= floor: break
        lift = floor-bottom+.01/fig.get_figheight()
        top = max(ax.get_position(original=True).y1 for ax in fig.axes)
        for ax in fig.axes:
            rect = ax.get_position(original=True)
            scale = max(.4, 1-lift/max(top-bottom, .1))
            ax.set_position([rect.x0, top-(top-rect.y0)*scale, rect.width, rect.height*scale])
        fig.canvas.draw()
    if left_axis is not None:
        text.set_x(left_axis.get_position().x0)
    return text


def save(fig, out, name):
    heading = fig._suptitle
    if heading is not None:
        width = heading.get_window_extent(fig.canvas.get_renderer()).width
        if width > .95 * fig.bbox.width:
            heading.set_fontsize(heading.get_fontsize() * .95 * fig.bbox.width / width)
    fig.savefig(out / (name + ".png"), dpi=185)
    fig.savefig(out / (name + ".pdf"))
    plt.close(fig)


def products(
    out,
    prefix,
    ev,
    array,
    geometry,
    times,
    fields,
    peaks,
    valid,
    nfreq,
    ids,
    slat,
    slon,
    tr,
    t0,
    dt,
    sh,
    cc,
    band,
    correction,
    names=None, make_movie=True, footprint=None, region=None, cc_window=None, zoom_padding=.5,
):
    from compare_imaging import LABELS, METHODS

    names = names or METHODS
    labels = {**dict(zip(METHODS, LABELS)), "CS": "Compressive sensing"}
    n = len(names)
    _, _, lat, lon = geometry
    shape = (len(lat), len(lon))
    grid = dict(lat_vec=lat, lon_vec=lon)
    dist, bearings = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)
    az = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(bearings))))) % 360
    event = ev.get("place", prefix.rsplit("_" + array, 1)[0]).split(",")[0]
    if prefix.startswith(("Gorkha_", "Tohoku_", "Wharton_", "Wenchuan_")):
        event = prefix.split("_")[0]
    event = "Wharton Basin" if event == "Wharton" else event
    region = region or bp_plots.array_name(array)
    title = f"{str(ev['time'])[:10]}  M{ev['mag']:.1f} {event}   ·   {region} (N={len(ids)})"
    height = [np.where(valid, np.maximum(v - floor, 0), 0) for v, floor in zip(fields, [nfreq if name == "MUSIC" else 0 for name in names], strict=True)]
    if correction:
        title += "  ·  aftershock calibration"
    preferred = names.index("third_root_BP") if "third_root_BP" in names else names.index("MUSIC")
    j = int(np.argmax(height[preferred][:, valid].max(axis=1)))
    caption = (
        f"{event}, {times[j]:g} s after origin. The upper row scales each map from zero to its own peak. "
        "The lower row shows the percentile of each grid point in the same map. Circles mark the same maxima in both rows. "
        "Arrows point toward the array. MUSIC is plotted above its theoretical background."
    )

    def draw(ax, values, col, scale):
        im = bp_plots.draw_image(
            ax, np.ma.array(values.reshape(shape), mask=~valid.reshape(shape)), grid
        )
        bp_plots.draw_base(ax, grid, ev, ticks=True, scale=scale)
        if array != "GLOBAL_LF":
            bp_plots.array_arrow(ax, az, label="")
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(3))
        ax.tick_params(labelsize=7, pad=2)
        ax.set_xlabel("")
        ax.set_ylabel("")
        if col:
            ax.tick_params(labelleft=False)
        return im

    fig, axes = plt.subplots(2, n, figsize=(max(6.1, 3.4*n), 6.7), squeeze=False)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.83, bottom=0.23, hspace=0.17, wspace=0.14)
    figure_heading(fig,
        title + f"\nSource time {times[j]:g} s   ·   {band[0]:g}–{band[1]:g} Hz",
        y=0.966,
        fontsize=13,
    )
    for i, (v, name) in enumerate(zip(height, names, strict=True)):
        row = v[j]
        ranks = np.zeros(len(row))
        ranks[valid] = rankdata(row[valid]) / valid.sum()
        y, x = np.unravel_index(peaks[name][0][j], shape)
        for k, vals in enumerate((row / max(row.max(), 1e-30), ranks)):
            ax = axes[k, i]
            im = draw(ax, vals, i, i == n - 1 and k == 1)
            if row.max() > 0:
                ax.plot(lon[x], lat[y], "o", ms=6, mec="black", mfc="none", zorder=9)
            if not k:
                ax.set_title(labels[name], fontsize=9)
                ax.tick_params(labelbottom=False)
        if i == 0:
            axes[0, i].set_ylabel("Relative height", fontsize=8)
            axes[1, i].set_ylabel("Spatial percentile", fontsize=8)
    c = fig.colorbar(im, cax=fig.add_axes([0.33, 0.155, 0.34, 0.018]), orientation="horizontal")
    c.set_label("Relative height or percentile / 100", fontsize=8)
    c.ax.tick_params(labelsize=7)
    footer(fig, caption)
    save(fig, out, prefix + "_source_maps")
    station_section(out, prefix, title, ev, band, ids, slat, slon, tr, t0, dt, sh, cc, cc_window)
    from comparison_figures import report, SHORT

    report(out, prefix, title, ev, geometry, valid, az if array != "GLOBAL_LF" else np.nan,
           band, times, height, [peaks[name] for name in names], [footprint] * n,
           [labels[name] for name in names], [SHORT[name] for name in names],
           make_movie, "comparison", zoom_padding=zoom_padding)


def station_section(out, prefix, title, ev, band, ids, slat, slon, tr, t0, dt, sh, cc, cc_window):
    """Show station geometry and the observed, shifted first P.

    Each trace is scaled by its peak in this display. The black stack is the
    arithmetic mean of all these unit traces on the aligned time axis. The ten
    printed station records sample the range of accepted correlations.
    """
    from station_maps import StationMap
    fig,(ax,bx)=plt.subplots(1,2,figsize=(8.4,4.85),gridspec_kw={"width_ratios":(1.15,.92)})
    fig.subplots_adjust(left=.04,right=.862,top=.80,bottom=.245,wspace=.33)
    figure_heading(fig, title,y=.947,fontsize=12)
    ax.set_title("Accepted stations",fontsize=10)
    bx.set_title("MCCC-shifted P seismograms",fontsize=10)
    geo=StationMap(ax,slon,slat)
    geo.rings(ev)
    points=geo.stations(slon,slat,s=17,marker="^",c=cc,cmap=STATION_CMAP,
                        vmin=min(float(np.min(cc)),.9999),vmax=1,edgecolor="white",linewidth=.24,zorder=3)
    bar=fig.colorbar(points,ax=ax,orientation="horizontal",fraction=.045,pad=.07,aspect=28)
    bar.set_label("First-P correlation (CCC)",fontsize=8)
    bar.ax.tick_params(labelsize=7)
    start=min(-5,cc_window[0]) if cc_window is not None else -5
    end=max(30,cc_window[1]+5) if cc_window is not None else 30
    sec=np.arange(start,end+dt/2,dt)
    native=t0+np.arange(tr.shape[1])*dt
    shown=correlation_comb(cc,10)
    distance=bp_stack.dist_az(ev["lat"],ev["lon"],slat,slon)[0]
    stack=np.zeros_like(sec)
    # Sum every accepted trace. Draw the station comb on identical amplitude scales.
    rows={idx:len(shown)-j for j,idx in enumerate(shown)}
    for idx,shift in enumerate(sh):
        aligned=np.interp(sec+shift,native,tr[idx])
        aligned/=max(np.max(np.abs(aligned)),1e-30)
        stack+=aligned
        if idx in rows:
            y=rows[idx]
            bx.plot(sec,y+.65*aligned,color="#262627",lw=.50)
            for col,val in ((1.02,f"{cc[idx]:.2f}"),(1.18,f"{distance[idx]:.1f}")):
                bx.text(col,y,val,transform=bx.get_yaxis_transform(),va="center",size=7)
    bx.plot(sec,.68*stack/len(tr),color="#141719",lw=1.30)
    if cc_window is not None:
        bx.axvspan(*cc_window,color="#e9e8e3",alpha=.8,zorder=0)
    bx.set(xlim=(start,end),ylim=(-.85,len(shown)+.85),xlabel="Time from aligned P (s)",
           yticks=[0,*[rows[i] for i in shown]])
    bx.set_yticklabels(["Stack",*[str(ids[i]).split(".")[1] for i in shown]],size=7)
    bx.get_yticklabels()[0].set_fontweight("bold")
    bx.tick_params(axis="x",labelsize=8)
    for col,label in ((1.02,"CCC"),(1.18,"Dist (°)")):
        bx.text(col,1.015,label,transform=bx.transAxes,size=7)
    footer(fig,f"{band[0]:g}–{band[1]:g} Hz. Shading marks the first-P correlation window. Each trace is normalized by peak amplitude. Stack is the mean of all {len(tr)} accepted, normalized traces.")
    save(fig,out,prefix+"_stations_and_P")
