# Do download timeouts change station coverage?

EarthScope and the federated archives returned waveforms from **5,422 distinct stations**, including **391 in the central United States** (32°–47°N, 110°–87°W). We verified 134 N4 and 55 US stations across their full footprints. The survey sampled 00 and 12 UTC on 27, 28 and 29 November 2026. A map of an earlier single minute had omitted the central US.

![Verified broadband stations and the central US](available_stations.png)

| Connect / idle read / total per request | Returned / assigned station-minutes | Distinct stations returned | At this limit only, compared to standard | At standard only, compared to this limit |
|---|---:|---:|---:|---:|
| 10 / 20 / 40 s | 9,281 / 15,796 (58.8%) | 5,243 | 0 | 0 |
| 20 / 40 / 80 s | 9,240 / 15,796 (58.5%) | 5,385 | 170 | 28 |
| 30 / 60 / 120 s | 8,224 / 15,796 (52.1%) | 5,055 | 157 | 345 |

Across the full searches, the distinct-station count changed by 2.7% with double limits and -3.6% with triple limits relative to standard. Individual stations could be gained or lost in either direction. The same station could return at one time and fail at another. Each station was assigned to each limit once at midnight and once at noon, on different dates. The three arms started in the order triple, double, standard. They neither requested the same station-minute nor reused a locally cached waveform. EarthScope went first in all arms. Three errors retired a center for that search, a 60 s stall ended the search, and the 280 s budget limited new requests. These counts measure station yield under that whole policy, including the effect of archive load. Live control checks across the survey and North American supplement: 24 verified.

The map also includes a separate EarthScope pass on North American networks at 00:01 and 12:01. This pass used small batches from the same network. Its returns count toward the map and do not enter the timeout comparison above.

[Stations and first verified minute](available_stations.tsv) · [All returned station-minutes](available_stations_observations.tsv) · [Counts and archive errors for all 18 groups](available_stations_timeouts.tsv) · [Distinct stations lost and recovered](timeout_yield.tsv) · [Live Gorkha P arrivals](../gorkha-australia/README.md) · [EarthScope data services](https://service.earthscope.org/)

## Timing the same response

A separate sample of 480 EarthScope station-minutes at 00:02 and 12:02 returned 472 records in 60 batches. Of these, **0/472 (0.0%)** arrived in 0 batches whose measured time to the first reply, gap between data, or total duration exceeded the standard limits by at least 0.5 s. Each record was timed during its own successful double- or triple-limit request. This sample did not establish a loss above 1% among its successful responses. An early abort would not necessarily lose a station on a later retry. Stations within a batch share the same timeout.

[Measured transfer times by station and minute](timed_transfers.tsv)
