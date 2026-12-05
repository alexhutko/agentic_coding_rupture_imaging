"""Compare Wenchuan peak times, locations, background and common-track speeds.

Read the one-second peak histories saved by check_beam_interval.py. Identify
the reference pulses independently on each station set and stack. Locate
their counterparts without using position in the match. Use only spatially
consistent maxima to estimate rupture migration speed. All public tables
use tab-separated text, seconds from origin and geographic coordinates.
"""

import argparse
import csv
import json
from itertools import combinations
from pathlib import Path

import bp_stack as bp
import numpy as np
from check_beam_interval import REGIONS
from scipy.optimize import linear_sum_assignment
from scipy.signal import find_peaks


def save(path, rows):
    # Public BP sensitivity tables use the same second-root stack as the catalog.
    rows = [row for row in rows if row.get("stack", "root") == "root"]
    with path.open("w") as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {
                    k: (
                        f"{v:.7g}"
                        if isinstance(v, (float, np.floating)) and np.isfinite(v)
                        else "NA"
                        if isinstance(v, (float, np.floating))
                        else v
                    )
                    for k, v in row.items()
                }
            )


def local_peaks(run, stack):
    """Keep distinct post-origin maxima, including small trial peaks for diagnosis."""
    v = run[stack + "_pow"]
    pos = find_peaks(v, distance=5)[0]
    return pos[run["time"][pos] >= 0]


def match(control, trial, t):
    """Maximize the number of unique time matches, then minimize total time shift."""
    cost = np.abs(t[control, None] - t[trial][None, :])
    cost = np.where(cost <= 5.0, cost, 1e5)
    cost = np.column_stack((cost, np.full((len(control), len(control)), 100.0)))
    a, b = linear_sum_assignment(cost)
    return {
        control[i]: trial[j]
        for i, j in zip(a, b)
        if j < len(trial) and cost[i, j] < 100.0
    }


def separation(lat1, lon1, lat2, lon2):
    return bp.dist_az(lat1, lon1, lat2, lon2)[0] * bp.KM_PER_DEG


def compare_peaks(ref, trial, stack, tag):
    t = ref["time"]
    if not np.array_equal(t, trial["time"]):
        raise ValueError("The maps do not have common reported times")

    def series(run):
        return [run[stack + "_" + k] for k in ("pow", "lat", "lon", "clean")]

    p, y, x, clean = series(ref)
    q, yy, xx, trial_clean = series(trial)
    candidates = local_peaks(ref, stack)
    candidates = candidates[p[candidates] >= 0.05 * p.max()]
    selected = sorted(sorted(candidates, key=lambda j: -p[j])[:8])
    trials = local_peaks(trial, stack)
    # Reserve matches for the eight reported pulses first. Match any other
    # reference pulses separately to identify newly appearing trial maxima.
    pairs = match(selected, trials, t)
    rest = [i for i in candidates if i not in selected]
    extra = match(
        np.asarray(rest, int),
        np.array([j for j in trials if j not in pairs.values()], int),
        t,
    )
    unmatched_new = [
        j
        for j in trials
        if q[j] >= 0.05 * q.max() and j not in set(pairs.values()) | set(extra.values())
    ]
    rows = []
    for num, i in enumerate(selected, 1):
        j = pairs.get(i)
        row = dict(
            tag,
            pulse=num,
            control_time_s=t[i],
            control_power_pct=100 * p[i] / p.max(),
            control_latitude=y[i],
            control_longitude=x[i],
            control_isolated=int(clean[i]),
        )
        row.update(
            trial_time_s=t[j] if j is not None else np.nan,
            dt_s=t[j] - t[i] if j is not None else np.nan,
            trial_power_pct=100 * q[j] / q.max() if j is not None else np.nan,
            trial_latitude=yy[j] if j is not None else np.nan,
            trial_longitude=xx[j] if j is not None else np.nan,
            shift_km=separation(y[i], x[i], yy[j], xx[j]) if j is not None else np.nan,
            shift_at_control_second_km=separation(y[i], x[i], yy[i], xx[i]),
            control_motion_between_seconds_km=separation(y[i], x[i], y[j], x[j])
            if j is not None
            else np.nan,
            trial_isolated=int(trial_clean[j]) if j is not None else 0,
            match="missing"
            if j is None
            else "below 5%"
            if q[j] < 0.05 * q.max()
            else "matched",
        )
        rows.append(row)
    shifts = [r["shift_km"] for r in rows if np.isfinite(r["shift_km"])]
    lag = [abs(r["dt_s"]) for r in rows if np.isfinite(r["dt_s"])]
    ok = [
        r["match"] == "matched" and r["shift_km"] <= 3.0 and abs(r["dt_s"]) <= 1
        for r in rows
    ]
    cleanrows = [r for r in rows if r["control_isolated"]]
    early = (t >= -30) & (t <= -15)
    signal = (t >= 0) & (t <= 110)
    noise = np.median(q[early])
    ref_noise = np.median(p[early])
    summary = dict(
        tag,
        ref_peaks=len(selected),
        within_3km_1s=sum(ok),
        missing=sum(r["match"] != "matched" for r in rows),
        new_above_5pct=len(unmatched_new),
        median_shift_km=np.median(shifts) if shifts else np.nan,
        max_shift_km=max(shifts, default=np.nan),
        max_abs_dt_s=max(lag, default=np.nan),
        ref_isolated=len(cleanrows),
        isolated_still_within_3km_1s=sum(
            r["match"] == "matched"
            and r["trial_isolated"]
            and r["shift_km"] <= 3.0
            and abs(r["dt_s"]) <= 1
            for r in cleanrows
        ),
        curve_rms_pct=100 * np.sqrt(np.mean(((q[signal] - p[signal]) / p.max()) ** 2)),
        background_peak_pct=100 * noise / p.max(),
        control_background_peak_pct=100 * ref_noise / p.max(),
        background_change_pct=100 * (noise / ref_noise - 1),
        spatial_median_background_pct=100
        * np.median(trial[stack + "_median"][early])
        / p.max(),
    )
    return rows, summary


def common_velocity(refs, trials, stack, ev_y, ev_x, tag, station_sets):
    """Use an identical set of whole seconds and a fixed NE axis at each comparison.

    An endpoint unique to one station subset cannot set the distance range.
    Pair the images at the same seconds across all station counts in the
    region, both in the trial and control. A 25 km limit on pairwise peak
    separation excludes a source that jumps to another part of the rupture.
    """
    t = refs[0]["time"]
    all_runs = refs + trials
    east, north = [], []
    for run in all_runs:
        e, n = bp.local_km(ev_y, ev_x, run[stack + "_lat"], run[stack + "_lon"])
        east.append(e)
        north.append(n)
    along = (np.array(east) + np.array(north)) / np.sqrt(2.0)
    clean = np.array([a[stack + "_clean"] for a in all_runs])
    active = (t > 0) & (t <= 110)
    k = len(refs)
    endpoint = min(
        np.percentile(s[active & c & (s > 0)], 95) for s, c in zip(along[:k], clean[:k])
    )
    usable = (
        active
        & clean.all(axis=0)
        & (along > 0).all(axis=0)
        & (along <= endpoint).all(axis=0)
    )
    for a, b in combinations(all_runs, 2):
        d = separation(
            a[stack + "_lat"], a[stack + "_lon"], b[stack + "_lat"], b[stack + "_lon"]
        )
        usable &= d <= 25.0
    times = t[usable]
    # Require more along-strike migration than a stationary point source
    # could produce, and enough time to exceed its quarter-power duration.
    extents = np.ptp(along[:, usable], axis=1) if len(times) else np.zeros(len(along))
    widths = []
    for a in all_runs:
        angle = np.deg2rad(45.0 - a[stack + "_arf_major_az"])
        widths.append(
            np.hypot(
                a[stack + "_arf_major_km"] * np.cos(angle),
                a[stack + "_arf_minor_km"] * np.sin(angle),
            )
        )
    resolved = (
        len(times) >= 5
        and np.ptp(times) >= max(a[stack + "_arf_dur25"] for a in all_runs)
        and (extents >= 1.5 * np.array(widths)).all()
        and not any(a[stack + "_arf_clipped"] for a in all_runs)
    )
    speed = (
        along[:, usable] @ times / (times @ times)
        if resolved
        else np.full(len(along), np.nan)
    )
    rows = []
    for i, (region, n) in enumerate(station_sets):
        rows.append(
            dict(
                tag,
                region=region,
                station_target=n,
                common_seconds=len(times),
                first_s=times.min() if len(times) else np.nan,
                last_s=times.max() if len(times) else np.nan,
                endpoint_limit_km=endpoint,
                trial_min_km=along[k + i, usable].min() if len(times) else np.nan,
                trial_max_km=along[k + i, usable].max() if len(times) else np.nan,
                control_speed_km_s=speed[i],
                trial_speed_km_s=speed[k + i],
                speed_change_pct=100 * (speed[k + i] / speed[i] - 1)
                if resolved
                else np.nan,
                result="resolved" if resolved else "insufficient common migration",
                included_seconds=",".join(str(int(s)) for s in times) or "NA",
            )
        )
    return rows


def epicentral_noise(folder, scans):
    """Measure pre-P noise at the hypocenter, where the differential travel times are zero."""
    s = json.loads((folder / "settings.json").read_text())
    with np.load(folder / "traces.npz") as f:
        tr, shift, weight = [f[k] for k in ("tr", "shift", "weights")]
        dt, t0 = float(f["dt"]), float(f["t0"])
    rows = []
    for (step, phase), by_count in sorted(scans.items()):
        if s["station_target"] not in by_count:
            continue
        tau = (
            bp.beam_axis(s["t_start"], s["t_end"], step, s["t_win"], s["t_avg"]) + phase
        )
        prepared = bp.prepare_stack_traces(tr, dt, weight, tau, s["nroot"], "nearest")
        beams = bp.beams_on_grid(
            prepared, t0, dt, np.zeros((1, len(tr))), shift, tau, s["nroot"], "nearest"
        )
        for stack, beam in zip(("lin", "root"), beams):
            t, p, _ = bp.beam_power(
                beam, tau, -30.0, -20.0, 1.0, s["t_win"], s["t_avg"]
            )
            value = np.median(p)
            rows.append(
                {
                    "region": s["region"],
                    "stations": s["count"],
                    "stack": stack,
                    "interval_s": step,
                    "phase_s": phase,
                    "from_s": t[0],
                    "to_s": t[-1],
                    "median_hypocentral_power": value,
                    "pct_of_control_event_peak": 100
                    * value
                    / scans[0.08, 0.0][s["station_target"]][stack + "_pow"].max(),
                }
            )
    for stack in ("lin", "root"):
        reference = next(
            r["median_hypocentral_power"]
            for r in rows
            if r["stack"] == stack and r["interval_s"] == 0.08 and r["phase_s"] == 0
        )
        for r in rows:
            if r["stack"] == stack:
                r["change_pct"] = 100 * (r["median_hypocentral_power"] / reference - 1)
    return rows


def main(work, dest):
    pulses = []
    summaries = []
    velocities = []
    histories = []
    noise = []
    all_regions = {}
    all_labels = []
    for region, (_, targets) in REGIONS.items():
        settings = [
            json.loads((work / f"{region}{n}" / "settings.json").read_text())
            for n in targets
        ]
        scans = {}
        for n in targets:
            for file in sorted((work / f"{region}{n}").glob("scan-*.npz")):
                if ".tmp." in file.name:
                    continue
                with np.load(file) as f:
                    run = dict(f)
                key = float(run["dt_beam"]), float(run["phase"])
                scans.setdefault(key, {})[n] = run
        refs = [scans[0.08, 0.0][n] for n in targets]
        labels = [(region, n) for n in targets]
        all_labels.extend(labels)
        for n in targets:
            noise.extend(epicentral_noise(work / f"{region}{n}", scans))
        for (dt, phase), by_count in sorted(scans.items()):
            if len(by_count) != len(targets):
                continue
            trials = [by_count[n] for n in targets]
            paired = all_regions.setdefault((dt, phase), ([], []))
            paired[0].extend(refs)
            paired[1].extend(trials)
            for stack in ("root", "lin"):
                common = {
                    "region": region,
                    "stack": stack,
                    "interval_s": dt,
                    "phase_s": phase,
                }
                velocities.extend(
                    common_velocity(
                        refs,
                        trials,
                        stack,
                        settings[0]["latitude"],
                        settings[0]["longitude"],
                        common,
                        labels,
                    )
                )
                for s, ref, trial in zip(settings, refs, trials):
                    tag = dict(
                        common,
                        station_target=s["station_target"],
                        stations=s["count"],
                        spacing_km=s["spacing_km"],
                    )
                    starts, summary = compare_peaks(ref, trial, stack, tag)
                    pulses.extend(starts)
                    summaries.append(
                        dict(
                            summary,
                            Hann1_samples=int(trial["n_win"]),
                            Hann2_samples=int(trial["n_avg"]),
                        )
                    )
                    for i, t in enumerate(trial["time"]):
                        histories.append(
                            dict(
                                tag,
                                time_s=int(t),
                                latitude=trial[stack + "_lat"][i],
                                longitude=trial[stack + "_lon"][i],
                                peak_power=trial[stack + "_pow"][i],
                                median_power=trial[stack + "_median"][i],
                                isolated=int(trial[stack + "_clean"][i]),
                            )
                        )
    joint = []
    for (dt, phase), (refs, trials) in sorted(all_regions.items()):
        if len(refs) == len(all_labels):
            for stack in ("root", "lin"):
                tag = {"stack": stack, "interval_s": dt, "phase_s": phase}
                joint.extend(
                    common_velocity(
                        refs,
                        trials,
                        stack,
                        settings[0]["latitude"],
                        settings[0]["longitude"],
                        tag,
                        all_labels,
                    )
                )
    for name, rows in (
        ("peaks", pulses),
        ("summary", summaries),
        ("velocity", velocities),
        ("joint_velocity", joint),
        ("histories", histories),
        ("pre_P_noise", noise),
    ):
        save(dest / f"Wenchuan_{name}.tsv", rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("results", type=Path)
    args = p.parse_args()
    main(args.work, args.results)
