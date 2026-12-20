# How long should a waveform request wait?

Data centers can be slow. If the program gives up too early, stations are lost. If it waits too long, one slow center holds up everything else. Each week one download is therefore repeated with the normal time limits, with all of them doubled, and with all of them tripled.

**Result for 2026-12-11 to 2026-12-13:** doubling every limit returned 434 more stations than the standard limits (+8.51%). Tripling every limit returned 435 more stations than the standard limits (+8.53%).

Each search asked the same 5,685 broadband stations for the same six minutes, at 00:00 and 12:00 UTC. A station counts once, even if it returned several of the minutes.

| Time limits | To make contact | Longest silence, up to 80 stations | Downloading time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|
| Standard | 20 s | 40 s | 280 s | 5,102 of 5,685 | 89.7% |
| Double | 40 s | 80 s | 560 s | 5,536 of 5,685 | 97.4% |
| Triple | 60 s | 120 s | 840 s | 5,537 of 5,685 | 97.4% |

**Longest silence:** a request is abandoned if nothing arrives for this long. For more than 80 stations the limit grows by 0.5 s per station, so it is 100 s for 200 stations with the normal limits. A request that keeps receiving data is never stopped for being slow.

**Downloading time:** a stopwatch that runs only while a data center is working on a request. When it reaches its limit, requests already under way get 20 s more to finish (40 or 60 s with longer limits), and no new ones are sent.

## What this test does not show

- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station (2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.
- Each search ran **on its own**. In the catalog, earthquakes share the data centers. [Several earthquakes downloading at once](../concurrent-downloads/README.md)
- Stations are counted **worldwide**. A small change in the total can hide a whole network missing from one array. [Station outcomes for each imaged array](../download-completeness/README.md)

## Stations returning each minute

| UTC minute | Standard | Double | Triple |
|---|---:|---:|---:|
| 2026-12-11 00:00 | 4,896 | 5,159 | 5,326 |
| 2026-12-11 12:00 | 5,028 | 5,460 | 5,460 |
| 2026-12-12 00:00 | 4,859 | 5,284 | 5,284 |
| 2026-12-12 12:00 | 5,007 | 5,268 | 5,435 |
| 2026-12-13 00:00 | 4,849 | 5,276 | 5,275 |
| 2026-12-13 12:00 | 4,225 | 5,264 | 5,179 |

Doubling the limits returned more than 1% additional stations in 6 of 6 minutes, and tripling them in 6 of 6. Standard limits returned more stations than double limits in 0 of 6 minutes.

All 5,102 stations that returned with standard limits also returned with double limits, which added 434 stations. Comparing double with triple limits, 1 stations returned only with triple limits and 0 only with double limits.

With the normal limits, 6 of 6 searches ran out of downloading time, with 4,719 station requests not sent or still arriving, mostly at webservices.ingv.it (3,002), service.earthscope.org (868), www.orfeus-eu.org (552). A slow center can need two minutes or more for one request. This test has only one round per minute. An earthquake would ask for those stations again in its next round. [Several earthquakes downloading at once](../concurrent-downloads/README.md)

## Which stations were expected?

A station list alone does not show which stations really have data. So every day the program asks for four minutes, chosen at random from two and three weeks earlier, and waits ten times longer than normal (200 s to make contact, 400 s of silence and 2,800 s of downloading time). A station is *expected* if it returned a vertical seismogram (HHZ or BHZ) for any of the four minutes. The list from 2026-12-20 has **5,685 stations**.

The four minutes were 2026-11-29 03:08 UTC, 2026-11-29 05:17 UTC, 2026-12-06 14:05 UTC, 2026-12-06 21:21 UTC. The same requests record which data center returned each station and how quickly each center answered. Earthquake downloads use that [station directory](station_directory.tsv) and the [center speeds](center_speed.tsv) to choose the order of data centers.

Every setting asked for the same stations and minutes, and each setting went first twice. EarthScope was asked first, then the other data centers for stations still missing. A station counts as returned when waveform samples fall inside the requested minute.

EarthScope was working before 18 of 18 searches, as shown by a known test minute. The data centers answered "too many requests" 0 times. The six searches sent 494 waveform requests with standard limits, 525 with double and 523 with triple. 8 of 18 searches ran out of downloading time.

[How earthquakes are downloaded](../../guides/data-acquisition.md)

## Tables

Plain text, with columns separated by tabs.

| Table | What it contains |
|---|---|
| [Expected stations](expected_stations.tsv) | One row per station: its location, how many of the four minutes it returned, its first channel (HHZ or BHZ), and the data center that sent it |
| [Results for each station](station_returns.tsv) | One row per station and one column per search. The column name gives the minute and the limits (1x standard, 2x double, 3x triple). 1 means the station returned data, 0 means it did not. |
| [Results for each search](test_minutes.tsv) | One row per search: the limits, the stations requested and returned, the requests sent, and whether the search ran out of time |
