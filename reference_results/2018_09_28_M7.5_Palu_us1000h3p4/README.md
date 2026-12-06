# Palu, Indonesia · M7.5 · 2018-09-28

The all-network federated search identified 1372 stations. A continuous vertical P record and response were available at 921 stations. Stations still affected by provider errors numbered 9.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000h3p4)

The catalog origin is 10:02:45.250 UTC at -0.256°, 119.846°, depth 20.0 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Palu_station_arrays.png)

Station coverage for the M7.5 Palu, Indonesia earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. [Vector figure](Palu_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Alaska (azimuth 15°)](AK_az015/README.md) | 332 | 140 | 0.25–1 | 7 | 64 × 49 |
| [Asia (azimuth 320°)](AS_az320/README.md) | 317 | 190 | 0.25–1 | 17 | 62 × 41 |
| [Australia (azimuth 135°)](AU_az135/README.md) | 118 | 22 | 0.25–1 | 8 | 122 × 58 |
| [Africa (azimuth 260°)](AF_az260/README.md) | 74 | 27 | 0.25–1 | 27 | 83 × 66 |
| [Pacific (azimuth 85°)](PAC_az085/README.md) | 53 | 19 | 0.25–1 | 8 | 70 × 37 |
| [Japan and Korea (azimuth 20°)](JK_az020/README.md) | 23 | 13 | 0.25–1 | 11 | 201 × 93 |
| [West Asia (azimuth 309°)](WA_az309/README.md) | 181 | 137 | 0.25–1 | 17 | 129 × 83 |
| [East Asia (azimuth 355°)](EA_az355/README.md) | 67 | 27 | 0.25–1 | 18 | 178 × 48 |
| [Australia (azimuth 146°)](AU_az146/README.md) | 48 | 18 | 0.25–1 | 6 | 317 × 57 |
| [Global (GSN)](GLOBAL_LF/README.md) | 63 | 31 | 0.05–0.25 | 18 | 56 × 38 |

![Independent source images from each array](Palu_fig5_arrays.png)

Palu, Indonesia. Figure 5. All arrays for the event of 2018-09-28T10:02:45 (M 7.5). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Palu_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | BP peak power |
|---|---|
| Alaska (azimuth 15°) (N=140) | [Peak beam power](AK_az015/Palu_AK_az015_PeakAmps.txt) |
| Asia (azimuth 320°) (N=190) | [Peak beam power](AS_az320/Palu_AS_az320_PeakAmps.txt) |
| Australia (azimuth 135°) (N=22) | [Peak beam power](AU_az135/Palu_AU_az135_PeakAmps.txt) |
| Africa (azimuth 260°) (N=27) | [Peak beam power](AF_az260/Palu_AF_az260_PeakAmps.txt) |
| Pacific (azimuth 85°) (N=19) | [Peak beam power](PAC_az085/Palu_PAC_az085_PeakAmps.txt) |
| Japan and Korea (azimuth 20°) (N=13) | [Peak beam power](JK_az020/Palu_JK_az020_PeakAmps.txt) |
| West Asia (azimuth 309°) (N=137) | [Peak beam power](WA_az309/Palu_WA_az309_PeakAmps.txt) |
| East Asia (azimuth 355°) (N=27) | [Peak beam power](EA_az355/Palu_EA_az355_PeakAmps.txt) |
| Australia (azimuth 146°) (N=18) | [Peak beam power](AU_az146/Palu_AU_az146_PeakAmps.txt) |
| Global (GSN) (N=31) | [Peak beam power](GLOBAL_LF/Palu_GLOBAL_LF_PeakAmps.txt) |
| Combined regional image | [Peak beam power](Palu_COMBINED_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 135°)](AU_az135/README.md) | AU | 22 | unreported | 8.0 | 6.8 | 40 | 0.86 |
| [Australia (azimuth 146°)](AU_az146/README.md) | AU | 18 | unreported | 6.0 | 6.8 | 25 | 0.91 |
| [Asia (azimuth 320°)](AS_az320/README.md) | EU | 190 | unreported | 17.0 | 14.8 | 24 | 0.80 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 31 | unreported | 18.0 | 15.8 | 73 | 0.85 |
| [Alaska (azimuth 15°)](AK_az015/README.md) | NA | 140 | unreported | 7.0 | 15.8 | 10 | 0.95 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

[BP measurements](array-results.csv)

# Interpretation

2018-09-28 M7.5 Palu, Indonesia. The table compares the N=3 maxima with the half-power dimensions of the point-source response at the same stations.

| Array (stations) | Strongest pulse (s) | Isolated seconds | Point-source dimensions (km) | Resolved migration |
|---|---:|---:|---:|---|
| Alaska (azimuth 15°) (N=140) | 7 | 21 | 64 × 49 | Insufficient spatial resolution |
| Asia (azimuth 320°) (N=190) | 17 | 32 | 62 × 41 | Along-axis extent 162 km |
| Australia (azimuth 135°) (N=22) | 8 | 6 | 122 × 58 | Insufficient spatial resolution |
| Africa (azimuth 260°) (N=27) | 27 | 16 | 83 × 66 | Insufficient spatial resolution |
| Pacific (azimuth 85°) (N=19) | 8 | 21 | 70 × 37 | Along-axis extent 199 km |
| Japan and Korea (azimuth 20°) (N=13) | 11 | 24 | 201 × 93 | Insufficient spatial resolution |
| West Asia (azimuth 309°) (N=137) | 17 | 18 | 129 × 83 | Insufficient spatial resolution |
| East Asia (azimuth 355°) (N=27) | 18 | 11 | 178 × 48 | Insufficient spatial resolution |
| Australia (azimuth 146°) (N=18) | 6 | 18 | 317 × 57 | Insufficient spatial resolution |
| Global (GSN) (N=31) | 18 | 0 | 56 × 38 | Insufficient spatial resolution |
