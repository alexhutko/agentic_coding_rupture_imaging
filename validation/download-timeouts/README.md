# How long should a waveform request wait?

Every download time limit was set to its standard value, to double and to triple. The same 5,664 broadband stations were asked for the same six one-minute records (2026-12-04 to 2026-12-06, 00:00 and 12:00 UTC) at each setting. Doubling every limit returned 423 more stations than the standard limits (+8.26%). Tripling every limit returned 424 more stations than the standard limits (+8.27%). Each station counts once, whichever minutes it returned.

| Time limits | Connect | Pause in incoming data | One request | Network time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 10 s | 20 s | 40 s | 280 s | 5,124 of 5,664 | 90.5% |
| Double | 20 s | 40 s | 80 s | 560 s | 5,547 of 5,664 | 97.9% |
| Triple | 30 s | 60 s | 120 s | 840 s | 5,548 of 5,664 | 98.0% |

The pause and one-request limits are for a request of 80 stations and grow in proportion for larger requests; a 200-station request gets 50 s and 100 s at the standard setting.

*Network time* counts only seconds while at least one of the search's requests is being transferred. Time spent waiting for a free slot at a data center does not count. After 280, 560 or 840 s of network time, no new request starts; a request already under way may finish within 20, 40 or 60 s more.

**What changed after this test.** All 423 stations that returned only with double limits are at INGV (319 in the IV network). INGV sends data steadily but slowly. With standard limits all 30 of its requests timed out; with double limits 10 still did, in both December 4 minutes; with triple limits none did. In the eight-earthquake test, every INGV request that failed was cut off at the one-request limit while its data were still arriving, at about 0.75 s per station against the 0.5 s allowed. EarthScope, separately, needed about 0.25–0.3 s per station before its first byte with 200-station requests, right at the 20 s per 80 stations allowed. From December 9, 2026: a request that keeps receiving data is no longer cut off; only a pause or the end of the pass's network time ends it. The connect and pause limits are doubled (20 s, and 40 s per 80 stations). Network time per pass stays at 280 s, because no search reached it and an earthquake that does gets another pass. [Decision](../../Working_Decisions.md) · [Stations](2026-12-06_station_returns.tsv)

## What this test does not show

- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station (2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.
- Each search ran **on its own**. In the catalog, several earthquakes share each data center's three request slots. [Several earthquakes downloading at once](../concurrent-downloads/README.md) tests that case.
- Stations are counted **worldwide**. A small change in the total can hide a whole network missing from one array. [Station outcomes for each imaged array](../download-completeness/README.md)

## Stations returning each minute

| UTC minute | Standard | Double | Triple |
|---|---:|---:|---:|
| 2026-12-04 00:00 | 4,793 | 4,698 | 5,302 |
| 2026-12-04 12:00 | 4,763 | 4,859 | 5,272 |
| 2026-12-05 00:00 | 4,868 | 5,288 | 5,288 |
| 2026-12-05 12:00 | 5,055 | 5,212 | 5,474 |
| 2026-12-06 00:00 | 4,867 | 5,288 | 5,288 |
| 2026-12-06 12:00 | 5,050 | 5,468 | 5,468 |

Doubling the limits returned more than 1% additional stations in 5 of 6 minutes, and tripling them in 6 of 6. Standard limits returned more stations than double limits in 1 of 6 minutes. [Requests for each search](test_minutes.tsv)

All 5,124 stations that returned with standard limits also returned with double limits, which added 423 stations. Comparing double with triple limits, 1 stations returned only with triple limits and 0 only with double limits.

## Which stations were expected?

Each UTC day, the control asks for four randomly chosen minutes from two and three weeks earlier, with every time limit ten times the standard value (100 s to connect, 200 s for a pause in incoming data, 400 s for one request and 2,800 s of network time for the search). A station is expected if it returned HHZ or BHZ samples in any of the four minutes. The list from 2026-12-09 has **5,664 stations**.

The four minutes were 2026-11-18 05:20 UTC, 2026-11-18 10:34 UTC, 2026-11-25 06:53 UTC, 2026-11-25 13:50 UTC. The same requests record which data center returned each station and how quickly each center answered. Earthquake downloads use that [station directory](station_directory.tsv) and the [center speeds](center_speed.tsv) to choose the order of data centers.

Every setting asked for the same stations and minutes, and each setting went first twice. EarthScope was asked first, then the other data centers for stations still missing. A station counts as returned when waveform samples fall inside the requested minute.

EarthScope returned its known check minute before 18 of 18 searches. The data centers returned 0 HTTP 429 (too many requests) replies. The six searches sent 516 waveform requests with standard limits, 512 with double and 516 with triple. 0 of 18 searches reached their network-time limit with requests still unsent. [Checks for each search](test_minutes.tsv)

[Four control minutes](control_minutes.tsv) · [Expected stations](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Latest daily control minutes](daily_control_minutes.tsv) · [Results for each station](station_returns.tsv) · [How earthquakes are downloaded](../../guides/data-acquisition.md)

## Data centers that stopped after three errors

After three failed requests, a search stops asking that data center. In 1 of 18 searches at least one center stopped this way. [Centers and skipped requests](archive_stops.tsv)

## Earlier tests

- **November 27–29, 2026, before the network-time change.** The search time also counted waiting for slots, and requests held 48 stations. Standard, double and triple limits returned 5,334, 5,449 and 5,449 of 5,539 stations. [Counts](2026-11-29_test_minutes.tsv) · [Stations](2026-11-29_station_returns.tsv) · [Expected stations](2026-11-29_expected_stations.tsv)
- **The same week on the original 5,480-station list,** before the Spanish archive address was corrected: 5,387, 5,391 and 5,391 stations. [Counts](original_5480_test_minutes.tsv) · [Spanish archive check](fallback_archive_check.tsv)
- **The same week with every search held to 280 s.** Longer limits for single requests returned 5,117, 5,178 and 4,945 stations: when the whole search has a fixed time, longer waits for single requests leave less time for the rest. [Counts](fixed_budget_minutes.tsv)
- **November survey.** Each setting asked for a different third of the stations, so the totals could not be compared station by station. [Counts](timeout_yield.tsv)
