# How many moment tensors do these records support?

**These tests used the first method.** The commands on this page work with the [program of December 10, 2026](https://github.com/alexhutko/agentic_coding_rupture_imaging/tree/3f056811f39de5a80215ff3c0c56defbae358cc1). [Present method](../../../guides/multi-cmt.md)

**In short:** How many separate sources do long-period records support? Usually one or two. The tests tried up to five for each earthquake, and only Tohoku went from two to three. Adding sources often improves the fit a little without fixing where they are.

Two was the upper limit in the first five reference runs below. Each search was repeated at orders one through five, keeping its displacement records, passband, PREM Green functions, station groups and source-selection rule fixed. Only Tohoku changed the selected count. The final column uses newly downloaded stations that took no part in the selection. A smaller value means less residual waveform energy.

| Event | Selected, original → expanded search | New-station errors at 1 / 2 / 3 / 4 / 5 centroids |
|---|---:|---|
| [Gorkha](../events/Gorkha/models.tsv) | 1 → 1 | 0.174 / 0.178 / 0.212 / 0.177 / 0.149 |
| [Illapel](../events/Illapel/models.tsv) | 1 → 1 | 0.067 / 0.072 / 0.068 / 0.069 / 0.066 |
| [Maule](../events/Maule/models.tsv) | 2 → 2 | 0.111 / 0.062 / 0.056 / 0.053 / 0.055 |
| [Wenchuan](../events/Wenchuan/models.tsv) | 2 → 2 | 0.251 / 0.188 / 0.175 / 0.161 / 0.159 |
| [Tohoku](../events/Tohoku/models.tsv) | 2 → 3 | 0.138 / 0.115 / 0.124 / 0.091 / 0.087 |

**Tohoku.** A third centroid only just clears the required 5% improvement on the selection stations. It slightly worsens prediction on both independent station groups relative to two. The three centroids lie at 60, 136 and 138 s. The last two move 251 and 579 km on disjoint stations. Four- and five-source fits achieve smaller errors on the new stations, but their individual moments sum to 3.0–4.0 times the net tensor moment. The records constrain the main early release much better than a choice of late mechanisms. [Moment tensors](../events/Tohoku/centroids.tsv) · [Station sensitivity](../events/Tohoku/station_sensitivity.tsv) · [New-station errors](../events/Tohoku/new_station_test.tsv)

## Can Wenchuan resolve seven sources?

Yue and Lay used teleseismic body waves and searched along a roughly 300 km line following the ruptured fault. Their seven subevents include changes from thrust to strike-slip faulting. The independent search here uses three-component displacement at 100–450 s. With the same 42 stations and Green functions, the test tried one through seven centroids. The preferred solution still has two. [Yue & Lay (2020), Figure 4 and Table S1](https://doi.org/10.1029/2019JB018601) · [All seven source orders](Wenchuan/models.tsv) · [Fitted moment tensors](Wenchuan/centroids.tsv)

| Wenchuan model | Fit stations | Selection stations | Original test stations | 11 newly downloaded stations | Sum of scalar moments / net tensor moment |
|---|---:|---:|---:|---:|---:|
| Two centroids | 0.167 | **0.218** | **0.210** | 0.188 | 1.21 |
| Seven centroids | **0.117** | 0.274 | 0.253 | **0.151** | 12.29 |

The first four numeric columns are residual energy divided by observed energy. The new stations favor seven, while the two original withheld groups favor two. The large cancellation in the seven-source model makes its individual moments difficult to interpret. [All independent predictions](Wenchuan/new_station_test.tsv) · [Figure of the selected model and errors by source count](Wenchuan/Wenchuan_centroids_and_moment.png)

Repeat with `run_rupture_imaging --method multi-cmt --event Wenchuan --preset full --max-sources 7`. The benchmark fit can be replayed with the [same displacement](../events/Wenchuan/Wenchuan_displacement.npz).

## How much record does Sumatra need?

![First-hour, nine-hour and published 2004 Sumatra mechanisms on the same scale](Sumatra/Sumatra_first_hour_nine_hours_and_Tsai.png)

**M9.1 Sumatra–Andaman.** The three panels have the same geographic limits and moment scale. The first-hour result has a northern source, but changing the stations moves it by 1,131 km. The nine-hour result misses late northern moment release. Tsai and colleagues placed the last source at 13.29°N at 490 s. [Figure PDF](Sumatra/Sumatra_first_hour_nine_hours_and_Tsai.pdf) · [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813)

Both free searches tested one through five sources at periods of 200–500 s. The early test used raw counts cut at origin +1 h **before** instrument correction or filtering. It retained 40 three-component stations and selected four centroids, totaling 7.12 × 10²² N m. The nine-hour test retained 46 stations and selected three centroids, totaling 4.08 × 10²² N m. The two fits use different phases and station selections. The next test holds the prediction stations fixed.

| Frozen source model | Error on the W phase | Error over nine hours |
|---|---:|---:|
| Four first-hour centroids | **0.137** | 0.689 |
| Three nine-hour centroids | 0.314 | **0.454** |

Both models predicted the same seven new stations in each column. The early and late portions of the records favor different source models. At Tsai et al.’s five fixed locations and times, the first-hour refit gives 1.18 × 10²³ N m, close to their 1.17 × 10²³ N m. This refit prescribes the published rupture geometry and timing. The freely located northern centroid remains uncertain. [Same-station predictions](Sumatra/common_station_predictions.tsv) · [First-hour models](Sumatra/models.tsv) · [Separate-station locations](Sumatra/station_sensitivity.tsv) · [Nine-hour models](../events/Sumatra/models.tsv)

Reproduce the early fit with `run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window first-hour`. Add `--cmt-records validation/multi-cmt/source-tests/Sumatra/Sumatra_first_hour_records.npz` for the measured sample. The W phase can be fitted before an hour on many earthquakes. This experiment tested a one-hour cutoff. [First-hour station seismograms](Sumatra/Sumatra_stations_and_displacement.png) · [Centroid migration and moment release](Sumatra/Sumatra_moment_release.mp4) · [Independent records](Sumatra/Sumatra_first_hour_independent.npz) · [Multi-CMT guide](../../../guides/multi-cmt.md)
