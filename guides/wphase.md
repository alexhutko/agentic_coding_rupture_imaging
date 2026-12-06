# W-phase moment magnitude

Kanamori and Rivera introduced the W-phase inversion for rapid estimates of seismic moment. Duputel and colleagues tested it systematically on large earthquakes. This independent Python implementation fits one deviatoric moment tensor to three-component displacement using QSSP Green functions in PREM. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)

Choose **20, 30 or 45 minutes after origin**. The earlier solution uses closer stations whose W-phase windows have already ended. Each cutoff is applied to raw counts before response removal. Cached data allow all three estimates to be made without waiting for another earthquake.

| Available data | Events checked | Accepted Mw comparisons | Weak fits | Too few records | Archive unavailable | Accepted / checked | Within ±0.4 | Within ±0.2 | Median ΔMw | Median N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| +20 min | 106 | 56 | 1 | 49 | 0 | 53% | 96% | 95% | -0.04 | 10 |
| +30 min | 106 | 94 | 0 | 12 | 0 | 89% | 99% | 90% | -0.01 | 19 |
| +45 min | 106 | 99 | 0 | 7 | 0 | 93% | 99% | 89% | -0.01 | 27 |

Accepted / checked counts how often a usable comparison was available. The two accuracy percentages use only accepted fits with a USGS moment magnitude. Weak fits and unavailable records are counted separately. Coverage and accuracy must both be considered when choosing a time limit. A USGS W-phase magnitude can use some of the same observations.

![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)

Use the 45-minute qualifying fit for the calculated Mw in comparison movie titles. The USGS catalog magnitude remains in the earthquake heading. The file below gives every event, station count, azimuthal gap, distance range, centroid delay, variance reduction and magnitude type.

[All catalog events and data windows](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)

### Processing time on one CPU

These timings start with downloaded records and include response removal, filtering and the tensor search. A missing Green-function depth has to be calculated once. The data window adds real-time latency.

| Elapsed waveform data | Timed fits | Median | 90th percentile |
|---|---:|---:|---:|
| +20 min | 24 | 4.1 s | 5.3 s |
| +30 min | 30 | 3.5 s | 5.0 s |
| +45 min | 31 | 3.7 s | 5.4 s |

## Calculate a magnitude

`run_rupture_imaging --method wphase --event Tohoku --minutes 30`

Records span 20°–90°. Fit P to P + 15 seconds per degree in the 100–500 s band. The search varies centroid time and duration at the catalog hypocenter, with the triangular source constrained to start at or after the origin. At least eight stations, positive variance reduction and an azimuthal gap no larger than 200° are required for a reported magnitude. Inspect the station coverage for one-sided geometries. A single centroid can underestimate long or complex ruptures.

[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)
