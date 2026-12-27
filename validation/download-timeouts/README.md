# How long should a waveform request wait?

Data centers can be slow. If the program gives up too early, stations are lost. If it waits too long, one slow center holds up everything else. Each week one download is therefore repeated with the normal time limits, with all of them doubled, and with all of them tripled.

**Result for 2026-12-18 to 2026-12-20:** doubling every limit returned 3,335 more stations than the standard limits (+152.21%). Tripling every limit returned 3,337 more stations than the standard limits (+152.30%).

Each search asked the same 5,648 broadband stations for the same six minutes, at 00:00 and 12:00 UTC. A station counts once, even if it returned several of the minutes.

| Time limits | To make contact | Longest silence, up to 80 stations | Downloading time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|
| Standard | 20 s | 40 s | 280 s | 2,191 of 5,648 | 38.8% |
| Double | 40 s | 80 s | 560 s | 5,526 of 5,648 | 97.8% |
| Triple | 60 s | 120 s | 840 s | 5,528 of 5,648 | 97.9% |

**Longest silence:** a request is abandoned if nothing arrives for this long. For more than 80 stations the limit grows by 0.5 s per station, so it is 100 s for 200 stations with the normal limits. A request that keeps receiving data is never stopped for being slow.

**Downloading time:** a stopwatch that runs only while a data center is working on a request. When it reaches its limit, requests already under way get 20 s more to finish (40 or 60 s with longer limits), and no new ones are sent.

## What this test does not show

- It downloads **one minute** per station. An earthquake asks for about 6½ minutes per station (2½ minutes before the P arrival to 1 minute after the end of the imaging window), so each reply is several times larger.
- Each search ran **on its own**. In the catalog, earthquakes share the data centers. [Several earthquakes downloading at once](../concurrent-downloads/README.md)
- Stations are counted **worldwide**. A small change in the total can hide a whole network missing from one array. [Station outcomes for each imaged array](../download-completeness/README.md)

## Stations returning each minute

| UTC minute | Standard | Double | Triple |
|---|---:|---:|---:|
| 2026-12-18 00:00 | 1,022 | 4,862 | 5,118 |
| 2026-12-18 12:00 | 1,323 | 5,465 | 5,465 |
| 2026-12-19 00:00 | 518 | 3,454 | 4,970 |
| 2026-12-19 12:00 | 1,031 | 4,485 | 5,401 |
| 2026-12-20 00:00 | 1,582 | 4,514 | 4,848 |
| 2026-12-20 12:00 | 1,288 | 4,967 | 5,177 |

Doubling the limits returned more than 1% additional stations in 6 of 6 minutes, and tripling them in 6 of 6. Standard limits returned more stations than double limits in 0 of 6 minutes.

Across the six minutes, 3,336 stations returned only with double limits and 1 only with standard limits. Comparing double with triple limits, 4 stations returned only with triple limits and 2 only with double limits.

With the normal limits, 5 of 6 searches ran out of downloading time, with 41,452 station requests not sent or still arriving, mostly at service.earthscope.org (20,848), www.orfeus-eu.org (3,453), webservices.ingv.it (2,626). A slow center can need two minutes or more for one request. This test has only one round per minute. An earthquake would ask for those stations again in its next round. [Several earthquakes downloading at once](../concurrent-downloads/README.md)

## Which stations were expected?

A station list alone does not show which stations really have data. So every day the program asks for four minutes, chosen at random from two and three weeks earlier, and waits ten times longer than normal (200 s to make contact, 400 s of silence and 2,800 s of downloading time). A station is *expected* if it returned a vertical seismogram (HHZ or BHZ) for any of the four minutes. The list from 2026-12-27 has **5,648 stations**.

The four minutes were 2026-12-06 09:41 UTC, 2026-12-06 13:45 UTC, 2026-12-13 03:18 UTC, 2026-12-13 22:46 UTC. The same requests record which data center returned each station and how quickly each center answered. Earthquake downloads use that [station directory](station_directory.tsv) and the [center speeds](center_speed.tsv) to choose the order of data centers.

Every setting asked for the same stations and minutes, and each setting went first twice. EarthScope was asked first, then the other data centers for stations still missing. A station counts as returned when waveform samples fall inside the requested minute.

EarthScope was working before 18 of 18 searches, as shown by a known test minute. The data centers answered "too many requests" 0 times. The six searches sent 114 waveform requests with standard limits, 514 with double and 587 with triple. 10 of 18 searches ran out of downloading time.

[How earthquakes are downloaded](../../guides/data-acquisition.md)

## Tables

Plain text, with columns separated by tabs.

| Table | What it contains |
|---|---|
| [Expected stations](expected_stations.tsv) | One row per station: its location, how many of the four minutes it returned, its first channel (HHZ or BHZ), and the data center that sent it |
| [Results for each station](station_returns.tsv) | One row per station and one column per search. The column name gives the minute and the limits (1x standard, 2x double, 3x triple). 1 means the station returned data, 0 means it did not. |
| [Results for each search](test_minutes.tsv) | One row per search: the limits, the stations requested and returned, the requests sent, and whether the search ran out of time |

## Data centers that stopped after three errors

After three failed requests, a search stops asking that data center. In 1 of 18 searches at least one center stopped this way.
