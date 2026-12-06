#!/usr/bin/env python3
"""Repeat the Palu MCCC window comparison using the published SAC records.

The controlled experiment retains the 26 stations of the original reduction.
Read their P arrival times independently of the candidate MCCC shifts, from a
recognizable early P pulse and from the station corrections saved by MUSICBP.
Then reopen station selection and check the source windows on both time references.
"""

from figure_titles import heading as figure_heading

import argparse
from pathlib import Path

import bp_align
import bp_params
import numpy as np
from check_music_reference import archive_time_reference, archived_maps, distance
from run_MUSIC import (
    CASES,
    PALU_FIRST_WINDOW_S,
    image_windows,
    reference_event,
    run,
    save,
    source_grid,
    station_windows,
    write_table,
)
from scipy import signal
from scipy.io import loadmat


def archive_timing(records, ev, travel, par):
    """Check the derived archive time origin against its saved, signed P waveforms."""
    indices, zero = archive_time_reference(records, ev, travel, par)
    cc = np.full(len(records), np.nan)
    sr = par["sr"]
    first = int(par["parr"] * sr) - 1
    samples = (first + np.arange(20 * sr)) / sr
    sos = signal.butter(4, (0.5, 1.0), fs=sr, btype="bandpass", output="sos")
    for i, (r, j) in enumerate(zip(records, indices, strict=True)):
        if j < 0:
            continue
        tr = r["tr"]
        first_sample = par["t1"][j] - float(tr.stats.sac.b)
        # Check the sign and time reference directly against the stored aligned
        # seismogram. The authors' final 0.5–1 Hz Butterworth filter is causal.
        data = tr.data.astype(float)
        if tr.stats.sampling_rate > sr:
            low = signal.butter(6, 0.4 * sr, fs=tr.stats.sampling_rate, output="sos")
            data = signal.sosfiltfilt(low, data)
        native = np.arange(len(data)) * tr.stats.delta
        decimated = np.arange(0, native[-1] - first_sample, 1 / sr)
        y = signal.sosfilt(sos, np.interp(decimated + first_sample, native, data))
        shifted = np.interp(samples + par["timeshift"][j], decimated, y)
        cc[i] = np.corrcoef(shifted, par["x"][j, first : first + len(samples)])[0, 1]
    return indices, zero, cc


def p_pulse(records, time):
    """Measure one early positive crest on each unshifted 0.25–1 Hz seismogram.

    On OOD the crest lies between the smaller initial P displacement and the
    subsequent large pulse. Match its signed -1 to +7 s waveform to each raw
    record within ±5 s. Read the local crest within 0.4 s of the matched sample.
    This timing measurement uses neither the MCCC corrections nor the archive.
    """
    ref = next(r["band"] for r in records if r["tr"].stats.station == "OOD")
    dt = time[1] - time[0]
    first, last = np.rint((np.array([-1.0, 7.0]) - time[0]) / dt).astype(int)
    template = ref[first : last + 1] - ref[first : last + 1].mean()
    crest = first + np.argmax(ref[first : round((6.0 - time[0]) / dt) + 1])
    radius, local = round(5.0 / dt), round(0.4 / dt)
    marks, scores = [], []
    for r in records:
        trace = r["band"]
        cuts = np.lib.stride_tricks.sliding_window_view(
            trace[first - radius : last + radius + 1], len(template)
        )
        cuts = cuts - cuts.mean(axis=1, keepdims=True)
        corr = (cuts @ template) / (
            np.linalg.norm(cuts, axis=1) * np.linalg.norm(template)
        )
        best = np.argmax(corr)
        k = crest + best - radius
        k0 = k - local
        j = np.argmax(trace[k0 : k + local + 1])
        marks.append(
            time[k0 + j] if 0 < j < 2 * local and 0 < best < 2 * radius else np.nan
        )
        scores.append(corr[best])
    return np.array(marks), np.array(scores)


def residuals(correction, reference):
    """Subtract the common median difference. Only relative station timing is measured."""
    delta = correction - reference
    return delta - np.nanmedian(delta)


def gap(times, near):
    """Signed difference of the two group medians, distant minus near, in seconds."""
    return np.nanmedian(times[~near]) - np.nanmedian(times[near])


def sections(out, records, t, marks, old, new):
    """Show the same positive P crest at every station, on a common amplitude and time scale."""
    import matplotlib.pyplot as plt

    order = np.argsort([r["dist"] for r in records])
    near = np.array([r["dist"] < 41 for r in records])
    fig, axes = plt.subplots(1, 3, sharex=True, sharey=True, figsize=(9.25, 7.2))
    fig.subplots_adjust(left=0.153, right=0.98, top=0.873, bottom=0.21, wspace=0.085)
    figure_heading(fig,
        "2018-09-28 M7.5 Palu, Indonesia   ·   Australian P seismograms\n"
        "0.25–1 Hz   ·   The same 26 stations in each panel",
        y=0.972,
        fontsize=12,
    )
    view = t[(t >= -5) & (t <= 30)]
    labels = []
    for pos, i in enumerate(order):
        r = records[i]
        code = r["sid"].split(".")
        labels.append(f"{code[0]}.{code[1]}   {r['dist']:.1f}°")
        y = r["band"]
        scale = 0.69 / abs(y[(t >= -5) & (t <= 22)]).max()
        for ax, delay in zip(axes, (0.0, old[i], new[i])):
            ax.plot(
                view, pos + scale * np.interp(view + delay, t, y), c="#202020", lw=0.65
            )
            ax.plot(
                marks[i] - delay,
                pos + scale * np.interp(marks[i], t, y),
                "o",
                ms=3.7,
                mfc="white",
                mec="#a83b20",
                mew=0.95,
            )
    for ax, title, sh, bounds in zip(
        axes,
        ("Predicted P", "Original MCCC", "30 s first MCCC window"),
        (0.0, old, new),
        ((-1, 7), (-5, 5.64), (-5, 25)),
    ):
        ax.axvspan(*bounds, color=".94", zorder=0)
        ax.set_title(title, fontsize=9.5)
        ax.axhline(near.sum() - 0.5, color=".54", ls="--", lw=0.65)
        ax.axvline(0, color=".70", lw=0.65, zorder=0)
        ax.set(xlim=(-5, 30), ylim=(-1, len(order)), xticks=[0, 10, 20, 30])
        ax.set_xlabel("Time from reference P (s)")
        ax.text(
            0.5,
            -0.095,
            f"Group delay  {gap(marks - sh, near):+.2f} s",
            transform=ax.transAxes,
            ha="center",
            fontsize=8,
        )
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(np.arange(len(order)), labels, fontsize=6.9)
    caption = (
        "M7.5 Palu, Indonesia. Unshifted and MCCC-shifted vertical P seismograms. "
        "Open circles mark the same early positive crest on each record. Each trace keeps its amplitude scale across panels. "
        "Shading marks the OOD template at predicted P and the first correlation window in each shifted panel. The dashed line separates 11 stations at 31.3–39.6° from 15 at 41.8–48.7°. "
        "Group delay is the distant minus near median crest time. The original first window ran from −5 to +5.64 s, "
        "and the revised first window runs from −5 to +25 s. Each station retains its recorded polarity."
    )
    save(fig, out / "Palu_MCCC_window_comparison", caption, 0.092)


def zero_clock_controls(source, saved, ev, travel, cases, indices, out):
    """Match all archived windows in physical time and retain the unmatched 20 s control."""
    ref = saved["bux"][-1, 0], saved["buy"][-1, 0]
    rows = []
    history = []
    times = np.asarray(saved["t"], dtype=int)

    def add(case, n, start, delta, glat, glon, maps):
        for method, field in zip(("MUSIC", "conventional"), maps):
            j = np.nanargmax(field)
            km = 111.195 * distance(glat[j], glon[j], *ref)
            rows.append(
                [
                    case,
                    method,
                    n,
                    f"{start:.3f}",
                    f"{delta:.3f}",
                    f"{glat[j]:.5f}",
                    f"{glon[j]:.5f}",
                    f"{km:.2f}",
                ]
            )

    for name, records, time, aligned, rate in cases:
        _, arc = archive_time_reference(records, ev, travel, saved["ret"])
        delta = np.nanmedian(arc - [r["shift"] for r in records])
        glat, glon, lat, lon, delays = source_grid("Palu", ev, travel, records)
        starts = [20.0, *np.rint((times + delta) * rate) / rate]
        _, maps = image_windows(aligned, time, rate, starts, 10.0, (0.25, 1.0), delays)
        for k, label in ((0, "catalog_P"), (-1, "archive_clock")):
            add(
                f"{name}_{label}",
                len(records),
                starts[k],
                delta,
                glat,
                glon,
                [m[k] for m in maps],
            )
        for j, start in enumerate(times, 1):
            ref_lat, ref_lon = saved["bux"][j - 1, 0], saved["buy"][j - 1, 0]
            for method, field in zip(("MUSIC", "conventional"), maps):
                i = np.nanargmax(field[j])
                km = 111.195 * distance(glat[i], glon[i], ref_lat, ref_lon)
                y, x = np.unravel_index(i, (len(lat), len(lon)))
                edge = y in (0, len(lat) - 1) or x in (0, len(lon) - 1)
                history.append(
                    [
                        len(records),
                        method,
                        int(start),
                        starts[j],
                        f"{glat[i]:.5f}",
                        f"{glon[i]:.5f}",
                        f"{ref_lat:.5f}",
                        f"{ref_lon:.5f}",
                        f"{km:.2f}",
                        "yes" if edge else "no",
                    ]
                )
    for subset, label in [
        (indices, "archive_same_26"),
        (np.arange(len(saved["ret"]["r"])), "archive_all"),
    ]:
        glat, glon, _, music, beam = archived_maps(source, saved, [20], subset)
        add(label, len(subset), 20.0, 0.0, glat, glon, [music[0], beam[0]])
    write_table(
        out / "Palu_MUSIC_window_clock.tsv",
        [
            "case",
            "method",
            "records",
            "window_start_on_case_clock_s",
            "archive_zero_minus_project_zero_s",
            "latitude_deg",
            "longitude_deg",
            "distance_to_archived_conventional_peak_km",
        ],
        rows,
    )
    write_table(
        out / "Palu_MUSIC_matched_windows.tsv",
        [
            "stations",
            "method",
            "archive_start_s",
            "project_start_s",
            "latitude_deg",
            "longitude_deg",
            "archive_latitude_deg",
            "archive_longitude_deg",
            "separation_km",
            "on_grid_edge",
        ],
        history,
    )
    plot_matched_windows(out, history)


def plot_matched_windows(out, history):
    """Plot agreement with the published conventional maximum at every available start."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(7.3, 4.85))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.78, bottom=0.35, wspace=0.15)
    figure_heading(fig,
        "2018-09-28 M7.5 Palu, Indonesia   ·   Matched ten-second P windows\n"
        "Separation from the MUSICBP conventional maximum",
        y=0.97,
        fontsize=12,
    )
    upper_km = 5 * np.ceil((1 + max(float(row[8]) for row in history)) / 5)
    for ax, n in zip(axes, sorted({row[0] for row in history})):
        for method, label, c, marker in (
            ("MUSIC", "MUSIC", "#176e83", "o"),
            ("conventional", "Conventional", "#a43d35", "x"),
        ):
            values = [row for row in history if row[0] == n and row[1] == method]
            ax.plot(
                [row[2] for row in values],
                [float(row[8]) for row in values],
                marker=marker,
                color=c,
                mfc="none",
                lw=1.0,
                ms=4,
                label=label,
            )
        ax.set(
            title=f"N stations = {n}",
            xlabel="Archive window start (s)",
            xlim=(0.5, 20.5),
            xticks=(1, 5, 10, 15, 20),
            ylim=(0, upper_km),
        )
        ax.grid(axis="y", lw=0.45, color=".88")
    axes[0].set_ylabel("Peak separation (km)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="center",
        bbox_to_anchor=(0.54, 0.205),
        ncol=2,
        frameon=False,
    )
    caption = (
        "M7.5 Palu, Indonesia. Great-circle distance between each 0.25–1 Hz project maximum "
        "and the archived 0.5–2 Hz conventional maximum. Each point compares the same "
        "ten-second interval after accounting for the difference between P time references. "
        "Successive windows overlap by nine seconds. Both panels use the same 2 km source grid."
    )
    save(fig, out / "Palu_MUSIC_matched_windows", caption, 0.145)


def eastern_station_check(
    out, ev, travel, full, par, corrections, scores, reference_time
):
    """Check the three eastern Australian P waveforms least similar to OOD.

    Each has a positive crest at the time seen across the original array. Its
    neighboring cycles have different relative amplitudes. Check that crest
    in the record section, the two ambiguous archive entries for CTAO, and the
    change in peak location when the three observations are withheld together.
    """
    import matplotlib.pyplot as plt

    records, t, aligned, rate = full
    use = (
        scores >= 0.85
    )  # The signed OOD template coefficient, before applying MCCC shifts.
    nearby = np.flatnonzero(abs(t - reference_time) <= 0.65)
    crests = np.full(len(records), np.nan)
    for i, trace in enumerate(aligned):
        k = np.argmax(trace[nearby])
        if 0 < k < len(nearby) - 1 and trace[nearby[k]] > 0:
            crests[i] = t[nearby[k]]

    ood = next(i for i, r in enumerate(records) if r["tr"].stats.station == "OOD")
    shown = [ood, *np.flatnonzero(~use)]
    fig, ax = plt.subplots(figsize=(6.8, 4.25))
    fig.subplots_adjust(left=0.18, right=0.95, top=0.81, bottom=0.37)
    figure_heading(fig,
        "2018-09-28 M7.5 Palu, Indonesia   ·   Eastern Australian P seismograms\n"
        "30 s first MCCC window   ·   0.25–1 Hz",
        y=0.97,
        fontsize=12,
    )
    view = (t >= -2) & (t <= 13)
    ax.axvspan(*records[ood]["cc_window"], color=".94", zorder=0)
    ax.axvline(reference_time, c=".65", lw=0.85, zorder=0)
    labels = []
    for row, i in enumerate(shown):
        wave = aligned[i] / np.max(abs(aligned[i, view]))
        ax.plot(t[view], row + 0.72 * wave[view], color=".14", lw=0.9)
        if np.isfinite(crests[i]):
            ax.plot(
                crests[i],
                row + 0.72 * np.interp(crests[i], t, wave),
                "o",
                ms=4.8,
                mfc="white",
                mec="#a83b20",
                mew=1.1,
            )
        labels.append(".".join(records[i]["sid"].split(".")[:2]))
    ax.set(
        xlim=(-2, 13),
        ylim=(-0.9, len(shown) - 0.15),
        xlabel="Time from MCCC-shifted P (s)",
    )
    ax.set_yticks(range(len(labels)), labels)
    ax.tick_params(axis="y", length=0)
    caption = (
        "M7.5 Palu, Indonesia. OOD and the three stations with a signed OOD template "
        "correlation below 0.85. Shading marks the aligned first-P stack correlation. Each trace is normalized by peak amplitude. The line marks "
        "the median crest time on the original stations in this reduction. Circles mark the "
        "local positive crest within 0.65 s of that time. Relative heights of adjacent P pulses "
        "vary among the stations."
    )
    save(fig, out / "Palu_MCCC_eastern_stations", caption, 0.19)

    ctao = next(i for i, r in enumerate(records) if r["tr"].stats.station == "CTAO")
    duplicate = []
    for j in np.flatnonzero(np.char.strip(par["nm"].astype(str)) == "CTAO"):
        entry = dict(par)
        for key in ("nm", "r", "timeshift", "t1", "x"):
            entry[key] = par[key][[j]]
        _, zero, cc = archive_timing([records[ctao]], ev, travel, entry)
        duplicate.append(
            [
                j + 1,
                records[ctao]["sid"],
                f"{zero[0] - records[ctao]['shift']:.3f}",
                f"{cc[0]:.6f}",
            ]
        )
    write_table(
        out / "Palu_CTAO_archive_records.tsv",
        [
            "archive_record_one_based",
            "project_station",
            "archive_zero_minus_project_zero_s",
            "waveform_cc",
        ],
        duplicate,
    )

    # Keep the 44-station time reference and station corrections for the paired
    # test. Withholding records then changes only the array contributing to each map.
    delta = np.nanmedian(corrections - [r["shift"] for r in records])
    starts = [0.0, round((20.0 + delta) * rate) / rate, 20.0]
    measurements = []
    for selection in (np.ones(len(records), bool), use):
        retained = [r for i, r in enumerate(records) if selection[i]]
        glat, glon, _, _, delays = source_grid("Palu", ev, travel, retained)
        _, maps = image_windows(
            aligned[selection], t, rate, starts, 10.0, (0.25, 1.0), delays
        )
        for start, music, beam in zip(starts, *maps, strict=True):
            for method, field in (("MUSIC", music), ("conventional", beam)):
                i = np.nanargmax(field)
                measurements.append(
                    [
                        len(retained),
                        method,
                        f"{start:.3f}",
                        f"{glat[i]:.5f}",
                        f"{glon[i]:.5f}",
                    ]
                )
    write_table(
        out / "Palu_MUSIC_station_sensitivity.tsv",
        [
            "stations",
            "method",
            "project_window_start_s",
            "latitude_deg",
            "longitude_deg",
        ],
        measurements,
    )
    return crests


def check(source, out):
    ev, travel = reference_event("Palu")
    folder, _, intervals = CASES["Palu"]
    band = (0.25, 1.0)
    legacy = bp_params.event_parameters(ev)["xc_win_lo"]

    def reduce(length, stations=None):
        _, kept, t, aligned, rate = station_windows(
            source / folder, ev, travel, intervals, band, length, stations
        )
        return kept, t, aligned, rate

    out.mkdir(parents=True, exist_ok=True)
    original, t, _, rate = reduce(legacy)
    ids = {r["sid"] for r in original}
    fixed = reduce(PALU_FIRST_WINDOW_S, ids)
    full = reduce(PALU_FIRST_WINDOW_S)
    if len(original) != 26 or [r["sid"] for r in original] != [
        r["sid"] for r in fixed[0]
    ]:
        raise ValueError(
            "The original and revised fixed-station reductions must use the same 26 channels"
        )
    saved = loadmat(
        source / "movieBP.mat",
        simplify_cells=True,
        variable_names=["ret", "ux", "uy", "bux", "buy", "t"],
    )
    idx, arc, waveform_cc = archive_timing(original, ev, travel, saved["ret"])
    if (idx < 0).any():
        raise ValueError("Each of the 26 channels needs a unique archive match")
    marks, mark_cc = p_pulse(original, t)
    if not np.isfinite(marks).all():
        raise ValueError("An original station lacks a clear P landmark")
    old = np.array([r["shift"] for r in original])
    new = np.array([r["shift"] for r in fixed[0]])
    near = np.array([r["dist"] < 41 for r in original])
    rows = []
    old_error, new_error = residuals(old, arc), residuals(new, arc)
    for i, r in enumerate(original):
        rows.append(
            [
                r["sid"],
                r["dist"],
                marks[i],
                mark_cc[i],
                old[i],
                new[i],
                arc[i],
                old_error[i],
                new_error[i],
                waveform_cc[i],
            ]
        )

    def formatted(row):
        return [
            f"{v:.5f}"
            if isinstance(v, (float, np.floating)) and np.isfinite(v)
            else "NA"
            if isinstance(v, (float, np.floating))
            else v
            for v in row
        ]

    write_table(
        out / "Palu_MCCC_station_delays.tsv",
        [
            "station_id",
            "distance_deg",
            "unshifted_P_crest_s",
            "P_template_cc",
            "original_project_shift_s",
            "revised_fixed_shift_s",
            "archive_zero_from_predicted_P_s",
            "original_relative_error_s",
            "revised_relative_error_s",
            "archive_waveform_cc",
        ],
        [formatted(r) for r in sorted(rows, key=lambda r: r[1])],
    )
    sections(out, original, t, marks, old, new)
    sweep = []
    waves = np.array([r["low"] for r in original])
    for length in (8.0, legacy, 12.0, 15.0, 18.0, 20.0, 25.0, 30.0, 35.0, 40.0):
        # Two low-band measurements. The second cuts each record at its first
        # correction. Hold all 325 station pairs, sign, band and ±4 s lag fixed.
        first = bp_align.mccc(waves, t[0], 1 / rate, -5.0, length, 4.0, False)[0]
        sh = bp_align.mccc(
            waves, t[0], 1 / rate, -5.0, length, 4.0, False, shift0=first
        )[0]
        rel = abs(residuals(sh, arc))
        screened, _, _, _ = full if length == PALU_FIRST_WINDOW_S else reduce(length)
        _, ss = archive_time_reference(screened, ev, travel, saved["ret"])
        e = abs(residuals([r["shift"] for r in screened], ss))
        sweep.append(
            formatted(
                [
                    length,
                    -5.0 + length,
                    gap(marks - sh, near),
                    np.percentile(rel, 90),
                    max(rel),
                    len(screened),
                    len(ids & {r["sid"] for r in screened}),
                    int(np.isfinite(ss).sum()),
                    np.nanmax(e),
                    len({r["sid"] for r in screened} ^ {r["sid"] for r in full[0]}),
                ]
            )
        )
    write_table(
        out / "Palu_MCCC_window_lengths.tsv",
        [
            "first_window_length_s",
            "end_after_predicted_P_s",
            "fixed26_coarse_far_minus_near_crest_s",
            "fixed26_coarse_archive_abs_p90_s",
            "fixed26_coarse_archive_abs_max_s",
            "full_screened_stations",
            "original_stations_retained",
            "unique_archive_matches",
            "full_final_archive_abs_max_s",
            "station_ids_different_from_30s",
        ],
        sweep,
    )
    current = full[0]
    _, arcs, acc = archive_timing(current, ev, travel, saved["ret"])
    marks_all, corr = p_pulse(current, t)
    delay = np.array([r["shift"] for r in current])
    e = residuals(delay, arcs)
    original_crest = np.nanmedian(
        [marks_all[i] - delay[i] for i, r in enumerate(current) if r["sid"] in ids]
    )
    nearby = eastern_station_check(
        out, ev, travel, full, saved["ret"], arcs, corr, original_crest
    )
    write_table(
        out / "Palu_MCCC_reselected_stations.tsv",
        [
            "station_id",
            "distance_deg",
            "was_in_original_26",
            "P_template_cc",
            "OOD_template_crest_s",
            "crest_near_array_median_s",
            "relative_error_vs_archive_s",
            "archive_waveform_cc",
        ],
        [
            formatted(
                [
                    r["sid"],
                    r["dist"],
                    int(r["sid"] in ids),
                    corr[i],
                    marks_all[i] - delay[i],
                    nearby[i],
                    e[i],
                    acc[i],
                ]
            )
            for i, r in sorted(enumerate(current), key=lambda item: item[1]["dist"])
        ],
    )
    zero_clock_controls(
        source,
        saved,
        ev,
        travel,
        [("fixed26", *fixed), ("reselected", *full)],
        idx,
        out,
    )
    run("Palu", source, out / "fixed-26", stations=ids)
    print(
        "Far minus near median crest time (s), predicted, original, revised:",
        [round(gap(marks - sh, near), 3) for sh in (0.0, old, new)],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Pinned MUSICBP code directory")
    p.add_argument("out", type=Path)
    args = p.parse_args()
    check(args.source, args.out)
