"""Draw the published time-integrated maps and isolated peak locations for one array.

The first image object in each catalog figure 2 is the color raster of its
normalized time integral. Coastlines, symbols, ticks and titles are separate PDF
objects. Reuse that raster at its original geographic extent and draw peak
locations from the numerical table. No new beam calculation is needed.
"""

from figure_titles import heading as figure_heading
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.ticker import MaxNLocator
import numpy as np
from pypdf import PdfReader
from PIL import Image
import bp_plots
import bp_stack


GRADE_COLORS = {"A": "#0f3d4c", "B": "#1b8a5a", "C": "#b87413", "D": "#b3301c"}


def time_colors(red):
    from source_time_colors import SOURCE_TIME
    return SOURCE_TIME if red else plt.get_cmap("viridis")


def read_table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def source_grid(info, latitude):
    """Recover every grid center from the archived bounds and spacing in km."""
    west, east, south, north = map(float, info["bounds_lon_lat"].split())
    dy = float(info["spacing_km"]) / bp_stack.KM_PER_DEG
    dx = dy / np.cos(np.radians(latitude))
    return {
        "lon_vec": np.linspace(west, east, 1 + round((east - west) / dx)),
        "lat_vec": np.linspace(south, north, 1 + round((north - south) / dy)),
    }


def integrated_map(array_dir, method):
    pdf = next(array_dir.glob("*_" + method + "_fig2_summary.pdf"))
    images = PdfReader(pdf).pages[0].images
    # The two horizontal color bars are much shorter than the map.
    raster = max(images, key=lambda x: x.image.height).image.convert("RGBA")
    return np.asarray(
        Image.alpha_composite(Image.new("RGBA", raster.size, "white"), raster).convert(
            "RGB"
        )
    )


def point_source_map(array_dir):
    """The ARF of an array, from 0 to 1, read back from the first map of its BP figure 4. North is up."""
    from grades import brightness
    from scipy.ndimage import median_filter

    pdf = next(array_dir.glob("*_BP_fig4_resolution.pdf"))
    maps = [x for x in PdfReader(pdf).pages[0].images if min(x.image.size) > 20]
    first = min(maps, key=lambda x: int("".join(c for c in Path(x.name).stem if c.isdigit()) or 0))
    # A few colors of the scale are nearly the same. The filter removes single wrong pixels.
    return median_filter(brightness(np.asarray(first.image.convert("RGB"))), 5)


def draw_oval(ax, array_dir, grid):
    values = point_source_map(array_dir)
    lon, lat = grid["lon_vec"], grid["lat_vec"]
    bp_plots.arf_oval(ax, np.linspace(lon[0], lon[-1], values.shape[1]),
                      np.linspace(lat[-1], lat[0], values.shape[0]), values)


def event_integrals(out, event, arrays, methods, letter=None):
    """Map each array's time integral and measured peak locations on the event page.

    Figure 2 stores the integral as a color raster. Overplot the archived
    geographic coordinates on its original cell edges. Station waveforms and
    three-dimensional power grids need not be stored a second time.
    letter: grade for each (array, method). It is printed on the map. MUSIC and CS maps
    with grade D are left out.
    """
    letter = letter or {}
    from plot_paired_imaging import footer, save
    from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME
    from bp_plots import array_name

    columns = [(m, "BP" if m.endswith("_BP") else m) for m in methods]
    measurements = []
    latest = 1.0
    for name, folder in arrays:
        folder = Path(folder)
        info = {
            r["quantity"]: r["value"]
            for r in read_table(next(folder.glob("*_settings.tsv")))
        }
        grid = source_grid(info, event["lat"])
        peaks = [
            r
            for r in read_table(next(folder.glob("*_peaks.tsv")))
            if r["trial"] == "common"
        ]
        available = {r["method"] for r in peaks}
        if not all(m in available for m, _ in columns):
            raise ValueError(
                f"Method identifiers differ from the peak table for {name}: {available}"
            )
        dots = [
            r
            for r in peaks
            if r["method"] in methods
            and float(r["source_time_s"]) >= 0
            and float(r["relative_height"]) >= 0.05
            and r["isolated"] == "1"
            and r["edge"] == "0"
        ]
        latest = max([latest] + [float(r["source_time_s"]) for r in dots])
        az = np.nan
        if name != "GLOBAL_LF":
            stations = [
                r
                for r in read_table(next(folder.glob("*_stations.tsv")))
                if r["trial"] == "common"
            ]
            _, bearings = bp_stack.dist_az(
                event["lat"],
                event["lon"],
                np.array([float(r["latitude"]) for r in stations]),
                np.array([float(r["longitude"]) for r in stations]),
            )
            az = np.rad2deg(np.angle(np.mean(np.exp(1j * np.deg2rad(bearings))))) % 360
        measurements.append((name, folder, info, grid, dots, az))

    norm = Normalize(0, latest)
    height = 2.50 * len(arrays) + 1.63
    fig, axes = plt.subplots(
        len(arrays),
        len(columns),
        figsize=(2.65 * len(columns) + 0.45, height),
        squeeze=False,
    )
    fig.subplots_adjust(
        left=0.105,
        right=0.965,
        bottom=1.06 / height,
        top=1 - 0.58 / height,
        wspace=0.25,
        hspace=0.32,
    )
    for row, (name, folder, info, grid, dots, az) in enumerate(measurements):
        for col, (method, short) in enumerate(columns):
            ax = axes[row, col]
            if row == 0:
                root = info.get("bp_stacking_root", "2")
                label = (
                    f"BP (N={root})"
                    if short == "BP"
                    else "Compressive sensing"
                    if short == "CS"
                    else short
                )
                rect = ax.get_position(original=True)
                fig.text(
                    (rect.x0 + rect.x1) / 2,
                    1 - 0.41 / height,
                    label,
                    ha="center",
                    fontsize=10,
                )
            grade = letter.get((name, method))
            if grade == "D" and short != "BP":
                ax.set_axis_off()
                ax.text(0.5, 0.5, f"{short}: grade D,\nleft out", transform=ax.transAxes, ha="center", va="center",
                        fontsize=9, color="0.35")
                continue
            ax.imshow(
                integrated_map(folder, short),
                origin="upper",
                extent=bp_plots.map_extent(grid),
                interpolation="nearest",
                zorder=1,
            )
            bp_plots.draw_base(ax, grid, event, scale=col == 0)
            if short == "BP":
                draw_oval(ax, folder, grid)
            if np.isfinite(az):
                bp_plots.array_arrow(ax, az, "")
            positions = [r for r in dots if r["method"] == method]
            ax.scatter(
                [float(r["longitude"]) for r in positions],
                [float(r["latitude"]) for r in positions],
                c=[float(r["source_time_s"]) for r in positions],
                norm=norm,
                cmap=SOURCE_TIME,
                s=DOT_AREA * 10,
                **DOT_EDGE,
                zorder=9,
            )
            ax.set(xlabel="", ylabel="")
            if grade:
                ax.text(0.03, 0.965, grade, transform=ax.transAxes, ha="left", va="top", fontsize=10,
                        fontweight="bold", color="white", zorder=20,
                        bbox=dict(boxstyle="square,pad=0.22", fc=GRADE_COLORS[grade], ec="none"))
            if col == 0:
                ax.set_title(
                    f"{array_name(name)} (N={info['accepted_stations']})",
                    fontsize=8,
                    loc="left",
                    pad=3,
                )
            ax.xaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_locator(MaxNLocator(3))
            ax.tick_params(labelsize=7, pad=1)
    for x, cmap, limits, label in (
        (0.12, bp_plots.POWER_CMAP, Normalize(0, 1), "Relative time integral"),
        (0.59, SOURCE_TIME, norm, "Time after origin (s)"),
    ):
        bar = fig.colorbar(
            ScalarMappable(norm=limits, cmap=cmap),
            cax=fig.add_axes([x, 0.66 / height, 0.28, 0.075 / height]),
            orientation="horizontal",
        )
        bar.set_label(label, fontsize=8)
        bar.ax.tick_params(labelsize=7)
    figure_heading(fig,
        f"{str(event['time'])[:10]}   M{event['mag']:.1f} {event['place']}   ·   Time-integrated rupture images",
        y=1 - 0.075 / height,
        fontsize=13,
    )
    footer(
        fig,
        "Each map is scaled to its own maximum time integral. Circles mark isolated interior peaks after origin above 5% of the event maximum for that method and array. Red oval: 25% of the peak of the array response function (ARF), the BP image of a synthetic point source at the star."
        + (" Letters: grade of each map, from A to D." if letter else ""),
    )
    save(fig, Path(out), event["id"] + "_time_integrated")


def draw(array_dir, dest, title, red=True):
    from source_time_colors import DOT_AREA, DOT_EDGE

    settings = {r["quantity"]: r["value"] for r in read_table(next(array_dir.glob("*_settings.tsv")))}
    evrow = next(r for r in read_table_csv() if r["event_name"] == settings["event"])
    ev = {"lat": float(evrow["lat"]), "lon": float(evrow["lon"])}
    peaks = [r for r in read_table(next(array_dir.glob("*_peaks.tsv"))) if r["trial"] == "common"]
    grid = source_grid(settings, ev["lat"])
    recorded_bp = next(m for m in settings["methods"].split(", ") if m.endswith("_BP"))
    order = {"second_root_BP": 2, "third_root_BP": 3}[recorded_bp]
    methods = ((recorded_bp, "BP", f"BP (N = {order})"),
               ("MUSIC", "MUSIC", "MUSIC"), ("CS", "CS", "Compressive sensing"))
    stations = read_table(next(array_dir.glob("*_stations.tsv")))
    _, bearings = bp_stack.dist_az(ev["lat"], ev["lon"], np.array([float(r["latitude"]) for r in stations]),
                                   np.array([float(r["longitude"]) for r in stations]))
    az = np.degrees(np.angle(np.mean(np.exp(1j*np.radians(bearings))))) % 360
    selected = [r for r in peaks if float(r["source_time_s"]) >= 0 and float(r["relative_height"]) >= .05
                and int(r["isolated"]) and not int(r["edge"])]
    norm = Normalize(0,max([1.] + [float(r["source_time_s"]) for r in selected]))
    colors = time_colors(red)
    fig, axes = plt.subplots(1,3, figsize=(8.4,5.8))
    fig.subplots_adjust(left=.07,right=.97,top=.81,bottom=.265,wspace=.24)
    figure_heading(fig, title, y=.966, fontsize=14)
    fig.text(.5,.885,f"Time-integrated image  ·  N={settings['accepted_stations']}  ·  "+
             '–'.join(settings['band_Hz'].strip('()').replace(' ','').split(','))+" Hz  ·  "+settings["primary_travel_times"]+" P times", ha="center",size=10)
    for ax,(method,short,label) in zip(axes,methods):
        ax.imshow(integrated_map(array_dir,short), origin="upper", extent=bp_plots.map_extent(grid),
                  interpolation="nearest", zorder=1)
        bp_plots.draw_base(ax,grid,ev,scale=short=="CS")
        if short == "BP":
            draw_oval(ax, array_dir, grid)
        if array_dir.name != "GLOBAL_LF":
            bp_plots.array_arrow(ax,az,"")
        rows=[r for r in selected if r["method"]==method]
        ax.scatter([float(r["longitude"]) for r in rows],[float(r["latitude"]) for r in rows],
                   c=[float(r["source_time_s"]) for r in rows],norm=norm,cmap=colors,
                   s=DOT_AREA*14,zorder=9,**DOT_EDGE)
        ax.set_title(label,size=10)
        ax.set(xlabel="",ylabel="")
        ax.xaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.tick_params(labelsize=8,pad=2)
    for left,cmap,scale,label in [(.10,bp_plots.POWER_CMAP,Normalize(0,1),"Fraction of maximum time integral"),
                                   (.565,colors,norm,"Time after origin (s)")]:
        cb=fig.colorbar(ScalarMappable(norm=scale,cmap=cmap),cax=fig.add_axes([left,.195,.33,.018]),
                        orientation="horizontal")
        cb.set_label(label,size=9);cb.ax.tick_params(labelsize=8)
    fig.text(.5,.042,"Dots mark isolated interior maxima above 5% of each method’s event maximum.\n"
             "Arrows point toward the array. Red oval: array response (ARF) at 25% of its peak.",ha="center",fontsize=9,linespacing=1.4)
    fig.savefig(dest,dpi=200,facecolor="white");plt.close(fig)


def read_table_csv():
    with (Path(__file__).resolve().parents[1]/"catalog/events.csv").open() as f:
        return list(csv.DictReader(f))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("array_dir",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--title",required=True)
    parser.add_argument("--yellow",action="store_true",help="Reproduce the earlier yellow-ended time scale for comparison.")
    args=parser.parse_args()
    draw(args.array_dir,args.dest,args.title,red=not args.yellow)
