#!/usr/bin/env python3
"""Assemble a single GitHub record-section page from the catalog MCCC measurements."""

import argparse
import csv
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy import signal

from bp_plots import array_name
from p_wave_sections import catalog_records
from review_catalog_mccc import ROOT, SETTINGS, STATION_FIELDS, SUMMARY_FIELDS, late_stack_cc, table

LATE_FIELDS = [
    "last_window_start_s",
    "last_window_end_s",
    "late_p10_CCC",
    "late_fraction_below_070",
    "late_negative_fraction",
]
STATION_EXTRA = ["late_window_CCC"]


def read_table(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def late_measure(rows, datafile, end):
    """Compare the last ten seconds shown, separately from the first-P alignment test."""
    with (
        nullcontext(datafile) if isinstance(datafile, dict) else np.load(datafile)
    ) as f:
        ids = f["used_id"].astype(str)
        shift = f["used_shift"]
        t0 = float(f["tr_t0"])
        dt = float(f["tr_dt"])
        tr = signal.resample_poly(f["tr_bb"], 1, round(1 / dt / 10.0), axis=1)
    tr = signal.sosfiltfilt(
        signal.butter(4, 1.0, fs=10.0, btype="lowpass", output="sos"), tr, axis=1
    )
    if list(ids) != [v["station"] for v in rows]:
        raise ValueError(f"Station order differs in {datafile}")
    return late_stack_cc(tr, t0, 0.1, shift, end)


def saved_late_correlations(folder, arrays, station_rows, archive_for):
    """Save one numerical CCC per station before releasing the BP plotting files.

    A new array reduction replaces arrays.tsv. Recompute its correlations
    before using that reduction in the review.
    """
    target = folder / "late_stack_cc.tsv"
    if (
        target.exists()
        and target.stat().st_mtime_ns >= (folder / "arrays.tsv").stat().st_mtime_ns
    ):
        values = read_table(target)
    else:
        values = []
        for row in arrays:
            name = row["array"]
            stations = [v for v in station_rows if v["array"] == name]
            with np.load(folder / (name + ".npz")) as panel:
                if "late_cc" in panel:
                    if list(panel["late_id"].astype(str)) != [s["station"] for s in stations]:
                        raise ValueError(f"Station order differs in {folder.name}/{name}")
                    cc = panel["late_cc"]
                else:
                    cc = late_measure(stations, archive_for(name), int(row["display_end_s"]))
            values.extend(
                dict(array=name, station=r["station"], CCC=c)
                for r, c in zip(stations, cc, strict=True)
            )
        tmp = target.with_suffix(".tmp")
        table(
            tmp,
            ["array", "station", "CCC"],
            ([v["array"], v["station"], v["CCC"]] for v in values),
        )
        tmp.replace(target)
    return {(v["array"], v["station"]): float(v["CCC"]) for v in values}


def event_results(task):
    name, results, measures, small, out, stamps = task
    dest = out / "stations" / (name + ".tsv")
    stamp = stamps / (name + ".tsv")
    raw = results / name
    info = raw / "render-state.json"
    state = json.loads(info.read_text()) if info.is_file() else {}
    arrays = {a["name"]: a for a in state.get("arrays", ())}
    work = []
    station_rows = []
    for folder in (measures / name, small / name):
        if not (folder / "arrays.tsv").exists():
            continue
        entries = read_table(folder / "arrays.tsv")
        stations = read_table(folder / "stations.tsv")

        def archive_for(a):
            if folder.parent == measures:
                path = raw / Path(arrays[a]["npz"]).name
                return (
                    path
                    if path.is_file()
                    else catalog_records(raw, arrays[a], state["ev"], state["par"])
                )
            return folder / (a + "_records.npz")

        scores = saved_late_correlations(folder, entries, stations, archive_for)
        for row in entries:
            a = row["array"]
            if a in arrays:
                from bp_align import p_correlation_window
                entry = arrays[a]
                row["cc_window"] = p_correlation_window(float(entry["first_P_s"]),entry["kind"]=="global")
            if arrays.get(a, {}).get("region"):
                row["region"] = arrays[a]["region"]
            old = [v for v in stations if v["array"] == a]
            cc = np.array([scores[(a, r["station"])] for r in old])
            for r, c in zip(old, cc, strict=True):
                station_rows.append([r[k] for k in STATION_FIELDS] + [c])
            finite = cc[np.isfinite(cc)]
            p10 = float(np.quantile(finite, 0.10)) if len(finite) else np.nan
            weak = float(np.mean(finite < 0.70)) if len(finite) else np.nan
            neg = float(np.mean(finite < 0)) if len(finite) else np.nan
            end = int(row["display_end_s"])
            row.update(
                dict(zip(LATE_FIELDS, [end - 10, end, p10, weak, neg], strict=True))
            )
            if len(finite) >= 3 and weak >= 0.20 and np.sum(finite < 0.70) >= 3:
                row["reason"] = (
                    row["reason"] + "; " if row["reason"] else ""
                ) + "late waveforms differ"
                row["review"] = "review"
            if "Mandalay" in name and a == "EU_az320":
                row["reason"] = "investigator review" + (
                    "; " + row["reason"] if row["reason"] else ""
                )
                row["review"] = "review"
            work.append(row)
    if work:
        table(dest, STATION_FIELDS + STATION_EXTRA, station_rows)
    table(
        stamp,
        list(SUMMARY_FIELDS) + LATE_FIELDS,
        ([r[k] for k in list(SUMMARY_FIELDS) + LATE_FIELDS] for r in work),
    )
    return work


def panel(ax, row, data, key, small_title=False):
    cc, waves, ids = [data[key + s] for s in ("_cc", "_wave", "_id")]
    end = int(row["display_end_s"])
    time = np.linspace(-5, end, waves.shape[1])
    window = data["cc_window"] if "cc_window" in data else row.get("cc_window")
    if window is not None:
        ax.axvspan(*window, color="#f0efeb", zorder=0)
    ax.axvline(0, c=".75", lw=0.55, zorder=0)
    for j, (w, c, sid) in enumerate(zip(waves, cc, ids, strict=True)):
        ax.plot(time, j + 0.80 * w, c="#262626", lw=0.52)
        ax.text(
            1.018,
            j,
            f"{c:.2f}" if np.isfinite(c) else "—",
            transform=ax.get_yaxis_transform(),
            va="center",
            fontsize=6.4,
        )
    if len(ids) == 0:
        ax.text(
            0.5,
            0.5,
            "Insufficient stations",
            transform=ax.transAxes,
            ha="center",
            fontsize=7,
        )
    ax.set(xlim=(-5, end), ylim=(-0.95, max(1, len(ids)) - 0.1))
    tick = [0, round(end / 2), end]
    ax.set_xticks(tick, [str(tick[0]), str(tick[1]), f"{end} s"])
    ax.tick_params(axis="x", labelsize=6.4, length=2, pad=1)
    ax.set_yticks(range(len(ids)), [str(v).split(".")[1] for v in ids], fontsize=5.9)
    ax.tick_params(axis="y", length=0, pad=2)
    for edge in ("top", "right", "left"):
        ax.spines[edge].set_visible(False)
    ax.spines["bottom"].set_color(".65")
    if small_title:
        n = {
            "fixed": "fixed_end_s",
            "30s": "long_end_s",
            "30pct": "end30_s",
            "50pct": "end50_s",
        }[key]
        tag = {
            "fixed": "Original length",
            "30s": "30 s length",
            "30pct": "30% target",
            "50pct": "50% target",
        }[key]
        title = f"{tag}  ·  ends +{float(row[n]):g} s"
    else:
        place = row["place"].split(",")[0].replace("_", " ")
        region = row.get("region", array_name(row["array"]))
        if " (azimuth " in region:
            region = region.replace(" (azimuth ", " ").removesuffix(")")
        title = f"M{float(row['mag']):.1f} {place}\n{row['event'][:10].replace('_', '-')}  ·  {region}  ·  N={row['stations']}"
    ax.set_title(
        title,
        fontsize=7.2 if small_title else 8.1,
        color="#8a3527" if row["review"] == "review" else "#162d34",
        pad=4,
    )


def save_sheet(fig, path):
    fig.savefig(path, dpi=146, facecolor="white")
    plt.close(fig)
    with Image.open(path) as source:
        img = source.convert("RGB").quantize(64, method=Image.Quantize.MEDIANCUT)
    img.save(path, optimize=True)


def sheet(job):
    index, rows, measures, small, out, stamps = job
    label = rows[0]["event"].split("_", 4)[-1].split("_")[0]
    stem = f"{index:03d}_{label}"
    # Refresh only sheets whose member arrays or record sections changed.
    files = []
    for row in rows:
        filename = row["array"] + ".npz"
        source = measures / row["event"] / filename
        if not source.exists():
            source = small / row["event"] / filename
        files.append(source)
    signature = hashlib.sha256()
    signature.update(json.dumps(rows, sort_keys=True).encode())
    signature.update(Path(__file__).read_bytes())
    for source in files:
        signature.update(source.read_bytes())
    stamp = stamps / (stem + ".sha256")
    if (
        stamp.exists()
        and stamp.read_text() == signature.hexdigest()
        and all(
            (out / "figures" / (stem + s)).is_file() for s in ("_P.png", "_windows.png")
        )
    ):
        return stem
    for details in (False, True):
        nr = len(rows) if details else (len(rows) + 2) // 3
        if details:
            fig = plt.figure(figsize=(9.8, 1.99 * nr + 0.22))
            grid = fig.add_gridspec(
                nr,
                4,
                left=0.075,
                right=0.958,
                top=1 - 0.49 / (1.99 * nr + 0.22),
                bottom=0.23 / (1.99 * nr + 0.22),
                wspace=0.46,
                hspace=0.58,
            )
        else:
            fig = plt.figure(figsize=(8.5, 2.23 * nr + 0.12))
            grid = fig.add_gridspec(
                nr,
                3,
                left=0.071,
                right=0.952,
                top=1 - 0.40 / (2.23 * nr + 0.12),
                bottom=0.21 / (2.23 * nr + 0.12),
                wspace=0.45,
                hspace=0.54,
            )
        for i, row in enumerate(rows):
            with np.load(files[i]) as data:
                if details:
                    for j, key in enumerate(SETTINGS[1:]):
                        ax = fig.add_subplot(grid[i, j])
                        panel(ax, row, data, key, True)
                        if j == 0:
                            ax.text(
                                0,
                                1.21,
                                f"{row['event'][:10].replace('_', '-')}  ·  M{float(row['mag']):.1f} {row['place']}  ·  {row.get('region', row['array'])} (N={row['stations']})",
                                transform=ax.transAxes,
                                fontsize=7.3,
                                weight="bold",
                            )
                else:
                    panel(fig.add_subplot(grid[i // 3, i % 3]), row, data, "production")
        save_sheet(
            fig, out / "figures" / (stem + ("_windows" if details else "_P") + ".png")
        )
    stamp.write_text(signature.hexdigest())
    return stem


def priority(r):
    reason = r["reason"]
    n = int(r["stations"])
    q = float(r["p90_window_spread_s"])
    if "investigator" in reason:
        group = 0
    elif n >= 10 and (
        "window-sensitive" in reason or "production and repeated" in reason
    ):
        group = 1
    elif n >= 10 and ("weak first" in reason or "late or weak" in reason):
        group = 2
    elif n >= 10:
        group = 3
    else:
        group = 4
    return (
        group,
        -float(r["mag"]),
        -q if np.isfinite(q) else 0,
        r["event"],
        r["array"],
    )


def assemble(results, measures, small, out, stamps, jobs):
    with (ROOT / "catalog/events.csv").open() as f:
        catalog = list(csv.DictReader(f))
    out.mkdir(parents=True, exist_ok=True)
    (out / "stations").mkdir(exist_ok=True)
    (out / "figures").mkdir(exist_ok=True)
    stamps.mkdir(parents=True, exist_ok=True)
    events = [r["event_name"] for r in catalog]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        blocks = list(
            pool.map(
                event_results,
                [(n, results, measures, small, out, stamps) for n in events],
            )
        )
    rows = [r for block in blocks for r in block]
    index = {n: [r for r in rows if r["event"] == n] for n in events}
    attempts = [v for n in events for v in read_table(small / n / "attempts.tsv")]
    table(
        out / "other_array_outcomes.tsv",
        ["event", "array", "candidates", "retained", "outcome"],
        (
            [v[k] for k in ("event", "array", "candidates", "retained", "outcome")]
            for v in attempts
        ),
    )
    headers = list(SUMMARY_FIELDS) + LATE_FIELDS
    table(
        out / "array_measurements.tsv", headers, ([r[k] for k in headers] for r in rows)
    )
    flags = sorted([r for r in rows if r["review"] == "review"], key=priority)
    clean = sorted(
        [r for r in rows if r["review"] != "review"],
        key=lambda r: (r["event"], r["array"]),
    )
    chunks = []
    groups = []
    uncertain = [
        r
        for r in flags
        if int(r["stations"]) >= 10 and r["reason"] != "late waveforms differ"
    ]
    sparse = [r for r in flags if int(r["stations"]) < 10]
    late_only = [
        r
        for r in flags
        if int(r["stations"]) >= 10 and r["reason"] == "late waveforms differ"
    ]
    for name, grp in [
        ("Review these first P arrivals", uncertain),
        ("Fewer than ten accepted stations", sparse),
        ("Later waveforms differ after a stable first P", late_only),
        ("Remaining arrays", clean),
    ]:
        group = []
        for i in range(0, len(grp), 6):
            group.append(len(chunks))
            chunks.append(grp[i : i + 6])
        groups.append((name, group))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        stems = list(
            pool.map(
                sheet,
                [
                    (i + 1, g, measures, small, out, stamps)
                    for i, g in enumerate(chunks)
                ],
            )
        )
    nofig = [n for n in events if not index[n]]
    imaged = sum((results / n / "render-state.json").exists() for n in events)
    smalls = sum(bool(int(v["retained"])) for v in attempts)
    assert (
        len(rows)
        == sum(
            len(json.loads((results / n / "render-state.json").read_text())["arrays"])
            for n in events
            if (results / n / "render-state.json").exists()
        )
        + smalls
    )
    intro = f"""# Catalog first-P alignment review

**In short:** these figures show the first P waves of every imaged array, with the least certain alignments first. Use them to check whether the first arrivals of an array really line up before you trust its image.

**Review the first P in {len(uncertain)} imaged arrays from {len({r["event"] for r in uncertain})} earthquakes, starting with Mandalay Europe.** Separately, {len(sparse)} arrays retained fewer than ten stations and {len(late_only)} imaged arrays passed the onset tests but diverged later in the displayed waveforms. Multiple sources and propagation across a large aperture can both affect the later part of a seismogram. Each panel shows up to ten accepted vertical P seismograms at 0.02–1 Hz. Weakest at bottom, strongest at top. Each number at right is the signed correlation with the stack of the other traces in the shaded window. An accepted station can correlate poorly over this broader passband or a different time window. The station map uses the positive correlations measured for selection in the imaging band. We show traces spanning the full range of the measured correlations. Times are relative to shifted P. Each trace is normalized by its peak in the displayed interval.

Of the {len(events)} catalog earthquakes, {imaged} produced a backprojection. {len(nofig)} have no accepted array to display. The {len(rows):,} record sections include {smalls} arrays with too few stations to image. Every accepted station enters the measurements. The panels show a sample of the traces. [Download the first-P record sections (PDF)](../../pdfs/validation/mccc-review/README.pdf) · [Download the four alignment window trials (PDF)](../../pdfs/validation/mccc-review/window-trials.pdf) · [How stations are selected](../../guides/station-selection.md) · [Mandalay before and after](../mandalay-selection/README.md) · [Array measurements](array_measurements.tsv) · [Event outcomes](events.tsv) · [Other array attempts](other_array_outcomes.tsv)

The four window trials use all originally accepted station pairs, fixed polarity and the same lag convention. They compare the original window length, a 30 s window and windows extended to include 30% or 50% of the peak absolute amplitude of the low-frequency stack. Each window starts 5 s before P. The amplitude test uses the available earthquake waveform, ending at the earlier of the catalog time limit and the common trace coverage. Extension stops at +25 s. The tables give the first crossing and the fraction reached after re-alignment. The two low-frequency passes use 5 Hz sampling. The published shifts also include later onset checks. Each repeated solution is put on the same median time reference. New choices of stations require a new event reduction.

A first-P flag means at least three stations and 15% of the array differ by more than 1 s among window choices, the early CCC distribution is weak (10th percentile below 0.45 or at least a quarter below 0.70), the 30% crossing is late or unmet, or a sizable group differs from the production shifts by over 2 s. A separate late-waveform flag marks at least three traces and 20% of the array below 0.70 in the last ten seconds shown. Later radiation can vary with azimuth even when the first P is well aligned. Arrays below ten stations are listed for review. A single station has no independent stack CCC. Network credits and station coordinates are on the linked catalog event pages. [MCCC method](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [Catalog data credits](../../catalog_results/README.md)
"""
    md = [intro]
    alaska = out.parent / "tohoku-alaska"
    if (alaska / "Tohoku_Alaska_first_P.png").exists():
        md.extend(["## Tohoku, Japan · Alaska-centered frequency comparison\n",
                   "![Accepted first P arrivals in the three Alaska passbands](../tohoku-alaska/Tohoku_Alaska_first_P.png)",
                   "The same 103 station candidates entered each frequency test. Each section shows the accepted broadband first arrivals after the MCCC solution for that imaging band. [Station measurements, windows and source images](../tohoku-alaska/README.md)\n"])
    event_rows = []
    sheets = {}
    for heading, group in groups:
        md.append("## " + heading + "\n")
        for i in group:
            stem = stems[i]
            chunk = chunks[i]
            short = ", ".join(dict.fromkeys(r["place"].split(",")[0] for r in chunk))
            md.append(f"![Accepted P seismograms for {short}](figures/{stem}_P.png)\n")
            md.append(
                f"<details><summary>Window trials and station measurements · sheet {i + 1}</summary>\n"
            )
            md.append(
                f"![Four MCCC window trials for {short}](figures/{stem}_windows.png)\n"
            )
            for n in dict.fromkeys(r["event"] for r in chunk):
                sheets.setdefault(n, set()).add(i + 1)
                eventpath = f"../../catalog_results/{n[:4]}/{n}/README.md"
                link = (
                    f" · [Event figures]({eventpath})"
                    if (results / n / "render-state.json").exists()
                    else ""
                )
                md.append(f"- [{n} station measurements](stations/{n}.tsv){link}")
            md.append("\n</details>\n")
    md.append("## Earthquakes without a record section\n")
    md.append("| Event | Recorded outcome |\n|---|---|")
    for n in events:
        received = read_table(results / "progress" / (n + ".tsv"))
        outcome = {v["field"]: v["value"] for v in received}.get(
            "state", "no processing receipt"
        )
        if n in nofig:
            md.append(f"| {n} | {outcome} |")
        event_rows.append(
            (
                n,
                outcome,
                len(index[n]),
                sum(r["review"] == "review" for r in index[n]),
                ",".join(map(str, sorted(sheets.get(n, set())))) or "none",
            )
        )
    obsolete = {p for p in (out / "figures").glob("*.png")} - {
        out / "figures" / (stem + suffix)
        for stem in stems
        for suffix in ("_P.png", "_windows.png")
    }
    for image in obsolete:
        image.unlink()
    table(
        out / "events.tsv",
        ["event", "backprojection_outcome", "arrays_shown", "arrays_flagged", "sheets"],
        event_rows,
    )
    (out / "README.md").write_text("\n".join(md) + "\n")
    print(
        len(rows), "sections", len(stems), "sheets", len(flags), "flagged", flush=True
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("results", "measures", "small", "out", "stamps"):
        p.add_argument(arg, type=Path)
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    sys.path.insert(0, str(ROOT))
    from resource_monitoring.common import nice_catalog_work

    nice_catalog_work()
    assemble(a.results, a.measures, a.small, a.out, a.stamps, a.jobs)
