# Open questions

Questions that wait for the investigator, and results that should be read with care. Decisions already made are in [Working decisions](Working_Decisions.md), with figures. [Project status](STATUS_detailed.md)

## Waiting for the investigator

Each change was measured on the catalog of December 11, 2026. None is in the catalog yet.

| Question | What the test showed | Recommendation |
|---|---|---|
| **A new rule for the dots on the maps?** The rule would allow several dots in one second. An agreement test would keep a dot only if the stations of the array recorded the same waveform from it. | On 51 earthquakes (321 arrays), the new rule helps CS on every measure: dots on the fault rise from 65% to 79%. For BP it gives three times as many dots, but fewer lie on the fault (75% → 65%). | CS gets both. BP and MUSIC keep one dot per second, and get the agreement test. |
| **Should a far dot of the best array be ignored too?** Dots of the other arrays are already ignored on the subduction page when they lie more than 100 km from every dot of the best array. | On the 104 earthquakes of the subduction page this removes 67 of 8,028 CS dots, in 24 earthquakes. A few single results improve, such as Sand Point 2023 (−88 → +4 km). The medians hardly move, and Ishinomaki 2021 stays wrong. | Yes, for CS only. |
| **A stricter or a looser rule for supershear segments?** | The strict rule calls 7 of 74 strike-slip earthquakes, the looser one 15. About 3 of the 7 would be expected by chance. [Supershear page](science/supershear/README.md) | Report both, and base conclusions on the strict rule. |
| **Which rule for rupture speed, and which layout for the event pages?** | Both are drafted for a sample of earthquakes. | See the drafts first. |
| **Should two earthquakes that overlap in time be imaged together?** The 2026-06-24 M7.5 Catia La Mar earthquake began 32 s after the M7.2 San Felipe earthquake, about 150 km away. | No station has a clear first P for the M7.5, so it has no image. The late part of the M7.2 images may belong to it. | Yes, from the first origin time. |
| **Should stations that do not match their array form a second array?** | It helps when at least 50 stations agree with each other. [Test on six earthquakes](validation/second-arrays/README.md) | Yes, from 50 stations. |

## Where interpretation remains uncertain

| Earthquake and observations | What the data support |
|---|---|
| 2002-11-03 Denali, Pacific (N=10) | Two halves of five stations each never agree on the source position (0 of 17 seconds). The catalog of December 11 replaced this array by one with 21 stations. [Split-array test](validation/cs-array-quality/README.md) · [Field-mapped rupture and combined tracks](decisions/figures/Denali_equal_and_quality_weighted_arrays.png) |
| 2010-02-27 Lebu and 2013-02-06 Lata, W-phase Mw | The 45-minute fits overestimate USGS Mw by 1.49 and 0.67. Both followed soon after larger earthquakes. The fits explain only 8% and 1.9% of the recorded motion. The 2021 M7.5 South Sandwich Islands earthquake is 0.63 too large. An M8.1 followed within three minutes. [Residuals and data windows](guides/wphase.md) |
| 2015-04-25 Gorkha, Europe (N=361) | The slowness correction moves three of four test aftershocks closer to their catalog epicenters, and the median error falls from 21.7 to 11.8 km. But it also moves the start of the mainshock in MUSIC from less than 1 km to 27 km from the hypocenter. Nothing in the correction forces the mainshock to start at the published epicenter. [Maps and independent location tests](validation/sebp/README.md) |
| 2008-05-12 Wenchuan, Alaska (N=102) | The rupture clearly moves northeast. Its distance curve depends on the frequency band, the stations, and the point from which distance is measured. Measuring from the pulse at 21 s moves that point about 37 km northeast. [Comparison on the same stations and the same clock](paper/comparisons/README.md#distance-from-a-shared-early-pulse) |
| 2011-03-11 Tohoku, Alaska (the same 74 stations in three frequency bands) | The early pulse is in the same place in all three frequency bands (within 6 km). At 101 s the two higher bands pick a point 129 km from that of the lowest band. Alaska alone does not give a reliable rupture speed. [Station coverage, point-source response and seismograms](validation/tohoku-alaska/README.md) |
| 2025-03-28 Mandalay, Europe (N=1,383 original and 1,369 revised) | The fraction of stations with first-P correlation below 0.70 fell from 2.5% to 1.3%. Later parts of the seismograms still differ more from station to station. [The same eight stations before and after](validation/mandalay-selection/README.md) |
| 2018-09-28 Palu, Australia (N=26 fixed, 44 reselected) | With a longer first alignment window, near and far stations agree to 0.01 s instead of 4.35 s (26 stations). With 44 stations, leaving out three eastern ones moved the strongest later MUSIC peak by 192 km. [Seismograms and location sensitivity](validation/music-reference/palu-mccc/README.md) |
| 2004-12-26 Sumatra and 2011-03-11 Tohoku, global long-period displacement | Tests with the first multi-CMT method, used until December 10. For Sumatra, the northern source from the first hour moves 1,131 km when the stations change. The nine-hour fit also misses some of the late moment in the north. For Tohoku, two sources only 2 s apart move by 251 and 579 km. [Centroid stability](validation/multi-cmt/source-tests/README.md) |
| 2012-04-11 Wharton Basin | Several faults broke. Europe and Australia each see different parts, and no single array follows every jump. [P-wave maps and long-period centroids](paper/comparisons/Wharton/README.md) |

[Check the first-P alignments, least certain first](validation/mccc-review/README.md) · [Station selection and alignment](guides/station-selection.md) · [Downloading seismograms](guides/data-acquisition.md)

<!-- download completeness -->
## Arrays with stations never requested

No imaged array has more than 5% of its possible stations never requested, and 15 arrays in 10 earthquakes lost more than 5% to data-center failures. [Arrays and counts](validation/download-completeness/README.md)
<!-- download completeness -->
