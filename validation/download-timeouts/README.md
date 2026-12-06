# How many stations returned waveforms?

In the November survey, **doubling the timeouts increased the station count by 2.7%**. Tripling them decreased it by 3.6%. Each station counts once, even if it returned more than one minute of data.

| Timeout setting | Connect | Wait for data | Finish request | Stations that returned waveforms |
|---|---:|---:|---:|---:|
| Standard | 10 s | 20 s | 40 s | 5,243 |
| Double | 20 s | 40 s | 80 s | 5,385 |
| Triple | 30 s | 60 s | 120 s | 5,055 |

The survey requested data at 00:00 and 12:00 UTC on November 27–29, 2026. At any one minute, the three settings requested different stations. A station could be online on one date and offline on another. These totals give no clear evidence that a shorter wait improves the chance of receiving a particular station. [Station counts](timeout_yield.tsv) · [Returns by date](available_stations_timeouts.tsv)

## Comparing the same stations

The daily control requests four randomly selected minutes, two from 14 days ago and two from 21 days ago. It allows ten times the standard timeouts. A permanent station joins the expected list if it returns HHZ or BHZ waveform samples at least once.

The four older minutes returned **5,480 distinct stations**. The weekly comparison is now requesting this list. [Expected stations](daily_expected_stations.tsv) · [Four control minutes and station counts](daily_control_minutes.tsv)

The weekly test requests that same list at the same six times under standard, double and triple timeouts. Each setting goes first twice. EarthScope is asked first, followed by the other federated archives for missing stations. [Download rules](../../guides/data-acquisition.md)

![Broadband stations that returned waveforms in the November survey](available_stations.png)

The map also includes a separate North American search. Across all searches 5,422 stations returned data, including 391 in the central United States. [Stations on the map](available_stations.tsv)
