# Current sticking points

Open questions, and results that should be read with care. Decisions already made are in [Working decisions](Working_Decisions.md), with figures. [Project status](STATUS_detailed.md)

## 5 December 2026 · Array quality

**Open question for the investigator: when is an array too weak to show?** The catalog still shows weak arrays.

One test is to split an array into two halves and see whether CS puts the source in the same place with each half. For Denali seen from the Pacific, the two halves agreed at 0 of the 17 seconds that could be compared. For Tohoku seen from North America, they agreed at 37 of 37. [Figures and measurements](validation/cs-array-quality/README.md)

## 10 December 2026 · New images for the catalog?

**Answered on December 11:** the catalog images were made again with the new stations, for all 401 earthquakes. Still open: should stations that do not match their array form a second array, if at least 50 of them agree with each other? And should the catalog images be made again with the stations gained on December 9 and 10? Only Chignik uses them so far. [Test of second arrays](validation/second-arrays/README.md)

## 11 December 2026 · Rules to decide before the images are made again

Each was measured on the whole catalog of December 11. The figures are on the investigator's review pages.

1. **Clutter below M7.5: the drawn map or the wide map?** On the wide map (at least 560 km) the limit of 20% is much milder for small earthquakes. 182 arrays below M7.5 rise from D to A or B there, but their dots are confirmed only 62% of the time, against 82% for A. Measured on the drawn map, the grades separate the arrays better. Recommendation: the drawn map.
2. **A short distance range: more letters?** Arrays with a range of 10 to 15° are confirmed 45% of the time, less than a typical C (63%). Recommendation: one letter below 20°, two below 15°. It would change the grade of 360 of 2,909 arrays.
3. **The deconvolution as a standard result?** It is on the new event pages as "in development". On 932 arrays of 159 earthquakes it gave about 25% more dots that other arrays confirm, with the same share confirmed.
4. **The agreement test and the new dot rule for BP and CS** (decided: test on the whole catalog first). The test is done and being scored.
5. **Earlier questions still open:** the W-phase source free below M7.5 (recommended for the magnitude only), the rupture-speed rule, the new event-page layout.

## 14 December 2026 · After the investigator's answers

Decided on December 14: the W-phase source may move below M7.5 for the magnitude only; clutter below M7.5 on the drawn map; the stricter distance limits; arrays ordered by grade, then stations; an arrow toward the array on every dot map. Each is prepared on its own branch ([Working decisions](Working_Decisions.md)).

1. **The new dot rule and the agreement test.** Side by side on 51 earthquakes (321 arrays), the new rule helps CS on every measure (on the fault 65% → 79%), but for BP it triples the dots and fewer lie on the fault (75% → 65%). Recommendation: CS gets the new rule and the test; BP and MUSIC keep one dot per second, with the test added.
2. **The third draft of the event pages** is ready for review, with every change requested on December 14.
3. **Doublets.** The 2026-06-24 M7.5 Catia La Mar earthquake began 32 s after the M7.2 San Felipe earthquake, about 150 km away. No station has a clear first P of its own, so the M7.5 has no array, and the late part of the M7.2 images may belong to the M7.5. Should such pairs be imaged together, from the first origin?
4. **BP smearing removed** (the deconvolution, renamed on 17 December) is now on the pages of 394 of the 401 earthquakes. It was added on 17 December to the 199 earthquakes imaged before the option existed, from the same aligned seismograms; recomputing six published arrays this way gave identical tables. The other seven earthquakes have no image (3) or no array of grade A or B (4).

## Where interpretation remains uncertain

| Earthquake and observations | What the data support |
|---|---|
| 2002-11-03 Denali, Pacific (N=10) | Two halves of five stations each never agree on the source position (0 of 17 seconds). The page still shows this array. [Split-array test](validation/cs-array-quality/README.md) · [Field-mapped rupture and combined tracks](decisions/figures/Denali_equal_and_quality_weighted_arrays.png) |
| 2010-02-27 Lebu and 2013-02-06 Lata, W-phase Mw | The 45-minute fits overestimate USGS Mw by 1.49 and 0.67. Both followed soon after larger earthquakes. The fits explain only 8% and 1.9% of the recorded motion. The 2021 M7.5 South Sandwich Islands earthquake is 0.63 too large. An M8.1 followed within three minutes. [Residuals and data windows](guides/wphase.md) |
| 2015-04-25 Gorkha, Europe (N=361) | The slowness correction moves three of four test aftershocks closer to their catalog epicenters, and the median error falls from 21.7 to 11.8 km. But it also moves the start of the mainshock in MUSIC from less than 1 km to 27 km from the hypocenter. Nothing in the correction forces the mainshock to start at the published epicenter. [Maps and independent location tests](validation/sebp/README.md) |
| 2008-05-12 Wenchuan, Alaska (N=102) | The rupture clearly moves northeast. Its distance curve depends on the frequency band, the stations, and the point from which distance is measured. Measuring from the pulse at 21 s moves that point about 37 km northeast. [Comparison on the same stations and the same clock](paper/comparisons/README.md#distance-from-a-shared-early-pulse) |
| 2011-03-11 Tohoku, Alaska (N=72 in all three passbands) | The early pulse is in the same place in all three frequency bands. At 101 s the two higher bands pick different peaks, 119 km apart. Alaska alone does not give a reliable rupture speed. [Station coverage, point-source response and seismograms](validation/tohoku-alaska/README.md) |
| 2025-03-28 Mandalay, Europe (N=1,383 original and 1,369 revised) | The fraction of stations with first-P correlation below 0.70 fell from 2.5% to 1.3%. Later parts of the seismograms still differ more from station to station. [The same eight stations before and after](validation/mandalay-selection/README.md) |
| 2018-09-28 Palu, Australia (N=26 fixed, 44 reselected) | With a longer first alignment window, near and far stations agree to 0.01 s instead of 4.35 s (26 stations). With 44 stations, leaving out three eastern ones moved the strongest later MUSIC peak by 192 km. [Seismograms and location sensitivity](validation/music-reference/palu-mccc/README.md) |
| 2004-12-26 Sumatra and 2011-03-11 Tohoku, global long-period displacement | For Sumatra, the northern source from the first hour moves 1,131 km when the stations change. The nine-hour fit also misses some of the late moment in the north. For Tohoku, two sources only 2 s apart move by 251 and 579 km. [Centroid stability](validation/multi-cmt/source-tests/README.md) |
| 2012-04-11 Wharton Basin | Several faults broke. Europe and Australia each see different parts, and no single array follows every jump. [P-wave maps and long-period centroids](paper/comparisons/Wharton/README.md) |

[Check the first-P alignments, least certain first](validation/mccc-review/README.md) · [Station selection and alignment](guides/station-selection.md) · [Downloading seismograms](guides/data-acquisition.md)

<!-- download completeness -->
## Arrays with stations never requested

No imaged array has more than 5% of its possible stations never requested, and 15 arrays in 10 earthquakes lost more than 5% to data-center failures. [Arrays and counts](validation/download-completeness/README.md)
<!-- download completeness -->
