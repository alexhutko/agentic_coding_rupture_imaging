# How many moment tensors do these records support?

**These tests used the first method.** The commands on this page work with the [program of December 10, 2026](https://github.com/alexhutko/agentic_coding_rupture_imaging/tree/3f056811f39de5a80215ff3c0c56defbae358cc1). [Present method](../../../guides/multi-cmt.md)

**In short:** How many separate sources do long-period records support? Usually one or two. The tests tried up to five for each earthquake, and only Tohoku went from two to three. Adding sources often improves the fit a little without fixing where they are.

At first, five of the earthquakes below were allowed two sources at most. The search was then repeated with up to five, and nothing else changed. Only Tohoku got another source. The last column shows the error at stations that were downloaded later and not used for the choice. Smaller is better.

| Event | Selected, original → expanded search | New-station errors at 1 / 2 / 3 / 4 / 5 centroids |
|---|---:|---|
| [Gorkha](../events/Gorkha/models.tsv) | 1 → 1 | 0.174 / 0.178 / 0.212 / 0.177 / 0.149 |
| [Illapel](../events/Illapel/models.tsv) | 1 → 1 | 0.067 / 0.072 / 0.068 / 0.069 / 0.066 |
| [Maule](../events/Maule/models.tsv) | 2 → 2 | 0.111 / 0.062 / 0.056 / 0.053 / 0.055 |
| [Wenchuan](../events/Wenchuan/models.tsv) | 2 → 2 | 0.251 / 0.188 / 0.175 / 0.161 / 0.159 |
| [Tohoku](../events/Tohoku/models.tsv) | 2 → 3 | 0.138 / 0.115 / 0.124 / 0.091 / 0.087 |

**Tohoku.** The third source only just gives the 5% improvement that was required, and at the two groups of stations not used for the choice it makes the fit slightly worse. The sources lie at 60, 136 and 138 s, and the last two move by 251 and 579 km when other stations are used. With four or five sources the error at the new stations is smaller, but the sources largely cancel each other: their moments add up to 3.0–4.0 times the total. So the early main source is well known, and the late ones are not. [Moment tensors](../events/Tohoku/centroids.tsv) · [Station sensitivity](../events/Tohoku/station_sensitivity.tsv) · [New-station errors](../events/Tohoku/new_station_test.tsv)

## Does Wenchuan show seven sources?

**Not in these long waves: two sources remain the best choice.** Yue and Lay found seven, changing from thrust to strike-slip, from body waves and along a line of about 300 km that follows the fault. The search here uses waves of 100–450 s at 42 stations and is not told where the fault is. It tried one to seven sources. [Yue & Lay (2020), Figure 4 and Table S1](https://doi.org/10.1029/2019JB018601) · [All seven source orders](Wenchuan/models.tsv) · [Fitted moment tensors](Wenchuan/centroids.tsv)

| Wenchuan model | Fit stations | Selection stations | Original test stations | 11 newly downloaded stations | Sum of scalar moments / net tensor moment |
|---|---:|---:|---:|---:|---:|
| Two centroids | 0.167 | **0.218** | **0.210** | 0.188 | 1.21 |
| Seven centroids | **0.117** | 0.274 | 0.253 | **0.151** | 12.29 |

The first four columns of numbers give the error: 0 is a perfect fit. The new stations prefer seven sources, and the two groups left out at first prefer two. In the model with seven, large moments cancel each other, so the single sources mean little. [All independent predictions](Wenchuan/new_station_test.tsv) · [Figure of the selected model and errors by source count](Wenchuan/Wenchuan_centroids_and_moment.png)

Repeat with `run_rupture_imaging --method multi-cmt --event Wenchuan --preset full --max-sources 7`. The same result can be obtained with the [records used here](../events/Wenchuan/Wenchuan_displacement.npz).

## How much record does Sumatra need?

![First-hour, nine-hour and published 2004 Sumatra mechanisms on the same scale](Sumatra/Sumatra_first_hour_nine_hours_and_Tsai.png)

**M9.1 Sumatra–Andaman.** All three maps have the same area and moment scale. With the first hour of records there is a northern source, but it moves by 1,131 km when the stations change. With nine hours, the late moment in the north is missing. Tsai and colleagues placed the last source at 13.29°N at 490 s. [Figure PDF](Sumatra/Sumatra_first_hour_nine_hours_and_Tsai.pdf) · [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813)

Both searches tried one to five sources at periods of 200–500 s:

- **First hour:** 40 stations, four sources, 7.12 × 10²² N m in all. The records were cut one hour after the origin time **before** any filter, so that nothing later could leak in.
- **Nine hours:** 46 stations, three sources, 4.08 × 10²² N m in all.

The two use different waves and stations. The next test compares them at the same stations.

| Frozen source model | Error on the W phase | Error over nine hours |
|---|---:|---:|
| Four first-hour centroids | **0.137** | 0.689 |
| Three nine-hour centroids | 0.314 | **0.454** |

In each column, both models predict the same seven new stations. The early and the late part of the records prefer different models. With the five places and times of Tsai et al. given, the first hour yields 1.18 × 10²³ N m, close to their 1.17 × 10²³ N m. But then the rupture is prescribed: without that, the place of the northern source stays uncertain. [Same-station predictions](Sumatra/common_station_predictions.tsv) · [First-hour models](Sumatra/models.tsv) · [Separate-station locations](Sumatra/station_sensitivity.tsv) · [Nine-hour models](../events/Sumatra/models.tsv)

Reproduce the early fit with `run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window first-hour`. Add `--cmt-records validation/multi-cmt/source-tests/Sumatra/Sumatra_first_hour_records.npz` for the measured sample. [First-hour station seismograms](Sumatra/Sumatra_stations_and_displacement.png) · [Centroid migration and moment release](Sumatra/Sumatra_moment_release.mp4) · [Independent records](Sumatra/Sumatra_first_hour_independent.npz) · [Multi-CMT guide](../../../guides/multi-cmt.md)
