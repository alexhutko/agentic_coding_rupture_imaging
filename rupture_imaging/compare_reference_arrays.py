"""Compare observed array images with independent products and directly inspect grid sensitivity."""

import argparse
import csv
from pathlib import Path

import numpy as np

from .backprojection import GEOD
from .compare import load_table
from .image_event import write_table


def read_peaks(run):
    with (run / "peaks.tsv").open() as f:
        return [
            {k: float(v) if v else np.nan for k, v in r.items()}
            for r in csv.DictReader(f, delimiter="\t")
        ]


def compare_archive(root, archive, out):
    """Evaluate historical and current peaks only at common origin times on the published clock."""
    rows = []
    for case in ("palu", "tohoku"):
        for folder in sorted((root / case).iterdir()):
            if not (folder / "run.txt").exists():
                continue
            array = folder.name.removeprefix("qc-")
            refs = list((archive / case).glob(f"*Hz.{array}.PeakAmps.txt"))
            if not refs:
                continue
            original = load_table(refs[0])
            new = {r["source_time_s"]: r for r in read_peaks(folder)}
            old = np.array([r for r in original if r[0] >= 0 and r[0] in new])
            a = old[np.argmax(old[:, 3])]
            eligible = [new[t] for t in old[:, 0]]
            b = max(eligible, key=lambda r: r["relative_beam_power"])
            times = old[:, 0]
            power = np.array([r["relative_beam_power"] for r in eligible])
            shared = (power >= 0.15) & (old[:, 3] >= 0.15)
            dist = np.array(
                [
                    GEOD.inv(o[2], o[1], n["longitude_deg"], n["latitude_deg"])[2] / 1000
                    for o, n in zip(old, eligible)
                ]
            )
            spacing = GEOD.inv(a[2], a[1], b["longitude_deg"], b["latitude_deg"])[2] / 1000
            rows.append(
                (
                    case,
                    array,
                    len(times),
                    a[0],
                    b["source_time_s"],
                    round(spacing, 2),
                    round(np.corrcoef(old[:, 3], power)[0, 1], 4),
                    int(shared.sum()),
                    round(np.median(dist[shared]), 2) if shared.any() else "",
                    round(np.percentile(dist[shared], 90), 2) if shared.any() else "",
                )
            )
    write_table(
        out / "earthscope-archive.tsv",
        (
            "event",
            "array",
            "matched_nonnegative_integer_seconds",
            "archived_peak_s",
            "new_peak_s_on_shared_seconds",
            "distance_between_strongest_positions_km",
            "envelope_correlation",
            "joint_seconds_at_least_15pct",
            "median_location_difference_km",
            "p90_location_difference_km",
        ),
        rows,
    )


def compare_earthscope_solver(aligned, native, out):
    """Use the identical 36 aligned Palu seismograms, native grid points and smoothing durations.

    Retain only times for which both calculations have complete recorded
    windows at every point. This compares the solver separately from QC,
    the smaller source bounds on the new maps, and historical service availability.
    """
    from .backprojection import differential_p_times, first_p_table, scan

    with np.load(native) as f:
        locations = f["locations_deg"]
        times = f["time_s"]
        powers = f["data_power"]
    with np.load(aligned / "aligned.npz") as f:
        data = dict(f)
    use = (times >= 0) & (times <= 65) & np.isclose(times % 1, 0)
    times = times[use]
    powers = powers[:, use]
    delays = differential_p_times(
        locations[:, 0],
        locations[:, 1],
        float(data["event_lat"]),
        float(data["event_lon"]),
        data["latitude"],
        data["longitude"],
        first_p_table(float(data["depth"]), "../data/restart/travel-times"),
        4,
    )
    new = scan(data["traces"], data["time"], delays, times, (5, 10), 4)
    common = np.isfinite(new) & np.isfinite(powers)
    # Native zero padding and this solver's missing-data mask differ near
    # field edges. Compare exactly the same supported cells in each column.
    old = np.where(common, powers, np.nan)
    new = np.where(common, new, np.nan)
    old /= np.nanmax(old)
    new /= np.nanmax(new)
    rows = []
    for k, t in enumerate(times):
        a, b = np.nanargmax(old[:, k]), np.nanargmax(new[:, k])
        od, nd = old[a, k], new[b, k]
        dist = GEOD.inv(*locations[a, ::-1], *locations[b, ::-1])[2] / 1000
        ok = common[:, k]
        rows.append(
            (
                t,
                round(od, 6),
                round(float(nd), 6),
                *locations[a],
                *locations[b],
                round(dist, 3),
                int(ok.sum()),
                round(np.corrcoef(old[ok, k], new[ok, k])[0, 1], 5),
            )
        )
    write_table(
        out / "palu-identical-inputs.tsv",
        (
            "source_time_s",
            "upstream_relative_peak",
            "rewritten_relative_peak",
            "upstream_lat_deg",
            "upstream_lon_deg",
            "rewritten_lat_deg",
            "rewritten_lon_deg",
            "peak_difference_km",
            "common_cells",
            "spatial_power_correlation",
        ),
        rows,
    )


def fine_grid_difference(root, controls, out):
    """Record every high-power frame that switches location, including the competing local peaks."""
    records = []
    for e, a in (("palu", "AU"), ("wenchuan", "qc-EU")):
        fine = controls / (e + "-1km")
        if not (fine / "run.txt").exists():
            continue
        coarser = root / e / a
        coarse = read_peaks(coarser)
        small = read_peaks(fine)
        cube = np.load(fine / "power.npy", mmap_mode="r")
        with np.load(fine / "coordinates.npz") as f:
            x = f["east"]
            y = f["north"]
        for k, (s, c) in enumerate(zip(small, coarse)):
            if (
                s["source_time_s"] < 0
                or s["relative_beam_power"] < 0.15
                or s["finite_trial_count"] != len(x) * len(y)
            ):
                continue
            diff = np.hypot(s["east_km"] - c["east_km"], s["north_km"] - c["north_km"])
            old = cube[np.argmin(abs(y - c["north_km"])), np.argmin(abs(x - c["east_km"])), k]
            high = cube[np.argmin(abs(y - s["north_km"])), np.argmin(abs(x - s["east_km"])), k]
            records.append(
                (
                    e,
                    s["source_time_s"],
                    s["east_km"],
                    s["north_km"],
                    c["east_km"],
                    c["north_km"],
                    round(diff, 3),
                    round(float(old / high), 6),
                )
            )
    write_table(
        out / "one-versus-two-km.tsv",
        (
            "event",
            "source_time_s",
            "one_km_peak_east",
            "one_km_peak_north",
            "two_km_peak_east",
            "two_km_peak_north",
            "displacement_km",
            "power_at_two_km_choice_over_one_km_maximum",
        ),
        records,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--controls", type=Path, required=True)
    p.add_argument("--aligned-palu", type=Path, required=True)
    p.add_argument("--native-palu", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(exist_ok=True, parents=True)
    compare_earthscope_solver(a.aligned_palu, a.native_palu, a.output)
    compare_archive(a.results, a.archive, a.output)
    fine_grid_difference(a.results, a.controls, a.output)
