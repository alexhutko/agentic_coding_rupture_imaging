# How long should a waveform request wait?

Every download time limit was set to its standard value, to double and to triple. The same 5,664 broadband stations were asked for the same six one-minute records (2026-12-04 to 2026-12-06, 00:00 and 12:00 UTC) at each setting. Doubling every limit returned 3 more stations than the standard limits (+0.05%). Tripling every limit returned 3 more stations than the standard limits (+0.05%). Each station counts once, whichever minutes it returned.

| Time limits | Connect | Pause in incoming data | Network time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|
| Standard | 20 s | 40 s | 280 s | 5,545 of 5,664 | 97.9% |
| Double | 40 s | 80 s | 560 s | 5,548 of 5,664 | 98.0% |
| Triple | 60 s | 120 s | 840 s | 5,548 of 5,664 | 98.0% |

The pause limit is for a request of 80 stations and grows in proportion for larger requests; a 200-station request may wait 100 s at the standard setting, including before the first byte. A request that keeps receiving data is not cut off.

*Network time* counts only seconds while at least one of the search's requests is being transferred. Time spent waiting for a free slot at a data center does not count. After 280, 560 or 840 s of network time, no new request starts; a request already under way may finish within 20, 40 or 60 s more.

## What this test does not show

- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station (2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.
- Each search ran **on its own**. In the catalog, several earthquakes share each data center's three request slots. [Several earthquakes downloading at once](../concurrent-downloads/README.md) tests that case.
- Stations are counted **worldwide**. A small change in the total can hide a whole network missing from one array. [Station outcomes for each imaged array](../download-completeness/README.md)

## Stations returning each minute

| UTC minute | Standard | Double | Triple |
|---|---:|---:|---:|
| 2026-12-04 00:00 | 4,973 | 5,302 | 5,302 |
| 2026-12-04 12:00 | 5,116 | 5,272 | 5,272 |
| 2026-12-05 00:00 | 4,868 | 5,288 | 5,288 |
| 2026-12-05 12:00 | 5,474 | 5,474 | 5,474 |
| 2026-12-06 00:00 | 5,127 | 5,288 | 5,288 |
| 2026-12-06 12:00 | 5,308 | 5,468 | 5,468 |

Doubling the limits returned more than 1% additional stations in 5 of 6 minutes, and tripling them in 5 of 6. Standard limits returned more stations than double limits in 0 of 6 minutes. [Requests for each search](test_minutes.tsv)

All 5,545 stations that returned with standard limits also returned with double limits, which added 3 stations. Double and triple limits returned exactly the same stations.

With standard limits, 5 of 6 searches reached their 280 s of network time with 1,440 station requests unsent or still arriving, all at webservices.ingv.it. A request that keeps receiving data is no longer cut off by its own limit, so a slow center can hold a request for two minutes or more and reach the search's time limit instead. This test makes one pass per minute; an earthquake download sends those stations again in its next pass. [Several earthquakes downloading at once](../concurrent-downloads/README.md)

## Which stations were expected?

Each UTC day, the control asks for four randomly chosen minutes from two and three weeks earlier, with every time limit ten times the standard value (200 s to connect, 400 s for a pause in incoming data and 2,800 s of network time for the search). A station is expected if it returned HHZ or BHZ samples in any of the four minutes. The list from 2026-12-09 has **5,664 stations**.

The four minutes were 2026-11-18 05:20 UTC, 2026-11-18 10:34 UTC, 2026-11-25 06:53 UTC, 2026-11-25 13:50 UTC. The same requests record which data center returned each station and how quickly each center answered. Earthquake downloads use that [station directory](station_directory.tsv) and the [center speeds](center_speed.tsv) to choose the order of data centers.

Every setting asked for the same stations and minutes, and each setting went first twice. EarthScope was asked first, then the other data centers for stations still missing. A station counts as returned when waveform samples fall inside the requested minute.

EarthScope returned its known check minute before 18 of 18 searches. The data centers returned 0 HTTP 429 (too many requests) replies. The six searches sent 509 waveform requests with standard limits, 515 with double and 515 with triple. 5 of 18 searches reached their network-time limit with requests unsent or still arriving. [Checks for each search](test_minutes.tsv)

[Four control minutes](control_minutes.tsv) · [Expected stations](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Latest daily control minutes](daily_control_minutes.tsv) · [Results for each station](station_returns.tsv) · [How earthquakes are downloaded](../../guides/data-acquisition.md)

## Earlier tests

- **December 4–6, 2026, with network time and 200-station requests, before the per-request limits were doubled** (then 10 s to connect, 20 s pause and 40 s per request for every 80 stations). Standard, double and triple limits returned 5,124, 5,547 and 5,548 of 5,664 stations; all 423 stations gained by doubling were at INGV. [Counts](2026-12-06_test_minutes.tsv) · [Stations](2026-12-06_station_returns.tsv) · [Expected stations](2026-12-06_expected_stations.tsv)
- **November 27–29, 2026, before the network-time change.** The search time also counted waiting for slots, and requests held 48 stations. Standard, double and triple limits returned 5,334, 5,449 and 5,449 of 5,539 stations. [Counts](2026-11-29_test_minutes.tsv) · [Stations](2026-11-29_station_returns.tsv) · [Expected stations](2026-11-29_expected_stations.tsv)
- **The same week on the original 5,480-station list,** before the Spanish archive address was corrected: 5,387, 5,391 and 5,391 stations. [Counts](original_5480_test_minutes.tsv) · [Spanish archive check](fallback_archive_check.tsv)
- **The same week with every search held to 280 s.** Longer limits for single requests returned 5,117, 5,178 and 4,945 stations: when the whole search has a fixed time, longer waits for single requests leave less time for the rest. [Counts](fixed_budget_minutes.tsv)
- **November survey.** Each setting asked for a different third of the stations, so the totals could not be compared station by station. [Counts](timeout_yield.tsv)
