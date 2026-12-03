# Palu, Indonesia · M7.5 · 2018-09-28

This development comparison used the 370 channel files and responses available at 2026-12-02 09:31:40 UTC. The wider federated search is continuing.

[Recording networks and data citations](Network_credits.md) · [Backprojection methods and map sources](../../REFERENCES.md) · [USGS earthquake record](https://earthquake.usgs.gov/earthquakes/eventpage/us1000h3p4)

The catalog origin is 10:02:45.250 UTC at -0.256°, 119.846°, depth 20.0 km. The trial-source spacing is 2.0 km with 1 s between images. The point-source tests below measure the spatial response of each array.

![Stations used by each array](Palu_station_arrays.png)

Station coverage for the M7.5 Palu, Indonesia earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. The star is the epicenter. Circles give epicentral distance at 30°, 60° and 90°. [Vector figure](Palu_station_arrays.pdf)

## Regional arrays and the global stack

| Array | Candidate stations | Stations used | Band (Hz) | Strongest beam (s) | Half-power response (km) |
|---|---:|---:|---|---:|---|
| [Asia (azimuth 325°)](AS_az325/README.md) | 136 | 86 | 0.25–1 | 17 | 60 × 40 |
| [Alaska (azimuth 50°)](AK_az050/README.md) | 134 | 23 | 0.25–1 | 9 | 180 × 52 |
| [Australia (azimuth 150°)](AU_az150/README.md) | 85 | 27 | 0.25–1 | 22 | 162 × 62 |
| [Global (GSN)](GLOBAL_LF/README.md) | 18 | 12 | 0.05–0.25 | 18 | 72 × 57 |

![Independent source images from each array](Palu_fig5_arrays.png)

Palu, Indonesia. Figure 5. All arrays for the event of 2018-09-28T10:02:45 (M 7.5). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [Vector figure](Palu_fig5_arrays.pdf)

## Peak amplitudes

One row per source time, in the six-column EarthScope format. Individual array files retain the calculated beam power. The combined image gives equal weight to the normalized regional images.

| Array | Signed Nth-root stack | Linear stack |
|---|---|---|
| Asia (azimuth 325°) | [Peak amplitudes](AS_az325/Palu_AS_az325_PeakAmps.txt) | [Peak amplitudes](AS_az325/Palu_AS_az325_linear_PeakAmps.txt) |
| Alaska (azimuth 50°) | [Peak amplitudes](AK_az050/Palu_AK_az050_PeakAmps.txt) | [Peak amplitudes](AK_az050/Palu_AK_az050_linear_PeakAmps.txt) |
| Australia (azimuth 150°) | [Peak amplitudes](AU_az150/Palu_AU_az150_PeakAmps.txt) | [Peak amplitudes](AU_az150/Palu_AU_az150_linear_PeakAmps.txt) |
| Global (GSN) | [Peak amplitudes](GLOBAL_LF/Palu_GLOBAL_LF_PeakAmps.txt) | [Peak amplitudes](GLOBAL_LF/Palu_GLOBAL_LF_linear_PeakAmps.txt) |
| Combined regional image | [Peak amplitudes](Palu_COMBINED_PeakAmps.txt) | [Peak amplitudes](Palu_COMBINED_linear_PeakAmps.txt) |

## Comparison with EarthScope

Each pair uses a common catalog time origin. The separation below is between the strongest locations in the two calculations. These locations can belong to different pulses. The correlation uses the full common peak-power time interval. EarthScope station counts come from published final trace lists. An unreported count means the release omits a roster.

| Array used here | EarthScope array | N here | N EarthScope | Peak here (s) | Peak at EarthScope (s) | Separation (km) | Correlation |
|---|---|---:|---:|---:|---:|---:|---:|
| [Australia (azimuth 150°)](AU_az150/README.md) | AU | 27 | unreported | 22.0 | 6.8 | 57 | 0.72 |
| [Asia (azimuth 325°)](AS_az325/README.md) | EU | 86 | unreported | 17.0 | 14.8 | 23 | 0.72 |
| [Global (GSN)](GLOBAL_LF/README.md) | GSN | 12 | unreported | 18.0 | 15.8 | 23 | 0.78 |
| [Alaska (azimuth 50°)](AK_az050/README.md) | NA | 23 | unreported | 9.0 | 15.8 | 13 | 0.73 |

[Numerical comparison](EarthScope-comparison.tsv) · [EarthScope archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

[Measurements for the linear and second-root stacks](array-results.csv)

## Which parts of the Palu rupture are resolved?

Bao et al. obtained a sustained rupture speed of 4.1 km/s using slowness-enhanced backprojection and checked the trajectory against surface offsets. The four conventional arrays tested here do not independently recover that speed. The distinction matters because a long beam-power time series can be produced by a poorly located source. [Bao et al. (2019)](https://www.nature.com/articles/s41561-018-0297-z)

The 86-station array northwest of Palu images a stronger early pulse north of the hypocenter, followed by a separate group of maxima about 100–125 km to the south at 25–36 s. The sign of the fitted axis is defined by the side with more summed power. Calling its fitted positive-axis slope the southward rupture speed would therefore be incorrect. The change of position is visible. The intervening migration is poorly sampled. [Northwestern array maps and seismograms](AS_az325/README.md)

Only five one-second samples for the Australian array pass the 5% beam-power and half-power footprint tests, at 20–23 s and 86 s. Its half-power point-source response measures about 162 × 62 km. The dominant location at +22 s is 57 km from EarthScope's Australian maximum at +6.75 s on the catalog clock. Neither the Alaskan array nor the global stack has a single time sample that passes the location tests. No rupture speed is reported from those three arrays. [Australian array](AU_az150/README.md) · [EarthScope comparison](EarthScope-comparison.tsv)
