# Palu, Indonesia · M7.5 · 2018-09-28

The all-network federated search identified 1372 stations. A continuous vertical P record and response were available at 921 stations. Stations still affected by provider errors numbered 9.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000h3p4)

The catalog origin is 10:02:45.250 UTC at -0.256°, 119.846°, depth 20.0 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Palu_station_arrays.png)

Station coverage for the M7.5 Palu, Indonesia earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°. [Vector figure](Palu_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Alaska (azimuth 15°)](AK_az015/README.md) | 332 | 140 | 0.25–1 | 7 | 75 × 52 |
| [Asia (azimuth 320°)](AS_az320/README.md) | 317 | 190 | 0.25–1 | 17 | 67 × 45 |
| [Australia (azimuth 135°)](AU_az135/README.md) | 118 | 23 | 0.25–1 | 7 | 136 × 52 |
| [Africa (azimuth 260°)](AF_az260/README.md) | 74 | 27 | 0.25–1 | 27 | 88 × 72 |
| [Pacific (azimuth 85°)](PAC_az085/README.md) | 53 | 20 | 0.25–1 | 31 | 75 × 39 |
| [Japan and Korea (azimuth 20°)](JK_az020/README.md) | 23 | 13 | 0.25–1 | 12 | 214 × 102 |
| [West Asia (azimuth 309°)](WA_az309/README.md) | 181 | 137 | 0.25–1 | 17 | 147 × 91 |
| [Global (GSN)](GLOBAL_LF/README.md) | 63 | 31 | 0.05–0.25 | 17 | 60 × 43 |

![Independent source images from each array](Palu_fig5_arrays.png)

Palu, Indonesia. Figure 5. All arrays for the event of 2018-09-28T10:02:45 (M 7.5). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Palu_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | Second-root BP (N = 2) |
|---|---|
| Alaska (azimuth 15°) (N=140) | [Peak beam power](AK_az015/Palu_AK_az015_PeakAmps.txt) |
| Asia (azimuth 320°) (N=190) | [Peak beam power](AS_az320/Palu_AS_az320_PeakAmps.txt) |
| Australia (azimuth 135°) (N=23) | [Peak beam power](AU_az135/Palu_AU_az135_PeakAmps.txt) |
| Africa (azimuth 260°) (N=27) | [Peak beam power](AF_az260/Palu_AF_az260_PeakAmps.txt) |
| Pacific (azimuth 85°) (N=20) | [Peak beam power](PAC_az085/Palu_PAC_az085_PeakAmps.txt) |
| Japan and Korea (azimuth 20°) (N=13) | [Peak beam power](JK_az020/Palu_JK_az020_PeakAmps.txt) |
| West Asia (azimuth 309°) (N=137) | [Peak beam power](WA_az309/Palu_WA_az309_PeakAmps.txt) |
| Global (GSN) (N=31) | [Peak beam power](GLOBAL_LF/Palu_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Palu_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 135°)](AU_az135/README.md) | AU | 23 | unreported | 7.0 | 6.8 | 40 | 0.87 |
| [Asia (azimuth 320°)](AS_az320/README.md) | EU | 190 | unreported | 17.0 | 14.8 | 24 | 0.79 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 31 | unreported | 17.0 | 15.8 | 18 | 0.84 |
| [Alaska (azimuth 15°)](AK_az015/README.md) | NA | 140 | unreported | 7.0 | 15.8 | 14 | 0.96 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

[Second-root BP measurements](array-results.csv)

## What the Palu arrays resolve

The 2018-09-28 M7.5 Palu rupture propagated southward. Bao et al. obtained 4.1 km/s with slowness-enhanced backprojection and compared that estimate with surface offsets. Early and late maxima alone give little constraint on the intervening path. [Bao et al. (2019)](https://www.nature.com/articles/s41561-018-0297-z)

**Asia (azimuth 320°) (N=190).** N stations = 190 from 317 candidates. Retained stations span 30.2°–89.6°. The source time of the largest signed second-root beam is 17 s after origin. 25 one-second samples passed the peak and half-power footprint tests. The point-source response measures 67 × 45 km. Its peak-power history spans 10 s above 25% of maximum. [Station map, P seismograms and beam power](AS_az320/README.md)

**Australia (azimuth 135°) (N=23).** N stations = 23 from 118 candidates. Retained stations span 37.2°–65.5°. The source time of the largest signed second-root beam is 7 s after origin. 8 one-second samples passed the peak and half-power footprint tests. The point-source response measures 136 × 52 km. Its peak-power history spans 30 s above 25% of maximum. [Station map, P seismograms and beam power](AU_az135/README.md)
