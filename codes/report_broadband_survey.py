"""Map observed broadband stations and compare randomized timeout assignments."""

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from bp_data import spaced_stations
from station_maps import StationMap, REGIONS, OTHER, region_for
from survey_broadband import read_table, write_table


def report(work, out):
    work = Path(work)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    arms = sorted(work.glob("*UTC_*x/sites.tsv"))
    if len(arms) != 18:
        raise ValueError(
            f"Expected 18 completed time/timeout groups, found {len(arms)}"
        )
    sites = {}
    unique = {k: set() for k in (1, 2, 3)}
    attempts = Counter()
    hits = Counter()
    offered = set()
    by_minute = []
    dates = set()
    observations = []
    header = (
        "date_UTC",
        "minute_UTC",
        "network",
        "station",
        "location",
        "channel",
        "latitude",
        "longitude",
        "returned_by",
    )
    retirements = set()
    failures = set()
    for f in arms:
        rows = read_table(f)
        arm = int(rows[0]["timeout_factor"])
        day = rows[0]["date_UTC"]
        hour = int(rows[0]["hour_UTC"])
        dates.add(day)
        ok = 0
        es = 0
        for q in rows:
            key = q["network"], q["station"]
            offered.add(key)
            attempts[arm] += 1
            if q["confirmed"] != "1":
                continue
            ok += 1
            hits[arm] += 1
            unique[arm].add(key)
            es += "earthscope" in q["returned_by"]
            item = (
                day,
                f"{hour:02d}:00",
                *key,
                q["location"],
                q["channel"],
                q["latitude"],
                q["longitude"],
                q["returned_by"],
            )
            observations.append(item)
            sites.setdefault(key, item)
        actual = read_table(f.parent / "download_requests.tsv")
        stops = [r["outcome"] for r in read_table(f.parent / "requests.tsv")]
        retired = {r["center"] for r in actual if r["status"] == "429"}
        retirements.update(retired)
        affected = {r["center"] for r in actual if r["outcome"] != "received"}
        failures.update(affected)
        by_minute.append(
            (
                day,
                f"{hour:02d}:00",
                arm,
                len(rows),
                ok,
                es,
                len([v for v in actual if v["service"] == "waveform"]),
                sum("no data from any center" in x for x in stops),
                sum("budget" in x for x in stops),
                ",".join(sorted(affected)),
                ",".join(sorted(retired)) or "none",
            )
        )
    for p in sorted((work / "north-america").glob("*/confirmed.tsv")):
        for q in read_table(p):
            item = tuple(q[c] for c in header)
            sites.setdefault((q["network"], q["station"]), item)
            observations.append(item)
    if not sites:
        raise RuntimeError("No waveform returned during the weekly survey")
    dates = sorted(dates)
    keys = sorted(sites)
    write_table(
        out / "available_stations_observations.tsv", header, sorted(set(observations))
    )
    write_table(
        out / "available_stations.tsv",
        (
            "date_UTC",
            "network",
            "station",
            "location",
            "channel",
            "latitude",
            "longitude",
            "minute_UTC",
            "returned_by",
        ),
        [(v[0], *v[2:8], v[1], v[8]) for k in keys if (v := sites[k])],
    )
    write_table(
        out / "available_stations_timeouts.tsv",
        (
            "date_UTC",
            "minute_UTC",
            "timeout_factor",
            "assigned_stations",
            "confirmed_stations",
            "earthscope_stations",
            "waveform_request_starts",
            "batches_stopped_by_stall",
            "batches_stopped_by_budget",
            "archives_with_errors",
            "HTTP_429_archives",
        ),
        by_minute,
    )
    write_table(
        out / "available_stations_search.tsv",
        (
            "date_UTC",
            "first_date_UTC",
            "offered_stations",
            "waveform_confirmed_stations",
            "search",
            "incomplete_archives",
            "archives_at_error_limit",
            "minute_UTC",
        ),
        [
            (
                dates[-1],
                dates[0],
                len(offered),
                len(sites),
                "partial"
                if failures or any(r[7] or r[8] for r in by_minute)
                else "completed",
                ", ".join(sorted(failures)),
                ", ".join(sorted(retirements)),
                "00:00,12:00",
            )
        ],
    )
    lat = np.array([float(sites[k][6]) for k in keys])
    lon = np.array([float(sites[k][7]) for k in keys])
    ids = np.array([".".join(k) for k in keys])
    region = np.array([region_for(a, b) or "Other" for a, b in zip(lat, lon)])
    keep = spaced_stations(
        lat,
        lon,
        ids,
        np.ones(len(keys), bool),
        np.ones(len(keys)),
        np.ones(len(keys)),
        50,
    )
    fig = plt.figure(figsize=(9, 7.85))
    fig.suptitle(
        "Broadband stations that returned vertical seismograms", size=15, y=0.976
    )
    fig.text(
        0.5,
        0.927,
        f"{dates[0]} – {dates[-1]}   ·   00 and 12 UTC   ·   N={len(sites):,} stations",
        ha="center",
        fontsize=10,
    )
    ax = fig.add_axes([0.075, 0.465, 0.85, 0.435])
    geo = StationMap(ax, [], [], world=True)
    for name, color in [("Other", OTHER), *((n, v[1]) for n, v in REGIONS.items())]:
        use = (region == name) & keep
        geo.stations(
            lon[use], lat[use], marker="^", s=8, linewidth=0, color=color, zorder=3
        )
    for n, ((a, b), col, _) in REGIONS.items():
        x, y = geo.xy(b, a)
        ax.plot(x, y, "+", ms=19, mew=4.8, color="white", zorder=4)
        ax.plot(x, y, "+", ms=17, mew=2.8, color=col, zorder=5)
        ax.annotate(
            n,
            (x, y),
            xytext=(4, 8),
            textcoords="offset points",
            fontsize=7.5,
            zorder=6,
            bbox=dict(fc="white", ec="none", pad=0.7, alpha=0.85),
        )
    ax = fig.add_axes([0.075, 0.105, 0.85, 0.30])
    geo = StationMap(ax, [-129, -64, -128, -65], [23, 23, 52, 52], center=(-98, 38))
    use = (lon >= -129) & (lon <= -64) & (lat >= 23) & (lat <= 52) & keep
    geo.stations(
        lon[use],
        lat[use],
        marker="^",
        s=10,
        linewidth=0.15,
        edgecolor="white",
        color=REGIONS["North America"][1],
        zorder=3,
    )
    x, y = geo.xy(-98.4, 38.9)
    ax.plot(x, y, "+", ms=16, mew=4.1, color="white", zorder=4)
    ax.plot(x, y, "+", ms=14, mew=2.3, color=REGIONS["North America"][1], zorder=5)
    interior = (32 <= lat) & (lat <= 47) & (-110 <= lon) & (lon <= -87)
    ax.set_title(
        f"North America   ·   {interior.sum():,} returned stations in the central US (32–47°N, 110–87°W)",
        fontsize=10,
    )
    fig.text(
        0.5,
        0.034,
        f"Triangles show {keep.sum():,} stations at least 50 km apart on the map. Counts include every distinct network and station.\nAn archive timeout leaves a gap in this survey. Metadata and availability replies alone do not qualify a station.",
        ha="center",
        fontsize=8,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("available_stations." + ext), dpi=185, facecolor="white")
    plt.close(fig)
    baseline = unique[1]
    write_table(
        out / "timeout_yield.tsv",
        (
            "timeout_factor",
            "assigned_station_minutes",
            "returned_station_minutes",
            "distinct_stations",
            "only_at_this_limit_vs_standard",
            "only_at_standard",
            "net_difference_pct_of_standard",
        ),
        [
            (
                i,
                attempts[i],
                hits[i],
                len(unique[i]),
                len(unique[i] - baseline),
                len(baseline - unique[i]),
                round(
                    100 * (len(unique[i]) - len(baseline)) / max(len(baseline), 1), 2
                ),
            )
            for i in (1, 2, 3)
        ],
    )
    return len(sites)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    report(args.work, args.out)
