"""Plot European-array locations for earthquakes withheld from the slowness fit.

The catalog epicenter is the independent reference. Published apparent locations
give the uncorrected error. A correction fitted without that earthquake gives
the third location. All lengths are horizontal epicentral distances.
"""

from figure_titles import heading as figure_heading

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

import bp_plots
import bp_params


def rows(filename):
    with filename.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def draw(out):
    fig, axes = plt.subplots(
        2, 2, figsize=(9.1, 7.0), gridspec_kw={"height_ratios": [2, 1]}
    )
    fig.subplots_adjust(
        left=0.095, right=0.98, top=0.83, bottom=0.14, hspace=0.46, wspace=0.28
    )
    shapes = [
        ("Catalog", "+", "#191919"),
        ("Ordinary P times", "o", "#a34522"),
        ("Calibrated P times", "s", "#256991"),
    ]
    with bp_params.catalog_file("events.csv").open() as f:
        catalog = list(csv.DictReader(f))
    for j, (name, event_id) in enumerate(
        [("Gorkha", "us20002926"), ("Noto", "us6000m0xl")]
    ):
        row = next(r for r in catalog if r["event_name"].endswith(event_id))
        ev = {"lat": float(row["lat"]), "lon": float(row["lon"])}
        locations = {
            r["event"]: r for r in rows(out / f"{name}_Europe_calibrators.tsv")
        }
        withheld = rows(out / f"{name}_Europe_withheld.tsv")
        ax, bx = axes[:, j]
        groups = []
        for r in withheld:
            ref = locations[r["withheld_event"]]
            groups.append(
                [
                    (float(ref["catalog_lon"]), float(ref["catalog_lat"])),
                    (float(ref["apparent_lon"]), float(ref["apparent_lat"])),
                    (float(r["predicted_lon"]), float(r["predicted_lat"])),
                ]
            )
        pts = np.array(groups)
        x = np.append(pts[:, :, 0], ev["lon"])
        y = np.append(pts[:, :, 1], ev["lat"])
        bp_plots.draw_base(
            ax,
            dict(
                lon_vec=np.linspace(x.min() - 0.12, x.max() + 0.12, 80),
                lat_vec=np.linspace(y.min() - 0.10, y.max() + 0.10, 80),
            ),
            ev,
        )
        for k, (points, r) in enumerate(zip(pts, withheld, strict=True)):
            ax.plot(
                points[[1, 0, 2], 0],
                points[[1, 0, 2], 1],
                color=".53",
                lw=0.8,
                zorder=6,
            )
            for (label, marker, color), (lon, lat) in zip(shapes, points, strict=True):
                ax.plot(
                    lon,
                    lat,
                    marker=marker,
                    ls="",
                    ms=6.2,
                    color=color,
                    mfc="white" if marker != "+" else color,
                    mew=1.15,
                    zorder=8 if marker == "+" else 7,
                )
            before = float(r["uncorrected_offset_km"])
            after = float(r["withheld_corrected_offset_km"])
            bx.plot([k, k], [before, after], color=".58", lw=1)
            bx.scatter(
                k,
                before,
                marker="o",
                edgecolors=shapes[1][2],
                facecolors="white",
                zorder=3,
            )
            bx.scatter(
                k,
                after,
                marker="s",
                edgecolors=shapes[2][2],
                facecolors="white",
                zorder=3,
            )
        old = np.array([float(r["uncorrected_offset_km"]) for r in withheld])
        new = np.array([float(r["withheld_corrected_offset_km"]) for r in withheld])
        labels = (
            [r["withheld_event"].split("_")[-1] for r in withheld]
            if j == 0
            else ["May '23", *map(str, range(2, len(withheld) + 1))]
        )
        n_stations = len(rows(out / f"{name}_Europe_stations.tsv"))
        ax.set_title(f"{row['utc'][:10]} {name}\nEurope (N={n_stations})", fontsize=10)
        bx.set(
            xticks=range(len(withheld)),
            xticklabels=labels,
            ylabel="Epicentral error (km)",
            ylim=(0, max(old.max(), new.max()) * 1.17),
        )
        bx.set_title(
            f"Median error   {np.median(old):.1f} → {np.median(new):.1f} km",
            fontsize=10,
        )
        bx.tick_params(labelsize=8)
        bx.grid(axis="y", lw=0.4, alpha=0.4)
    figure_heading(fig,
        "Testing the travel-time correction on earthquakes left out of the fit",
        fontsize=14,
        y=0.98,
    )
    fig.legend(
        handles=[
            Line2D([], [], marker=m, color=c, mfc="white", ls="", label=l)
            for l, m, c in shapes
        ]
        + [Line2D([], [], marker="*", color="black", ls="", label="Mainshock")],
        ncol=4,
        loc="upper center",
        bbox_to_anchor=(0.52, 0.935),
        frameon=False,
        fontsize=9,
    )
    fig.text(
        0.06,
        0.035,
        "Lines connect three estimates for each earthquake. Error is distance to the catalog epicenter. Each square uses a fit to the other events.\nThe May 2023 Noto earthquake preceded the mainshock. Gorkha locations are from Meng et al. (2016), Noto from Xu et al. (2024).",
        fontsize=8,
    )
    for suffix in ("pdf", "png"):
        fig.savefig(out / f"Gorkha_Noto_calibration.{suffix}", dpi=200)
    plt.close(fig)


def plot_accepted_arrivals(out):
    """Count the usable first arrivals and compare P locations with the catalog."""
    fig, axes = plt.subplots(1, 2, figsize=(10.1, 4.75))
    fig.subplots_adjust(left=.17, right=.98, top=.76, bottom=.17, wspace=.78)
    for ax, name, title in zip(axes, ("Wenchuan", "Wharton"),
                               ("2008-05-12 M7.9 Wenchuan", "2012-04-11 M8.6 Wharton Basin"), strict=True):
        folder = out / (name + "_nearby_events")
        catalog = {r["id"]: r for r in rows(folder / "candidate_origins.tsv")}
        counts = sorted(rows(folder / "aftershock_selection.tsv"),
                        key=lambda r: catalog[r["aftershock"]]["time"])
        offsets = {r["event"]: float(r["uncorrected_offset_km"])
                   for r in rows(folder / "locations.tsv")}
        yy = np.arange(len(counts))
        ax.barh(yy, [int(r["records"]) for r in counts], color="#d5d9d9",
                height=.69, label="Records returned")
        ax.barh(yy, [int(r["passing_stack_CCC"]) for r in counts], height=.39,
                color="#21638b", label="Accepted first P")
        labels = []
        for i, row in enumerate(counts):
            quake = catalog[row["aftershock"]]
            labels.append(quake["time"][:16].replace("T", " ") +
                          (" *" if quake["period"] == "prior" else ""))
            err = offsets.get(row["aftershock"])
            ax.text(83, i, "–" if err is None else f"{err:.1f}", ha="center",
                    va="center", fontsize=8, color="#262c32")
        ax.text(83, 1.025, "Offset (km)", transform=ax.get_xaxis_transform(),
                ha="center", va="bottom", fontsize=8)
        ax.set(yticks=yy, yticklabels=labels, xlim=(0, 94),
               xticks=[0, 18, 36, 54, 72], xlabel="Number of stations")
        ax.tick_params(axis="y", labelsize=8, length=0)
        ax.tick_params(axis="x", labelsize=8)
        ax.set_axisbelow(True)
        ax.grid(axis="x", linewidth=.4, color=".86")
        ax.invert_yaxis()
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.set_title(title, loc="left", fontsize=12, pad=16)
    figure_heading(fig, "European P arrivals from nearby earthquakes", y=.98, fontsize=15)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center",
               bbox_to_anchor=(.5, .92), ncol=2, frameon=False, fontsize=9)
    fig.text(.5, .035, "*  Earthquake before the mainshock. Dates and times in UTC.",
             ha="center", fontsize=9)
    for suffix in ("pdf", "png"):
        fig.savefig(out / f"Wenchuan_Wharton_calibration_records.{suffix}", dpi=220)
    plt.close(fig)


def gorkha_mainshock(out):
    """Compare mainshock lobe distances with independent errors on four calibration events."""
    source = out.parent / "station-treatments"
    lobes = rows(source / "Gorkha_EU_az315_lobes.tsv")
    n = sum(row["trial"]=="common" for row in rows(source/"Gorkha_EU_az315_stations.tsv"))
    fig,(ax,bx)=plt.subplots(1,2,figsize=(9.6,4.4),gridspec_kw={"width_ratios":[1.65,1]})
    fig.subplots_adjust(left=.08,right=.98,bottom=.27,top=.80,wspace=.33)
    figure_heading(fig, f"2015-04-25 M7.8 Gorkha  ·  Europe (N={n})",fontsize=15)
    ordinary, corrected = (("ordinary", "common") if any(r["trial"] == "ordinary" for r in lobes)
                           else ("common", "calibrated"))
    for name,label,color in ((ordinary,"Ordinary iasp91","#384855"),(corrected,"Slowness corrected","#a23d26")):
        series=[r for r in lobes if r["trial"]==name and r["method"]=="MUSIC" and float(r["contour_fraction"])==.5]
        t=np.array([float(r["source_time_s"]) for r in series])
        d=np.array([np.hypot(float(r["east_km"]),float(r["north_km"])) for r in series])
        valid=np.array([float(r["relative_height"])>=.05 and float(r["rival_fraction"])<.8 and int(r["touches_boundary"])==0 for r in series])
        ax.plot(t,np.where(valid & (t>=0),d,np.nan),marker=".",ms=3,color=color,label=label,lw=1.2)
    ax.set(xlabel="Time after origin (s)",ylabel="Distance from hypocenter (km)",title="Mainshock MUSIC lobe")
    ax.legend(frameon=False,fontsize=8)
    checks=rows(out/"Gorkha_Europe_withheld.tsv")
    for i,row in enumerate(checks):
        d=[float(row[x]) for x in ("uncorrected_offset_km","withheld_corrected_offset_km")]
        bx.plot([0,1],d,color=".69",lw=1)
        bx.scatter([0,1],d,c=["#384855","#a23d26"],s=22,zorder=3)
        bx.annotate(row["withheld_event"].split("_")[-1],(1,d[1]),xytext=(4,0),textcoords="offset points",fontsize=7)
    bx.set(xticks=[0,1],xticklabels=["Ordinary","Corrected"],xlim=(-.18,1.34),ylim=(0,39),
           ylabel="Epicentral error (km)",title="Withheld calibration earthquakes")
    fig.text(.075,.055,"The mainshock curve follows the center of the isolated half-height lobe. The reference is the catalog hypocenter.\n"
             "Each line at right joins locations of the same earthquake withheld from the fit. The ordinary and corrected times use the same stations.",fontsize=8)
    for ext in ("png","pdf"):
        fig.savefig(out/("Gorkha_MUSIC_mainshock_and_calibration."+ext),dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    directory = Path(__file__).resolve().parents[1] / "validation/sebp"
    draw(directory)
    gorkha_mainshock(directory)
    plot_accepted_arrivals(directory)
