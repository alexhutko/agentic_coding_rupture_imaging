#!/usr/bin/env python3
"""Test MUSIC on independent continental arrays for the Gorkha and Tohoku earthquakes.

Read only the accepted, polarity-corrected vertical seismograms from a catalog
run. Align to each array's observed first P. Image ten-second windows on the
same 2 km grid in each array and retain the peak table, record section and movie.
"""

from figure_titles import heading as figure_heading

import argparse
import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from station_colors import STATION_CMAP
import numpy as np
from scipy import signal
from obspy import UTCDateTime

import bp_plots
import bp_stack
import imaging_options
import sebp
from music import source_maps
from compare_imaging import spectral_fields
from compare_first_p import select_first_p
from p_wave_sections import (
    catalog_records,
    correlation_comb,
    normalize_rows,
    shifted_records,
)
from run_MUSIC import write_table

CASES = {
    "Gorkha": (
        "2015_04_25_M7.8_Bharatpur_Nepal_us20002926",
        ("EU_az315", "AK_az035"),
        (-180, 180, -140, 140),
        70,
        1,
    ),
    "Tohoku": (
        "2011_03_11_M9.1_Tohoku_official20110311054624120_30",
        ("NA_az040", "EU_az330"),
        (-320, 320, -350, 350),
        160,
        1,
    ),
}


def raw_observations(event, array, ev, par):
    """Read accepted records from temporary plot data or rebuild from MiniSEED and StationXML."""
    archive = event / Path(array["npz"]).name
    if archive.is_file():
        with np.load(archive) as z:
            d = {
                k: z[k]
                for k in (
                    "used_id",
                    "used_lat",
                    "used_lon",
                    "used_shift",
                    "tr_dt",
                    "tr_t0",
                    "tr_bb",
                )
            }
    else:
        d = catalog_records(event, array, ev, par, full_record=True)
    dt = float(d["tr_dt"])
    broad = signal.resample_poly(d["tr_bb"], 1, round(1 / dt / 10), axis=-1)
    traces = bp_stack.bandpass(broad, 0.1, 0.5, 1.0)
    return (
        d["used_id"].astype(str),
        d["used_lat"],
        d["used_lon"],
        d["used_shift"] + float(array["first_P_s"]),
        float(d["tr_t0"]),
        traces,
    )


def summarize_maps(
    out, ev, region, prefix, glat, glon, lat, lon, delays, centers, music, beam, weights=None
):
    """Tabulate peak coordinates and correct each window for mean differential P time."""
    spectra = (music, beam)
    rows = []
    y0, x0 = ev["lat"], ev["lon"]
    for method, maps in zip(("MUSIC", "conventional"), spectra):
        for j, values in enumerate(maps):
            i = np.nanargmax(values)
            y, x = np.unravel_index(i, (len(lat), len(lon)))
            east, north = bp_stack.local_km(
                y0, x0, np.array([glat[i]]), np.array([glon[i]])
            )
            rows.append(
                [
                    method,
                    centers[j] + np.mean(delays[i]),
                    centers[j],
                    glat[i],
                    glon[i],
                    float(east[0]),
                    float(north[0]),
                    values[i],
                    beam[j, i] / np.nanmax(beam),
                    y in (0, len(lat) - 1) or x in (0, len(lon) - 1),
                ]
            )
    write_table(
        out / (prefix + "_peaks.tsv"),
        [
            "method",
            "aligned_center_s",
            "source_center_s",
            "latitude",
            "longitude",
            "east_km",
            "north_km",
            "peak",
            "relative_conventional_power_at_peak",
            "grid_edge",
        ],
        rows,
    )
    return [r for r in rows if r[0] == "MUSIC"]


def movie(out, prefix, ev, region, n, lat, lon, az, centers, maps, rows):
    """Display each MUSIC map with a common legend and source-time label; bookend with the integrated image."""
    fig, ax = plt.subplots(figsize=(5.2, 5.35), dpi=110)
    fig.subplots_adjust(left=0.15, right=0.93, top=0.83, bottom=0.20)
    figure_heading(fig,
        f"{str(ev['time'])[:10]}   M{ev['mag']:.1f} {ev['place']}  ·  {region}\nMUSIC   ·   N stations = {n}   ·   0.5–1 Hz",
        y=0.98,
        fontsize=11,
    )
    grid = dict(lat_vec=lat, lon_vec=lon)

    def contrast(v):
        v = v - np.nanmin(v)
        return (v / max(np.nanmax(v), 1e-15)).reshape(len(lat), len(lon))

    integrated = np.nansum(maps - np.nanmin(maps, axis=1)[:, None], axis=0)
    im = bp_plots.draw_image(ax, np.ma.masked_invalid(contrast(integrated)), grid)
    bp_plots.draw_base(ax, grid, ev, scale=True)
    bp_plots.array_arrow(ax, az, label="")
    (mark,) = ax.plot(
        [], [], marker="o", ls="none", mfc="none", mec="black", ms=7, zorder=10
    )
    bar = fig.colorbar(
        im, cax=fig.add_axes([0.25, 0.098, 0.5, 0.018]), orientation="horizontal"
    )
    bar.set_label("MUSIC above map minimum / map range", fontsize=8)
    fig.text(
        0.05,
        0.013,
        "The arrow points toward the array. The circle marks the MUSIC peak.",
        fontsize=7,
    )
    w, h = fig.canvas.get_width_height()
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{w}x{h}",
        "-framerate",
        "3",
        "-i",
        "-",
        "-vf",
        "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        str(out / (prefix + ".mp4")),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for j in [None, *range(len(centers)), None]:
            if j is None:
                im.set_data(contrast(integrated))
                mark.set_data([], [])
                ax.set_title("Time-integrated MUSIC", fontsize=9)
            else:
                im.set_data(contrast(maps[j]))
                v = rows[j]
                mark.set_data([v[4]], [v[3]])
                mark.set_marker("o" if v[8] >= 0.2 else ".")
                ax.set_title(
                    f"Time after origin  {centers[j]:g} s",
                    fontsize=9,
                )
            fig.canvas.draw()
            frame = np.ascontiguousarray(
                np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
            ).tobytes()
            encoder.stdin.write(frame)
        encoder.stdin.close()
        code = encoder.wait()
        if code:
            raise RuntimeError(f"Movie encoder exited {code}")
    plt.close(fig)


def run(name, code, root, out, options=None):
    key, arrays, bounds, last, step = CASES[name]
    event = root / "results/backprojection" / key
    state = json.loads((event / "render-state.json").read_text())
    ev = dict(state["ev"])
    ev["id"] = key
    ev["time"] = UTCDateTime(ev["time"])
    ev["place"] = "Gorkha, Nepal" if name == "Gorkha" else "Tohoku, Japan"
    a = next(v for v in state["arrays"] if v["name"] == code)
    region = bp_plots.array_name(code)
    out.mkdir(parents=True, exist_ok=True)
    prefix = name + "_MUSIC_" + code
    station, slat, slon, shift, t0, tr = raw_observations(event, a, ev, state["par"])
    rate = 10.0
    dt = 1 / rate
    from bp_data import spaced_stations
    import bp_params
    shift, cc, snr, keep, diagnostics = select_first_p(tr, t0, dt, shift, (0.5, 1.0))
    keep = spaced_stations(slat, slon, station, keep, cc, snr, bp_params.MIN_STATION_SPACING_KM)
    station, slat, slon, shift, tr, cc = (v[keep] for v in (station,slat,slon,shift,tr,cc))
    secs = np.arange(-10, last + 6 + dt / 2, dt)
    if min(secs) + min(shift) < t0 or max(secs) + max(shift) > t0 + dt * (
        tr.shape[1] - 1
    ):
        raise ValueError("Incomplete common time interval")
    aligned = shifted_records(tr, t0, dt, shift, secs)
    options = options or {
        "normalization": "std",
        "station_weights": "equal",
        "weight_radius_km": 250,
    }
    norm = options["normalization"]
    bounds_norm = (0.0, 30.0) if norm == "std" else (-5.0, a["norm_win_end"])
    if norm == "std":
        divisor = aligned[:, (secs >= 0) & (secs < 30)].std(axis=1)
    else:
        divisor = imaging_options.scales(tr, t0, dt, shift, *bounds_norm, norm)
    if np.any(divisor <= 0) or not np.isfinite(divisor).all():
        raise ValueError("Invalid amplitude for trace normalization")
    aligned /= divisor[:, None]
    weights = imaging_options.weights_for(
        station,
        slat,
        slon,
        options["station_weights"],
        options["weight_radius_km"],
        options.get("weight_file"),
    )
    dist, sta_az = bp_stack.dist_az(ev["lat"], ev["lon"], slat, slon)
    write_table(
        out / (prefix + "_stations.tsv"),
        [
            "station",
            "latitude",
            "longitude",
            "distance_deg",
            "azimuth_deg",
            "shift_from_predicted_P_s",
            "first_P_CCC",
            "amplitude_divisor",
            "station_weight",
        ],
        zip(station, slat, slon, dist, sta_az, shift, cc, divisor, weights, strict=True),
    )
    glat, glon, lat, lon = bp_stack.make_grid(
        ev["lat"], ev["lon"], 3.0, 2.0 / bp_stack.KM_PER_DEG, bounds
    )
    table = bp_stack.tt_table(ev["depth"], cache_dir=root / "data/backprojection" / key)
    delays = bp_stack.time_shifts(glat, glon, slat, slon, ev["lat"], ev["lon"], *table)[
        0
    ]
    sebp.apply_table(delays, glat, glon, ev, code, station, options.get("sebp_table"))
    centers = np.arange(-10, last + .1, step)
    # Make every intermediate frame a map at the same source time at every
    # grid point. The fixed first-P windows precede conversion to this clock.
    mean_delay = np.mean(delays, axis=1)
    valid = np.isfinite(mean_delay)
    (beam, music), freq = spectral_fields(
        tr / divisor[:, None], t0, dt, shift, weights, delays, centers,
        (0.5, 1.), 10., 1., mean_delay, valid
    )
    rows = summarize_maps(
        out, ev, region, prefix, glat, glon, lat, lon, delays, centers, music, beam, weights
    )
    # A delayed copy of one pulse at every station should return to its injection
    # cell. The conventional half-power area describes the geometrical focusing.
    arf = []
    for east, north in [(0, 0), (80, 0)]:
        j = np.argmin(
            (glat - ev["lat"] - north / 111.195) ** 2
            + ((glon - ev["lon"]) * np.cos(np.radians(ev["lat"])) - east / 111.195) ** 2
        )
        synthetic = np.exp(-2j * np.pi * freq[:, None] * delays[j][None, :])[:, :, None]
        mm, bb = source_maps([synthetic], freq, delays, station_weights=weights)
        i = np.nanargmax(mm[0])
        de, dn = bp_stack.local_km(glat[j], glon[j], glat[i], glon[i])
        arf.append(
            [
                east,
                north,
                glat[j],
                glon[j],
                glat[i],
                glon[i],
                float(np.hypot(de, dn)),
                4 * int(np.sum(bb[0] >= np.nanmax(bb[0]) * 0.5)),
            ]
        )
    write_table(
        out / (prefix + "_point_sources.tsv"),
        [
            "east_km",
            "north_km",
            "injected_lat",
            "injected_lon",
            "recovered_lat",
            "recovered_lon",
            "error_km",
            "conventional_half_power_area_km2",
        ],
        arf,
    )
    az = np.angle(np.exp(1j * np.radians(sta_az)).mean(), deg=True) % 360
    movie(out, prefix, ev, region, len(station), lat, lon, az, centers, music, rows)
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(7, 4.0), gridspec_kw={"width_ratios": [1, 1.15]}
    )
    fig.subplots_adjust(left=0.07, right=0.94, bottom=0.18, top=0.83, wspace=0.24)
    figure_heading(fig,
        f"{str(ev['time'])[:10]}   M{ev['mag']:.1f} {ev['place']}  ·  {region}\nN stations = {len(station)}   ·   0.5–1 Hz",
        y=0.98,
        fontsize=11,
    )
    bp_plots.station_projection(ax, ev)
    rad = np.radians(sta_az)
    dots = ax.scatter(dist*np.sin(rad), dist*np.cos(rad), c=cc, vmin=cc.min(), vmax=1,
                      cmap=STATION_CMAP, marker="^", s=12, edgecolors=".3", linewidths=.2, zorder=4)
    bar = fig.colorbar(dots, ax=ax, orientation="horizontal", pad=.015, shrink=.75, fraction=.05)
    bar.set_label("First-P CCC", fontsize=7)
    bar.ax.tick_params(labelsize=6)
    bx.axvspan(diagnostics[0], diagnostics[1], color="#8ab1af", alpha=.15)
    ax.set_title("Accepted stations", fontsize=9)
    ids = correlation_comb(cc, 10)
    use = (secs >= -5) & (secs <= 30)
    w = normalize_rows(aligned[ids][:, use])
    for k, (i, cut) in enumerate(zip(ids, w, strict=True)):
        bx.plot(secs[use], k + 0.68 * cut, c=".2", lw=0.65)
        bx.text(
            1.015,
            k,
            f"{cc[i]:.2f}",
            transform=bx.get_yaxis_transform(),
            va="center",
            fontsize=6.5,
        )
    bx.set(
        xlim=(-5, 30),
        ylim=(-1, len(ids)),
        xlabel="Time from shifted first P (s)",
        yticks=range(len(ids)),
    )
    bx.set_yticklabels([station[i].split(".")[1] for i in ids], fontsize=6.5)
    bx.set_title("MCCC-shifted vertical P seismograms", fontsize=9)
    cap = "Traces shown span the accepted range of first-P stack CCC, printed at right."
    fig.text(0.05, 0.03, cap, fontsize=7)
    fig.savefig(out / (prefix + "_data.png"), dpi=190)
    fig.savefig(out / (prefix + "_data.pdf"))
    plt.close(fig)
    print(name, code, len(station), "stations", len(centers), "windows", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", choices=CASES)
    p.add_argument("array")
    p.add_argument("project", type=Path)
    p.add_argument("out", type=Path)
    imaging_options.add_options(p, "bp")
    a = p.parse_args()
    run(a.event, a.array, a.project, a.out, imaging_options.settings(a))
