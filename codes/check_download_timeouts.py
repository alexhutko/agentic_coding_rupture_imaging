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

from download_queue import BUDGET, CONNECT_TIMEOUT, GRACE, READ_TIMEOUT, REFERENCE_ROWS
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



def budget_cut_offs(work):
    """Stations whose standard-limit request was unsent or cut off when network time ran out."""
    centers = defaultdict(int)
    searches = total = 0
    for path in sorted((work / "comparison_scaled").glob("*_1x/requests.tsv")):
        total += 1
        rows = [q for q in read_table(path) if "budget" in q["outcome"].lower()]
        searches += bool(rows)
        for q in rows:
            centers[q["provider"].split("://")[-1]] += int(q["rows"])
    ranked = sorted(centers.items(), key=lambda item: (-item[1], item[0]))
    return dict(searches=searches, total=total, rows=sum(centers.values()), centers=ranked)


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
            return "could not be compared because the standard limits returned no stations"
        if not diff:
            return "returned the same number of stations as the standard limits"
        word = "more" if diff > 0 else "fewer"
        return f"returned {abs(diff):,} {word} stations than the standard limits ({100 * diff / base:+.2f}%)"

    first, last = test_times[0][0], test_times[-1][0]
    lines = [
        "# How long should a waveform request wait?",
        "",
        "Data centers can be slow. If we give up too early we lose stations, and if we wait too long one slow "
        "center holds up everything else. Each week we therefore repeat one download with our normal time limits, "
        "with all of them doubled, and with all of them tripled.",
        "",
        f"**Result for {first} to {last}:** doubling every limit {change(2)}. Tripling every limit {change(3)}.",
        "",
        f"Each search asked the same {n:,} broadband stations for the same six minutes, at 00:00 and 12:00 UTC. "
        "A station counts once, even if it returned several of the minutes.",
        "",
        "| Time limits | To make contact | Longest silence, up to 80 stations | Downloading time for the whole search | Stations that returned data | Share of expected stations |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for f, label in ((1, "Standard"), (2, "Double"), (3, "Triple")):
        k = len(found[f])
        lines.append(
            f"| {label} | {CONNECT_TIMEOUT * f:g} s | {READ_TIMEOUT * f:g} s | "
            f"{BUDGET * f:g} s | {k:,} of {n:,} | {100 * k / n:.1f}% |"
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
        f"**Longest silence:** we give up on a request if nothing arrives for this long. For more than "
        f"{REFERENCE_ROWS} stations the limit grows by {READ_TIMEOUT / REFERENCE_ROWS:g} s per station, so it is "
        f"{READ_TIMEOUT * 200 / REFERENCE_ROWS:g} s for 200 stations with the normal limits. A request that keeps "
        "receiving data is never stopped for being slow.",
        "",
        "**Downloading time:** a stopwatch that runs only while a data center is working on one of our requests. "
        f"When it reaches its limit, requests already under way get {GRACE:g} s more to finish "
        f"({2 * GRACE:g} or {3 * GRACE:g} s with longer limits), and no new ones are sent.",
        "",
        "## What this test does not show",
        "",
        "- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station "
        "(2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.",
        "- Each search ran **on its own**. In the catalog, earthquakes share the data centers. "
        "[Several earthquakes downloading at once](../concurrent-downloads/README.md)",
        "- Stations are counted **worldwide**. A small change in the total can hide a whole network missing "
        "from one array. [Station outcomes for each imaged array](../download-completeness/README.md)",
        "",
        "## Stations returning each minute",
        "",
        "| UTC minute | Standard | Double | Triple |",
        "|---|---:|---:|---:|",
    ]
    for stamp, counts in sorted(counts_by_minute.items()):
        utc = stamp.replace("T", " ").removesuffix("Z")
        lines.append(f"| {utc} | {counts[1]:,} | {counts[2]:,} | {counts[3]:,} |")
    gained, lost = len(found[2] - found[1]), len(found[1] - found[2])
    station_sets = (
        f"All {len(found[1]):,} stations that returned with standard limits also returned with double limits, "
        f"which added {gained:,} stations."
        if not lost else
        f"Across the six minutes, {gained:,} stations returned only with double limits and {lost:,} only with "
        "standard limits."
    )
    if found[2] == found[3]:
        station_sets += " Double and triple limits returned exactly the same stations."
    else:
        station_sets += (f" Comparing double with triple limits, {len(found[3] - found[2]):,} stations returned "
                         f"only with triple limits and {len(found[2] - found[3]):,} only with double limits.")
    cut = budget_cut_offs(work)
    lines += [
        "",
        f"Doubling the limits returned more than 1% additional stations in {above_one_percent[2]} of {comparable} minutes, "
        f"and tripling them in {above_one_percent[3]} of {comparable}. "
        f"Standard limits returned more stations than double limits in {standard_ahead} of {len(counts_by_minute)} minutes. "
        "[Requests for each search](test_minutes.tsv)",
        "",
        station_sets,
    ]
    if cut["searches"]:
        top = ("all at " + cut["centers"][0][0] if len(cut["centers"]) == 1 else
               "mostly at " + ", ".join(f"{center} ({rows:,})" for center, rows in cut["centers"][:3]))
        lines += [
            "",
            f"With the normal limits, {cut['searches']} of {cut['total']} searches ran out of downloading time, with "
            f"{cut['rows']:,} station requests not sent or still arriving, {top}. A slow center can need two minutes "
            "or more for one request. This test has only one round per minute. An earthquake would ask for those "
            "stations again in its next round. "
            "[Several earthquakes downloading at once](../concurrent-downloads/README.md)",
        ]
    lines += [
        "",
        "## Which stations were expected?",
        "",
        "We cannot tell from a station list alone which stations really have data. So every day we ask for four "
        "minutes, chosen at random from two and three weeks earlier, and wait ten times longer than normal "
        f"({10 * CONNECT_TIMEOUT:g} s to make contact, {10 * READ_TIMEOUT:g} s of silence and "
        f"{10 * BUDGET:,g} s of downloading time). A station is *expected* if it returned "
        f"a vertical seismogram (HHZ or BHZ) for any of the four minutes. The list from {today} has **{n:,} stations**.",
        "",
        "The four minutes were "
        + ", ".join(f"{day} {m // 60:02d}:{m % 60:02d} UTC" for day, m in controls)
        + ". The same requests record which data center returned each station and how quickly each center "
        "answered. Earthquake downloads use that [station directory](station_directory.tsv) and the "
        "[center speeds](center_speed.tsv) to choose the order of data centers.",
        "",
        "Every setting asked for the same stations and minutes, and each setting went first twice. "
        "EarthScope was asked first, then the other data centers for stations still missing. "
        "A station counts as returned when waveform samples fall inside the requested minute.",
        "",
        f"EarthScope was working before {verified} of {len(attempts)} searches, as shown by a known test minute. "
        f"The data centers answered \"too many requests\" {throttled} times. "
        f"The six searches sent {started[0]:,} waveform requests with standard limits, {started[1]:,} with double "
        f"and {started[2]:,} with triple. {stopped} of {len(attempts)} searches ran out of downloading time. "
        "[Checks for each search](test_minutes.tsv)",
        "",
        "[Four control minutes](control_minutes.tsv) · [Expected stations](expected_stations.tsv) · "
        "[Latest daily station list](daily_expected_stations.tsv) · [Latest daily control minutes](daily_control_minutes.tsv) · "
        "[Results for each station](station_returns.tsv) · [How earthquakes are downloaded](../../guides/data-acquisition.md)",
        "",
    ]
    stops = archives_stopped_after_errors(work, attempts)
    if stops:
        lines += [
            "## Data centers that stopped after three errors",
            "",
            "After three failed requests, a search stops asking that data center. In "
            f"{len({(t, f) for t, f, *_ in stops})} of {len(attempts)} searches at least one center stopped this way. "
            "[Centers and skipped requests](archive_stops.tsv)",
            "",
        ]
    public = Path(__file__).resolve().parents[1] / "validation/download-timeouts"
    history = []
    if (public / "2026-12-06_test_minutes.tsv").is_file():
        history.append(
            "- **December 4–6, 2026, with the present downloading time, before the limits for single "
            "requests were doubled** (then 10 s to make contact, and for every 80 stations 20 s of silence and 40 s in total). "
            "Standard, double and triple limits returned 5,124, 5,547 and 5,548 of 5,664 stations; all 423 "
            "stations gained by doubling were at INGV. [Counts](2026-12-06_test_minutes.tsv) · "
            "[Stations](2026-12-06_station_returns.tsv) · [Expected stations](2026-12-06_expected_stations.tsv)")
    if (public / "2026-11-29_test_minutes.tsv").is_file():
        history.append(
            "- **November 27–29, 2026, when the stopwatch also ran during waits.** "
            "Requests had 48 stations. Standard, double and triple limits returned 5,334, 5,449 "
            "and 5,449 of 5,539 stations. [Counts](2026-11-29_test_minutes.tsv) · "
            "[Stations](2026-11-29_station_returns.tsv) · [Expected stations](2026-11-29_expected_stations.tsv)")
    if (public / "original_5480_test_minutes.tsv").is_file():
        history.append(
            "- **The same week on the original 5,480-station list,** before the Spanish archive address was "
            "corrected: 5,387, 5,391 and 5,391 stations. [Counts](original_5480_test_minutes.tsv) · "
            "[Spanish archive check](fallback_archive_check.tsv)")
    if (public / "fixed_budget_minutes.tsv").is_file():
        history.append(
            "- **The same week with every search held to 280 s.** Longer limits for single requests returned "
            "5,117, 5,178 and 4,945 stations: when the whole search has a fixed time, longer waits for single "
            "requests leave less time for the rest. [Counts](fixed_budget_minutes.tsv)")
    if (public / "timeout_yield.tsv").is_file():
        history.append(
            "- **November survey.** Each setting asked for a different third of the stations, so the totals "
            "could not be compared station by station. [Counts](timeout_yield.tsv)")
    if history:
        lines += ["## Earlier tests", "", *history, ""]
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
