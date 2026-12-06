# How long should a waveform request wait?

When the time allowed for each request and the whole search was doubled, the number of stations returning waveforms increased by 0.07%. When both were tripled, it increased by 0.07%. Each station counts once, even if it returned all six minutes.

| Request timeouts | Time to connect | Wait for data | Maximum time per request | Time for the whole search | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 10 s | 20 s | 40 s | 280 s | 5,387 of 5,480 | 98.3% |
| Double | 20 s | 40 s | 80 s | 560 s | 5,391 of 5,480 | 98.4% |
| Triple | 30 s | 60 s | 120 s | 840 s | 5,391 of 5,480 | 98.4% |

Standard timeouts returned more stations than double in 0 of 6 individual minutes. The totals above count distinct stations across all six minutes. [Counts for each minute](test_minutes.tsv)

## Which stations did we expect?

We requested four randomly chosen minutes from two and three weeks earlier. A station went on the list if it returned HHZ or BHZ samples in any of the four minutes. That gave **5,480 expected stations**. The **10× baseline** used 100 s to connect, 200 s waiting for data and 400 s to finish each waveform request. It allowed 600 s with no data and 2,800 s to start requests across all archives. The control is repeated once per UTC day. This comparison uses the list from 2026-12-06.

The four UTC minutes were 2026-11-15 03:29, 2026-11-15 05:52, 2026-11-22 09:37, 2026-11-22 17:54.

All three settings started with the same list of 5,480 stations. We asked for waveforms at 00:00 and 12:00 UTC on 2026-11-27, 2026-11-28 and 2026-11-29. Each setting was tested on all six minutes and went first twice. EarthScope was asked first, followed by other federated archives for missing stations. We counted a station once by network and station code whenever waveform samples fell inside the requested minute.

The six searches started 1,357 waveform requests at standard timeouts, 1,460 at double and 1,460 at triple. Time limits for a search with no incoming data were 60, 120 and 180 s. Across all settings, 3 of 18 searches reached their respective time limits with requests still waiting.

[Station counts at the four 10× baseline minutes](control_minutes.tsv) · [Expected station list for this comparison](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Four minutes requested in the latest daily control](daily_control_minutes.tsv) · [Returns for each minute](test_minutes.tsv) · [Results for each station](station_returns.tsv) · [Download rules](../../guides/data-acquisition.md)

## What happened when every search stopped at 280 seconds?

In the earlier comparison the same six UTC minutes returned 5,117 stations at standard timeouts, 5,178 at double (+1.19%) and 4,945 at triple (−3.36%). All 18 searches hit the same 280 s limit. [Counts for each minute](fixed_budget_minutes.tsv) · [Station-by-station returns](fixed_budget_station_returns.tsv)

## Why did the earlier test give different counts?

In the November survey, standard timeouts returned 5,243 stations. Doubling the timeouts increased that count by 2.7% to 5,385. Tripling them decreased it by 3.6% to 5,055. Different stations were requested at a given minute under each setting. Those totals alone could not show whether a shorter timeout helped a particular station.

[November survey counts](timeout_yield.tsv) · [Stations verified in the November survey](available_stations.png) · [Timing individual transfers](timed_transfers.tsv)
