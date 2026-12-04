# Wenchuan, China · M7.9 · 2008-05-12

The all-network federated search identified 1870 stations. A continuous vertical P record and response were available at 1095 stations. Stations still affected by provider errors numbered 75.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650)

The catalog origin is 06:28:01.570 UTC at 31.002°, 103.322°, depth 19.0 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Wenchuan_station_arrays.png)

Station coverage for the M7.9 Wenchuan, China earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°. [Vector figure](Wenchuan_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Europe (azimuth 320°)](EU_az320/README.md) | 724 | 634 | 0.25–1 | 57 | 76 × 48 |
| [Alaska (azimuth 20°)](AK_az020/README.md) | 134 | 102 | 0.25–1 | 53 | 74 × 43 |
| [Australia (azimuth 165°)](AU_az165/README.md) | 86 | 40 | 0.25–1 | 54 | 131 × 32 |
| [Africa (azimuth 270°)](AF_az270/README.md) | 69 | 66 | 0.25–1 | 54 | 81 × 36 |
| [Australia (azimuth 115°)](AU_az115/README.md) | 38 | 16 | 0.25–1 | 54 | 63 × 37 |
| [Europe (azimuth 0°)](EU_az000/README.md) | 18 | 16 | 0.25–1 | 31 | 294 × 109 |
| [Southeast Asia (azimuth 184°)](SEA_az184/README.md) | 65 | 35 | 0.25–1 | 54 | 547 × 83 |
| [West Asia (azimuth 299°)](WA_az299/README.md) | 68 | 59 | 0.25–1 | 24 | 138 × 100 |
| [Global (GSN)](GLOBAL_LF/README.md) | 53 | 49 | 0.05–0.25 | 30 | 43 × 41 |

![Independent source images from each array](Wenchuan_fig5_arrays.png)

Wenchuan, China. Figure 5. All arrays for the event of 2008-05-12T06:28:01 (M 7.9). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Wenchuan_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | Second-root BP (N = 2) |
|---|---|
| Europe (azimuth 320°) (N=634) | [Peak beam power](EU_az320/Wenchuan_EU_az320_PeakAmps.txt) |
| Alaska (azimuth 20°) (N=102) | [Peak beam power](AK_az020/Wenchuan_AK_az020_PeakAmps.txt) |
| Australia (azimuth 165°) (N=40) | [Peak beam power](AU_az165/Wenchuan_AU_az165_PeakAmps.txt) |
| Africa (azimuth 270°) (N=66) | [Peak beam power](AF_az270/Wenchuan_AF_az270_PeakAmps.txt) |
| Australia (azimuth 115°) (N=16) | [Peak beam power](AU_az115/Wenchuan_AU_az115_PeakAmps.txt) |
| Europe (azimuth 0°) (N=16) | [Peak beam power](EU_az000/Wenchuan_EU_az000_PeakAmps.txt) |
| Southeast Asia (azimuth 184°) (N=35) | [Peak beam power](SEA_az184/Wenchuan_SEA_az184_PeakAmps.txt) |
| West Asia (azimuth 299°) (N=59) | [Peak beam power](WA_az299/Wenchuan_WA_az299_PeakAmps.txt) |
| Global (GSN) (N=49) | [Peak beam power](GLOBAL_LF/Wenchuan_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Wenchuan_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 165°)](AU_az165/README.md) | AU | 40 | unreported | 54.0 | 51.4 | 9 | 0.83 |
| [Australia (azimuth 115°)](AU_az115/README.md) | AU | 16 | unreported | 54.0 | 51.4 | 19 | 0.68 |
| [Europe (azimuth 320°)](EU_az320/README.md) | EU | 634 | unreported | 57.0 | 26.4 | 83 | 0.80 |
| [Europe (azimuth 0°)](EU_az000/README.md) | EU | 16 | unreported | 31.0 | 26.4 | 12 | 0.73 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 49 | unreported | 30.0 | 27.4 | 24 | 0.90 |
| [Alaska (azimuth 20°)](AK_az020/README.md) | NA | 102 | unreported | 53.0 | 32.4 | 60 | 0.78 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/)

[Second-root BP measurements](array-results.csv)

## Northeastward propagation

On 2008-05-12, both European and Alaskan P waves tracked northeastward migration. A passband and station set held fixed across three methods give apparent speeds of BP 2.89, MUSIC 2.65 and CS 2.69 km/s from Alaska (N=102, 0.2–0.6 Hz). The conventional catalog BP below uses 0.25–1 Hz. [Matched three-method tracks](../../validation/compressive-sensing/events/Wenchuan/README.md)

**Europe (azimuth 320°) (N=634).** N stations = 634 from 724 candidates. Retained stations span 32.0°–89.3°. The source time of the largest signed second-root beam is 57 s after origin. 75 one-second samples passed the peak and half-power footprint tests. The point-source response measures 76 × 48 km. Its peak-power history spans 12 s above 25% of maximum. [Station map, P seismograms and beam power](EU_az320/README.md)

**Alaska (azimuth 20°) (N=102).** N stations = 102 from 134 candidates. Retained stations span 35.4°–89.5°. The source time of the largest signed second-root beam is 53 s after origin. 73 one-second samples passed the peak and half-power footprint tests. The point-source response measures 74 × 43 km. Its peak-power history spans 10 s above 25% of maximum. [Station map, P seismograms and beam power](AK_az020/README.md)
