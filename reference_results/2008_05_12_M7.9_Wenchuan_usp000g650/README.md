# Wenchuan, China · M7.9 · 2008-05-12

The all-network federated search identified 1870 stations. A continuous vertical P record and response were available at 1095 stations. Stations still affected by provider errors numbered 75.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650)

The catalog origin is 06:28:01.570 UTC at 31.002°, 103.322°, depth 19.0 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Wenchuan_station_arrays.png)

Station coverage for the M7.9 Wenchuan, China earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. [Vector figure](Wenchuan_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Europe (azimuth 320°)](EU_az320/README.md) | 724 | 634 | 0.25–1 | 57 | 67 × 44 |
| [Alaska (azimuth 20°)](AK_az020/README.md) | 134 | 102 | 0.25–1 | 53 | 62 × 39 |
| [Australia (azimuth 165°)](AU_az165/README.md) | 86 | 40 | 0.25–1 | 54 | 117 × 31 |
| [Africa (azimuth 270°)](AF_az270/README.md) | 69 | 66 | 0.25–1 | 54 | 73 × 34 |
| [Australia (azimuth 115°)](AU_az115/README.md) | 38 | 16 | 0.25–1 | 54 | 57 × 34 |
| [Southeast Asia (azimuth 184°)](SEA_az184/README.md) | 65 | 35 | 0.25–1 | 54 | 504 × 77 |
| [West Asia (azimuth 299°)](WA_az299/README.md) | 68 | 59 | 0.25–1 | 24 | 129 × 89 |
| [Australia (azimuth 146°)](AU_az146/README.md) | 30 | 22 | 0.25–1 | 53 | 94 × 48 |
| [Global (GSN)](GLOBAL_LF/README.md) | 53 | 49 | 0.05–0.25 | 30 | 39 × 37 |

![Independent source images from each array](Wenchuan_fig5_arrays.png)

Wenchuan, China. Figure 5. All arrays for the event of 2008-05-12T06:28:01 (M 7.9). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Wenchuan_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | BP peak power |
|---|---|
| Europe (azimuth 320°) (N=634) | [Peak beam power](EU_az320/Wenchuan_EU_az320_PeakAmps.txt) |
| Alaska (azimuth 20°) (N=102) | [Peak beam power](AK_az020/Wenchuan_AK_az020_PeakAmps.txt) |
| Australia (azimuth 165°) (N=40) | [Peak beam power](AU_az165/Wenchuan_AU_az165_PeakAmps.txt) |
| Africa (azimuth 270°) (N=66) | [Peak beam power](AF_az270/Wenchuan_AF_az270_PeakAmps.txt) |
| Australia (azimuth 115°) (N=16) | [Peak beam power](AU_az115/Wenchuan_AU_az115_PeakAmps.txt) |
| Southeast Asia (azimuth 184°) (N=35) | [Peak beam power](SEA_az184/Wenchuan_SEA_az184_PeakAmps.txt) |
| West Asia (azimuth 299°) (N=59) | [Peak beam power](WA_az299/Wenchuan_WA_az299_PeakAmps.txt) |
| Australia (azimuth 146°) (N=22) | [Peak beam power](AU_az146/Wenchuan_AU_az146_PeakAmps.txt) |
| Global (GSN) (N=49) | [Peak beam power](GLOBAL_LF/Wenchuan_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Wenchuan_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 165°)](AU_az165/README.md) | AU | 40 | unreported | 54.0 | 51.4 | 9 | 0.82 |
| [Australia (azimuth 115°)](AU_az115/README.md) | AU | 16 | unreported | 54.0 | 51.4 | 19 | 0.69 |
| [Australia (azimuth 146°)](AU_az146/README.md) | AU | 22 | unreported | 53.0 | 51.4 | 16 | 0.85 |
| [Europe (azimuth 320°)](EU_az320/README.md) | EU | 634 | unreported | 57.0 | 26.4 | 83 | 0.80 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 49 | unreported | 30.0 | 27.4 | 27 | 0.90 |
| [Alaska (azimuth 20°)](AK_az020/README.md) | NA | 102 | unreported | 53.0 | 32.4 | 60 | 0.72 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/)

[BP measurements](array-results.csv)

# Interpretation

2008-05-12 M7.9 Wenchuan, China. The table compares the N=3 maxima with the half-power dimensions of the point-source response at the same stations.

| Array (stations) | Strongest pulse (s) | Isolated seconds | Point-source dimensions (km) | Resolved migration |
|---|---:|---:|---:|---|
| Europe (azimuth 320°) (N=634) | 57 | 69 | 67 × 44 | Along-axis extent 137 km |
| Alaska (azimuth 20°) (N=102) | 53 | 73 | 62 × 39 | Along-axis extent 218 km |
| Australia (azimuth 165°) (N=40) | 54 | 38 | 117 × 31 | Along-axis extent 249 km |
| Africa (azimuth 270°) (N=66) | 54 | 59 | 73 × 34 | Along-axis extent 268 km |
| Australia (azimuth 115°) (N=16) | 54 | 57 | 57 × 34 | Along-axis extent 155 km |
| Southeast Asia (azimuth 184°) (N=35) | 54 | 32 | 504 × 77 | Insufficient spatial resolution |
| West Asia (azimuth 299°) (N=59) | 24 | 37 | 129 × 89 | Along-axis extent 220 km |
| Australia (azimuth 146°) (N=22) | 53 | 53 | 94 × 48 | Along-axis extent 150 km |
| Global (GSN) (N=49) | 30 | 37 | 39 × 37 | Along-axis extent 252 km |

[Fixed-input Wenchuan N=2 comparison](EU_az000/README.md)
