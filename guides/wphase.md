# W-phase moment magnitude

Kanamori and Rivera introduced the W-phase inversion for rapid estimates of seismic moment. Duputel and colleagues tested it systematically on large earthquakes. This independent Python implementation fits one deviatoric moment tensor to three-component displacement using QSSP Green functions in PREM. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)

Choose **20, 30 or 45 minutes after origin**. The earlier solution uses closer stations whose W-phase windows have already ended. Each cutoff is applied to raw counts before response removal. Cached data allow all three estimates to be made without waiting for another earthquake.

| Data through | Accepted / checked | Poor fit or azimuth coverage | Too few records | Archive unavailable |
|---|---:|---:|---:|---:|
| +20 min | 176/401 (44%) | 5 | 220 | 0 |
| +30 min | 350/401 (87%) | 3 | 48 | 0 |
| +45 min | 370/401 (92%) | 1 | 30 | 0 |

| Data through | Comparisons with USGS Mw | Within ±0.4 | Within ±0.2 | Median ΔMw | Median stations |
|---|---:|---:|---:|---:|---:|
| +20 min | 176 | 99% | 90% | -0.01 | 10 |
| +30 min | 350 | 99% | 91% | -0.01 | 16 |
| +45 min | 370 | 99% | 92% | -0.01 | 19 |

The accuracy percentages use only qualifying fits with a USGS moment magnitude. The USGS W-phase solution may use some of the same seismograms.

Event pages also give the catalog W-phase magnitude (Mww) beside each calculation. ComCat identifies the contributing agency. [Published W-phase magnitudes and sources](wphase/usgs_wphase.tsv)

![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)

Use the 45-minute qualifying fit for the calculated Mw in comparison movie titles. The USGS catalog magnitude remains in the earthquake heading. The file below gives every event, station count, azimuthal gap, distance range, centroid delay, variance reduction and magnitude type.

[Station maps and waveform fits by earthquake](wphase/events/README.md) · [All catalog events and data windows](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)

Two aftershocks give large errors. At +45 min Lebu gave Mw 9.22 (USGS 7.4), 87 min after the Mw 8.8 Maule mainshock. Lata gave Mw 7.82 (USGS 7.1), 11 min after the Mw 8.0 Santa Cruz mainshock. The two fits explain only 9% and 0.8% of the waveform variance. Long-period motion from the preceding earthquakes may contribute. [USGS Lebu](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h7sq) · [USGS Lata](https://earthquake.usgs.gov/earthquakes/eventpage/usc000f1se)

## Choosing a deadline

The time contours depend on epicentral distance and source depth in PREM, independent of azimuth. They mark the end of P + 15 s per degree plus a 100 s filter margin, up to 90°. The inversion separately requires eight distinct stations, a largest azimuthal gap of 200° or less and positive overall variance reduction. Any public network with suitable three-component LH records can contribute. Variance reduction is 100 × (1 − residual energy / observed energy), using the weighted displacements across all stations and components. A perfect fit gives 100%. A positive value means the fitted tensor explains some energy. The positive cutoff is permissive. Lata qualified at 0.8% and its +45 min Mw was 0.72 above the catalog value. Inspect the station fits before using a low-variance-reduction magnitude.

From +20 to +30 min, 174 additional earthquakes qualified. For the 176 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.07.

From +30 to +45 min, 20 additional earthquakes qualified. For the 350 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.03.

![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)

[Station windows and SNR](wphase/station_windows.tsv) · [Recording networks, dataset DOIs and FDSN records](wphase/recording_networks.tsv)

### Processing time on one CPU

Wall time starts with the records on disk and ends after response removal, filtering and fitting the tensor. Each row counts qualifying earthquakes with a saved timing. Half finished within the third column and nine out of ten within the fourth. The first earthquake at a new Green-function depth also pays the cost of calculating those synthetics.

| Records through | Earthquakes timed | Wall time for 50% | Wall time for 90% |
|---|---:|---:|---:|
| +20 min | 144 | 4.5 s | 86.6 s |
| +30 min | 286 | 4.4 s | 6.7 s |
| +45 min | 302 | 4.4 s | 6.3 s |

## Calculate a magnitude

`run_rupture_imaging --method wphase --event Tohoku --minutes 30`

Fast requests +20 min and full requests +45 min. To measure all three, add `--minutes 20 30 45`. A later update retains earlier estimates and requests the missing part of an already downloaded channel.

From a checkout, `python -m resource_monitoring.wphase_catalog --jobs 4` runs all three windows for the catalog and resumes completed events. Add `--offline` to use downloaded records.

Records span 20°–90°. Fit P to P + 15 seconds per degree in the 100–500 s band. The search varies centroid time and duration at the catalog hypocenter, with the triangular source constrained to start at or after the origin. At least eight stations, positive variance reduction and an azimuthal gap no larger than 200° are required for a reported magnitude. Inspect the station coverage for one-sided geometries. A single centroid can underestimate long or complex ruptures.

[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)
