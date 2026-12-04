# Kaikōura, New Zealand · M7.8 · 2016-11-13

The all-network federated search identified 608 stations. A continuous vertical P record and response were available at 431 stations. Stations still affected by provider errors numbered 0.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i)

The catalog origin is 11:02:56.340 UTC at -42.737°, 173.054°, depth 15.1 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Kaikoura_station_arrays.png)

Station coverage for the M7.8 Kaikōura, New Zealand earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°. [Vector figure](Kaikoura_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Australia (azimuth 300°)](AU_az300/README.md) | 157 | 63 | 0.25–1 | 14 | 76 × 56 |
| [Antarctica (azimuth 155°)](Antarctica_az155/README.md) | 77 | 64 | 0.25–1 | 66 | 115 × 74 |
| [South America (azimuth 155°)](SA_az155/README.md) | 70 | 39 | 0.25–1 | 64 | 209 × 103 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | 29 | 18 | 0.25–1 | 13 | 155 × 49 |
| [Antarctica (azimuth 200°)](ANT_az200/README.md) | 22 | 19 | 0.25–1 | 18 | 99 × 49 |
| [South America (azimuth 105°)](SA_az105/README.md) | 16 | 13 | 0.25–1 | 77 | 671 × 202 |
| [Japan and Korea (azimuth 329°)](JK_az329/README.md) | 24 | 16 | 0.25–1 | 12 | 329 × 110 |
| [Southeast Asia (azimuth 298°)](SEA_az298/README.md) | 84 | 46 | 0.25–1 | 14 | 84 × 75 |
| [Global (GSN)](GLOBAL_LF/README.md) | 35 | 12 | 0.05–0.25 | 68 | 132 × 62 |

![Independent source images from each array](Kaikoura_fig5_arrays.png)

Kaikōura, New Zealand. Figure 5. All arrays for the event of 2016-11-13T11:02:56 (M 7.8). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Kaikoura_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | Second-root BP (N = 2) |
|---|---|
| Australia (azimuth 300°) (N=63) | [Peak beam power](AU_az300/Kaikoura_AU_az300_PeakAmps.txt) |
| Antarctica (azimuth 155°) (N=64) | [Peak beam power](Antarctica_az155/Kaikoura_Antarctica_az155_PeakAmps.txt) |
| South America (azimuth 155°) (N=39) | [Peak beam power](SA_az155/Kaikoura_SA_az155_PeakAmps.txt) |
| East Asia (azimuth 315°) (N=18) | [Peak beam power](JP_az315/Kaikoura_JP_az315_PeakAmps.txt) |
| Antarctica (azimuth 200°) (N=19) | [Peak beam power](ANT_az200/Kaikoura_ANT_az200_PeakAmps.txt) |
| South America (azimuth 105°) (N=13) | [Peak beam power](SA_az105/Kaikoura_SA_az105_PeakAmps.txt) |
| Japan and Korea (azimuth 329°) (N=16) | [Peak beam power](JK_az329/Kaikoura_JK_az329_PeakAmps.txt) |
| Southeast Asia (azimuth 298°) (N=46) | [Peak beam power](SEA_az298/Kaikoura_SEA_az298_PeakAmps.txt) |
| Global (GSN) (N=12) | [Peak beam power](GLOBAL_LF/Kaikoura_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Kaikoura_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 300°)](AU_az300/README.md) | AU | 63 | unreported | 14.0 | 14.7 | 12 | 0.90 |
| [Australia (azimuth 300°)](AU_az300/README.md) | EU | 63 | unreported | 14.0 | 16.7 | 12 | 0.91 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | EU | 18 | unreported | 13.0 | 16.7 | 15 | 0.82 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 12 | unreported | 68.0 | 70.7 | 71 | 0.82 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2016/es-dp-bp_eseid-5197722/)

[Second-root BP measurements](array-results.csv)

## Early and late P-wave radiation

The two Antarctic apertures view the 2016-11-13 M7.8 Kaikōura rupture from different azimuths. The strongest pulse switches from late to early between them. The aligned P seismograms and the array responses give the basis for interpreting that difference. [First-arrival and passband comparisons](../../validation/kaikoura/README.md)

**Antarctica (azimuth 155°) (N=64).** N stations = 64 from 77 candidates. Retained stations span 35.8°–66.6°. The source time of the largest signed second-root beam is 66 s after origin. 29 one-second samples passed the peak and half-power footprint tests. The point-source response measures 115 × 74 km. Its peak-power history spans 14 s above 25% of maximum. [Station map, P seismograms and beam power](Antarctica_az155/README.md)

**Antarctica (azimuth 200°) (N=19).** N stations = 19 from 22 candidates. Retained stations span 33.6°–65.9°. The source time of the largest signed second-root beam is 18 s after origin. 40 one-second samples passed the peak and half-power footprint tests. The point-source response measures 99 × 49 km. Its peak-power history spans 14 s above 25% of maximum. [Station map, P seismograms and beam power](ANT_az200/README.md)
