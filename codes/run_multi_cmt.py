"""Invert an earthquake's three-component long-period displacement for one or more CMTs."""

import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import time

import numpy as np
from cmt_greens import QSSP_REVISION, build, compile_qssp
from cmt_inversion import (
    Fit,
    Greens,
    KM,
    UNIT_MOMENT,
    moment,
    read_records,
    six,
    solve_order,
    optimize,
)
from cmt_records import download, prepare
from run_rupture_imaging import catalog_event


REFERENCES = {
    "official20041226005853450_30": ("Sumatra", (200, 500), "orbits", 620, 1400, 25, 5),
    "official20120411083836720_20": ("Wharton", (150, 500), "W", 180, 440, 30, 3),
    "us1000778i": ("Kaikoura", (100, 450), "surface", 145, 320, 20, 4),
    "us20002926": ("Gorkha", (100, 450), "W", 115, 240, 15, 5),
    "usp000g650": ("Wenchuan", (100, 450), "W", 155, 360, 20, 5),
    "us20003k7a": ("Illapel", (120, 500), "W", 165, 350, 25, 5),
    "official20110311054624120_30": ("Tohoku", (150, 500), "W", 265, 620, 25, 5),
    "official20100227063411530_30": ("Maule", (150, 500), "W", 245, 650, 30, 5),
}


def alternate_depths(depth, mode):
    if mode == "orbits":
        return (15, 40)
    if depth > 40:
        return (max(8, depth - 20), min(720, depth + 20))
    return sorted((8, 15, 20, 25, 30, 40), key=lambda z: abs(z - depth))[1:3]


def reference_event(query):
    """Recognize the eight named mainshocks, including Kaikōura and the 2004 Sumatra rupture."""
    aliases = {data[0].casefold(): event_id for event_id, data in REFERENCES.items()}
    aliases["kaikōura"] = aliases["kaikoura"]
    return catalog_event(aliases.get(str(query).casefold(), query))


def settings(event):
    if event["id"] in REFERENCES:
        return REFERENCES[event["id"]]
    m = float(event["mag"])
    duration = np.clip(80 * 10 ** (0.45 * (m - 7.6)), 65, 600)
    depth = min(
        (8, 15, 20, 25, 30, 40), key=lambda z: abs(z - float(event["depth_km"]))
    )
    if float(event["depth_km"]) > 60:
        depth = round(float(event["depth_km"]) / 10) * 10
    return (
        event["event_name"],
        (100, 450),
        "W",
        round(duration),
        round(3 * duration),
        depth,
        5,
    )


def table(file, fields, rows):
    with file.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def source_checkout(folder):
    """Download the published QSSP revision once. Building needs git and gfortran."""
    folder = Path(folder)
    from federated import exclusive

    with exclusive(folder.parent / (folder.name + ".checkout.lock")):
        if not (folder / ".git").is_dir():
            folder.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
                path = Path(tmp) / "qssp2017"
                subprocess.run(
                    [
                        "git",
                        "clone",
                        "--quiet",
                        "https://github.com/pyrocko/fomosto-qssp2017.git",
                        str(path),
                    ],
                    check=True,
                )
                subprocess.run(
                    ["git", "-C", str(path), "checkout", "--quiet", QSSP_REVISION],
                    check=True,
                )
                path.rename(folder)
    rev = subprocess.check_output(
        ["git", "-C", str(folder), "rev-parse", "HEAD"], text=True
    ).strip()
    if rev != QSSP_REVISION:
        raise ValueError("The QSSP checkout differs from the documented revision")
    return folder


def reference_sources(tag, fit):
    if tag == "Wharton":
        fixed = [(2.22, 92.74, 36, 30, 43), (1.44, 91.04, 106, 30, 70)]
    elif tag == "Sumatra":
        # Tsai et al. Tables 1–2. 2.2e-8 (M0 in dyn cm)^(1/3) is the full duration.
        fixed = [
            (lat, lon, t, 25, 1.1e-8 * (m * 1e30) ** (1 / 3))
            for lat, lon, t, m in [
                (3.27, 94.60, 93, 0.318),
                (5.39, 93.16, 162.6, 0.387),
                (8.39, 91.91, 281.2, 0.275),
                (11.19, 91.30, 378.5, 0.105),
                (13.29, 92.14, 490.4, 0.081),
            ]
        ]
    elif tag == "Kaikoura":
        # Duputel & Rivera (2017), supplement Tables S1–S3. Use the published
        # mechanisms and depths. Table S1 omits durations, so use GCMT moment scaling.
        fixed = [
            (y, x, t, z, 1.05e-8 * (m * 1e27) ** (1 / 3))
            for y, x, t, z, m in [
                (-42.611, 173.062, 19, 10.5, 0.729),
                (-42.380, 173.417, 26, 10.5, 1.778),
                (-42.050, 173.884, 72, 19.5, 3.541),
                (-42.153, 173.866, 66, 19.5, 3.440),
            ]
        ]
    else:
        return []
    from obspy import UTCDateTime

    paper_origin = {
        "Wharton": "2012-04-11T08:38:37Z",
        "Sumatra": "2004-12-26T00:58:53.5Z",
        "Kaikoura": "2016-11-13T11:02:56Z",
    }[tag]
    dt = UTCDateTime(paper_origin) - UTCDateTime(fit.event["utc"])
    return np.array(
        [[*fit.offsets(lat, lon), t + dt, z, h] for lat, lon, t, z, h in fixed]
    )


def dc_tensor(strike, dip, rake):
    """Unit double couple in the Global CMT up, south, east system (Aki & Richards)."""
    s, d, r = np.radians([strike, dip, rake])
    dz = np.sin(2 * d)
    cr, sr = np.cos(r), np.sin(r)
    cd, sd = np.cos(d), np.sin(d)
    rr = dz * sr
    tt = -(sd * cr * np.sin(2 * s) + dz * sr * np.sin(s) ** 2)
    rt = -(cd * cr * np.cos(s) + np.cos(2 * d) * sr * np.sin(s))
    rp = cd * cr * np.sin(s) - np.cos(2 * d) * sr * np.cos(s)
    tp = -(sd * cr * np.cos(2 * s) + 0.5 * dz * sr * np.sin(2 * s))
    return np.array([rr, tt, rt, rp, tp])


def subsample(indices, az, count):
    ordered = indices[np.argsort(az[indices])]
    return ordered[
        np.linspace(0, len(ordered) - 1, min(count, len(ordered)), dtype=int)
    ]


def free_sources(search, max_sources, depth, duration, radius, full):
    """Fit successive model orders with the same search for either set of stations."""
    base_half = float(max(10, round(duration * 0.16 / 4) * 4))
    short = float(max(8, round(base_half * 0.67 / 4) * 4))
    one = previous = None
    for k in range(1, max_sources + 1):
        src = solve_order(
            search,
            k,
            depth if k == 1 else one,
            duration,
            radius,
            base_half if k == 1 else short,
            full,
            previous,
        )
        if full:
            # Duration and centroid time trade off at long period. Try several
            # durations at each location, then move all centroids once more.
            widths = np.unique(
                np.maximum(
                    6, np.round(base_half * np.array([0.5, 1.0, 1.5, 2.5]) / 2) * 2
                )
            )
            for j in range(k):
                candidates = [src.copy()]
                for width in widths[widths <= src[j, 2]]:
                    trial = src.copy()
                    trial[j, 4] = width
                    candidates.append(trial)
                src = min(candidates, key=lambda a: search.tensors(a)[1])
            src = optimize(search, src, duration, radius, 12)
        previous = src
        yield src
        if k == 1:
            one = src


def run(
    event,
    record_file,
    greens,
    out,
    preset="full",
    max_sources=None,
    movie=True,
    reference_file=None,
    window=None,
):
    tic = time.monotonic()
    tag, periods, mode, duration, radius, depth, default_n = settings(event)
    if window == "first-hour":
        mode = "W"
        with np.load(record_file) as records:
            if "raw_record_end_s" not in records or records["raw_record_end_s"] > 3600:
                raise ValueError("First-hour inversion requires raw counts cut at +3600 s before response removal")
    full = preset == "full"
    max_sources = (default_n if full else 2) if max_sources is None else max_sources
    if max_sources < 1:
        raise ValueError("The largest number of centroids to test must be at least one")
    data = read_records(record_file, event, periods, mode)
    green = Greens(greens, periods, mode == "orbits")
    out.mkdir(parents=True, exist_ok=True)
    # Models are fitted on three station groups. A fourth selects model order,
    # and the fifth first enters when making the final prediction score.
    train = np.flatnonzero(data.fold >= 2)
    val = np.flatnonzero(data.fold == 1)
    test = np.flatnonzero(data.fold == 0)
    step = 32 if mode == "orbits" else 12
    search_count = 20 if mode == "orbits" else (30 if full else 13)
    search_step = 40 if mode == "orbits" else (20 if full else 28)
    search = Fit(
        event,
        data,
        green,
        subsample(train, data.az, search_count),
        step=search_step,
    )
    fits = [Fit(event, data, green, i, step) for i in (train, val, test)]
    table(
        out / "stations.tsv",
        "FDSN_station latitude longitude distance_deg azimuth_deg P_s end_s signal_to_noise role",
        [
            [
                n,
                *xy,
                f"{d:.2f}",
                f"{a:.2f}",
                f"{p:.1f}",
                f"{stop:.0f}",
                f"{sn:.2f}",
                ("test", "selection", "fit", "fit", "fit")[i],
            ]
            for n, xy, d, a, p, stop, sn, i in zip(
                data.ids,
                data.sites,
                data.delta,
                data.az,
                data.p,
                data.ends,
                data.snr,
                data.fold,
            )
        ],
    )
    models = {}
    rows = []
    centroids = []
    controls = []

    def score(name, src, x=None):
        x = fits[0].tensors(src)[0] if x is None else x
        error = np.array([f.misfit(src, x) for f in fits])
        m = moment(x)
        ratio = m.sum() / max(1e-30, moment(x.sum(axis=0)))
        models[name] = (src, x, error, ratio)
        rows.append(
            [
                name,
                len(src),
                *[f"{v:.5f}" for v in error],
                f"{m.sum():.6e}",
                f"{ratio:.3f}",
            ]
        )
        for j, (s, tensor, mo) in enumerate(zip(src, x, m)):
            lat, lon = search.coordinates(*s[:2])
            centroids.append(
                [
                    name,
                    j + 1,
                    f"{lat:.5f}",
                    f"{lon:.5f}",
                    f"{s[0]:.2f}",
                    f"{s[1]:.2f}",
                    f"{s[2]:.2f}",
                    s[3],
                    f"{s[4]:.2f}",
                    f"{mo:.6e}",
                    *[f"{v:.6e}" for v in six(tensor) * UNIT_MOMENT],
                ]
            )
        print(
            tag,
            name,
            len(data.ids),
            "errors",
            error,
            "Mw",
            round((np.log10(m.sum()) - 9.1) / 1.5, 2),
            flush=True,
        )

    for k, src in enumerate(
        free_sources(search, max_sources, depth, duration, radius, full), 1
    ):
        score("free_" + str(k), src)
    # Sequential selection is blind to the final test stations. A new source
    # must lower selection-station residual energy by 5%. Grossly opposing
    # moments, depth artifacts or a tiny isolated source cannot justify an extra centroid.
    chosen = "free_1"
    for k in range(2, max_sources + 1):
        name = "free_" + str(k)
        src, x, err, ratio = models[name]
        if (
            err[1] >= 0.95 * models[chosen][2][1]
            or ratio > 2
            or moment(x).min() / moment(x).sum() < 0.05
        ):
            continue
        chosen = name
    fixed = reference_sources(tag, search)
    if (
        full
        and len(fixed)
        and all(
            (
                Path(greens)
                / (f"PREM_{z:g}km" + ("_9h" if mode == "orbits" else "") + ".npz")
            ).is_file()
            for z in fixed[:, 3]
        )
    ):
        score("published_centroids_refit", fixed)
        if tag == "Sumatra":
            sdr = [
                (318, 6.4, 94, 0.318),
                (345, 6.3, 109, 0.387),
                (343, 5.8, 95, 0.275),
                (15, 8.4, 132, 0.105),
                (35, 8.1, 155, 0.081),
            ]
            score(
                "published_double_couples",
                fixed,
                np.array(
                    [dc_tensor(s, d, r) * m * 1e23 / UNIT_MOMENT for s, d, r, m in sdr]
                ),
            )
        if tag == "Kaikoura":
            sdr = [
                (236, 68, 177, 0.729),
                (258, 44, 141, 1.778),
                (230, 49, 177, 3.541),
                (196, 17, 83, 3.440),
            ]
            score(
                "published_double_couples",
                fixed,
                np.array([dc_tensor(s, d, r) * m for s, d, r, m in sdr]),
            )
    gcmt = []
    if reference_file and reference_file.is_file():
        with reference_file.open() as f:
            gcmt = next(
                (
                    r
                    for r in csv.DictReader(f, delimiter="\t")
                    if r["event_id"] == event["id"]
                ),
                {},
            )
    if gcmt:
        catalog_depth = float(gcmt["depth_km"])
        path = Path(greens) / (
            f"PREM_{catalog_depth:g}km" + ("_9h" if mode == "orbits" else "") + ".npz"
        )
        use_depth = catalog_depth if full and path.is_file() else depth
        known = np.array(
            [
                [
                    *search.offsets(float(gcmt["latitude"]), float(gcmt["longitude"])),
                    float(gcmt["centroid_s"]),
                    use_depth,
                    float(gcmt["half_duration_s"]),
                ]
            ]
        )
        x = np.array(
            [
                [
                    float(gcmt[c]) / UNIT_MOMENT
                    for c in ("Mrr", "Mtt", "Mrt", "Mrp", "Mtp")
                ]
            ]
        )
        score("GCMT" if use_depth == catalog_depth else "GCMT_at_test_depth", known, x)
    # Independent station partitions test location stability; fixed-centroid depth
    # and duration alternatives test the trade-offs without using reference locations.
    selected, x, err, ratio = models[chosen]
    if full:
        alt = Fit(
            event,
            data,
            green,
            subsample(
                np.flatnonzero((data.fold == 0) | (data.fold == 1)),
                data.az,
                search_count,
            ),
            step=search_step,
        )
        # Freeze the selected order, then repeat the original location, time and
        # duration search on separate stations at the same time sampling.
        alt_src = list(free_sources(alt, len(selected), depth, duration, radius, full))[
            -1
        ]
        for j, (a, b) in enumerate(zip(selected, alt_src), 1):
            controls.append(
                [
                    "disjoint_stations",
                    j,
                    a[2],
                    b[2],
                    float(np.linalg.norm(a[:2] - b[:2])),
                    *b[:2],
                ]
            )
        for damp in (0.000005, 0.0005):
            score(f"damping_{damp:g}", selected, fits[0].tensors(selected, damp)[0])
        for factor in (0.65, 1.5):
            test_src = selected.copy()
            test_src[:, 4] = np.maximum(4, np.round(test_src[:, 4] * factor))
            score("half_duration_x" + str(factor), test_src)
        alternatives = alternate_depths(depth, mode)
        for z in alternatives:
            name = f"PREM_{z}km" + ("_9h" if mode == "orbits" else "") + ".npz"
            if (Path(greens) / name).is_file():
                test_src = selected.copy()
                test_src[:, 3] = z
                score(f"depth_{z}km", test_src)
        if mode == "orbits":
            from dataclasses import replace

            # The mantle waves of later orbits have longer paths over which
            # lateral structure can accumulate phase errors. Compare R1/G1.
            short_data = replace(
                data, ends=np.minimum(data.ends, data.delta * KM / 3.2 + 400)
            )
            short_fits = [
                Fit(event, short_data, green, i, step=24) for i in (train, val, test)
            ]
            window_rows = []
            for label in (
                "free_1",
                chosen,
                "published_centroids_refit",
                "published_double_couples",
            ):
                src0, x0, *_ = models[label]
                refit = short_fits[0].tensors(src0)[0]
                window_rows.append(
                    [
                        label,
                        *[f"{s.misfit(src0, x0):.5f}" for s in short_fits],
                        f"{short_fits[-1].misfit(src0, refit):.5f}",
                        f"{sum(moment(refit)):.7e}",
                    ]
                )
            table(
                out / "minor_arc.tsv",
                "model fit_error selection_error test_error test_error_after_tensor_refit refitted_summed_moment_Nm",
                window_rows,
            )
    table(
        out / "models.tsv",
        "model sources training_residual_energy selection_residual_energy test_residual_energy summed_moment_Nm moment_sum_over_net",
        rows,
    )
    table(
        out / "centroids.tsv",
        "model source latitude longitude east_km north_km centroid_s depth_km half_duration_s scalar_moment_Nm Mrr_Nm Mtt_Nm Mpp_Nm Mrt_Nm Mrp_Nm Mtp_Nm",
        centroids,
    )
    table(
        out / "station_sensitivity.tsv",
        "test source centroid_s disjoint_centroid_s shift_km disjoint_east_km disjoint_north_km",
        controls,
    )
    params = dict(
        event=tag,
        catalog_id=event["id"],
        origin_utc=event["utc"],
        origin_latitude=event["lat"],
        origin_longitude=event["lon"],
        magnitude=event["mag"],
        period_short_s=periods[0],
        period_long_s=periods[1],
        window=mode,
        preferred=chosen,
        max_sources_tested=max_sources,
        record_window=window or "event",
        preset=preset,
        search_halfwidth_km=radius,
        search_duration_s=duration,
        fit_stations=len(train),
        selection_stations=len(val),
        test_stations=len(test),
        stations=len(data.ids),
    )
    elapsed = time.monotonic() - tic
    params["inversion_seconds"] = f"{elapsed:.1f}"
    table(out / "settings.tsv", "field value", params.items())
    from cmt_figures import render

    render(out, data, models, fits, params, event, movie)
    params["inversion_plots_movie_seconds"] = f"{time.monotonic() - tic:.1f}"
    table(out / "settings.tsv", "field value", params.items())
    return out


def execute(
    event,
    work,
    out,
    preset,
    max_sources=None,
    movie=True,
    offline=False,
    greens=None,
    record_file=None,
    qssp=None,
    window=None,
):
    from federated import exclusive

    tag, _, mode, _, _, depth, _ = settings(event)
    if window == "first-hour":
        mode = "W"
    cutoff = 3600 if window == "first-hour" else None
    work = Path(work)
    root = work / "long_period" / event["event_name"]
    if record_file is not None and not record_file.is_file():
        raise FileNotFoundError(f"Displacement file does not exist: {record_file}")
    record_file = record_file or root / ("observed_first_hour.npz" if cutoff else "observed.npz")
    if not record_file.is_file():
        with exclusive(root / "records.lock"):
            if not record_file.is_file():
                if not offline:
                    download(event, root / "FDSN", mode == "orbits", record_end_s=cutoff)
                prepare(event, [root / "FDSN"], record_file, mode == "orbits", cutoff)
    greens = greens or work / "PREM"
    from run_rupture_imaging import distributed_file

    ref = distributed_file(
        "validation/multi-cmt", "rupture_imaging_multicmt", "global_cmt.tsv"
    )
    required = [depth]
    if preset == "full":
        with ref.open() as f:
            required.extend(
                float(r["depth_km"])
                for r in csv.DictReader(f, delimiter="\t")
                if r["event_id"] == event["id"]
            )
        if tag == "Kaikoura":
            required.extend([10.5, 19.5])
        if mode == "orbits":
            required.extend([15, 40])
    if preset == "full" and mode != "orbits":
        required.extend(alternate_depths(depth, mode))
    for z in dict.fromkeys(required):
        filename = greens / (
            f"PREM_{z:g}km" + ("_9h" if mode == "orbits" else "") + ".npz"
        )
        if filename.is_file():
            continue
        with exclusive(greens / (filename.stem + ".lock")):
            if filename.is_file():
                continue
            source = qssp or work / "qssp2017"
            if offline and not source.is_dir():
                raise FileNotFoundError(
                    "Offline calculation requires the PREM files or a local QSSP checkout"
                )
            exe = compile_qssp(source_checkout(source), greens / "qssp")
            build(exe, greens, z, mode == "orbits")
    return run(event, record_file, greens, out, preset, max_sources, movie, ref, window)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument("--work", type=Path, default=Path("work"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--greens", type=Path)
    p.add_argument("--record-file", type=Path)
    p.add_argument("--preset", choices=("fast", "full"), default="full")
    p.add_argument("--max-sources", type=int, metavar="N")
    p.add_argument("--cmt-window", choices=("event", "first-hour"))
    p.add_argument("--offline", action="store_true")
    p.add_argument("--no-movie", action="store_true")
    a = p.parse_args()
    execute(
        reference_event(a.event),
        a.work,
        a.out,
        a.preset,
        a.max_sources,
        not a.no_movie,
        a.offline,
        a.greens,
        a.record_file,
        window=a.cmt_window,
    )
