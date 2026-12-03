# Kaikōura, New Zealand · M7.8 · 2016-11-13

The all-network federated search identified 608 stations. A continuous vertical P record and response were available at 431 stations. Stations still affected by provider errors numbered 45.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i)

The catalog origin is 11:02:56.340 UTC at -42.737°, 173.054°, depth 15.1 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Kaikoura_station_arrays.png)

Station coverage for the M7.8 Kaikōura, New Zealand earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°. [Vector figure](Kaikoura_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Australia (azimuth 300°)](AU_az300/README.md) | 157 | 80 | 0.25–1 | 14 | 55 × 50 |
| [Antarctica (azimuth 155°)](Antarctica_az155/README.md) | 77 | 64 | 0.25–1 | 67 | 112 × 67 |
| [South America (azimuth 155°)](SA_az155/README.md) | 70 | 38 | 0.25–1 | 63 | 271 × 122 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | 29 | 22 | 0.25–1 | 13 | 154 × 48 |
| [Antarctica (azimuth 200°)](ANT_az200/README.md) | 22 | 21 | 0.25–1 | 18 | 90 × 40 |
| [South America (azimuth 105°)](SA_az105/README.md) | 16 | 14 | 0.25–1 | 78 | 267 × 52 |
| [Global (GSN)](GLOBAL_LF/README.md) | 35 | 12 | 0.05–0.25 | 68 | 131 × 62 |

![Independent source images from each array](Kaikoura_fig5_arrays.png)

Kaikōura, New Zealand. Figure 5. All arrays for the event of 2016-11-13T11:02:56 (M 7.8). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Kaikoura_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | Signed Nth-root stack | Linear stack |
|---|---|---|
| Australia (azimuth 300°) | [Peak amplitudes](AU_az300/Kaikoura_AU_az300_PeakAmps.txt) | [Peak amplitudes](AU_az300/Kaikoura_AU_az300_linear_PeakAmps.txt) |
| Antarctica (azimuth 155°) | [Peak amplitudes](Antarctica_az155/Kaikoura_Antarctica_az155_PeakAmps.txt) | [Peak amplitudes](Antarctica_az155/Kaikoura_Antarctica_az155_linear_PeakAmps.txt) |
| South America (azimuth 155°) | [Peak amplitudes](SA_az155/Kaikoura_SA_az155_PeakAmps.txt) | [Peak amplitudes](SA_az155/Kaikoura_SA_az155_linear_PeakAmps.txt) |
| East Asia (azimuth 315°) | [Peak amplitudes](JP_az315/Kaikoura_JP_az315_PeakAmps.txt) | [Peak amplitudes](JP_az315/Kaikoura_JP_az315_linear_PeakAmps.txt) |
| Antarctica (azimuth 200°) | [Peak amplitudes](ANT_az200/Kaikoura_ANT_az200_PeakAmps.txt) | [Peak amplitudes](ANT_az200/Kaikoura_ANT_az200_linear_PeakAmps.txt) |
| South America (azimuth 105°) | [Peak amplitudes](SA_az105/Kaikoura_SA_az105_PeakAmps.txt) | [Peak amplitudes](SA_az105/Kaikoura_SA_az105_linear_PeakAmps.txt) |
| Global (GSN) | [Peak amplitudes](GLOBAL_LF/Kaikoura_GLOBAL_LF_PeakAmps.txt) | [Peak amplitudes](GLOBAL_LF/Kaikoura_GLOBAL_LF_linear_PeakAmps.txt) |
| Combined regional image | [Peak amplitudes](Kaikoura_COMBINED_PeakAmps.txt) | [Peak amplitudes](Kaikoura_COMBINED_linear_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 300°)](AU_az300/README.md) | AU | 80 | unreported | 14.0 | 14.7 | 14 | 0.91 |
| [Australia (azimuth 300°)](AU_az300/README.md) | EU | 80 | unreported | 14.0 | 16.7 | 14 | 0.94 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | EU | 22 | unreported | 13.0 | 16.7 | 14 | 0.82 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 12 | unreported | 68.0 | 70.7 | 71 | 0.82 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2016/es-dp-bp_eseid-5197722/)

[Measurements for the linear and second-root stacks](array-results.csv)

## What the Kaikōura images resolve

Two regional Antarctic arrays retain distinct early and late pulses. At azimuth 155°, 64 stations give a pulse at 18 s with 74% of the maximum and the strongest pulse at 67 s. At azimuth 200°, 21 stations give their strongest pulse at 18 s and a 64 s pulse at 54%. The Australian stations favor the early pulse and the low-frequency global array favors the late pulse. Differences in relative power affect which arrival is reported as strongest. Independent seismic and geodetic analysis places substantial radiation in the first 10–20 s and again near 70 s. [Array-by-array pulse comparison](../../validation/kaikoura/Kaikoura_array_pulses.tsv) · [Hollingsworth et al. (2017)](https://doi.org/10.1002/2016GL072228)

The first-pass window for both Antarctic groups ended near +17.4 s after predicted P. The low-band stack reached 41% and 33% of its full-window maximum at the two arrays. The separate broadband residual measurement on the fixed station control still finds some lags exceeding a second. Confidence in a weak isolated location depends on both alignment and the point-source response. [Fixed-station validation](../../validation/kaikoura/README.md)
