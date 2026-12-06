"""Draw the published time-integrated maps and isolated peak locations for one array.

The first image object in each catalog figure 2 is the color raster of its
normalized time integral. Coastlines, symbols, ticks and titles are separate PDF
objects. Reuse that raster at its original geographic extent and draw peak
locations from the numerical table. No new beam calculation is needed.
"""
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
import bp_plots
import bp_stack


METHODS = (("second_root_BP", "BP", "Second-root BP (N = 2)"),
           ("MUSIC", "MUSIC", "MUSIC"), ("CS", "CS", "Compressive sensing"))


def time_colors(red):
    base = plt.get_cmap("viridis")
    if not red:
        return base
    stops = [(v, base(v)) for v in np.linspace(0, .75, 48)]
    return LinearSegmentedColormap.from_list("late_red", stops + [(.87, "#f3a743"), (1., "#cf2029")])


def read_table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def integrated_map(array_dir, method):
    pdf = next(array_dir.glob("*_" + method + "_fig2_summary.pdf"))
    images = PdfReader(pdf).pages[0].images
    # The two horizontal color bars are much shorter than the map.
    return np.asarray(max(images, key=lambda x: x.image.height).image.convert("RGB"))


def draw(array_dir, dest, title, red=True):
    settings = {r["quantity"]: r["value"] for r in read_table(next(array_dir.glob("*_settings.tsv")))}
    evrow = next(r for r in read_table_csv() if r["event_name"] == settings["event"])
    ev = {"lat": float(evrow["lat"]), "lon": float(evrow["lon"])}
    west, east, south, north = map(float, settings["bounds_lon_lat"].split())
    peaks = [r for r in read_table(next(array_dir.glob("*_peaks.tsv"))) if r["trial"] == "common"]
    def cell_spacing(key):
        points = np.unique([float(r[key]) for r in peaks if np.isfinite(float(r[key]))])
        adjacent = np.diff(points)
        return min(adjacent[adjacent > 1e-6])
    # Map bounds in the settings are the centers of the outer grid cells.
    dx, dy = cell_spacing("longitude"), cell_spacing("latitude")
    grid = {"lon_vec": np.linspace(west, east, round((east-west)/dx)+1),
            "lat_vec": np.linspace(south, north, round((north-south)/dy)+1)}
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
    fig.suptitle(title, y=.966, fontsize=14)
    fig.text(.5,.885,f"Time-integrated image  ·  N={settings['accepted_stations']}  ·  "+
             '–'.join(settings['band_Hz'].strip('()').replace(' ','').split(','))+" Hz  ·  "+settings["primary_travel_times"]+" P times", ha="center",size=10)
    for ax,(method,short,label) in zip(axes,METHODS):
        ax.imshow(integrated_map(array_dir,short), origin="upper", extent=bp_plots.map_extent(grid),
                  interpolation="nearest", zorder=1)
        bp_plots.draw_base(ax,grid,ev,scale=short=="CS")
        if array_dir.name != "GLOBAL_LF":
            bp_plots.array_arrow(ax,az,"")
        rows=[r for r in selected if r["method"]==method]
        ax.scatter([float(r["longitude"]) for r in rows],[float(r["latitude"]) for r in rows],
                   c=[float(r["source_time_s"]) for r in rows],norm=norm,cmap=colors,
                   s=14,edgecolor="white",linewidth=.35,zorder=9)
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
             "The star marks the epicenter. Arrows point toward the array.",ha="center",fontsize=9,linespacing=1.4)
    fig.savefig(dest,dpi=200,facecolor="white");plt.close(fig)


def read_table_csv():
    with (Path(__file__).resolve().parents[1]/"catalog/events.csv").open() as f:
        return list(csv.DictReader(f))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("array_dir",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--title",required=True)
    parser.add_argument("--yellow",action="store_true",help="Keep the catalog time colors.")
    args=parser.parse_args()
    draw(args.array_dir,args.dest,args.title,red=not args.yellow)
