# W-phase moment magnitude

Kanamori and Rivera introduced the W-phase inversion for rapid estimates of seismic moment. Duputel and colleagues tested it systematically on large earthquakes. This independent Python implementation fits one deviatoric moment tensor to three-component displacement using QSSP Green functions in PREM. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)

Choose **20, 30 or 45 minutes after origin**. The earlier solution uses closer stations whose W-phase windows have already ended. Each cutoff is applied to raw counts before response removal. Cached data allow all three estimates to be made without waiting for another earthquake.

| Available data | Events checked | Accepted Mw comparisons | Weak fits | Too few records | Within ±0.4 | Within ±0.2 | Median ΔMw | Median N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| +20 min | 37 | 7 | 0 | 30 | 100% | 100% | -0.02 | 8 |
| +30 min | 37 | 30 | 0 | 7 | 87% | 63% | +0.10 | 14 |
| +45 min | 37 | 31 | 0 | 6 | 90% | 68% | +0.09 | 21 |

Percentages use accepted fits with a USGS moment magnitude. Weak fits and unavailable records are counted separately. Coverage and accuracy must both be considered when choosing a time limit. A USGS W-phase magnitude can use some of the same observations.

![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)

Use the 45-minute qualifying fit for the calculated Mw in comparison movie titles. The USGS catalog magnitude remains in the earthquake heading. The file below gives every event, station count, azimuthal gap, distance range, centroid delay, variance reduction and magnitude type.

[All catalog events and data windows](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)

## Calculate a magnitude

`run_rupture_imaging --method wphase --event Tohoku --minutes 30`

Records span 20°–90°. Fit P to P + 15 seconds per degree in the 100–500 s band. The search varies centroid time and duration at the catalog hypocenter. At least eight stations, positive variance reduction and an azimuthal gap no larger than 200° are required for a reported magnitude. Inspect the station coverage for one-sided geometries. A single centroid can underestimate long or complex ruptures.

[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)
