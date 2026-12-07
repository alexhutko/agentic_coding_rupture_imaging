# How long should a waveform request wait?

When the time allowed for each request and the whole search was doubled, the number of stations returning waveforms increased by 2.16%. When both were tripled, it increased by 2.16%. Each station counts once, even if it returned all six minutes.

| Request timeouts | Time to connect | Wait for data | Maximum time per request | Time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 10 s | 20 s | 40 s | 280 s | 5,334 of 5,539 | 96.3% |
| Double | 20 s | 40 s | 80 s | 560 s | 5,449 of 5,539 | 98.4% |
| Triple | 30 s | 60 s | 120 s | 840 s | 5,449 of 5,539 | 98.4% |

After 280, 560 or 840 s, no new request starts. A download already in progress can take up to 20, 40 or 60 s more, respectively.

## Stations returning each minute

| UTC minute | 280 s | 560 s | 840 s |
|---|---:|---:|---:|
| 2026-11-27 00:00 | 4,858 | 5,287 | 5,287 |
| 2026-11-27 12:00 | 4,633 | 5,273 | 5,273 |
| 2026-11-28 00:00 | 3,342 | 2,664 | 5,274 |
| 2026-11-28 12:00 | 4,978 | 5,303 | 2,659 |
| 2026-11-29 00:00 | 5,114 | 5,269 | 5,354 |
| 2026-11-29 12:00 | 4,641 | 5,362 | 5,362 |

Doubling the limits returned more than 1% additional stations in 5 of 6 minutes. Tripling them did so in 5 of 6. Standard timeouts returned more stations than double in 1 of 6 individual minutes. [Request counts](test_minutes.tsv)

Across the six minutes, 115 stations returned only at double in the comparison with standard, and 0 returned only at standard. An archive can answer differently on successive requests for the same historical data.

At 2026-11-28 00:00 UTC, EarthScope reached the three-error limit during the 280 s and 560 s searches. The known waveform minute had succeeded before the search. Across all archives that minute, 3,342 stations returned at 280 s, 2,664 at 560 s and 5,274 at 840 s. [Archives that reached three errors](archive_stops.tsv)

## Which stations did we expect?

We requested four randomly chosen minutes from two and three weeks earlier. A station went on the list if it returned HHZ or BHZ samples in any of the four minutes. That gave **5,539 expected stations**. The **10× baseline** used 100 s to connect, 200 s waiting for data and 400 s to finish each waveform request. It allowed 600 s with no data and 2,800 s to start requests across all archives. The control is repeated once per UTC day. This comparison uses the list from 2026-12-06.

The four UTC minutes were 2026-11-15 03:29, 2026-11-15 05:52, 2026-11-22 09:37, 2026-11-22 17:54.

All three settings started with the same list of 5,539 stations. We asked for waveforms at 00:00 and 12:00 UTC on 2026-11-27, 2026-11-28 and 2026-11-29. Each setting was tested on all six minutes and went first twice. EarthScope was asked first, followed by other federated archives for missing stations. We counted a station once by network and station code whenever waveform samples fell inside the requested minute.

EarthScope returned the known waveform minute before 18 of 18 searches. The archives returned 0 HTTP 429 rate-limit responses. [Per-search checks](test_minutes.tsv)

The six searches started 1,001 waveform requests at standard timeouts, 1,334 at double and 1,334 at triple. Time limits for a search with no incoming data were 60, 120 and 180 s. Across all settings, 5 of 18 searches reached their respective time limits with requests still waiting.

[Station counts at the four 10× baseline minutes](control_minutes.tsv) · [Expected station list for this comparison](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Four minutes requested in the latest daily control](daily_control_minutes.tsv) · [Returns for each minute](test_minutes.tsv) · [Results for each station](station_returns.tsv) · [Download rules](../../guides/data-acquisition.md)

## What changed when the Spanish archive address was corrected?

The original inventory shortened the Spanish waveform archive address. Four 10× control minutes at the corrected address recovered 59 additional stations. The original list had 5,480 stations and the revised list had 5,539. The two Spanish stations already on the original list returned data in all 18 searches. [Four-minute check for Spain](fallback_archive_check.tsv)

On the original 5,480-station list, the 280, 560 and 840 s searches returned 5,387, 5,391 and 5,391 distinct stations. Longer waits mattered more for some individual minutes. On November 29 at 12:00 UTC, doubling recovered 519 stations, including 416 from Italy’s INGV archive. At the standard limits, that archive stopped after three request errors. [Original counts](original_5480_test_minutes.tsv) · [Stations recovered by archive](original_5480_extra_stations_by_archive.tsv) · [Original 10× control](original_5480_control_minutes.tsv)

On the 5,480 stations shared by the two tests, the repeat returned 5,276, 5,391 and 5,391 stations. On the 59 added stations, it returned 58, 58 and 58. Both tests used the same historical minutes. The requests reached the archives at different times. [Original station list](original_5480_expected_stations.tsv)

## What happened when every search stopped at 280 seconds?

The November 27–29, 2026 comparison returned 5,117 stations at standard timeouts, 5,178 at double (+1.19%) and 4,945 at triple (−3.36%). All 18 searches hit the same 280 s limit. [Counts for each minute](fixed_budget_minutes.tsv) · [Station-by-station returns](fixed_budget_station_returns.tsv)

## Why did the earlier test give different counts?

In the November survey, standard timeouts returned 5,243 stations. Doubling the timeouts increased that count by 2.7% to 5,385. Tripling them decreased it by 3.6% to 5,055. Different stations were requested at a given minute under each setting. Those totals alone could not show whether a shorter timeout helped a particular station.

[November survey counts](timeout_yield.tsv) · [Stations verified in the November survey](available_stations.png) · [Timing individual transfers](timed_transfers.tsv)
