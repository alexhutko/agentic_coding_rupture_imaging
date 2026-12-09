# Several earthquakes downloading at once: old and new rules

The same 8 catalog earthquakes started downloading together, first with the code used before December 9, 2026 and then with the current code. Each run started from an empty cache, so every station was requested from the data centers, and both used the host's shared request queue (requests at least 0.1 s apart, at most three under way at a data center). All eight earthquakes had stopped on the download time limit in the catalog.

| | Old rules | New rules |
|---|---:|---:|
| Candidate stations, all eight earthquakes | 20,868 | 20,778 |
| Stations received | **2,730** | **13,064** |
| No data at the data center | 2,200 | 7,376 |
| Provider errors | 5,489 | 338 |
| Never requested (time ran out) | **10,449** | **0** |
| HTTP requests | 590 | 1,145 |
| Wall-clock time until the last earthquake finished | 5.1 min | 49.6 min |

**Old rules:** all eight earthquakes downloaded at once. Each had 280 s, and the clock also ran while its requests waited for a slot that another earthquake was using. **New rules:** two earthquakes download at a time, the clock runs only while an earthquake's own request is being transferred, and an earthquake that runs out of time gets further passes for the stations not yet requested. [Download rules](../../guides/data-acquisition.md)

The new rules take longer by the clock for two reasons. They keep requesting until every candidate station has been tried instead of stopping after about 5 minutes. And the eight earthquakes take turns, two at a time, without using any of their time while they wait. **Provider errors** are stations that every data center holding them failed to deliver (a timeout, a server error or a broken reply), after one retry in smaller requests.

## Each earthquake

| Earthquake | Candidates | Received, old → new | Never requested, old → new | Passes (new) | Network time, new |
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

Candidate stations inside each array's window (its source azimuth ±25° at 30°–90°, or the II, IU and IC stations for the global low-frequency array), by outcome.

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

[Texas stations, old rules](chignik_texas_old.tsv) · [Texas stations, new rules](chignik_texas_new.tsv)

## Earlier trials of the new rules

Each trial exposed a problem that was fixed before the next one.

| Trial | Code | Received | Provider errors | Never requested | What it showed |
|---|---|---:|---:|---:|---|
| new-v1 | `78538e77aa` | 10,017 | 1,912 | 2,579 | The 60 s no-data limit ended South Sandwich's passes while EarthScope was still assembling 200-station replies. The limit now scales with request size (150 s). |
| new-v2 | `ee25c06744` | 10,505 | 3,928 | 118 | A 200-station request that timed out as a whole counted its stations as provider errors (510 at South Sandwich). They are now sent again in half-size requests. Chignik's last pass spent its time on failing centers and left 118 stations unsent; later passes now send never-requested stations first. |
| new-v3 | `4a4f97502b` | 11,668 | 2,077 | 0 | INGV requests were cut off at 40 s per 80 stations while their data were still arriving, and EarthScope's 200-station requests waited at the 20 s per 80 stations pause limit. A request receiving data is now not cut off, and the pause limit is 40 s per 80 stations. |
| new-v4 | `2dde7537c5` | 4,380 | 13,769 | 375 | With the longer pause limit, 200-station requests to EarthScope waited until EarthScope's own gateway gave up after 60 s (HTTP 504). Three such replies closed EarthScope for the pass, and received stations fell to 4,380. A 504 on a large request now counts like a timeout: smaller requests follow and it is not a failure. Reduced request sizes now carry into the next pass. |
| new | `1b8c41c9e6` | 13,064 | 338 | 0 | Current rules. |

Old run started 2026-12-09 01:50 UTC (code `fc57799a49`) and new run 2026-12-09 07:27 UTC (code `1b8c41c9e6`). The data centers' load differed between the runs.

[Each earthquake](events.tsv) · [Each array](arrays.tsv) · [Test program](../../codes/check_concurrent_downloads.py)
