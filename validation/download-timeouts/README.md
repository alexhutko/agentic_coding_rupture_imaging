# How long should a waveform request wait?

**10× baseline.** Four one-minute requests returned **5,480 distinct stations**. The control allowed 100 s to connect, 200 s waiting for data, 400 s per request, 600 s without data and 2,800 s for the search. [Four minutes and counts](control_minutes.tsv) · [Expected stations](expected_stations.tsv)

The repeat will give the three searches 280, 560 and 840 seconds, respectively. The earlier measurements below gave all three searches 280 seconds.

## Earlier test with a 280-second limit for every search

When the timeouts were doubled, the number of stations returning waveforms increased by 1.19%. When the timeouts were tripled, it decreased by 3.36%. Each station counts once, even if it returned all six minutes.

| Request timeouts | Time to connect | Wait for data | Maximum time per request | Stations that returned data | Share of expected stations |
|---|---:|---:|---:|---:|---:|
| Standard | 10 s | 20 s | 40 s | 5,117 of 5,480 | 93.4% |
| Double | 20 s | 40 s | 80 s | 5,178 of 5,480 | 94.5% |
| Triple | 30 s | 60 s | 120 s | 4,945 of 5,480 | 90.2% |

Standard timeouts returned more stations than double in 4 of 6 individual minutes. The totals above count distinct stations across all six minutes. [Counts for each minute](test_minutes.tsv)

## Which stations did we expect?

We requested four randomly chosen minutes from two and three weeks earlier. A station went on the list if it returned HHZ or BHZ samples in any of the four minutes. That gave **5,480 expected stations**. The **10× baseline** used 100 s to connect, 200 s waiting for data and 400 s to finish each waveform request. It allowed 600 s with no data and 2,800 s to start requests across all archives. The control is repeated once per UTC day. This comparison uses the list from 2026-12-06.

The four UTC minutes were 2026-11-15 03:29, 2026-11-15 05:52, 2026-11-22 09:37, 2026-11-22 17:54.

All three settings started with the same list of 5,480 stations. We asked for waveforms at 00:00 and 12:00 UTC on 2026-11-27, 2026-11-28 and 2026-11-29. Each setting was tested on all six minutes and went first twice. EarthScope was asked first, followed by other federated archives for missing stations. We counted a station once by network and station code whenever waveform samples fell inside the requested minute.

The six searches started 1,142 waveform requests at standard timeouts, 953 at double and 910 at triple. A station that worked two weeks ago can be offline in the test week. A longer timeout can also leave less time to reach later stations before the 280 s search ends. 18 of 18 searches ran out of time with requests still waiting.

[Station counts at the four 10× baseline minutes](control_minutes.tsv) · [Expected station list for this comparison](expected_stations.tsv) · [Latest daily station list](daily_expected_stations.tsv) · [Four minutes requested in the latest daily control](daily_control_minutes.tsv) · [Returns for each minute](test_minutes.tsv) · [Results for each station](station_returns.tsv) · [Download rules](../../guides/data-acquisition.md)

## Why did the earlier test give different counts?

In the November survey, standard timeouts returned 5,243 stations. Doubling the timeouts increased that count by 2.7% to 5,385. Tripling them decreased it by 3.6% to 5,055. Different stations were requested at a given minute under each setting. Those totals alone could not show whether a shorter timeout helped a particular station.

[November survey counts](timeout_yield.tsv) · [Stations verified in the November survey](available_stations.png) · [Timing individual transfers](timed_transfers.tsv)
