"""Compare regional or global P-wave stacks with the EarthScope backprojection.

Pair regional arrays by source-to-array azimuth and frequency band. Register
source times to the catalog origin. The two station maps remain visible even
for older EarthScope releases that publish a map without a station list.
"""

import argparse
import csv
import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np
from obspy import UTCDateTime
from PIL import Image
from scipy.ndimage import label
import bp_params
import bp_plots
import bp_stack


def official_array(path):
    match = re.search(r"(?:^|[._-])(GSN|NA|EU|AU)(?:[._-]|$)", path.name, re.I)
    return match.group(1).upper() if match else None


def station_panel(path):
    """Crop the archive's station map and count distinct red station symbols.

    Overlapping symbols can touch. Their connected components give a lower
    bound on the number of plotted stations. The raster supplies no station IDs.
    """
    if path is None:
        return None, None
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if not (0.70 < w / h < 1.05):
        return None, None
    # Locate the four map spines in the upper-right quadrant. Older
    # EarthScope sheets have a neighboring source map at the left edge.
    dark = np.asarray(im).max(axis=2) < 210
    cols = np.flatnonzero(dark[round(0.065 * h) : round(0.37 * h)].mean(axis=0) > 0.78)
    cols = cols[cols > 0.54 * w]
    rows = np.flatnonzero(
        dark[:, round(0.59 * w) : round(0.90 * w)].mean(axis=1) > 0.78
    )
    rows = rows[(rows > 0.015 * h) & (rows < 0.455 * h)]
    if (
        len(cols) < 2
        or len(rows) < 2
        or cols[-1] - cols[0] < 0.25 * w
        or rows[-1] - rows[0] < 0.26 * h
    ):
        return None, None
    patch = im.crop(
        (int(cols[0]) - 1, int(rows[0]) - 1, int(cols[-1]) + 2, int(rows[-1]) + 2)
    )
    rgb = np.asarray(patch)
    mask = (rgb[:, :, 0] > 190) & (rgb[:, :, 1] < 90) & (rgb[:, :, 2] < 90)
    groups, n = label(mask, np.ones((3, 3), int))
    count = int(np.count_nonzero(np.bincount(groups.ravel(), minlength=n + 1)[1:] >= 3))
    return patch, count if count else None


def read_station_list(path):
    """Read a table explicitly identifying NET, STA, latitude and longitude."""
    lines = path.read_text().splitlines()
    for k, line in enumerate(lines):
        columns = line.lstrip("# ").lower().replace("|", " ").split()
        lookup = {s: i for i, s in enumerate(columns)}
        fields = [
            next((lookup[x] for x in group if x in lookup), None)
            for group in [
                ("network", "net"),
                ("station", "sta"),
                ("latitude", "lat"),
                ("longitude", "lon"),
            ]
        ]
        if None in fields:
            continue
        out = {}
        for ln in lines[k + 1 :]:
            cells = ln.replace("|", " ").split()
            if len(cells) <= max(fields) or ln.startswith("#"):
                continue
            if "used" in lookup and cells[lookup["used"]].lower() not in (
                "1",
                "true",
                "yes",
            ):
                continue
            try:
                out[cells[fields[0]] + "." + cells[fields[1]]] = (
                    float(cells[fields[2]]),
                    float(cells[fields[3]]),
                )
            except ValueError:
                continue
        return out
    return {}


def pairs(arrays, archived, ev):
    """Match the actual regional arrays and allow two azimuth ranges on a continent."""
    result = []
    for r in arrays:
        if r["kind"] == "global":
            if "GSN" in archived:
                result.append(("GSN", r["name"]))
            continue
        scores = []
        for code, position in bp_params.FIXED_ARRAY_CENTERS.items():
            if code not in archived:
                continue
            az = bp_stack.dist_az(ev["lat"], ev["lon"], *position)[1]
            difference = abs((az - r["az_center"] + 180) % 360 - 180)
            same_region = code == r["name"].split("_")[0]
            if difference <= bp_params.AZ_HALFWIDTH or (
                same_region and difference <= 2 * bp_params.AZ_HALFWIDTH
            ):
                scores.append((difference, code))
        if scores:
            result.append((min(scores)[1], r["name"]))
    return result


def compare(event_dir, archive):
    state = json.loads((event_dir / "render-state.json").read_text())
    ev, par, arrays = state["ev"], state["par"], state["arrays"]
    files = {
        official_array(p): p for p in archive.glob("*PeakAmps.txt") if official_array(p)
    }
    if not archive.is_dir():
        raise FileNotFoundError(archive)
    offers = pairs(arrays, files, ev)
    meta_path = archive / "meta_data.json"
    meta = (
        json.loads(meta_path.read_text())["BackProjection"]
        if meta_path.exists()
        else {}
    )
    origin = meta.get("Event", {}).get("Time")
    if files and not origin:
        raise ValueError("EarthScope origin time is required for time registration")
    offset = float(UTCDateTime(origin) - UTCDateTime(ev["time"])) if origin else 0.0
    rows = []
    for code, name in offers:
        res = next(r for r in arrays if r["name"] == name)
        local = read_station_list(event_dir / ("stations_" + name + ".txt"))
        external = {}
        for f in archive.glob("*.txt"):
            if official_array(f) == code and "station" in f.name.lower():
                external = read_station_list(f)
                break
        png = next(
            (
                p
                for p in archive.glob("*.png")
                if official_array(p) == code and "summary" in p.name.lower()
            ),
            None,
        )
        raster, visible = station_panel(png)
        if external:
            membership = (
                "same stations used"
                if local.keys() == external.keys()
                else f"{len(local.keys() & external.keys())} common, {len(local.keys() - external.keys())} only here, {len(external.keys() - local.keys())} only at EarthScope"
            )
        else:
            membership = "EarthScope omits station IDs. Overlapping symbols may conceal stations."
        n_es = (
            str(len(external))
            if external
            else ("≥ " + str(visible) if visible else "unreported")
        )
        with np.load(event_dir / Path(res["npz"]).name) as z:
            tau = z["tau"]
            lat = z["lat_vec"]
            lon = z["lon_vec"]
            d = dict(lat_vec=lat, lon_vec=lon)
        powers = np.loadtxt(event_dir / ("peaks_" + name + ".txt"))
        our = powers[len(tau) :]
        es = np.atleast_2d(np.loadtxt(files[code], skiprows=1))
        # The old and R2 text formats both place source time, latitude,
        # longitude and DataPeak in the first four columns.
        tes = es[:, 0] + offset
        y = es[:, 3] / max(es[:, 3])
        z = our[:, 3] / max(our[:, 3])
        root = np.sqrt(y)
        ie = int(np.argmax(y))
        ii = int(np.argmax(z))
        grid = np.arange(max(tau[0], tes[0]), min(tau[-1], tes[-1]) + 0.1)
        corr = (
            float(np.corrcoef(np.interp(grid, tau, z), np.interp(grid, tes, y))[0, 1])
            if len(grid) > 2
            else np.nan
        )
        dr = (
            bp_stack.dist_az(our[ii, 1], our[ii, 2], es[ie, 1], es[ie, 2])[0]
            * bp_stack.KM_PER_DEG
        )
        fig, axes = plt.subplots(
            2,
            2,
            figsize=(8, 6.8),
            layout="constrained",
            gridspec_kw={"height_ratios": [1, 1.1]},
        )
        fig.suptitle(
            ev["place"]
            + "  ·  "
            + str(ev["time"])[:10]
            + "  ·  EarthScope comparison\n"
            + res.get("region", bp_plots.array_name(name))
            + "  ·  %.2g–%.2g Hz" % (res["fmin"], res["fmax"]),
            fontsize=10,
        )
        ax = axes[0, 0]
        bp_plots.station_projection(ax, ev)
        for st, (la, lo) in local.items():
            dist, az = bp_stack.dist_az(ev["lat"], ev["lon"], la, lo)
            a = np.radians(az)
            ax.plot(
                dist * np.sin(a), dist * np.cos(a), "o", ms=2.8, color="#bd3330", mew=0
            )
        if external:
            for st, (la, lo) in external.items():
                dist, az = bp_stack.dist_az(ev["lat"], ev["lon"], la, lo)
                a = np.radians(az)
                ax.plot(
                    dist * np.sin(a),
                    dist * np.cos(a),
                    "o",
                    ms=4.3,
                    mfc="none",
                    mec="#16778c",
                    mew=0.6,
                )
        ax.set_title(
            "This study · N stations = " + str(len(local)), loc="left", fontsize=9
        )
        ax = axes[0, 1]
        ax.axis("off")
        if raster:
            ax.imshow(raster)
        else:
            ax.text(
                0.5,
                0.52,
                "Station map unavailable in the archive",
                ha="center",
                transform=ax.transAxes,
                fontsize=8,
            )
        ax.set_title(
            "EarthScope " + code + " · N stations " + ("= " if external else "") + n_es,
            loc="left",
            fontsize=8.5,
        )
        ax = axes[1, 0]
        ax.plot(tau, z, "k", lw=1.3, label="This study")
        ax.plot(tes, y, color="#ad4131", lw=1.0, label="EarthScope, as archived")
        ax.plot(
            tes,
            root,
            color="#ad4131",
            lw=0.85,
            ls="--",
            label="EarthScope, square root",
        )
        ax.set(
            xlabel="Time after origin (s)",
            ylabel="Relative beam power",
            xlim=(min(tau[0], tes[0]), max(tau[-1], tes[-1])),
            ylim=(0, 1.08),
        )
        ax.legend(frameon=False, fontsize=7)
        ax.set_title("Peak beam power", loc="left", fontsize=9)
        ax = axes[1, 1]
        bp_plots.draw_base(ax, d, ev, scale=True)
        if res["kind"] == "regional":
            bp_plots.array_arrow(ax, res["az_center"])
        clean = np.array(res["m_root"]["track_time"])
        ours = res["m_root"]
        ax.scatter(
            ours["track_lon"],
            ours["track_lat"],
            s=12,
            facecolor="k",
            edgecolor="white",
            linewidth=0.4,
            label="This study",
        )
        matched = []
        for t in clean:
            i = int(np.argmin(abs(tes - t)))
            if abs(tes[i] - t) <= 0.51 and y[i] >= par["peak_fraction"]:
                matched.append(i)
        if matched:
            ax.scatter(
                es[matched, 2],
                es[matched, 1],
                marker="s",
                s=21,
                facecolor="none",
                edgecolor="#b03f28",
                lw=0.8,
                label="EarthScope",
            )
        ax.legend(loc="upper left", fontsize=6)
        ax.set_title("Peak locations at matched times", loc="left", fontsize=9)
        caption = (
            ev["place"]
            + ". "
            + membership
            + " The station maps show the two apertures. Red on the left marks stations used here. "
            "The EarthScope count is exact only when the archive supplies a station list. Peak locations are compared at common times relative to the catalog origin. "
            "An EarthScope square is shown when the local maximum passed the half-power footprint test and both images exceeded the plotting threshold. "
            "The historical archive supplies peak values, without the half-power footprint at each time."
        )
        # Use explicit margins so the caption cannot overlap the axes.
        fig.set_layout_engine(None)
        fig.subplots_adjust(
            left=0.1, right=0.96, top=0.87, bottom=0.12, wspace=0.31, hspace=0.27
        )
        bp_plots.save_figure(
            fig,
            ev,
            event_dir,
            "EarthScope_comparison_" + code + "_" + name,
            caption,
            True,
        )
        rows.append(
            (
                code,
                name,
                len(local),
                n_es,
                membership,
                float(tau[ii]),
                float(tes[ie]),
                float(dr),
                corr,
                offset,
            )
        )
    with (event_dir / "EarthScope-comparison.tsv").open("w") as f:
        print(
            "earthscope_array\tarray\tstations_this_study\tstations_earthscope\tmembership\tthis_peak_s\tearthscope_peak_s\tseparation_of_strongest_peaks_km\tcurve_cc\tearthscope_minus_catalog_origin_s",
            file=f,
        )
        for r in rows:
            print(
                *[round(x, 4) if isinstance(x, float) else x for x in r],
                sep="\t",
                file=f,
            )
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event_directory", type=Path)
    p.add_argument("earthscope_directory", type=Path)
    args = p.parse_args()
    compare(args.event_directory, args.earthscope_directory)
