# Several earthquakes downloading at once: old and new rules

**In short:** under the rules used before December 9, 2026, earthquakes that downloaded at the same time used up each other's time, and half of the stations were never asked for. Under the new rules every station is asked for.

The same 8 earthquakes were started together, once with the old rules and once with the new ones. Both tests began with no seismograms on disk. These earthquakes had all run out of time in the catalog.

| | Old rules | New rules |
|---|---:|---:|
| Candidate stations, all 8 earthquakes | 20,868 | 20,778 |
| Stations received | **2,730** | **13,064** |
| No usable record at the data center | 2,200 | 7,376 |
| Lost because a data center failed | 5,489 | 338 |
| Never requested, because time ran out | **10,449** | **0** |
| Requests sent | 590 | 1,145 |
| Time until the last earthquake finished | 5.1 min | 49.6 min |

**Old rules.** All the earthquakes downloaded at once. Each had 280 s, and its stopwatch kept running while it waited for a data center that was busy with another earthquake.

**New rules.** Two earthquakes download at a time. The stopwatch of an earthquake runs only while a data center is working on its requests. If its time runs out, the earthquake goes to the back of the line and later asks for the stations that are left. [How earthquakes are downloaded](../../guides/data-acquisition.md)

The new rules take longer because they continue until every station has been asked for.

## Each earthquake

| Earthquake | Candidates | Received, old → new | Never requested, old → new | Rounds (new) | Downloading time (new) |
|---|---:|---:|---:|---:|---:|
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | 5,725 | 863 → 3,784 | 3,352 → 0 | 4 | 845 s |
| 2009_09_29_M8.1_Samoa_usp000h1ys | 2,130 | 244 → 1,405 | 1,424 → 0 | 3 | 711 s |
| 2010_02_27_M7.4_Lebu_Chile_usp000h7sq | 1,691 | 288 → 1,177 | 983 → 0 | 4 | 658 s |
| 2016_05_28_M7.2_South_Sandwich_Islands_region_us20005ysu | 1,237 | 285 → 734 | 556 → 0 | 1 | 275 s |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | 3,378 | 275 → 2,106 | 9 → 0 | 5 | 1089 s |
| 2009_08_09_M7.1_Yama_Japan_usp000h04j | 2,975 | 378 → 1,831 | 1,830 → 0 | 4 | 800 s |
| 2011_07_06_M7.6_Kermadec_Islands_region_usp000j48h | 1,097 | 0 → 555 | 1,097 → 0 | 2 | 296 s |
| 2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj | 2,545 | 397 → 1,472 | 1,198 → 0 | 3 | 539 s |

## Imaged arrays

The stations that could have been part of each array: those within ±25° of its azimuth at 30°–90°, or the II, IU and IC stations for the global low-frequency array.

| Earthquake | Array | Candidates | Received, old → new | Never requested, old → new |
|---|---|---:|---:|---:|
| 2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj | AK_az315 | 1,119 | 74 → 679 | 789 → 0 |
| 2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj | EU_az020 | 621 | 145 → 287 | 135 → 0 |
| 2009_08_09_M7.1_Yama_Japan_usp000h04j | AK_az030 | 1,439 | 45 → 945 | 1,145 → 0 |
| 2009_08_09_M7.1_Yama_Japan_usp000h04j | EU_az325 | 1,054 | 240 → 606 | 430 → 0 |
| 2009_09_29_M8.1_Samoa_usp000h1ys | AK_az025 | 1,329 | 75 → 869 | 981 → 0 |
| 2009_09_29_M8.1_Samoa_usp000h1ys | AU_az245 | 129 | 29 → 45 | 40 → 0 |
| 2009_09_29_M8.1_Samoa_usp000h1ys | GLOBAL_LF | 49 | 21 → 43 | 1 → 0 |
| 2009_09_29_M8.1_Samoa_usp000h1ys | JP_az320 | 227 | 45 → 168 | 144 → 0 |
| 2010_02_27_M7.4_Lebu_Chile_usp000h7sq | ANT_az205 | 80 | 61 → 66 | 4 → 0 |
| 2010_02_27_M7.4_Lebu_Chile_usp000h7sq | NA_az345 | 1,377 | 151 → 984 | 904 → 0 |
| 2016_05_28_M7.2_South_Sandwich_Islands_region_us20005ysu | CAR_az319 | 619 | 128 → 343 | 334 → 0 |
| 2016_05_28_M7.2_South_Sandwich_Islands_region_us20005ysu | EU_az000 | 91 | 53 → 81 | 14 → 0 |
| 2016_05_28_M7.2_South_Sandwich_Islands_region_us20005ysu | SA_az315 | 638 | 134 → 358 | 341 → 0 |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | EU_az015 | 3,038 | 723 → 2,171 | 1,324 → 0 |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | NA_az080 | 1,476 | 49 → 877 | 1,377 → 0 |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | NA_az105 | 1,490 | 36 → 897 | 1,119 → 0 |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | WA_az354 | 3,003 | 603 → 2,113 | 1,425 → 0 |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | ANT_az170 | 69 | 35 → 42 | 4 → 0 |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | EU_az055 | 271 | 132 → 143 | 0 → 0 |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | NA_az300 | 949 | 8 → 670 | 0 → 0 |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | NA_az350 | 1,957 | 86 → 1,231 | 3 → 0 |

## Texas stations for Chignik

| Network | Stations | Received, old → new | Never requested, old → new | No data, old → new |
|---|---:|---:|---:|---:|
| TX | 90 | 0 → 86 | 90 → 0 | 0 → 4 |
| 2T | 23 | 3 → 9 | 20 → 0 | 0 → 14 |

Two tables list the Texas stations and what happened to each: under the [old rules](chignik_texas_old.tsv) and the [new rules](chignik_texas_new.tsv).

## Earlier trials of the new rules

It took five trials to reach the present rules. Each one showed a problem, which was fixed before the next.

| Trial | Program version | Received | Data center failed | Never requested | What it showed |
|---|---|---:|---:|---:|---|
| new-v1 | `78538e77aa` | 10,017 | 1,912 | 2,579 | EarthScope sometimes needs more than a minute to prepare 200 seismograms, but the program gave up after 60 s without new data. It now waits 150 s. |
| new-v2 | `ee25c06744` | 10,505 | 3,928 | 118 | When a request for 200 stations took too long, all its stations were counted as lost. The program now asks again for half as many at a time. One earthquake also spent its last round on centers that were failing, so stations not yet asked for now go first. |
| new-v3 | `4a4f97502b` | 11,668 | 2,077 | 0 | Requests to INGV in Italy were stopped while their data were still arriving, and EarthScope was often just too slow for the limit. A request that is receiving data is no longer stopped, and the longest silence allowed is twice as long: 0.5 s per station. |
| new-v4 | `2dde7537c5` | 4,380 | 13,769 | 375 | With the longer limit, EarthScope itself gave up on large requests after 60 s. After three such replies the program stopped asking EarthScope. It now asks again for half as many stations, and does not count this as a failure. |
| new | `1b8c41c9e6` | 13,064 | 338 | 0 | The rules of December 9, 2026. Smaller requests for instrument responses were added on December 10. |

Old run started 2026-12-09 01:50 UTC (code `fc57799a49`) and new run 2026-12-09 07:27 UTC (code `1b8c41c9e6`). The data centers may have been more or less busy in one test than in the other.

The station counts are also in two tables, one row [per earthquake](events.tsv) or [per array](arrays.tsv) and set of rules. [Test program](../../codes/check_concurrent_downloads.py)
