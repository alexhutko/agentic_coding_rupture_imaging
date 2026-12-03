#!/usr/bin/env python3
"""Evaluate MUSIC on the published Palu and Tohoku arrays, using the catalog source grid.

This reference driver uses local SAC records from the MUSICBP tutorial by Meng, Bao and Feng.
Choose the earthquake and an output directory. The two windows are measured in
seconds from the aligned hypocentral P. Each reported peak also has a source-time
interval corrected for the mean differential P travel time to that location.
"""

from argparse import ArgumentParser
from pathlib import Path
import csv
import time

import numpy as np
from obspy import UTCDateTime, read
from scipy.signal import detrend
from scipy.signal.windows import tukey

import bp_align
from bp_data import spaced_stations
import bp_params
import bp_plots
import bp_stack
from music import spectral_windows, source_maps

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "Palu": ("PaluAUData", "Australia", (0, 20)),
    "Tohoku": ("TohokuTAData", "North America", (0, 60)),
}


def write_table(path, names, rows):
    with path.open("w") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(names)
        out.writerows(rows)


def station_windows(directory, ev, travel, intervals, band):
    """Put each SAC vertical on time from predicted P, then check SNR and P coherence."""
    rows = []
    for p in sorted(directory.iterdir()):
        if ".SAC" not in p.name.upper() or not p.is_file():
            continue
        tr = read(str(p), format="SAC")[0]
        if tr.stats.channel not in ("BHZ", "HHZ"):
            continue
        la, lo = map(float, (tr.stats.sac.stla, tr.stats.sac.stlo))
        distance, az = bp_stack.dist_az(ev["lat"], ev["lon"], la, lo)
        rows.append(
            dict(
                tr=tr,
                sid=tr.id,
                lat=la,
                lon=lo,
                dist=float(distance),
                az=float(az),
                reason="outside 30–90 degrees",
                file=p.name,
            )
        )
    # The authors' SAC files include multiple components/locations at some sites.
    # Prefer HHZ and select only one qualifying vertical at each network.station.
    rate = 40.0
    dt = 1 / rate
    seconds = np.arange(-35.0, max(90.0, max(intervals) + 22.0), dt)
    selected = []
    used_sites = set()
    for row in sorted(
        rows,
        key=lambda r: (
            r["tr"].stats.channel != "HHZ",
            r["tr"].stats.location,
            r["sid"],
        ),
    ):
        tr = row["tr"]
        if not 30 <= row["dist"] <= 90:
            continue
        site = (tr.stats.network, tr.stats.station)
        if site in used_sites:
            row["reason"] = "duplicate station"
            continue
        pred = float(np.interp(row["dist"], *travel))
        start = tr.stats.starttime - (ev["time"] + pred)
        native = start + np.arange(tr.stats.npts) * tr.stats.delta
        wave = tr.data.astype(float)
        if (
            native[0] > seconds[0]
            or native[-1] < seconds[-1]
            or not np.isfinite(wave).all()
            or np.ptp(wave) == 0
        ):
            row["reason"] = "incomplete common P window or invalid samples"
            continue
        wave = detrend(wave) * tukey(len(wave), 0.06)
        # Filter the full native trace before interpolation; both high corners
        # are well below the common 40 Hz Nyquist frequency.
        for key, corners in (
            ("low", (0.05, 0.25)),
            ("band", band),
            ("broad", (0.02, 2.0)),
        ):
            filtered = bp_stack.bandpass(wave, tr.stats.delta, *corners)
            row[key] = np.interp(seconds, native, filtered)
        noise = np.max(np.abs(row["band"][(seconds >= -30) & (seconds < -10)]))
        signal = np.max(np.abs(row["band"][(seconds >= -5) & (seconds < 35)]))
        row["snr"] = signal / noise if noise > 0 else 0.0
        if row["snr"] < bp_params.SNR_MIN:
            row["reason"] = "low SNR"
            continue
        used_sites.add(site)
        selected.append(row)

    def array(k):
        return np.asarray([r[k] for r in selected])

    if len(selected) < 4:
        raise ValueError("Fewer than four eligible station records")
    par = bp_params.event_parameters(ev)
    par.update(fmin=band[0], fmax=band[1], ccmin=0.55, xc_maxlag=4.0)
    ok = np.ones(len(selected), bool)
    align = bp_align.align_array(
        array("low"), array("band"), seconds[0], dt, ok, par, False
    )
    shift, keep, _, onset = bp_align.check_first_arrivals(
        array("broad"),
        seconds[0],
        dt,
        align["shift"],
        align["pol"],
        align["keep"].copy(),
    )
    cc = bp_align.correlation_with_p_stack(
        array("band"), seconds[0], dt, shift, align["pol"], keep, onset
    )
    coherent = keep & (cc >= 0.55)
    passed = spaced_stations(
        array("lat"),
        array("lon"),
        array("sid"),
        coherent,
        cc,
        array("snr"),
        bp_params.MIN_STATION_SPACING_KM,
    )
    for i, r in enumerate(selected):
        if not align["keep"][i]:
            reason = align["reason"][i]
        elif not keep[i]:
            reason = "broadband first-P arrival check"
        elif not coherent[i]:
            reason = "correlation with the leave-one-out P stack below 0.55"
        elif not passed[i]:
            reason = "within 10 km of a better-correlated station"
        else:
            reason = "accepted"
        r.update(shift=shift[i], cc=cc[i], reason=reason)
    kept = [r for i, r in enumerate(selected) if passed[i]]
    if len(kept) < 4:
        raise ValueError(f"Only {len(kept)} stations passed the first-P checks")
    aligned = np.array(
        [np.interp(seconds + r["shift"], seconds, r["band"]) for r in kept]
    )
    scales = aligned[:, (seconds >= 0) & (seconds < 30)].std(axis=1)
    return rows, kept, seconds, aligned / scales[:, None], rate


def figures(
    out,
    name,
    region,
    ev,
    kept,
    t,
    aligned,
    axes,
    intervals,
    width,
    band,
    maps,
    archived_peak,
):
    """Plot both methods on common geographic axes and show the actual P observations."""
    import matplotlib.pyplot as plt

    lat, lon = axes
    d = dict(lat_vec=lat, lon_vec=lon)
    az = (
        np.angle(np.mean(np.exp(1j * np.radians([r["az"] for r in kept]))), deg=True)
        % 360
    )
    fig, axs = plt.subplots(2, 2, figsize=(7.1, 7.5))
    fig.subplots_adjust(
        left=0.105, right=0.985, top=0.875, bottom=0.235, wspace=0.15, hspace=0.26
    )
    tname = f"M{ev['mag']:.1f} {ev['place']}  ·  {region}"
    fig.suptitle(
        tname + f"\nN stations = {len(kept)}   ·   {band[0]:g}–{band[1]:g} Hz", y=0.985
    )
    for col, (method, field) in enumerate(
        zip(("MUSIC pseudospectrum", "Conventional beam power"), maps)
    ):
        for j, start in enumerate(intervals):
            ax = axs[j, col]
            image = field[j].reshape(len(lat), len(lon))
            low, high = np.nanmin(image), np.nanmax(image)
            contrast = (image - low) / (high - low)
            im = bp_plots.draw_image(ax, np.ma.masked_invalid(contrast), d)
            bp_plots.draw_base(ax, d, ev, scale=(j == 1 and col == 1))
            bp_plots.array_arrow(ax, az)
            y, x = np.unravel_index(np.nanargmax(image), image.shape)
            ax.plot(
                lon[x],
                lat[y],
                marker="o",
                mfc="none",
                mec="black",
                mew=1.1,
                ms=7,
                zorder=9,
            )
            if archived_peak and start == archived_peak["window"]:
                ax.plot(
                    archived_peak["lon"],
                    archived_peak["lat"],
                    marker="D",
                    ms=5,
                    mfc="white",
                    mec="#00766e",
                    mew=1.2,
                    zorder=10,
                )
            ax.set_title(f"{method}   ·   {start:g}–{start + width:g} s", fontsize=9)
            if col:
                ax.set_ylabel("")
            if not j:
                ax.set_xlabel("")
    cb = fig.colorbar(
        im, cax=fig.add_axes([0.27, 0.155, 0.49, 0.014]), orientation="horizontal"
    )
    cb.set_label("Fraction of peak above the map minimum")
    caption = f"{tname}. N stations = {len(kept)}, {band[0]:g}–{band[1]:g} Hz. Circles mark the maxima, the star the epicenter and the arrow the array. The panels use the same stations and ten-second windows measured from aligned hypocentral P. Colors span the minimum to the maximum in each map."
    if archived_peak:
        caption += " Diamonds mark the archived 50-station conventional maximum for the 20–30 s window at 0.5–2 Hz."
    save(fig, out / (name + "_MUSIC_source_windows"), caption, 0.096)
    fig, (ax, trace) = plt.subplots(
        1, 2, figsize=(7.4, 4.8), gridspec_kw={"width_ratios": (1, 1.2)}
    )
    fig.subplots_adjust(left=0.055, right=0.97, top=0.82, bottom=0.24, wspace=0.30)
    fig.suptitle(
        tname + f"\nN stations = {len(kept)}   ·   {band[0]:g}–{band[1]:g} Hz", y=0.98
    )
    bp_plots.station_projection(ax, ev)
    dist = np.array([r["dist"] for r in kept])
    angles = np.radians([r["az"] for r in kept])
    ax.scatter(
        dist * np.sin(angles),
        dist * np.cos(angles),
        marker="^",
        s=17,
        c="#ad3039",
        edgecolors="white",
        linewidths=0.4,
    )
    ax.set_title("Stations used", fontsize=10)
    view = (t >= -5) & (t <= 30)
    order = np.argsort(dist)
    # Offset successive traces evenly and label their range, so neighboring
    # stations remain legible in the dense North American array.
    shown = order[np.linspace(0, len(order) - 1, min(len(order), 30), dtype=int)]
    for j, i in enumerate(shown):
        w = aligned[i, view]
        trace.plot(t[view], j + 0.9 * w / max(abs(w)), color=".14", lw=0.4)
    trace.set(
        xlim=(-5, 30),
        ylim=(-1, len(shown)),
        xlabel="Time from MCCC-shifted P (s)",
        ylabel="Stations in order of epicentral distance",
    )
    trace.set_yticks([0, len(shown) - 1], [f"{min(dist):.1f}°", f"{max(dist):.1f}°"])
    trace.set_title("MCCC-shifted P seismograms", fontsize=10)
    caption = f"{tname}. Triangles mark all {len(kept)} accepted stations. Circles lie 30°, 60° and 90° from the epicenter. P seismograms are shifted by their station corrections and normalized by peak amplitude in the displayed window."
    if len(shown) < len(kept):
        caption += f" The section displays {len(shown)} of {len(kept)} stations, sampled in order of distance."
    save(fig, out / (name + "_MUSIC_stations_and_P"), caption, 0.125)


def figure_credits(stem):
    """Identify the source of the plotted records and the status of the Palu reduction."""
    if stem == "Palu_MUSIC_archived_alignment":
        return ("Aligned records and conventional source positions from the MUSICBP Palu example.",
                "Meng, Bao and Feng (software and archive). Bao et al. (2019), doi:10.1038/s41561-018-0297-z.")
    if stem.startswith("Palu_"):
        return ("First-P alignment under review. Both Palu source windows are withdrawn from interpretation.",
                "P records from AU and S1, distributed in MUSICBP by Meng, Bao and Feng.")
    return ("P records from the USArray Transportable Array and the United States National Seismic Network.",
            "SAC files from MUSICBP by Meng, Bao and Feng. Meng et al. (2011), doi:10.1029/2011GL048118.")


def save(fig, base, caption, y):
    """Extend the figure below the caption so credits stay with the downloadable artwork."""
    import matplotlib.pyplot as plt
    from matplotlib.transforms import Bbox
    from textwrap import fill

    fig.text(0.055, y, fill(caption, 108), ha="left", va="top", fontsize=7.4)
    width, height = fig.get_size_inches()
    credits = figure_credits(base.name)
    footer_inches = 0.35
    for line, depth in zip(credits, (0.07, 0.21)):
        fig.text(0.055, -depth / height, line, va="top", fontsize=7.1)
    page = Bbox.from_bounds(0, -footer_inches, width, height + footer_inches)
    fig.savefig(base.with_suffix(".png"), dpi=260, bbox_inches=page)
    fig.savefig(base.with_suffix(".pdf"), bbox_inches=page)
    base.with_suffix(".txt").write_text(fill(caption, 88) + "\n\n" + "\n".join(credits) + "\n")
    plt.close(fig)


def run(args):
    clock = time.monotonic()
    src, region, intervals = CASES[args.event]
    base = args.source or next((ROOT.parent / "data/sources/musicbp").glob("*/code"))
    with (ROOT / "catalog/events.csv").open() as f:
        row = next(
            r for r in csv.DictReader(f) if r["reference"].lower() == args.event.lower()
        )
    ev = dict(
        time=UTCDateTime(row["utc"]),
        lat=float(row["lat"]),
        lon=float(row["lon"]),
        mag=float(row["mag"]),
        depth=float(row["depth_km"]),
        place="Palu, Indonesia" if args.event == "Palu" else "Tohoku, Japan",
    )
    directory = ROOT.parent / "data/backprojection" / row["event_name"]
    tab = bp_stack.tt_table(ev["depth"], cache_dir=directory)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    band = (0.25, 1.0)
    rows, kept, t, aligned, rate = station_windows(base / src, ev, tab, intervals, band)
    print(args.event, "accepted", len(kept), "of", len(rows), "SAC files", flush=True)
    names = ["sid", "lat", "lon", "dist", "az", "snr", "cc", "shift", "reason", "file"]
    write_table(
        out / (args.event + "_MUSIC_stations.tsv"),
        names,
        [[r.get(k, "NA") for k in names] for r in rows],
    )
    par = bp_params.event_parameters(ev)
    bounds = par["grid_bounds_km"]
    if args.event == "Palu":
        # The 20–30 s maximum reached the southern edge of the standard M7.5 grid.
        # Extend the same 2 km grid south for both methods.
        half_width = par["grid_hw"] * bp_stack.KM_PER_DEG
        bounds = (-half_width, half_width, -320.0, half_width)
    glat, glon, lat, lon = bp_stack.make_grid(
        ev["lat"], ev["lon"], par["grid_hw"], par["grid_step"], bounds
    )
    delays = bp_stack.time_shifts(
        glat,
        glon,
        np.array([r["lat"] for r in kept]),
        np.array([r["lon"] for r in kept]),
        ev["lat"],
        ev["lon"],
        *tab,
    )[0]
    windows = []
    width = 10.0
    for begin in intervals:
        i = int(round((begin - t[0]) * rate))
        freq, x = spectral_windows(aligned[:, i : i + int(width * rate)], rate, band)
        windows.append(x)
    maps = source_maps(windows, freq, delays)
    archived_peak = None
    if args.event == "Palu":
        # The distributed workspace saves the conventional time-domain beam.
        # It contains Pm alone and the peak power equals Pm at that location.
        from scipy.io import loadmat

        stored = loadmat(
            base / "movieBP.mat",
            simplify_cells=True,
            variable_names=["t", "bux", "buy", "ret", "Power", "Pm", "Pw"],
        )
        archived_peak = dict(
            window=int(stored["t"][-1]),
            lat=stored["bux"][-1, 0],
            lon=stored["buy"][-1, 0],
        )
        if "Pw" in stored or not np.isclose(stored["Power"][-1, 0], stored["Pm"].max()):
            raise ValueError(
                "Unexpected Palu reference workspace; check the archived beam definition"
            )
    results = []
    for method, field in zip(("MUSIC", "conventional"), maps):
        for start, values in zip(intervals, field):
            peak = np.nanargmax(values)
            mean_delay = delays[peak].mean(dtype=float)
            iy, ix = np.unravel_index(peak, (len(lat), len(lon)))
            boundary = iy in (0, len(lat) - 1) or ix in (0, len(lon) - 1)
            results.append(
                [
                    method,
                    start,
                    start + width,
                    len(kept),
                    f"{glat[peak]:.5f}",
                    f"{glon[peak]:.5f}",
                    f"{np.nanmin(values):.7g}",
                    f"{values[peak]:.7g}",
                    f"{mean_delay:.3f}",
                    f"{start - mean_delay:.3f}",
                    f"{start + width - mean_delay:.3f}",
                    "yes" if boundary else "no",
                ]
            )
    write_table(
        out / (args.event + "_MUSIC_peaks.tsv"),
        [
            "method",
            "window_start_s",
            "window_end_s",
            "stations",
            "latitude_deg",
            "longitude_deg",
            "minimum",
            "maximum",
            "mean_differential_P_s",
            "estimated_source_window_start_s",
            "estimated_source_window_end_s",
            "on_grid_edge",
        ],
        results,
    )
    if archived_peak:
        selected = [r for r in results if r[1] == archived_peak["window"]]
        comparison = []
        for r in selected:
            delta, _ = bp_stack.dist_az(
                float(r[4]), float(r[5]), archived_peak["lat"], archived_peak["lon"]
            )
            comparison.append(
                [
                    r[0],
                    r[1],
                    r[3],
                    r[4],
                    r[5],
                    len(stored["ret"]["r"]),
                    f"{archived_peak['lat']:.5f}",
                    f"{archived_peak['lon']:.5f}",
                    f"{float(delta) * bp_stack.KM_PER_DEG:.1f}",
                ]
            )
        write_table(
            out / "Palu_archived_comparison.tsv",
            [
                "method",
                "aligned_window_start_s",
                "stations",
                "latitude_deg",
                "longitude_deg",
                "archive_stations",
                "archive_latitude_deg",
                "archive_longitude_deg",
                "separation_km",
            ],
            comparison,
        )
    figures(
        out,
        args.event,
        region,
        ev,
        kept,
        t,
        aligned,
        (lat, lon),
        intervals,
        width,
        band,
        maps,
        archived_peak,
    )
    print(
        args.event,
        "frequencies",
        freq,
        "elapsed",
        round(time.monotonic() - clock, 1),
        flush=True,
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--event", choices=CASES, required=True)
    p.add_argument(
        "--source",
        type=Path,
        help="MUSICBP code directory containing the two SAC folders",
    )
    p.add_argument("--out", type=Path, required=True)
    run(p.parse_args())
