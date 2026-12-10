# How long should a waveform request wait?

Data centers can be slow. If we give up too early we lose stations, and if we wait too long one slow center holds up everything else. Each week we therefore repeat one download with our normal time limits, with all of them doubled, and with all of them tripled.

**Result for 2026-12-04 to 2026-12-06:** doubling every limit returned 3 more stations than the standard limits (+0.05%). Tripling every limit returned 3 more stations than the standard limits (+0.05%).

Each search asked the same 5,664 broadband stations for the same six minutes, at 00:00 and 12:00 UTC. A station counts once, even if it returned several of the minutes.

| Time limits | To make contact | Longest silence, up to 80 stations | Downloading time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|
| Standard | 20 s | 40 s | 280 s | 5,545 of 5,664 | 97.9% |
| Double | 40 s | 80 s | 560 s | 5,548 of 5,664 | 98.0% |
| Triple | 60 s | 120 s | 840 s | 5,548 of 5,664 | 98.0% |

**Longest silence:** we give up on a request if nothing arrives for this long. For more than 80 stations the limit grows by 0.5 s per station, so it is 100 s for 200 stations with the normal limits. A request that keeps receiving data is never stopped for being slow.

**Downloading time:** a stopwatch that runs only while a data center is working on one of our requests. When it reaches its limit, requests already under way get 20 s more to finish (40 or 60 s with longer limits), and no new ones are sent.

## What this test does not show

- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station (2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.
- Each search ran **on its own**. In the catalog, earthquakes share the data centers. [Several earthquakes downloading at once](../concurrent-downloads/README.md)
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

With the normal limits, 5 of 6 searches ran out of downloading time, with 1,440 station requests not sent or still arriving, all at webservices.ingv.it. A slow center can need two minutes or more for one request. This test has only one round per minute. An earthquake would ask for those stations again in its next round. [Several earthquakes downloading at once](../concurrent-downloads/README.md)

## Which stations were expected?

We cannot tell from a station list alone which stations really have data. So every day we ask for four minutes, chosen at random from two and three weeks earlier, and wait ten times longer than normal (200 s to make contact, 400 s of silence and 2,800 s of downloading time). A station is *expected* if it returned a vertical seismogram (HHZ or BHZ) for any of the four minutes. The list from 2026-12-09 has **5,664 stations**.

The four minutes were 2026-11-18 05:20 UTC, 2026-11-18 10:34 UTC, 2026-11-25 06:53 UTC, 2026-11-25 13:50 UTC. The same requests record which data center returned each station and how quickly each center answered. Earthquake downloads use that [station directory](station_directory.tsv) and the [center speeds](center_speed.tsv) to choose the order of data centers.

Every setting asked for the same stations and minutes, and each setting went first twice. EarthScope was asked first, then the other data centers for stations still missing. A station counts as returned when waveform samples fall inside the requested minute.

EarthScope was working before 18 of 18 searches, as shown by a known test minute. The data centers answered "too many requests" 0 times. The six searches sent 509 waveform requests with standard limits, 515 with double and 515 with triple. 5 of 18 searches ran out of downloading time. [Checks for each search](test_minutes.tsv)

[Four control minutes](control_minutes.tsv) · [Expected stations](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Latest daily control minutes](daily_control_minutes.tsv) · [Results for each station](station_returns.tsv) · [How earthquakes are downloaded](../../guides/data-acquisition.md)

## Earlier tests

- **December 4–6, 2026, with the present downloading time, before the limits for single requests were doubled** (then 10 s to make contact, and for every 80 stations 20 s of silence and 40 s in total). Standard, double and triple limits returned 5,124, 5,547 and 5,548 of 5,664 stations; all 423 stations gained by doubling were at INGV. [Counts](2026-12-06_test_minutes.tsv) · [Stations](2026-12-06_station_returns.tsv) · [Expected stations](2026-12-06_expected_stations.tsv)
- **November 27–29, 2026, when the stopwatch also ran during waits.** Requests had 48 stations. Standard, double and triple limits returned 5,334, 5,449 and 5,449 of 5,539 stations. [Counts](2026-11-29_test_minutes.tsv) · [Stations](2026-11-29_station_returns.tsv) · [Expected stations](2026-11-29_expected_stations.tsv)
- **The same week on the original 5,480-station list,** before the Spanish archive address was corrected: 5,387, 5,391 and 5,391 stations. [Counts](original_5480_test_minutes.tsv) · [Spanish archive check](fallback_archive_check.tsv)
- **The same week with every search held to 280 s.** Longer limits for single requests returned 5,117, 5,178 and 4,945 stations: when the whole search has a fixed time, longer waits for single requests leave less time for the rest. [Counts](fixed_budget_minutes.tsv)
- **November survey.** Each setting asked for a different third of the stations, so the totals could not be compared station by station. [Counts](timeout_yield.tsv)
