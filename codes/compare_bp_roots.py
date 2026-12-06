"""Compare signed linear, second-root and third-root BP on identical seismograms."""

import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import bp_stack
from bp_plots import array_name
from comparison_figures import panel
from plot_paired_imaging import footer, save
from rupture_velocity import draw, distance_km


def frozen_p_selection(path, ids, shifts, signs, ccc):
    """Restore published P shifts and the accepted station set for a root-only comparison."""
    with Path(path).open() as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        fields = {"aligned_P_shift_s", "first_P_CCC", "polarity", "trial", "station"}
        if not fields.issubset(reader.fieldnames or ()):
            return None
        rows = {row["station"]: row for row in reader if row["trial"] == "common"}
    if not rows or not rows.keys() <= set(ids):
        raise ValueError(
            "Published root-comparison roster is empty or a seismogram is missing"
        )
    keep = np.isin(ids, list(rows))
    shifts, ccc = (
        np.array(shifts, dtype=float, copy=True),
        np.array(ccc, dtype=float, copy=True),
    )
    for i in np.flatnonzero(keep):
        row = rows[ids[i]]
        if int(row["polarity"]) != signs[i]:
            raise ValueError(f"Stored waveform polarity differs for {ids[i]}")
        shifts[i] = float(row["aligned_P_shift_s"])
        ccc[i] = float(row["first_P_CCC"])
    return keep, shifts, ccc


def root_experiment(
    out,
    ev,
    array,
    geometry,
    valid,
    tr,
    t0,
    dt,
    delay,
    sh,
    weight,
    times,
    beam_step,
    step,
    width,
    band,
    pulse,
    injection,
    make_movie=True,
):
    from compare_imaging import measure

    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    glat, glon, lat, lon = geometry
    grid = dict(lat_vec=lat, lon_vec=lon)
    arf = bp_stack.second_root_footprint(
        delay, injection, valid, weight, dt, beam_step, band, pulse
    )
    times = np.asarray(times)
    az = float(array.rsplit("_az", 1)[1]) if "_az" in array else np.nan
    fig, (maps, curves) = plt.subplots(2, 3, figsize=(10, 6.4), height_ratios=(1.45, 1))
    fig.subplots_adjust(
        left=0.08, right=0.965, top=0.83, bottom=0.18, wspace=0.30, hspace=0.31
    )
    tracks = []
    pixels = []
    rows = []
    fields, positions = [], []
    for root in (1, 2, 3):
        cube = bp_stack.stack(
            tr,
            t0,
            dt,
            delay,
            sh,
            weight,
            times[0],
            times[-1],
            beam_step,
            step,
            root,
            width,
            0,
            sampling="nearest",
            root_only=True,
        )
        field = cube["root"].T
        label = f"N={root}"
        _, _, pos = measure([field], geometry, times, arf, valid, [0.0], [label])
        idx, rel, clean, edge = pos[label]
        if make_movie:
            fields.append(field)
            positions.append(pos[label])
        good = (times >= 0) & (rel >= 0.05) & clean & ~edge
        tracks.append((times[good], glat[idx[good]], glon[idx[good]]))
        integ = field.sum(axis=0)
        pixels.append(integ / max(1.0e-30, float(integ.max())))
        rows.extend(
            (root, t, float(glat[k]), float(glon[k]), float(h), int(g))
            for t, k, h, g in zip(times, idx, rel, good)
        )
    norm = Normalize(0, max([1] + [t.max() for t, _, _ in tracks if len(t)]))
    radii = [distance_km(ev, la, lo) for _, la, lo in tracks]
    ymax = max([15] + [d.max() * 1.12 for d in radii if len(d)])
    for i, ((t, la, lo), d, im) in enumerate(zip(tracks, radii, pixels)):
        panel(maps[i], grid, ev, im, valid, az, scale=i == 2)
        dots = maps[i].scatter(
            lo,
            la,
            c=t,
            cmap="viridis",
            norm=norm,
            s=15,
            edgecolors="white",
            lw=0.35,
            zorder=10,
        )
        maps[i].set_title(
            ("Linear (N = 1)", "Second root (N = 2)", "Third root (N = 3)")[i],
            fontsize=10,
        )
        draw(curves[i], t, d, norm, norm.vmax * 1.04, ymax, label=i == 0)
    cb = fig.colorbar(
        dots, cax=fig.add_axes([0.32, 0.105, 0.36, 0.013]), orientation="horizontal"
    )
    cb.set_label("Time after origin (s)", fontsize=8)
    fig.suptitle(
        f"{str(ev['time'])[:10]}   M{ev['mag']:.1f} {ev.get('place', '')}\n{array_name(array)}  (N={len(tr)})   ·   {band[0]:g}–{band[1]:g} Hz",
        size=12,
        y=0.96,
    )
    footer(
        fig,
        "Same stations, shifts, weights, travel times and source grid. Each panel uses its own maximum. Dots mark isolated interior peaks above 5% against the same second-root point-source footprint. Dashed lines fit radial migration after 10 s.",
    )
    name = ev["id"] + "_" + array + "_BP_roots"
    save(fig, out, name)
    if make_movie:
        from comparison_figures import animate

        title = f"{str(ev['time'])[:10]}  M{ev['mag']:.1f} {ev.get('place', '')} · {array_name(array)} (N={len(tr)})"
        movie = out / (name + ".mp4")
        staging = out / (name + ".part.mp4")
        animate(
            staging,
            title,
            ev,
            grid,
            valid,
            az,
            band,
            times,
            fields,
            positions,
            pixels,
            ["Linear (N=1)", "Second root (N=2)", "Third root (N=3)"],
            "Only the stacking root changes. Dashed lines show radial migration after 10 s.",
            velocity=True,
        )
        staging.replace(movie)
    with (out / (name + ".tsv")).open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "root",
                "time_s",
                "latitude",
                "longitude",
                "relative_power",
                "isolated_interior_above_5pct",
            )
        )
        writer.writerows(rows)
