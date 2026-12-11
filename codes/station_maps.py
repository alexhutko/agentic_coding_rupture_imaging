"""Geographic projections and legends for teleseismic station maps.

Use an azimuthal equidistant projection for a single regional footprint. Use
a pole-centered view when high-latitude stations surround a pole, and Equal Earth
for arrays spread across continents. Both axes have the same scale
in projected kilometres, independent of the space left by the page layout.
"""

from station_colors import STATION_CMAP
import numpy as np
from matplotlib.lines import Line2D
from pyproj import Geod, Transformer
from bp_plots import read_lines

GEOD = Geod(ellps="WGS84")
# These colors and centers identify regions on the availability map. The event
# station list is determined separately from distance, azimuth and first-P QC.
REGIONS = {
    "Alaska": ((63.0, -150.0), "#923b83", (50, 73, -175, -128)),
    "North America": ((38.9, -98.4), "#29629d", (15, 83, -169, -49)),
    "Europe": ((51.6, 20.6), "#ce572f", (34, 74, -26, 50)),
    "East Asia": ((36.0, 126.0), "#29806b", (18, 63, 95, 157)),
    "Australia": ((-24.3, 134.4), "#b87912", (-48, -9, 111, 158)),
    "South America": ((-17.0, -60.0), "#704a9c", (-58, 14, -83, -32)),
}
OTHER = "#7b8084"
# One color for each array, in order of size. Gray is kept for rejected stations.
ARRAY_COLORS = ("#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#bcbd22", "#17becf",
                "#0b3c5d", "#f4c20d", "#7a0177")
LEFT_OUT = "array left out, grade D"  # reason in rejected_stations.tsv


def region_for(lat, lon):
    lon = (lon + 180) % 360 - 180
    for name, (_, _, bounds) in REGIONS.items():
        south, north, west, east = bounds
        if south <= lat <= north and west <= lon <= east:
            return name
    return None


def longitude_coverage(lon):
    """Width and midpoint of the shortest longitude interval containing the stations."""
    lon360 = np.sort(np.unique(np.asarray(lon, dtype=float) % 360))
    if not len(lon360):
        return 360.0, 0.0
    gaps = np.diff(np.r_[lon360, lon360[0] + 360])
    i = np.argmax(gaps)
    width = 360 - gaps[i]
    middle = (lon360[(i + 1) % len(lon360)] + width / 2 + 180) % 360 - 180
    return width, middle


def polar_center(width, lat):
    """Identify stations that span many meridians within one polar region."""
    if width > 112 and len(lat):
        if np.max(lat) <= -45:
            return -90
        if np.min(lat) >= 45:
            return 90
    return None


class StationMap:
    """Place meridians, coastlines, stations and distance rings on one projection."""

    def __init__(self, ax, lon, lat, *, world=False, center=None):
        self.ax = ax
        lon = np.asarray(lon, dtype=float)
        lat = np.asarray(lat, dtype=float)
        spread, mid = longitude_coverage(lon)
        lat0 = float((min(lat) + max(lat)) / 2) if len(lat) else 0.0
        if center is not None:
            mid, lat0 = center
        wide = world or spread > 112 or (len(lat) and np.ptp(lat) > 78)
        if world:
            mid = 0.0
        pole = None if world else polar_center(spread, lat)
        if pole is not None:
            wide, lat0 = False, pole
        self.mid = mid
        crs = (
            f"+proj=eqearth +lon_0={mid} +datum=WGS84"
            if wide
            else f"+proj=aeqd +lat_0={lat0} +lon_0={mid} +datum=WGS84"
        )
        self.project = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
        self.world = world
        if world:
            x, _ = self.xy([mid - 179.999, mid + 179.999], [0.0, 0.0])
            _, y = self.xy([mid, mid], [-89.99, 89.99])
        else:
            x, y = self.xy(lon, lat)
        dx = max(float(np.ptp(x)) * 0.055, 160)
        dy = max(float(np.ptp(y)) * 0.065, 160)
        ax.set(
            xlim=(min(x) - dx, max(x) + dx),
            ylim=(min(y) - dy, max(y) + dy),
            aspect="equal",
            xticks=[],
            yticks=[],
        )
        ax.set_aspect("equal", adjustable="box")
        for spine in ax.spines.values():
            spine.set_visible(False)
        for meridian in np.arange(-180, 180, 30):
            self.line(
                np.full(151, meridian),
                np.linspace(-89.9, 89.9, 151) if pole is not None else np.linspace(-75, 75, 151),
                color=".90",
                lw=0.38,
                zorder=0.1,
            )
        for parallel in (range(-75, 76, 15) if pole is not None else range(-60, 61, 30)):
            self.line(
                mid + np.linspace(-179.95, 179.95, 361),
                np.full(361, parallel),
                color=".90",
                lw=0.38,
                zorder=0.1,
            )
        coastline, y = read_lines("coast_110m.txt" if wide else "coast_10m.txt")
        self.line(coastline, y, color=".44", lw=0.52, zorder=1)

    def xy(self, lon, lat):
        x, y = self.project(lon, lat)
        return np.asarray(x) / 1000.0, np.asarray(y) / 1000.0

    def line(self, lon, lat, **kw):
        lon, lat = np.asarray(lon), np.asarray(lat)
        x, y = self.xy(lon, lat)
        # Break segments at the central meridian's antipode and at a projection singularity.
        wrap = (lon - self.mid + 180) % 360 - 180
        jump = np.r_[
            False,
            (np.abs(np.diff(wrap)) > 180) | (np.hypot(np.diff(x), np.diff(y)) > 3500),
        ]
        valid = np.isfinite(x) & np.isfinite(y) & ~jump
        self.ax.plot(np.where(valid, x, np.nan), np.where(valid, y, np.nan), **kw)

    def rings(self, event):
        az = np.linspace(0.0, 360.0, 481)
        for delta in (30, 60, 90):
            lon, lat, _ = GEOD.fwd(
                np.full(len(az), event["lon"]),
                np.full(len(az), event["lat"]),
                az,
                np.full(len(az), delta * 111195.0),
            )
            self.line(lon, lat, color=".54", lw=0.64, ls=(0, (3, 3)), zorder=0.6)
            x, y = self.xy(lon, lat)
            xl = self.ax.get_xlim()
            yl = self.ax.get_ylim()
            u = (x - xl[0]) / (xl[1] - xl[0])
            v = (y - yl[0]) / (yl[1] - yl[0])
            use = np.flatnonzero((u > 0.04) & (u < 0.96) & (v > 0.06) & (v < 0.92))
            if len(use):
                i = use[np.argmin((u[use] - 0.14) ** 2 + (v[use] - 0.83) ** 2)]
                self.ax.text(
                    x[i],
                    y[i],
                    f"{delta}°",
                    color=".33",
                    size=7,
                    ha="center",
                    va="center",
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.8),
                    zorder=2,
                )

    def stations(self, lon, lat, **kwargs):
        return self.ax.scatter(*self.xy(lon, lat), **kwargs)


def rejected_handles(geo, rejected):
    """Draw stations that were downloaded and processed but not used, under all others and half transparent."""
    handles = []
    for left_out, label, style in (
        (False, "Rejected stations", dict(facecolors=".45", linewidths=0)),
        (True, "Arrays left out (grade D)", dict(facecolors="none", edgecolors=".35", linewidths=0.6)),
    ):
        rows = [q for q in rejected if (q["reason"] == LEFT_OUT) == left_out]
        if not rows:
            continue
        geo.stations([float(q["longitude"]) for q in rows], [float(q["latitude"]) for q in rows],
                     marker="^", s=11, alpha=0.5, zorder=2.2, **style)
        handles.append(Line2D([], [], ls="", marker="^", markersize=4.8, alpha=0.6, color=".45",
                              markerfacecolor="none" if left_out else ".45", markeredgecolor=".35" if left_out else "none",
                              label=f"{label} (N={len(rows)})"))
    return handles


def event_station_map(fig, ax, event, arrays, rosters, rejected=()):
    from bp_plots import array_name

    lon = [float(q["longitude"]) for rr in (*rosters, rejected) for q in rr] + [event["lon"]]
    lat = [float(q["latitude"]) for rr in (*rosters, rejected) for q in rr] + [event["lat"]]
    geo = StationMap(ax, lon, lat)
    geo.rings(event)
    gray = rejected_handles(geo, rejected)
    handles = []
    for i, ((name, _), rr) in enumerate(zip(arrays, rosters, strict=True)):
        label = f"{array_name(name)} (N={len(rr)})"
        cc = [float(q["first_P_CCC"]) for q in rr]
        colors = (
            dict(c=cc, cmap=STATION_CMAP, vmin=min(0.9999, min(cc)), vmax=1.0)
            if len(arrays) == 1
            else dict(color=ARRAY_COLORS[i % len(ARRAY_COLORS)])
        )
        im = geo.stations(
            [float(q["longitude"]) for q in rr],
            [float(q["latitude"]) for q in rr],
            marker="^",
            s=17,
            edgecolors="white",
            linewidths=0.28,
            zorder=3,
            **colors,
        )
        if len(arrays) == 1:
            fig.colorbar(im, ax=ax, shrink=0.5, pad=0.03, aspect=30, orientation="horizontal", label="Accepted first-P CCC")
        else:
            handles.append(
                Line2D(
                    [],
                    [],
                    ls="",
                    marker="^",
                    markersize=5.5,
                    color=ARRAY_COLORS[i % len(ARRAY_COLORS)],
                    label=label,
                )
            )
    geo.stations(
        event["lon"],
        event["lat"],
        marker="*",
        s=95,
        facecolors="white",
        edgecolors=".12",
        zorder=5,
    )
    return handles + gray


def compact_key(fig, handles, y=0.164):
    """Wrap the legend before any label or station symbol reaches a page edge."""
    if not handles:
        return
    renderer = fig.canvas.get_renderer()
    candidates = sorted(
        {int(np.ceil(len(handles) / rows)) for rows in range(1, len(handles) + 1)},
        reverse=True,
    )
    for n in (value for value in candidates if value <= 5):
        leg = fig.legend(
            handles=handles,
            loc="upper center",
            bbox_to_anchor=(0.5, y),
            ncol=n,
            frameon=False,
            fontsize=8,
            handletextpad=0.32,
            columnspacing=0.8,
            handlelength=1.0,
            borderaxespad=0,
            labelspacing=0.36,
        )
        if leg.get_window_extent(renderer).width <= fig.bbox.width * 0.95 or n == 1:
            break
        leg.remove()
