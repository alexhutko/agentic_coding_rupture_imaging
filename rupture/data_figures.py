"""Plot the receivers and observations that contribute to one method result."""
import csv
from functools import lru_cache
import json
from pathlib import Path

from matplotlib.lines import Line2D
from matplotlib.collections import LineCollection
from matplotlib.ticker import FuncFormatter
import numpy as np

from .catalog import event_name
from .figures import LABELS, plt, write
from .geometry import dimensions, distance_deg


STYLES = {
    "Imaged": ("#006a75", "o"),
    "Also withheld for prediction check": ("#bd531b", "^"),
    "Tensor fit": ("#006a75", "o"),
    "Model selection": ("#906e05", "s"),
    "Held out": ("#b34530", "^"),
}


@lru_cache(maxsize=1)
def coastlines():
    path = Path(__file__).with_name("coastline-110m.json")
    return [np.asarray(line) for line in json.loads(path.read_text())]


def wrap(lon, center):
    return center + (np.asarray(lon) - center + 180) % 360 - 180


def receiver_center(lons):
    ordered = np.sort(np.asarray(lons) % 360)
    gaps = np.diff(np.r_[ordered, ordered[0] + 360])
    cut = np.argmax(gaps)
    return float((ordered[(cut + 1) % len(ordered)] + (360 - gaps[cut]) / 2 + 180) % 360 - 180)


def title(event, method):
    name = event_name(event)
    prefix = name.split("_", 4)[-1].removesuffix("_" + event["id"]).replace("_", " ")
    if event.get("reference") == "tohoku":
        prefix = "Tohoku, Japan"
    return f"{prefix}  ·  {event['utc'][:10]} UTC  ·  M{float(event['mag']):.1f}  ·  {LABELS[method]}"


def station_map(event, method, ids, lats, lons, roles, dest, *, frame=None, omitted=None):
    dist = distance_deg(event["lat"], event["lon"], lats, lons)
    with (dest / "stations.csv").open("w", newline="") as output:
        table = csv.writer(output, lineterminator="\n")
        table.writerow(("station", "latitude", "longitude", "epicentral_distance_deg", "role"))
        for i in np.argsort(dist):
            table.writerow((ids[i], f"{lats[i]:.5f}", f"{lons[i]:.5f}", f"{dist[i]:.2f}", roles[i]))

    regional = method != "cmt"
    fig, axes = plt.subplots(1, 2 if regional else 1, figsize=(11.5 if regional else 9, 5.1),
                             squeeze=False, layout="constrained")
    fig.suptitle(f"{title(event, method)}\nN stations = {len(ids)}", fontsize=13)
    for i, ax in enumerate(axes[0]):
        center = receiver_center(frame[1]) if i else event["lon"]
        x = wrap(lons, center)
        segments = []
        for line in coastlines():
            xy = np.column_stack((wrap(line[:, 0], center), line[:, 1]))
            cuts = np.flatnonzero(abs(np.diff(xy[:, 0])) > 180) + 1
            segments.extend(part for part in np.split(xy, cuts) if len(part) > 1)
        ax.set_facecolor("white")
        ax.add_collection(LineCollection(segments, colors="#87969a", linewidths=.65, zorder=1))
        if omitted is not None and len(omitted[0]):
            ax.scatter(wrap(omitted[1], center), omitted[0], marker="x", color=".47", s=22,
                       linewidths=.8, zorder=4, label=f"Omitted in dense patches ({len(omitted[0])})")
        for role, (color, marker) in STYLES.items():
            pick = roles == role
            if np.any(pick):
                ax.scatter(x[pick], lats[pick], c=color, marker=marker, s=24 if len(ids) <= 40 else 10,
                           label=f"{role} ({pick.sum()})", alpha=.85, zorder=3)
        ax.scatter(wrap(event["lon"], center), event["lat"], color="#171c21", edgecolor="white",
                   marker="*", s=150, linewidth=.55, label="Epicenter", zorder=5)
        if i:
            frame_lat, frame_lon = frame[0], wrap(frame[1], center)
            pad_x = max(1., np.ptp(frame_lon) * .10)
            pad_y = max(1., np.ptp(frame_lat) * .12)
            ax.set(xlim=(frame_lon.min()-pad_x, frame_lon.max()+pad_x), ylim=(max(-90,frame_lat.min()-pad_y), min(90,frame_lat.max()+pad_y)),
                   title="Receiver array")
            ax.set_aspect(1 / max(.2, np.cos(np.radians(np.mean(frame_lat)))))
        else:
            ax.set(xlim=(center-180, center+180), ylim=(-90, 90), title="Epicenter and receivers", aspect="equal")
            grid_lon, grid_lat = np.meshgrid(np.linspace(center-180,center+180,181),np.linspace(-90,90,91))
            degrees = distance_deg(event["lat"],event["lon"],grid_lat,grid_lon)
            rings = ax.contour(grid_lon,grid_lat,degrees,levels=[30,60,90,120,150],colors="#85969c",
                               linewidths=.5,linestyles="dashed",zorder=2)
            ax.clabel(rings,fmt=lambda value:f"{value:.0f}°",fontsize=6,colors="#536369")
        if (i or not regional) and len(ids) <= 24:
            for sx, sy, code in zip(x, lats, ids):
                ax.annotate(".".join(str(code).split(".")[:2]), (sx, sy), xytext=(3, 3),
                            textcoords="offset points", fontsize=6, clip_on=True, zorder=4)
        ax.set(xlabel="Longitude (°)", ylabel="Latitude (°)")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{(value+180)%360-180:.0f}"))
        ax.grid(alpha=.22, lw=.55)
    axes[0, 0].legend(loc="lower center", bbox_to_anchor=(.5,-.38), ncol=2, frameon=False, fontsize=8)
    write(fig, dest / "stations.png")


def short_period(event, method, data, image, dest):
    """Two full record sections with identical amplitude scales and representative trace pairs."""
    dest.mkdir(exist_ok=True, parents=True)
    ix = np.asarray(image["stations"], dtype=int)
    ids = data["ids"][ix]
    roles = np.full(len(ix), "Imaged", dtype="U40")
    roles[np.isin(ix, image.get("heldout_station_indices", []))] = "Also withheld for prediction check"
    omitted = None
    if method == "bp" and "cluster_owner" in image:
        owners = image["cluster_owner"]
        dropped = (owners >= 0) & (owners != np.arange(len(owners)))
        omitted = data["lat"][dropped], data["lon"][dropped]
        imaged = set(ix.tolist())
        with (dest / "station_selection.csv").open("w", newline="") as handle:
            table = csv.writer(handle, lineterminator="\n")
            table.writerow(("station", "latitude", "longitude", "epicentral_distance_deg", "selection",
                            "cluster_representative", "representative_separation_km", "mccc", "snr"))
            degrees = distance_deg(event["lat"], event["lon"], data["lat"], data["lon"])
            for j, rep in enumerate(owners):
                if rep < 0:
                    reason = "outside 30-90 degrees"
                elif rep != j:
                    reason = "omitted in dense patch"
                else:
                    reason = "imaged" if j in imaged else "outside requested station subset"
                km = (np.deg2rad(distance_deg(data["lat"][j], data["lon"][j],
                                              data["lat"][rep], data["lon"][rep])) * 6371 if rep >= 0 else None)
                table.writerow((data["ids"][j], data["lat"][j], data["lon"][j], round(degrees[j], 5), reason,
                                data["ids"][rep] if rep >= 0 else "", round(km, 2) if km is not None else "",
                                round(float(data["cc"][j]), 3), round(float(data["snr"][j]), 2) if "snr" in data else ""))
    station_map(event, method, ids, data["lat"][ix], data["lon"][ix], roles, dest,
                frame=(data["lat"], data["lon"]), omitted=omitted)
    dist = distance_deg(event["lat"], event["lon"], data["lat"][ix], data["lon"][ix])
    order = np.argsort(dist)
    t = data["time"]
    coverage = np.isfinite(data["raw"][ix]).any(axis=0) | np.isfinite(data["aligned"][ix]).any(axis=0)
    last_record = t[np.flatnonzero(coverage)[-1]]
    keep = (t >= -20) & (t <= min(dimensions(event["mag"])[1], last_record))
    t = t[keep]
    raw, aligned = (data[key][ix[order]][:,keep] for key in ("raw", "aligned"))
    # Keep a separately rendered raster row for every receiver, including dense arrays.
    section_height = max(3.2, len(ix) / 100)
    fig = plt.figure(figsize=(11, section_height + 4.2), layout="constrained")
    grid = fig.add_gridspec(2, 3, width_ratios=(1, 1, .035),
                            height_ratios=(section_height, 3.2 / 1.2))
    ticks = np.unique(np.linspace(0, len(ix)-1, min(7,len(ix))).round().astype(int))
    tick_labels = [f"{ids[order[k]]}  {dist[order[k]]:.1f}°" for k in ticks]
    top = [fig.add_subplot(grid[0, k]) for k in (0, 1)]
    for ax, traces, heading in zip(top, (raw, aligned), ("Before MCCC alignment", "After MCCC alignment")):
        img = ax.imshow(traces, cmap=plt.get_cmap("RdBu_r").with_extremes(bad="#bdc2c5"), vmin=-2, vmax=2, interpolation="nearest", aspect="auto",
                        extent=(t[0],t[-1],len(ix)-.5,-.5))
        ax.axvline(0, color="0.25", lw=.65)
        ax.set(title=heading, xlabel="Time relative to predicted P (s)")
        ax.set_yticks(ticks, tick_labels if ax is top[0] else [], fontsize=7)
    fig.colorbar(img, cax=fig.add_subplot(grid[0, 2]), label="Trace amplitude / P-window RMS")

    onset_limits = (-5., 60. if event.get("reference") == "tohoku" else 30.)
    first, last = (np.argmin(np.abs(t - bound)) for bound in onset_limits)
    onset = slice(first, last + 1)
    pairs = np.stack((raw[ticks, onset], aligned[ticks, onset]))
    # One gain per station across both panels. Preserve gaps in the plotted samples.
    peaks = np.max(np.abs(pairs), axis=(0, 2), where=np.isfinite(pairs), initial=0.)
    gains = .43 / np.maximum(peaks, 1.e-12)
    before = fig.add_subplot(grid[1, 0])
    after = fig.add_subplot(grid[1, 1], sharex=before, sharey=before)
    for ax, traces, heading in zip((before, after), pairs, ("P onset before alignment", "P onset after alignment")):
        ax.axvline(0, color=".5", ls="--", lw=.7, zorder=0)
        for row, trace in enumerate(traces):
            ax.plot(t[onset], row - gains[row] * trace, color="#25313a", lw=.7)
        ax.set(title=heading, xlabel="Time relative to predicted P (s)")
    before.set(xlim=onset_limits, ylim=(len(ticks)-.5, -.5), xticks=np.unique(np.r_[-5, np.arange(0, onset_limits[1]+1, 10)]))
    before.set_yticks(np.arange(len(ticks)), tick_labels, fontsize=8)
    after.tick_params(axis="y", left=False, labelleft=False)
    low, high = data.get("imaging_band", (.5, 1.5))
    subtitle = f"{low:g}–{high:g} Hz observed P waveforms · N stations = {len(ix)}"
    if np.isnan(raw).any() or np.isnan(aligned).any():
        subtitle += " · Gray cells mark gaps"
    fig.suptitle(f"{title(event,method)}\n{subtitle}", fontsize=13)
    write(fig, dest / "waveforms.png")


def long_period(event, fit, dest):
    dest.mkdir(exist_ok=True, parents=True)
    ids = fit["ids"]
    roles = np.full(len(ids), "Tensor fit", dtype="U24")
    roles[fit["selection"]] = "Model selection"
    roles[fit["holdout"]] = "Held out"
    station_map(event, "cmt", ids, fit["lat"], fit["lon"], roles, dest)
    dist = distance_deg(event["lat"], event["lon"], fit["lat"], fit["lon"])
    order = np.argsort(dist)
    fig, axes = plt.subplots(1,3,figsize=(12, max(5.6, .22*len(ids)+2.1)),sharex=True,sharey=True,layout="constrained")
    for comp, ax in enumerate(axes):
        for j, i in enumerate(order):
            k = fit["windows"][i].astype(bool)
            x = fit["time"][k] - dist[i]*111.195/4.
            obs, pred = (fit[field][i,comp,k] for field in ("observed","predicted"))
            peak = max(np.max(abs(obs)), np.max(abs(pred)), 1.e-30)
            ax.plot(x,j+.42*obs/peak,color=".23",lw=.9)
            ax.plot(x,j+.42*pred/peak,color=STYLES[roles[i]][0],lw=.9,ls="--")
        ax.set(title=("Vertical","Radial","Transverse")[comp], xlabel="Seconds relative to 4 km/s")
        ax.axvline(0,color=".65",lw=.5,zorder=0)
    axes[0].set_yticks(np.arange(len(ids)),[f"{ids[i]}  {dist[i]:.1f}°" for i in order],fontsize=7)
    axes[0].set_ylim(len(ids)-.45,-.55)
    handles = [Line2D([],[],color=".23",label="Observed displacement")]
    for role in ("Tensor fit","Model selection","Held out"):
        if np.any(roles==role):
            handles.append(Line2D([],[],color=STYLES[role][0],ls="--",label=f"Predicted · {role.lower()}"))
    fig.legend(handles=handles,loc="outside lower center",ncol=2,frameon=False,fontsize=8)
    fig.suptitle(f"{title(event,'cmt')}\n80–250 s waveforms in the analysis windows. Each trace pair shares a scale.",fontsize=13)
    write(fig, dest / "waveforms.png")
