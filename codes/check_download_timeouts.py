"""Measure how many of the same broadband stations return data at three timeout lengths.

Build a reference list once per UTC day from four older waveform minutes. For
the weekly comparison, request the same stations and minutes at all three
settings. Rotating the order gives each setting two turns going first.
"""

import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from itertools import permutations
import os
from pathlib import Path
from random import Random

from survey_broadband import arrange, inventory, minute, read_table, write_table


def reference_minutes(today):
    random = Random("waveform-return-control:" + today.isoformat())
    return [
        (today - timedelta(days=days), m)
        for days in (21, 14)
        for m in sorted(random.sample(range(1440), 2))
    ]


def fetch_minute(cache, work, day, clock, factor, sites, stations):
    hour, mi = divmod(clock, 60)
    path = work / f"{day}_{hour:02d}{mi:02d}UTC_{factor}x" / "sites.tsv"
    if not path.is_file():
        minute(
            cache,
            work,
            day.isoformat(),
            hour,
            factor,
            sites,
            stations,
            batch=200,
            minute_of_hour=mi,
        )
    return read_table(path)


def run(today, work, cache, test_end=None):
    work.mkdir(parents=True, exist_ok=True)
    os.environ["RUPTURE_DOWNLOAD_RUN"] = "timeout-control-" + today.isoformat()
    controls = reference_minutes(today)
    if not (work / "inventory.tsv").is_file():
        inventory(
            cache,
            [controls[0][0].isoformat(), (today - timedelta(days=7)).isoformat()],
            work,
        )
    sites, _ = arrange(read_table(work / "inventory.tsv"))
    # Keep each network's channels together in a bulk request. This is also
    # how the North American national networks are requested by the collector.
    offered = sorted(sites)
    returned = defaultdict(dict)
    control_counts = []
    for day, clock in controls:
        key = f"{day}T{clock // 60:02d}:{clock % 60:02d}Z"
        result = fetch_minute(cache, work, day, clock, 10, sites, offered)
        control_counts.append(
            (today, key, len(offered), sum(r["confirmed"] == "1" for r in result))
        )
        for r in result:
            if r["confirmed"] == "1":
                returned[r["network"], r["station"]][key] = r
    write_table(
        work / "control_minutes.tsv",
        (
            "date_checked_UTC",
            "requested_UTC_minute",
            "stations_requested",
            "stations_returned",
        ),
        control_counts,
    )
    if not returned:
        raise RuntimeError(
            "None of the four control minutes returned waveform samples."
        )
    # Which archive returned each station, and how quickly each archive answered.
    from station_directory import build

    build(
        [work / f"{day}_{clock // 60:02d}{clock % 60:02d}UTC_10x" for day, clock in controls],
        work,
    )
    roster = sorted(returned)
    rows = []
    for sta in roster:
        entries = returned[sta]
        times = sorted(entries)
        r = entries[times[0]]
        rows.append(
            (
                *sta,
                r["latitude"],
                r["longitude"],
                len(times),
                ",".join(times),
                r["channel"],
                r["returned_by"],
            )
        )
    write_table(
        work / "expected_stations.tsv",
        (
            "network",
            "station",
            "latitude",
            "longitude",
            "minutes_returned",
            "UTC_minutes",
            "first_channel",
            "first_archive",
        ),
        rows,
    )
    if test_end is None:
        return
    # The earlier fixed-budget experiment has different limits and cannot supply these results.
    compare = work / "comparison_scaled"
    compare.mkdir(exist_ok=True)
    test_times = [
        (test_end - timedelta(days=d), m) for d in (2, 1, 0) for m in (0, 720)
    ]
    trials = list(permutations((1, 2, 3)))
    Random("weekly-order:" + str(test_end)).shuffle(trials)
    outcomes = defaultdict(dict)
    summary = []
    for (day, m), order in zip(test_times, trials, strict=True):
        time = f"{day}T{m // 60:02d}:00Z"
        for turn, factor in enumerate(order, 1):
            result = fetch_minute(cache, compare, day, m, factor, sites, roster)
            if {(q["network"], q["station"]) for q in result} != set(roster):
                raise ValueError("The station list changed during the timeout test")
            hits = {
                (q["network"], q["station"]) for q in result if q["confirmed"] == "1"
            }
            outcomes[factor][time] = hits
            path = compare / f"{day}_{m // 60:02d}00UTC_{factor}x"
            calls = read_table(path / "download_requests.tsv")
            attempts = sum(q["service"] == "waveform" for q in calls)
            preflight = read_table(path / "download_checks.tsv")
            verified = any(q["purpose"] == "event preflight" and q["result"] == "verified" for q in preflight)
            batches = read_table(path / "requests.tsv")
            budget_stopped = sum("budget" in q["outcome"].lower() for q in batches)
            summary.append(
                (
                    time,
                    factor,
                    turn,
                    len(roster),
                    len(hits),
                    280 * factor,
                    60 * factor,
                    attempts,
                    budget_stopped,
                    sum(q["status"] == "429" for q in calls),
                    int(verified),
                )
            )
    write_table(
        work / "test_minutes.tsv",
        (
            "UTC_minute",
            "timeout_multiplier",
            "order_requested",
            "stations_requested",
            "stations_returned",
            "search_budget_s",
            "global_stall_s",
            "waveform_requests_started",
            "batches_stopped_by_search_budget",
            "HTTP_429",
            "EarthScope_control_verified",
        ),
        summary,
    )
    times = sorted(outcomes[1])
    write_table(
        work / "station_returns.tsv",
        ("network", "station", *(f"{t}_{f}x" for t in times for f in (1, 2, 3))),
        [
            (*s, *(int(s in outcomes[f][t]) for t in times for f in (1, 2, 3)))
            for s in roster
        ],
    )
    report(today, controls, work, test_times)



def archives_stopped_after_errors(work, attempts):
    """Count the bulk requests skipped when an archive reached three errors."""
    root = work / "comparison_scaled"
    if not root.is_dir():
        return []
    stops = []
    for trial in attempts:
        stamp = trial["UTC_minute"].replace("T", "_").replace(":", "").removesuffix("Z")
        factor = int(trial["timeout_multiplier"])
        requests = read_table(root / f"{stamp}UTC_{factor}x" / "requests.tsv")
        skipped = defaultdict(list)
        for row in requests:
            if "three request errors" in row["outcome"]:
                skipped[row["provider"]].append(int(row["rows"]))
        for provider, batches in sorted(skipped.items()):
            stops.append((trial["UTC_minute"], factor, provider, len(batches), sum(batches)))
    write_table(
        work / "archive_stops.tsv",
        ("UTC_minute", "timeout_multiplier", "archive", "bulk_requests_skipped", "channel_windows_in_skipped_requests"),
        stops,
    )
    return stops

def report(today, controls, work, test_times):
    records = read_table(work / "station_returns.tsv")
    n = len(records)
    found = {}
    for f in (1, 2, 3):
        cols = [k for k in records[0] if k.endswith(f"_{f}x")]
        found[f] = {
            (r["network"], r["station"])
            for r in records
            if any(r[k] == "1" for k in cols)
        }
    base = len(found[1])
    attempts = read_table(work / "test_minutes.tsv")
    started = [
        sum(
            int(q["waveform_requests_started"])
            for q in attempts
            if int(q["timeout_multiplier"]) == factor
        )
        for factor in (1, 2, 3)
    ]

    counts_by_minute = defaultdict(dict)
    for search in attempts:
        counts_by_minute[search["UTC_minute"]][int(search["timeout_multiplier"])] = int(
            search["stations_returned"]
        )
    verified = sum(q.get("EarthScope_control_verified") == "1" for q in attempts)
    throttled = sum(int(q.get("HTTP_429", 0)) for q in attempts)
    standard_ahead = sum(counts[1] > counts[2] for counts in counts_by_minute.values())
    stopped = sum(int(q["batches_stopped_by_search_budget"]) > 0 for q in attempts)

    def change(f):
        diff = len(found[f]) - base
        if not base:
            return "undefined because standard returned zero stations"
        return (
            f"{'increased' if diff > 0 else 'decreased'} by {abs(100 * diff / base):.2f}%"
            if diff
            else "stayed the same (0.00% change)"
        )

    lines = [
        "# How long should a waveform request wait?",
        "",
        f"When the time allowed for each request and the whole search was doubled, the number of stations returning waveforms {change(2)}. When both were tripled, it {change(3)}. Each station counts once, even if it returned all six minutes.",
        "",
        "| Request timeouts | Time to connect | Wait for data | Maximum time per request | Time for the whole search | Stations that returned data | Share of expected stations |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for f, label in ((1, "Standard"), (2, "Double"), (3, "Triple")):
        k = len(found[f])
        lines.append(
            f"| {label} | {10 * f} s | {20 * f} s | {40 * f} s | {280 * f} s | {k:,} of {n:,} | {100 * k / n:.1f}% |"
        )
    above_one_percent = {
        factor: sum(
            counts[factor] * 100 > counts[1] * 101
            for counts in counts_by_minute.values()
            if counts[1] > 0
        )
        for factor in (2, 3)
    }
    comparable = sum(counts[1] > 0 for counts in counts_by_minute.values())
    lines += [
        "",
        "After 280, 560 or 840 s, no new request starts. A download already in progress can take up to 20, 40 or 60 s more, respectively.",
        "",
        "## Stations returning each minute",
        "",
        "| UTC minute | 280 s | 560 s | 840 s |",
        "|---|---:|---:|---:|",
    ]
    for stamp, counts in sorted(counts_by_minute.items()):
        utc = stamp.replace("T", " ").removesuffix("Z")
        lines.append(f"| {utc} | {counts[1]:,} | {counts[2]:,} | {counts[3]:,} |")
    gained, lost = len(found[2] - found[1]), len(found[1] - found[2])
    station_sets = (
        f"All {len(found[1]):,} stations that returned at 280 s also returned at 560 s, which recovered {gained:,} additional stations."
        if not lost else
        f"Across the six minutes, {gained:,} stations returned at 560 s and missed at 280 s, while {lost:,} returned at 280 s and missed at 560 s."
    )
    if found[2] == found[3]:
        station_sets += " The 560 s and 840 s searches returned exactly the same station list across the six minutes."
    else:
        station_sets += (f" Comparing 560 with 840 s, {len(found[3] - found[2]):,} stations appeared at the longer limit "
                         f"and {len(found[2] - found[3]):,} appeared only at 560 s.")
    lines += [
        "",
        f"Doubling the limits returned more than 1% additional stations in {above_one_percent[2]} of {comparable} minutes. "
        f"Tripling them did so in {above_one_percent[3]} of {comparable}. "
        f"Standard timeouts returned more stations than double in {standard_ahead} of {len(counts_by_minute)} individual minutes. [Request counts](test_minutes.tsv)",
        "",
        station_sets,
        "",
        "## Which stations did we expect?",
        "",
        f"We requested four randomly chosen minutes from two and three weeks earlier. A station went on the list if it returned HHZ or BHZ samples in any of the four minutes. That gave **{n:,} expected stations**. The **10× baseline** used 100 s to connect, 200 s waiting for data and 400 s to finish each waveform request. It allowed 600 s with no data and 2,800 s to start requests across all archives. The control is repeated once per UTC day. This comparison uses the list from {today}.",
        "",
        "The four UTC minutes were "
        + ", ".join(f"{day} {m // 60:02d}:{m % 60:02d}" for day, m in controls)
        + ".",
        "",
        f"All three settings started with the same list of {n:,} stations. We asked for waveforms at 00:00 and 12:00 UTC on {test_times[0][0]}, {test_times[2][0]} and {test_times[4][0]}. Each setting was tested on all six minutes and went first twice. EarthScope was asked first, followed by other federated archives for missing stations. We counted a station once by network and station code whenever waveform samples fell inside the requested minute.",
        "",
        f"EarthScope returned the known waveform minute before {verified} of {len(attempts)} searches. The archives returned {throttled} HTTP 429 rate-limit responses. [Per-search checks](test_minutes.tsv)",
        "",
        f"The six searches started {started[0]:,} waveform requests at standard timeouts, {started[1]:,} at double and {started[2]:,} at triple. Time limits for a search with no incoming data were 60, 120 and 180 s. Across all settings, {stopped} of {len(attempts)} searches reached their respective time limits with requests still waiting.",
        "",
        "[Station counts at the four 10× baseline minutes](control_minutes.tsv) · [Expected station list for this comparison](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Four minutes requested in the latest daily control](daily_control_minutes.tsv) · [Returns for each minute](test_minutes.tsv) · [Results for each station](station_returns.tsv) · [Download rules](../../guides/data-acquisition.md)",
        "",
        "## What happened when every search stopped at 280 seconds?",
        "",
        "The November 27–29, 2026 comparison returned 5,117 stations at standard timeouts, 5,178 at double (+1.19%) and 4,945 at triple (−3.36%). All 18 searches hit the same 280 s limit. [Counts for each minute](fixed_budget_minutes.tsv) · [Station-by-station returns](fixed_budget_station_returns.tsv)",
        "",
        "## Why did the earlier test give different counts?",
        "",
        "In the November survey, standard timeouts returned 5,243 stations. Doubling the timeouts increased that count by 2.7% to 5,385. Tripling them decreased it by 3.6% to 5,055. Different stations were requested at a given minute under each setting. Those totals alone could not show whether a shorter timeout helped a particular station.",
        "",
        "[November survey counts](timeout_yield.tsv) · [Stations verified in the November survey](available_stations.png) · [Timing individual transfers](timed_transfers.tsv)",
        "",
    ]
    stops = archives_stopped_after_errors(work, attempts)
    source_minutes = [stamp for stamp, factor, host, _, _ in stops
                      if factor == 1 and "earthscope.org" in host]
    if source_minutes:
        stamp = max(source_minutes, key=lambda t: max(counts_by_minute[t].values()) - min(counts_by_minute[t].values()))
        counts = counts_by_minute[stamp]
        affected = sorted({factor for t, factor, host, _, _ in stops if t == stamp and "earthscope.org" in host})
        retired = " and ".join(f"{280 * k} s" for k in affected)
        search_word = "search" if len(affected) == 1 else "searches"
        utc = stamp.replace("T", " ").removesuffix("Z")
        pos = lines.index("## Which stations did we expect?")
        lines[pos:pos] = [
            f"At {utc} UTC, EarthScope reached the three-error limit during the {retired} {search_word}. "
            f"The known waveform minute had succeeded before the search. Across all archives that minute, "
            f"{counts[1]:,} stations returned at 280 s, {counts[2]:,} at 560 s and {counts[3]:,} at 840 s. "
            "[Archives that reached three errors](archive_stops.tsv)",
            "",
        ]
    public = Path(__file__).resolve().parents[1] / "validation/download-timeouts"
    if (public / "fallback_archive_check.tsv").is_file():
        before = lines.index("## What happened when every search stopped at 280 seconds?")
        lines[before:before] = [
            "## What changed when the Spanish archive address was corrected?",
            "",
            "The original inventory shortened the Spanish waveform archive address. Four 10× control minutes at the corrected address recovered 59 additional stations. The original list had 5,480 stations and the revised list had 5,539. The two Spanish stations already on the original list returned data in all 18 searches. [Four-minute check for Spain](fallback_archive_check.tsv)",
            "",
            "On the original 5,480-station list, the 280, 560 and 840 s searches returned 5,387, 5,391 and 5,391 distinct stations. Longer waits mattered more for some individual minutes. On November 29 at 12:00 UTC, doubling recovered 519 stations, including 416 from Italy’s INGV archive. At the standard limits, that archive stopped after three request errors. [Original counts](original_5480_test_minutes.tsv) · [Stations recovered by archive](original_5480_extra_stations_by_archive.tsv) · [Original 10× control](original_5480_control_minutes.tsv)",
            "",
        ]
    earlier_roster = public / "original_5480_expected_stations.tsv"
    if test_times[-1][0] == date(2026, 11, 29) and earlier_roster.is_file():
        original = {(r["network"], r["station"]) for r in read_table(earlier_roster)}
        expected = {(r["network"], r["station"]) for r in records}
        if original < expected:
            common = [len(found[k] & original) for k in (1, 2, 3)]
            added = [len(found[k] - original) for k in (1, 2, 3)]
            pos = lines.index("## What happened when every search stopped at 280 seconds?")
            lines[pos:pos] = [
                f"On the {len(original):,} stations shared by the two tests, the repeat returned {common[0]:,}, {common[1]:,} and {common[2]:,} stations. "
                f"On the {len(expected - original):,} added stations, it returned {added[0]}, {added[1]} and {added[2]}. Both tests used the same historical minutes. The requests reached the archives at different times. [Original station list](original_5480_expected_stations.tsv)",
                "",
            ]
    (work / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--day", type=date.fromisoformat, default=datetime.now(timezone.utc).date()
    )
    p.add_argument("--test-end", type=date.fromisoformat)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    a = p.parse_args()
    run(a.day, a.work, a.cache, a.test_end)
