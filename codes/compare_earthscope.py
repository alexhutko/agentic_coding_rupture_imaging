#!/usr/bin/env python3
"""Compare regional or global P-wave stacks with the EarthScope backprojection.

Pair regional arrays by source-to-array azimuth and frequency band. Register
source times to the catalog origin. Use published station IDs and epoch-specific
coordinates wherever EarthScope provides a final trace list.
"""

from figure_titles import heading as figure_heading

import argparse
import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np
from obspy import UTCDateTime
from earthscope_archive import station_requests
from bp_metrics import peak_filename
import bp_params
import bp_plots
import bp_stack


def official_array(path):
    match = re.search(r"(?:^|[._-])(GSN|NA|EU|AU)(?:[._-]|$)", path.name, re.I)
    return match.group(1).upper() if match else None


def read_station_list(path):
    """Read used NET.STA codes. Missing coordinates do not change the count."""
    content = path.read_text()
    routed = station_requests(content)
    if routed:
        stations = {r[0] + "." + r[1]: (np.nan, np.nan) for rows in routed.values() for r in rows}
        coordinates = path.with_suffix(".coordinates.tsv")
        if coordinates.is_file():
            positions = read_station_list(coordinates)
            stations.update({key: xy for key, xy in positions.items() if key in stations})
        return stations
    lines = content.splitlines()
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


def roster_for(archive, code):
    for path in sorted(archive.glob("*.txt")):
        if official_array(path) == code and "station" in path.name.lower():
            return read_station_list(path)
    return {}


def pairs(arrays, archived, ev, event_dir, archive):
    """Compare arrays at like bearings. Exact membership is an independent test.

    A named R1 array may span two of the local geographic groups. The three
    reviewed historical events below were paired by the geography shown on
    EarthScope's station maps. Some Palu and Kaikōura arrays share a bearing
    while occupying separate regions. Their individual memberships are unknown.
    """
    historical = {
        "2008-05-12": {"EU": ("EU",), "AU": ("AU",), "NA": ("AK", "NA")},
        "2018-09-28": {"EU": ("AS",), "AU": ("AU",), "NA": ("AK", "NA")},
        "2016-11-13": {"EU": ("AU", "JP"), "AU": ("AU",), "NA": ()},
    }.get(ev["time"][:10], {})
    result = []
    for code in sorted(archived):
        external = roster_for(archive, code)
        coordinates = np.asarray([xy for xy in external.values() if np.isfinite(xy).all()])
        for r in arrays:
            if r["kind"] == "global" or code == "GSN":
                if r["kind"] == "global" and code == "GSN":
                    result.append((code, r["name"], "global low-frequency stacks"))
                continue
            if len(coordinates):
                az = bp_stack.dist_az(ev["lat"], ev["lon"], coordinates[:, 0], coordinates[:, 1])[1]
                coords = np.asarray(list(read_station_list(event_dir / ("stations_" + r["name"] + ".txt")).values()))
                if not len(coords):
                    continue
                local = bp_stack.dist_az(ev["lat"], ev["lon"], coords[:, 0], coords[:, 1])[1]
                gap = abs((local[:, None] - az[None, :] + 180) % 360 - 180)
                matched = (gap.min(axis=1) <= 10).mean() >= 0.5 and (gap.min(axis=0) <= 10).mean() >= 0.2
                reason = "overlap of measured station bearings"
            elif code in historical:
                matched = r["name"].split("_")[0] in historical[code]
                reason = "regional bearing from the archived station map; membership unavailable"
            elif code in bp_params.FIXED_ARRAY_CENTERS:
                az = bp_stack.dist_az(ev["lat"], ev["lon"], *bp_params.FIXED_ARRAY_CENTERS[code])[1]
                matched = abs((az - r["az_center"] + 180) % 360 - 180) <= bp_params.AZ_HALFWIDTH
                reason = "nominal regional bearing; archived aperture unavailable"
            else:
                continue
            if matched:
                result.append((code, r["name"], reason))
    return result


def station_points(ax, ev, stations, selected, marker, color, label):
    """Draw original map symbols from station coordinates in an azimuthal projection."""
    coordinates = np.asarray([stations[key] for key in sorted(selected) if np.isfinite(stations[key]).all()])
    if not len(coordinates):
        return
    dist, az = bp_stack.dist_az(ev["lat"], ev["lon"], coordinates[:, 0], coordinates[:, 1])
    az = np.radians(az)
    ax.scatter(dist*np.sin(az), dist*np.cos(az), marker=marker, s=19, fc=color, ec="white",
               lw=0.35, label=label, zorder=4)


def compare(event_dir, archive):
    state = json.loads((event_dir / "render-state.json").read_text())
    ev, par, arrays = state["ev"], state["par"], state["arrays"]
    files = {
        official_array(p): p for p in archive.glob("*PeakAmps*.txt") if official_array(p)
    }
    if not archive.is_dir():
        raise FileNotFoundError(archive)
    offers = pairs(arrays, files, ev, event_dir, archive)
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
    for code, name, pairing in offers:
        res = next(r for r in arrays if r["name"] == name)
        local = read_station_list(event_dir / ("stations_" + name + ".txt"))
        external = roster_for(archive, code)
        common = local.keys() & external.keys()
        if external:
            membership = ("same stations used" if local.keys() == external.keys() else
                          f"{len(common)} in both, {len(local)-len(common)} only here, {len(external)-len(common)} only at EarthScope")
        else:
            membership = "EarthScope did not publish a station list for this release. Station count and overlap are unknown."
        n_es = str(len(external)) if external else "unreported"
        station_table = bp_plots.event_filename(ev, f"station_membership_{code}_{name}.tsv")
        with (event_dir / station_table).open("w") as out:
            print("network_station\tlatitude\tlongitude\tthis_study\tearthscope", file=out)
            for station in sorted(local.keys() | external.keys()):
                lat, lon = local.get(station, external.get(station))
                present = str(int(station in external)) if external else "unknown"
                print(f"{station}\t{lat:.5f}\t{lon:.5f}\t{int(station in local)}\t{present}", file=out)
        # Both archives release the peak-power history as text. This also works
        # after the temporary plotting files have been discarded.
        history = np.atleast_2d(np.loadtxt(event_dir / peak_filename(ev, name, "root"), skiprows=1))
        tau = history[:, 0]
        _, _, lat, lon = bp_stack.make_grid(ev["lat"], ev["lon"], par["grid_hw"],
                                            par["grid_step"], par.get("grid_bounds_km"))
        d = dict(lat_vec=lat, lon_vec=lon)
        es = np.atleast_2d(np.loadtxt(files[code], skiprows=1))
        # The old and R2 text formats both place source time, latitude,
        # longitude and DataPeak in the first four columns.
        tes = es[:, 0] + offset
        y = es[:, 3] / max(es[:, 3])
        z = history[:, 3] / max(history[:, 3])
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
            bp_stack.dist_az(history[ii, 1], history[ii, 2], es[ie, 1], es[ie, 2])[0]
            * bp_stack.KM_PER_DEG
        )
        fig, axes = plt.subplots(
            2,
            2,
            figsize=(8, 6.8),
            layout="constrained",
            gridspec_kw={"height_ratios": [1, 1.1]},
        )
        figure_heading(fig,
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
        if external:
            station_points(ax, ev, local, local.keys() - common, "^", "#c64332", "Only this study")
            station_points(ax, ev, local, common, "o", "#694781", "Used by both")
        else:
            station_points(ax, ev, local, local.keys(), "^", "#c64332", "Stations used")
        ax.set_title(f"This study · N stations = {len(local)}", loc="left", fontsize=9)
        ax.legend(loc="lower left", frameon=False, fontsize=6)
        ax = axes[0, 1]
        if external:
            bp_plots.station_projection(ax, ev)
            station_points(ax, ev, external, external.keys() - common, "s", "#247781", "Only EarthScope")
            station_points(ax, ev, external, common, "o", "#694781", "Used by both")
            ax.legend(loc="lower left", fontsize=6, frameon=False)
            ax.set_title(f"EarthScope {code} · N stations = {n_es}", loc="left", fontsize=9)
            located = sum(np.isfinite(xy).all() for xy in external.values())
            if located < len(external):
                membership += f" Epoch coordinates are available for {located} of the {len(external)} archived stations."
        else:
            ax.axis("off")
            ax.set_title(f"EarthScope {code} · station coverage", loc="left", fontsize=9)
            ax.text(0.06, 0.68, "Station count unreported", fontsize=10, va="top", transform=ax.transAxes)
            ax.text(0.06, 0.50, "The archived release supplies peak powers\nand locations. It omits individual station IDs.\nStation overlap cannot be measured.",
                    fontsize=8, linespacing=1.6, va="top", transform=ax.transAxes)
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
        track = res["m_root"]
        ax.scatter(
            track["track_lon"],
            track["track_lat"],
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
            + " The station map is drawn from epoch coordinates. "
            "When EarthScope supplies a roster, colors distinguish common stations from stations used by one analysis. Peak locations are compared at common times relative to the catalog origin. "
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
                pairing,
                files[code].name,
                station_table,
            )
        )
    with (event_dir / "EarthScope-comparison.tsv").open("w") as f:
        print(
            "earthscope_array\tarray\tstations_this_study\tstations_earthscope\tmembership\tthis_peak_s\tearthscope_peak_s\tseparation_of_strongest_peaks_km\tcurve_cc\tearthscope_minus_catalog_origin_s\taperture_comparison\tearthscope_peak_file\tstation_membership_file",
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
