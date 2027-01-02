"""Check rupture positions on independent stations and compare arrays before culling.

For an event, alternate stations in latitude order to form disjoint halves.
Use the usual BP, MUSIC and CS settings on each half. The diagnostic takes
both half solutions and the original result solely from their peak tables.
"""

from figure_titles import heading as figure_heading

import csv
from source_time_colors import DOT_AREA, DOT_EDGE, SOURCE_TIME
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from movie_frames import BeamMovieWriter
from bp_params import event_place, event_filename
from matplotlib import cm
from scipy.spatial import ConvexHull, cKDTree
from importlib.resources import files
from bp_stack import dist_az, KM_PER_DEG
from grades import COMBINE
from review_array_tracks import METHODS, table, load_tracks, combined
from rupture_velocity import draw
from plot_paired_imaging import footer, save


def repeats(folder, halves):
    ref = table(folder, "peaks")
    sub = [table(d, "peaks") for d in halves]
    polygon = table(folder, "point_response")
    xy = np.array([[float(r["east_km"]), float(r["north_km"])] for r in polygon])
    contour = ConvexHull(xy)
    radius = np.sqrt(contour.volume / np.pi)
    # Test the measured offset along its azimuth as well as its length.
    # Symmetrizing the contour avoids assigning a preferred order to the two halves.
    oriented = ConvexHull(np.vstack([xy, -xy])).equations
    clipped = any(r["touches_boundary"] == "1" for r in polygon)

    def catalog_shifts(directory):
        return {
            row["station"]: (float(row["aligned_P_shift_s"]), int(row["polarity"]))
            for row in table(directory, "stations")
        }

    original = catalog_shifts(folder)
    first, second = (catalog_shifts(d) for d in halves)
    if first.keys() & second.keys() or (first | second) != original:
        raise ValueError(
            "The two halves must partition the published stations and retain their P shifts and signs"
        )
    n = len(original)
    sizes = (len(first), len(second))
    result = []
    for method, _ in METHODS:
        left, right = [
            {float(r["source_time_s"]): r for r in p if r["method"] == method}
            for p in sub
        ]
        all_times = []
        both = []
        agreement = []
        directional = []
        for r in ref:
            t = float(r["source_time_s"])
            if r["method"] != method or t < 0 or float(r["relative_height"]) < 0.05:
                continue
            all_times.append(t)
            if t not in left or t not in right:
                continue
            a, b = left[t], right[t]
            if not all(
                row["isolated"] == "1"
                and row["edge"] == "0"
                and float(row["relative_height"]) >= 0.05
                for row in (a, b)
            ):
                continue
            both.append(t)
            delta, azimuth = dist_az(
                float(a["latitude"]),
                float(a["longitude"]),
                float(b["latitude"]),
                float(b["longitude"]),
            )
            km = KM_PER_DEG * delta
            az = np.radians(azimuth)
            offset = km * np.array([np.sin(az), np.cos(az)])
            directional.append(
                bool(np.all(oriented[:, :2] @ offset + oriented[:, 2] <= 1e-7))
            )
            agreement.append(float(km))
        result.append(
            dict(
                method=method,
                total=n,
                first_half=sizes[0],
                second_half=sizes[1],
                full_active_slices=len(all_times),
                both_isolated=len(both),
                within_one_radius=sum(x <= radius for x in agreement),
                radius_km=radius,
                within_half_power_contour=sum(directional),
                full_array_contour_touches_grid=int(clipped),
                median_separation_km=np.median(agreement) if agreement else np.nan,
            )
        )
    return result


def quality_figure(out, cases, fold):
    rows = []
    for label, folder, case in cases:
        for row in repeats(folder, [fold / case / "0", fold / case / "1"]):
            rows.append(dict(array=label, **row))
    with (out / "Subarray_repeatability.tsv").open("w") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    fig, ax = plt.subplots(figsize=(8, max(4.9, len(cases) * 0.94 + 1.9)))
    fig.subplots_adjust(left=0.28, right=0.96, bottom=0.25, top=0.84)
    lab = []
    ticks = []
    for i, (label, folder, case) in enumerate(cases):
        for j, (method, short) in enumerate(METHODS):
            q = next(x for x in rows if x["array"] == label and x["method"] == method)
            y = 3.7 * (len(cases) - 1 - i) + 2 - j
            n = q["full_active_slices"]
            both = q["both_isolated"]
            near = q["within_one_radius"]
            ax.barh(y, both / max(n, 1), color="#b6cbd0", height=0.7)
            ax.barh(y, near / max(n, 1), color="#245d70", height=0.7)
            ax.text(
                both / max(n, 1) + 0.015,
                y,
                f"{near}/{both}/{n}",
                va="center",
                fontsize=7,
            )
            ax.text(
                -0.017, y, ("BP", "MUSIC", "CS")[j], ha="right", va="center", fontsize=8
            )
        ticks.append(y + 1)
        lab.append(label + f"\nN={q['total']} ({q['first_half']} + {q['second_half']})")
    ax.set(
        yticks=ticks,
        yticklabels=lab,
        xlim=(0, 1.13),
        xlabel="Fraction of full-array time slices above 5%",
    )
    ax.tick_params(axis="y", length=0, pad=42, labelsize=8)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    figure_heading(fig,
        "Do independent halves of the array locate the same radiation?",
        fontsize=13,
        y=0.95,
    )
    footer(
        fig,
        "The disjoint halves retain the catalog P shifts. Pale bars show isolated peaks in both halves. Dark bars also require agreement within one full-array point-source radius (equal area of the half-power contour). Counts give agreeing / both isolated / active. A sparse CS solution can still be poorly located.",
    )
    save(fig, out, "Kablalan_Denali_independent_station_halves")


def denali_fault(event):
    from pathlib import Path

    path = (
        Path(__file__).resolve().parents[1] / "map_data/denali_2002_surface_rupture.txt"
    )
    if not path.is_file():
        path = files("map_data").joinpath("denali_2002_surface_rupture.txt")
    with path.open() as stream:
        lon, lat = np.loadtxt(stream, unpack=True)
    km, az = dist_az(event["lat"], event["lon"], lat, lon)
    az = np.deg2rad(az)
    return KM_PER_DEG * np.column_stack((km * np.sin(az), km * np.cos(az)))


def combination(out, event, arrays, movie=True, grades=None):
    """Combine the positions of several arrays. grades: rows of grades.grade_folder. Only grade A takes part."""
    if len(arrays) < 2:
        return False
    tracks = load_tracks(event, arrays)
    if grades:
        # The global array is graded by the same rules but shares its stations and has another band.
        good = {r["array"]: r for r in grades if not r["array"].startswith("GLOBAL")}
        short = {"third_root_BP": "BP", "second_root_BP": "BP"}
        for track in tracks:
            track["methods"] = {code: m for code, m in track["methods"].items()
                                if good.get(track["name"], {}).get(short.get(code, code)) == COMBINE}
        tracks = [track for track in tracks if track["methods"]]
        if len(tracks) < 2:
            return False
    place = event_place(event["time"], event.get("place", event["id"]))
    prefix = event_filename({"place": place}, "").rstrip("_")
    is_denali = str(event["time"]).startswith("2002-11-03") and "Denali" in place
    if is_denali:
        prefix = "Denali"
    fault = denali_fault(event) if is_denali else np.empty((0, 2))
    fault_note = (
        " Brown marks the mapped Denali surface rupture (Haeussler, USGS, 2009)."
        if is_denali
        else ""
    )
    groups = {c: combined(tracks, c) for c, _ in METHODS}
    detail = []
    for i, tr in enumerate(tracks):
        for code, _ in METHODS:
            if code not in tr["methods"]:
                continue
            mi = sum(code in other["methods"] for other in tracks[:i])
            a = tr["methods"][code]
            keep = a["keep"]
            sig = a["signal"]
            detail.append(
                dict(
                    array=tr["name"],
                    method=code,
                    stations=len(tr["ids"]),
                    isolated=int(keep.sum()),
                    above_5pct=int(sig.sum()),
                    pre_origin_fraction=round(a["background"], 4),
                    ARF_radius_km=round(np.sqrt(tr["area"] / np.pi), 1),
                    normalized_weight=round(groups[code][1][mi], 4),
                )
            )
    with (out / (prefix + "_array_support.tsv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=detail[0], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(detail)
    with (out / (prefix + "_combined_tracks.tsv")).open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "method",
                "time_s",
                "equal_east_km",
                "equal_north_km",
                "weighted_east_km",
                "weighted_north_km",
                "arrays",
                "median_scatter_km",
                "max_leave_one_array_out_shift_km",
            )
        )
        for code, _ in METHODS:
            for q in groups[code][0]:
                w.writerow((code, *q))
    if not any(len(v[0]) for v in groups.values()):
        return False
    if is_denali:
        nearby = cKDTree(fault)
        with (out / "Denali_distance_to_mapped_rupture.tsv").open("w") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(
                (
                    "method",
                    "array_weights",
                    "simultaneous_slices",
                    "median_offset_km",
                    "p90_offset_km",
                )
            )
            for code, _ in METHODS:
                data = groups[code][0]
                for label, cols in (("equal", (1, 2)), ("quality", (3, 4))):
                    if not len(data):
                        continue
                    offset = nearby.query(data[:, cols])[0]
                    writer.writerow(
                        (
                            code,
                            label,
                            len(offset),
                            f"{np.median(offset):.1f}",
                            f"{np.percentile(offset, 90):.1f}",
                        )
                    )
    fig, axes = plt.subplots(2, 3, figsize=(10.2, 6.55), sharex=True, sharey=True)
    fig.subplots_adjust(
        left=0.085, right=0.98, top=0.84, bottom=0.21, hspace=0.27, wspace=0.18
    )
    clock = Normalize(0, max(v[0][:, 0].max(initial=1) for v in groups.values()))
    for i, (code, label) in enumerate(METHODS):
        data = groups[code][0]
        for j, (a, b) in enumerate(((1, 2), (3, 4))):
            ax = axes[j, i]
            ax.scatter(
                *fault.T, s=1.0, color="#795846", linewidth=0, alpha=0.7, zorder=1
            )
            pos = ax.scatter(
                data[:, a],
                data[:, b],
                c=data[:, 0],
                s=DOT_AREA * 15,
                **DOT_EDGE,
                cmap=SOURCE_TIME,
                norm=clock,
                zorder=3,
            )
            ax.plot(0, 0, "k*", ms=8)
            if not len(data):
                ax.text(
                    0.5,
                    0.12,
                    "No simultaneous peaks",
                    ha="center",
                    transform=ax.transAxes,
                    fontsize=7,
                )
            ax.set_aspect("equal", adjustable="box")
            ax.grid(lw=0.3, alpha=0.4)
            if j == 0:
                ax.set_title(label, fontsize=10)
            if i == 0:
                ax.set_ylabel(
                    ("Equal array votes" if j == 0 else "Quality weighted")
                    + "\nNorth (km)",
                    fontsize=9,
                )
            if j == 1:
                ax.set_xlabel("East (km)")
    bar = fig.colorbar(
        pos, cax=fig.add_axes([0.32, 0.13, 0.36, 0.017]), orientation="horizontal"
    )
    bar.set_label("Time after origin (s)", fontsize=8)
    figure_heading(fig,
        f"{str(event['time'])[:10]}   M{event['mag']:.1f} {place}   ·   Combining {len(tracks)} arrays",
        fontsize=13,
        y=0.953,
    )
    footer(
        fig,
        "Each circle is the weighted median of at least two arrays that see one clear source in the same second. Only arrays of grade A take part. Weights favor clear sources, a quiet start, a narrow point-source response, and stations that no other array uses."
        + fault_note,
    )
    save(fig, out, prefix + "_equal_and_quality_weighted_arrays")
    if movie:
        for velocity in (False, True):
            combined_movie(
                out, event, groups, clock, velocity, fault, place, prefix, fault_note
            )

    return True


def combined_movie(
    out, event, groups, clock, velocity, fault, place, prefix, fault_note
):
    fig, axes = plt.subplots(
        2 if velocity else 1,
        3,
        squeeze=False,
        figsize=(10.5, 7.0 if velocity else 4.75),
    )
    fig.subplots_adjust(
        left=0.08,
        right=0.97,
        top=0.80,
        bottom=0.19 if velocity else 0.22,
        hspace=0.48,
        wspace=0.28,
    )
    figure_heading(fig,
        f"{str(event['time'])[:10]}  M{event['mag']:.1f} {place}   ·   Quality-weighted array locations",
        fontsize=13,
        y=0.929,
    )
    label = fig.text(0.5, 0.865, "", ha="center", fontsize=9)
    merged = np.concatenate([group[0] for group in groups.values()])
    bound = lambda v: (min(0, v.min()) - 20, max(0, v.max()) + 20)
    bounds = (
        bound(np.r_[merged[:, 3], fault[:, 0]]),
        bound(np.r_[merged[:, 4], fault[:, 1]]),
    )
    tracks = []
    for i, (code, name) in enumerate(METHODS):
        ax = axes[0, i]
        d = groups[code][0]
        ax.set(
            xlim=bounds[0],
            ylim=bounds[1],
            aspect="equal",
            xlabel="East (km)",
            title=name,
        )
        ax.scatter(*fault.T, s=1.0, color="#795846", linewidth=0, alpha=0.7, zorder=1)
        ax.grid(color=".86", lw=0.45)
        ax.plot(0, 0, "k*", ms=8)
        if i == 0:
            ax.set_ylabel("North (km)")
        dots = ax.scatter(
            [],
            [],
            c=[],
            cmap=SOURCE_TIME,
            norm=clock,
            s=DOT_AREA * 18,
            **DOT_EDGE,
            zorder=3,
        )
        current = ax.plot([], [], "o", ms=7, mec="black", mfc="none")[0]
        tracks.append((d, dots, current))
        if velocity:
            draw(
                axes[1, i],
                d[:, 0],
                np.hypot(d[:, 3], d[:, 4]),
                clock,
                clock.vmax * 1.06,
                max(10, np.hypot(merged[:, 3], merged[:, 4]).max() * 1.1),
                label=i == 0,
            )
    cb = fig.colorbar(
        cm.ScalarMappable(norm=clock, cmap=SOURCE_TIME),
        cax=fig.add_axes([0.37, 0.105, 0.26, 0.013]),
        orientation="horizontal",
    )
    cb.set_label("Time after origin (s)", fontsize=8)
    footer(
        fig,
        "Time-colored dots show the combined positions of simultaneous isolated peaks. Open circles mark the current location. At least two arrays must contribute to each position."
        + fault_note,
        left_axis=axes[0, 0],
    )
    path = out / (
        prefix + "_combined_arrays" + ("_velocity" if velocity else "") + ".mp4"
    )
    blank = fig.text(0, 0, "")
    writer = BeamMovieWriter(
        maps=[],
        markers=[a for _, dots, cur in tracks for a in (dots, cur)],
        time_label=label,
        cursor=blank,
        legend=blank,
        fps=4,
        codec="libx264",
        extra_args=[
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-vf",
            "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
        ],
    )
    with writer.saving(fig, str(path), 100):
        for t in [
            None,
            *range(int(max(a[0][:, 0].max(initial=0) for a in groups.values())) + 1),
            None,
        ]:
            label.set_text("All source times" if t is None else f"{t} s after origin")
            for d, dots, cur in tracks:
                take = d if t is None else d[d[:, 0] <= t]
                dots.set_offsets(take[:, 3:5])
                dots.set_array(take[:, 0])
                now = d[d[:, 0] == t] if t is not None else d[:0]
                cur.set_data(now[:, 3], now[:, 4])
            writer.grab_frame()
    plt.close(fig)
