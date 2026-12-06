# Current sticking points

**Investigator review.** The dated [Working Decisions](Working_Decisions.md) page has side-by-side evidence for time colors, movie layouts, first-P polarity, station coverage, and flagging weak arrays. The Denali Pacific result remains visible pending that decision. [Live status](STATUS_detailed.md)

## 5 December 2026 · Array quality

The catalog keeps weak arrays for inspection. The Denali Pacific CS result has zero agreeing locations in 17 seconds when both station halves have isolated peaks. Tohoku North America has 42 in 42. The comparison gives the number of stations, the denominator and the location differences. The cutoff for excluding an array remains an investigator decision. [Station-split figures and measurements](validation/cs-array-quality/README.md)

## Where interpretation remains uncertain

| Earthquake and observations | What the data support |
|---|---|
| 2002-11-03 Denali, Pacific (N=10) | The two five-station halves did not reproduce a CS peak within the point-source radius on any of 17 jointly isolated time slices. The event page retains the array for review. [Split-array test](decisions/figures/Kablalan_Denali_independent_station_halves.png) · [Field-mapped rupture and combined tracks](decisions/figures/Denali_equal_and_quality_weighted_arrays.png) |
| 2010-02-27 Lebu and 2013-02-06 Lata, W-phase Mw | The 45-minute fits overestimated USGS Mw by 1.82 and 0.72. Both earthquakes followed larger shocks, and the fits explain 9% and 0.8% of the waveform variance. [Residuals and data windows](guides/wphase.md) |
| 2015-04-25 Gorkha, Europe (N=361) | Three of four withheld earthquakes move closer to their catalog epicenters after slowness calibration. Median error falls from 21.7 to 11.8 km. The strongest mainshock MUSIC lobe moves from less than 1 km to 27 km from the hypocenter at origin time. The calibration does not constrain the mainshock to start at the published epicenter. [Maps and independent location tests](validation/sebp/README.md) |
| 2008-05-12 Wenchuan, Alaska (N=102) | The P waves track northeastward migration. In the earlier comparisons, changing the passband, station selection and distance origin changed the two curves. Referring the track to the 21 s pulse shifts its origin about 37 km northeast. [Comparison on the same stations and the same clock](paper/comparisons/README.md#distance-from-a-shared-early-pulse) |
| 2011-03-11 Tohoku, Alaska (N=72 in all three passbands) | The earlier pulse agrees across the three bands. At 101 s the higher-frequency maxima occupy different lobes separated by 119 km. A single Alaska rupture speed is poorly constrained. [Station coverage, point-source response and seismograms](validation/tohoku-alaska/README.md) |
| 2025-03-28 Mandalay, Europe (N=1,383 original and 1,369 revised) | The fraction of stations with first-P correlation below 0.70 fell from 2.5% to 1.3%. Later waveforms remain more variable across the array. [The same eight stations before and after](validation/mandalay-selection/README.md) |
| 2018-09-28 Palu, Australia (N=26 fixed, 44 reselected) | A longer first MCCC window reduced the near–far timing difference from 4.35 to 0.01 s on the 26 fixed stations. In the larger selection, removing three eastern stations shifted the strongest later MUSIC peak by 192 km. [Seismograms and location sensitivity](validation/music-reference/palu-mccc/README.md) |
| 2004-12-26 Sumatra and 2011-03-11 Tohoku, global long-period displacement | At Sumatra the northern centroid in the first-hour fit shifts 1,131 km when the fitting stations change. The nine-hour fit also underestimates late northern moment release. At Tohoku two centroids only 2 s apart move 251 and 579 km in the independent fit. [Centroid stability](validation/multi-cmt/source-tests/README.md) |
| 2012-04-11 Wharton Basin | Europe and Australia resolve different parts of the multifault rupture. No individual P-wave array tracks every jump. [P-wave maps and long-period centroids](paper/comparisons/Wharton/README.md) |

[Review first-P alignments, least certain cases first](validation/mccc-review/README.md) · [Station selection and alignment](guides/station-selection.md) · [Federated download limits](guides/data-acquisition.md)
