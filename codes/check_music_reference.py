#!/usr/bin/env python3
"""Compare Palu source positions using the station corrections saved with MUSICBP.

The original workspace preserves the final, aligned 0.5–1 Hz P seismograms.
Use those observations, station coordinates, travel times, sample indices and
map axes. Compare with the archived conventional 0.5–2 Hz location at every
window. The raw aligned broad-band array is absent from this workspace.
"""

from figure_titles import heading as figure_heading

import csv
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from music import source_maps, spectral_windows
from scipy.io import loadmat


def distance(latitude, longitude, station_latitude, station_longitude):
    """Great-circle distance in degrees on the sphere used by MUSICBP's distance22.m."""
    lat, slat = np.radians(latitude), np.radians(station_latitude)
    hav = (
        np.sin((lat - slat) / 2) ** 2
        + np.cos(lat)
        * np.cos(slat)
        * np.sin(np.radians(longitude - station_longitude) / 2) ** 2
    )
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(hav, 0, 1))))


def archive_time_reference(records, ev, travel, par):
    """Express the archive's P reference in seconds from the project's iasp91 P at each station.

    MUSICBP decimates each SAC record, advances it by ret.timeshift and starts
    its first window at MATLAB index ret.parr * sr. ret.t1 gives the first
    decimated sample relative to the SAC reference timestamp. SAC b gives the
    first native sample relative to that timestamp. A shared origin offset
    cancels in comparisons of relative station delays.
    """
    names = np.char.strip(par["nm"].astype(str))
    indices = np.full(len(records), -1, int)
    zero = np.full(len(records), np.nan)
    sr = par["sr"]
    first = int(par["parr"] * sr) - 1
    for i, r in enumerate(records):
        tr = r["tr"]
        matches = np.flatnonzero(
            (names == tr.stats.station)
            & (abs(par["r"][:, 0] - r["lon"]) < 0.001)
            & (abs(par["r"][:, 1] - r["lat"]) < 0.001)
        )
        # The archive omits channel and location codes. Two records share the
        # name and coordinates of CTAO; neither can identify this station's zero.
        if len(matches) != 1:
            continue
        j = indices[i] = matches[0]
        pred = ev["time"] + np.interp(r["dist"], *travel)
        first_sample = par["t1"][j] - float(tr.stats.sac.b)
        zero[i] = (
            tr.stats.starttime - pred + first_sample + par["timeshift"][j] + first / sr
        )
    return indices, zero


def archived_maps(source, saved, times, stations=slice(None)):
    """Image the saved, aligned records on the authors' grid and sample clock."""
    par = saved["ret"]
    rate, width, p = par["sr"], par["win"], par["parr"]
    receiver_lon, receiver_lat = par["r"][stations].T
    epicentral = distance(par["lat0"], par["lon0"], receiver_lat, receiver_lon)
    if not np.all((epicentral >= 30) & (epicentral <= 90)):
        raise ValueError(
            "Archived station set extends outside the permitted direct-P aperture"
        )
    table = loadmat(source / "Ptimesdepth.mat", simplify_cells=True)
    (depth,) = np.flatnonzero(table["dep"] == par["dep0"])
    travel = table["Ptt"][depth]
    glat, glon = np.meshgrid(saved["ux"], saved["uy"], indexing="ij")
    glat, glon = glat.ravel(), glon.ravel()
    path = distance(glat[:, None], glon[:, None], receiver_lat, receiver_lon)
    delays = np.interp(path, table["dis"], travel) - np.interp(
        epicentral, table["dis"], travel
    )
    # MATLAB's time*rate is a one-based sample index. Its scale window includes
    # both endpoints. Dividing each record by its own standard deviation follows
    # the normalization in runteleBPmusic.m.
    traces = par["x"][stations]
    scaled = (
        traces / traces[:, p * rate - 1 : (p + 30) * rate].std(axis=1, ddof=1)[:, None]
    )
    spectra = []
    for start in times:
        first = (start + p) * rate - 1
        freq, x = spectral_windows(
            scaled[:, first : first + width * rate], rate, (0.5, 1.0)
        )
        spectra.append(x)
    music, conventional = source_maps(spectra, freq, delays)
    return glat, glon, delays, music, conventional


def compare(source, out):
    """Locate the strongest source in each of the twenty archived windows."""
    saved = loadmat(source / "movieBP.mat", simplify_cells=True,
                    variable_names=["ret", "ux", "uy", "t", "bux", "buy"])
    par = saved["ret"]
    times = np.asarray(saved["t"], dtype=int)
    glat, glon, delays, music, conventional = archived_maps(source, saved, times)
    receiver_lon, receiver_lat = par["r"].T
    epicentral = distance(par["lat0"], par["lon0"], receiver_lat, receiver_lon)
    n_stations = len({n.strip() for n in par["nm"]})
    out.mkdir(parents=True, exist_ok=True)
    with (out / "Palu_archived_alignment.tsv").open("w") as f:
        record = csv.writer(f, delimiter="\t", lineterminator="\n")
        record.writerow(
            [
                "aligned_window_start_s",
                "method",
                "stations",
                "records",
                "latitude_deg",
                "longitude_deg",
                "archive_conventional_latitude_deg",
                "archive_conventional_longitude_deg",
                "separation_km",
                "estimated_source_window_start_s",
            ]
        )
        for j, start in enumerate(times):
            ref_lat, ref_lon = saved["bux"][j, 0], saved["buy"][j, 0]
            for name, field in (("MUSIC", music), ("conventional", conventional)):
                i = np.argmax(field[j])
                shift = distance(glat[i], glon[i], ref_lat, ref_lon) * 111.195
                record.writerow(
                    [
                        start,
                        name,
                        n_stations,
                        len(par["r"]),
                        f"{glat[i]:.5f}",
                        f"{glon[i]:.5f}",
                        f"{ref_lat:.5f}",
                        f"{ref_lon:.5f}",
                        f"{shift:.2f}",
                        f"{start - delays[i].mean():.3f}",
                    ]
                )
    with (out / "Palu_archived_stations.tsv").open("w") as f:
        record = csv.writer(f, delimiter="\t", lineterminator="\n")
        record.writerow(
            [
                "station_in_archive",
                "latitude_deg",
                "longitude_deg",
                "epicentral_distance_deg",
            ]
        )
        for code, lat, lon, delta in zip(
            par["nm"], receiver_lat, receiver_lon, epicentral, strict=True
        ):
            record.writerow([code.strip(), f"{lat:.5f}", f"{lon:.5f}", f"{delta:.3f}"])

    plot_comparison(out, saved, glat, glon, music, conventional)


def plot_comparison(out, saved, glat, glon, music, conventional):
    """Compare locations at exactly the same starts, including each discrepant window."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from bp_plots import array_arrow, draw_base
    from bp_stack import dist_az
    from run_MUSIC import save

    fig, (ax, residual) = plt.subplots(
        1, 2, figsize=(7.6, 5.3), gridspec_kw={"width_ratios": (1, 1.3)}
    )
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.35, top=0.85, wspace=0.31)
    figure_heading(fig,
        "2018-09-28 M7.5 Palu, Indonesia   ·   Published alignment\n50 archived records   ·   N stations = 49",
        y=0.975,
    )
    ax.set_title("Peak locations", fontsize=10)
    par = saved["ret"]
    ev = dict(lat=par["lat0"], lon=par["lon0"])
    draw_base(ax, dict(lat_vec=saved["ux"], lon_vec=saved["uy"]), ev, scale=False)
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    center = xmin + 0.5 * (xmax - xmin)
    ybar = ymin + 0.06 * (ymax - ymin)
    half_width = 10 / (111.195 * np.cos(np.radians(ev["lat"])))
    ax.plot(
        [center - half_width, center + half_width], [ybar, ybar], color="black", lw=1.7
    )
    ax.text(
        center,
        ybar + 0.02 * (ymax - ymin),
        "20 km",
        ha="center",
        va="bottom",
        fontsize=7,
    )
    _, az = dist_az(ev["lat"], ev["lon"], par["r"][:, 1], par["r"][:, 0])
    mean_az = np.angle(np.mean(np.exp(1j * np.radians(az))), deg=True) % 360
    array_arrow(ax, mean_az, label="AU")
    ref_lat, ref_lon = saved["bux"][:, 0], saved["buy"][:, 0]
    ax.plot(ref_lon, ref_lat, "k.-", lw=0.8, ms=4, label="Published conventional")
    for field, name, color, marker in [
        (music, "MUSIC", "#176e83", "o"),
        (conventional, "Spectral conventional", "#a43d35", "x"),
    ]:
        peaks = np.argmax(field, axis=1)
        ys, xs = glat[peaks], glon[peaks]
        ax.plot(
            xs,
            ys,
            ls="none",
            marker=marker,
            mfc="none",
            mec=color,
            mew=0.9,
            ms=5,
            label=name,
        )
        residual.plot(
            saved["t"],
            distance(ys, xs, ref_lat, ref_lon) * 111.195,
            color=color,
            marker=marker,
            mfc="none",
            lw=0.9,
            ms=4,
        )
    residual.set(
        title="Distance from published maximum",
        xlabel="Start of aligned P window (s)",
        ylabel="Great-circle distance (km)",
        xlim=(0.6, 20.4),
        ylim=(0, 40),
        xticks=[1, 5, 10, 15, 20],
    )
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="center",
        bbox_to_anchor=(0.53, 0.215),
        ncol=3,
        frameon=False,
        fontsize=8,
    )
    caption = (
        "M7.5 Palu, Indonesia. Each symbol represents a ten-second window for the same "
        "50 archived records at 49 named stations and their published P alignment. The black line follows the published "
        "0.5–2 Hz conventional maxima. Open circles and crosses use the archived 0.5–1 Hz "
        "alignment records. Separations compare maxima at identical window starts."
    )
    save(fig, out / "Palu_MUSIC_archived_alignment", caption, 0.15)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument(
        "source", type=Path, help="Code directory of the pinned MUSICBP release"
    )
    p.add_argument("out", type=Path, help="Directory for the window and station tables")
    args = p.parse_args()
    compare(args.source, args.out)
