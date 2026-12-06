# Kaikōura, New Zealand · M7.8 · 2016-11-13

The all-network federated search identified 608 stations. A continuous vertical P record and response were available at 431 stations. Stations still affected by provider errors numbered 0.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i)

The catalog origin is 11:02:56.340 UTC at -42.737°, 173.054°, depth 15.1 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Kaikoura_station_arrays.png)

Station coverage for the M7.8 Kaikōura, New Zealand earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. [Vector figure](Kaikoura_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Australia (azimuth 300°)](AU_az300/README.md) | 157 | 65 | 0.25–1 | 14 | 65 × 51 |
| [Antarctica (azimuth 155°)](Antarctica_az155/README.md) | 77 | 65 | 0.25–1 | 66 | 103 × 67 |
| [South America (azimuth 155°)](SA_az155/README.md) | 70 | 40 | 0.25–1 | 64 | 199 × 96 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | 29 | 18 | 0.25–1 | 13 | 143 × 45 |
| [Antarctica (azimuth 200°)](ANT_az200/README.md) | 22 | 19 | 0.25–1 | 18 | 89 × 44 |
| [South America (azimuth 105°)](SA_az105/README.md) | 16 | 13 | 0.25–1 | 77 | 652 × 194 |
| [Japan and Korea (azimuth 329°)](JK_az329/README.md) | 24 | 16 | 0.25–1 | 11 | 293 × 100 |
| [Southeast Asia (azimuth 298°)](SEA_az298/README.md) | 84 | 46 | 0.25–1 | 14 | 77 × 67 |
| [South America (azimuth 134°)](SA_az134/README.md) | 83 | 51 | 0.25–1 | 64 | 193 × 83 |
| [East Asia (azimuth 323°)](EA_az323/README.md) | 40 | 29 | 0.25–1 | 12 | 261 × 67 |
| [Australia (azimuth 285°)](AU_az285/README.md) | 68 | 32 | 0.25–1 | 64 | 118 × 33 |
| [Global (GSN)](GLOBAL_LF/README.md) | 35 | 12 | 0.05–0.25 | 68 | 124 × 57 |

![Independent source images from each array](Kaikoura_fig5_arrays.png)

Kaikōura, New Zealand. Figure 5. All arrays for the event of 2016-11-13T11:02:56 (M 7.8). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Kaikoura_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | BP peak power |
|---|---|
| Australia (azimuth 300°) (N=65) | [Peak beam power](AU_az300/Kaikoura_AU_az300_PeakAmps.txt) |
| Antarctica (azimuth 155°) (N=65) | [Peak beam power](Antarctica_az155/Kaikoura_Antarctica_az155_PeakAmps.txt) |
| South America (azimuth 155°) (N=40) | [Peak beam power](SA_az155/Kaikoura_SA_az155_PeakAmps.txt) |
| East Asia (azimuth 315°) (N=18) | [Peak beam power](JP_az315/Kaikoura_JP_az315_PeakAmps.txt) |
| Antarctica (azimuth 200°) (N=19) | [Peak beam power](ANT_az200/Kaikoura_ANT_az200_PeakAmps.txt) |
| South America (azimuth 105°) (N=13) | [Peak beam power](SA_az105/Kaikoura_SA_az105_PeakAmps.txt) |
| Japan and Korea (azimuth 329°) (N=16) | [Peak beam power](JK_az329/Kaikoura_JK_az329_PeakAmps.txt) |
| Southeast Asia (azimuth 298°) (N=46) | [Peak beam power](SEA_az298/Kaikoura_SEA_az298_PeakAmps.txt) |
| South America (azimuth 134°) (N=51) | [Peak beam power](SA_az134/Kaikoura_SA_az134_PeakAmps.txt) |
| East Asia (azimuth 323°) (N=29) | [Peak beam power](EA_az323/Kaikoura_EA_az323_PeakAmps.txt) |
| Australia (azimuth 285°) (N=32) | [Peak beam power](AU_az285/Kaikoura_AU_az285_PeakAmps.txt) |
| Global (GSN) (N=12) | [Peak beam power](GLOBAL_LF/Kaikoura_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Kaikoura_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 300°)](AU_az300/README.md) | AU | 65 | unreported | 14.0 | 14.7 | 12 | 0.89 |
| [Australia (azimuth 285°)](AU_az285/README.md) | AU | 32 | unreported | 64.0 | 14.7 | 100 | 0.70 |
| [Australia (azimuth 300°)](AU_az300/README.md) | EU | 65 | unreported | 14.0 | 16.7 | 12 | 0.92 |
| [East Asia (azimuth 315°)](JP_az315/README.md) | EU | 18 | unreported | 13.0 | 16.7 | 13 | 0.84 |
| [Australia (azimuth 285°)](AU_az285/README.md) | EU | 32 | unreported | 64.0 | 16.7 | 100 | 0.62 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 12 | unreported | 68.0 | 70.7 | 74 | 0.82 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2016/es-dp-bp_eseid-5197722/)

[BP measurements](array-results.csv)

# Interpretation

2016-11-13 M7.8 Kaikōura, New Zealand. The table compares the N=3 maxima with the half-power dimensions of the point-source response at the same stations.

| Array (stations) | Strongest pulse (s) | Isolated seconds | Point-source dimensions (km) | Resolved migration |
|---|---:|---:|---:|---|
| Australia (azimuth 300°) (N=65) | 14 | 62 | 65 × 51 | Along-axis extent 105 km |
| Antarctica (azimuth 155°) (N=65) | 66 | 39 | 103 × 67 | Insufficient spatial resolution |
| South America (azimuth 155°) (N=40) | 64 | 35 | 199 × 96 | Insufficient spatial resolution |
| East Asia (azimuth 315°) (N=18) | 13 | 30 | 143 × 45 | Along-axis extent 160 km |
| Antarctica (azimuth 200°) (N=19) | 18 | 45 | 89 × 44 | Along-axis extent 135 km |
| South America (azimuth 105°) (N=13) | 77 | 0 | 652 × 194 | Insufficient spatial resolution |
| Japan and Korea (azimuth 329°) (N=16) | 11 | 16 | 293 × 100 | Insufficient spatial resolution |
| Southeast Asia (azimuth 298°) (N=46) | 14 | 60 | 77 × 67 | Along-axis extent 110 km |
| South America (azimuth 134°) (N=51) | 64 | 41 | 193 × 83 | Insufficient spatial resolution |
| East Asia (azimuth 323°) (N=29) | 12 | 36 | 261 × 67 | Insufficient spatial resolution |
| Australia (azimuth 285°) (N=32) | 64 | 47 | 118 × 33 | Along-axis extent 118 km |
| Global (GSN) (N=12) | 68 | 9 | 124 × 57 | Insufficient spatial resolution |
