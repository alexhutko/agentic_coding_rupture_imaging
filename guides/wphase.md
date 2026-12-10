# W-phase moment magnitude

The W phase is a long-period wave that arrives soon after P. It gives a quick and stable estimate of the moment of a large earthquake. The program here fits one moment tensor, with no volume change, to ground displacement on three components at periods of 100–500 s. Kanamori and Rivera introduced the method, and Duputel and colleagues tested it on many large earthquakes. It was written for this project and uses the PREM Earth model and Wang's program QSSP. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)

**How soon do you need the magnitude?** Choose 20, 30 or 45 minutes after the origin time. An earlier estimate can use only the closer stations, because the W phase has not yet ended at the others. To imitate a real earthquake, the raw records are cut at that time before any processing.

| Data through | Earthquakes with a magnitude | Poor fit or poor azimuth coverage | Too few records | Data center not available |
|---|---:|---:|---:|---:|
| +20 min | 176/401 (44%) | 5 | 220 | 0 |
| +30 min | 350/401 (87%) | 3 | 48 | 0 |
| +45 min | 370/401 (92%) | 1 | 30 | 0 |

| Data through | Earthquakes compared with USGS Mw | Within ±0.4 | Within ±0.2 | Median difference (this project − USGS) | Median number of stations |
|---|---:|---:|---:|---:|---:|
| +20 min | 176 | 99% | 90% | -0.01 | 10 |
| +30 min | 350 | 99% | 91% | -0.01 | 16 |
| +45 min | 370 | 99% | 92% | -0.01 | 19 |

The second table includes only earthquakes with a magnitude reported here. The comparison is not fully independent, because the USGS may have used some of the same seismograms.

The earthquake pages also show the published W-phase magnitude (Mww) next to the one calculated here, and the agency that calculated it. [Published W-phase magnitudes and sources](wphase/usgs_wphase.tsv)

![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)

Movie titles that show a calculated Mw use the 45-minute value. Page headings use the USGS catalog magnitude. The catalog table below gives, for every earthquake, the number of stations, the largest azimuth gap, the distance range, the centroid delay, the variance reduction and the type of magnitude.

[Station maps and waveform fits by earthquake](wphase/events/README.md) · [Catalog table](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)

**Two aftershocks give large errors.** At +45 min Lebu gave Mw 9.22 (USGS 7.4), 87 min after the Mw 8.8 Maule mainshock. Lata gave Mw 7.82 (USGS 7.1), 11 min after the Mw 8.0 Santa Cruz mainshock. The two fits explain only 9% and 0.8% of the waveform variance. Long-period waves from the mainshocks may still have been present. [USGS Lebu](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h7sq) · [USGS Lata](https://earthquake.usgs.gov/earthquakes/eventpage/usc000f1se)

## How long to wait

The figure below shows how long you must wait for a station at each distance. The curves mark the end of the W phase (P plus 15 s per degree) plus 100 s for the filter.

A magnitude is reported only if there are at least eight stations, the largest gap in azimuth is 200° or less, and the variance reduction is above zero.

**Variance reduction** says how much of the recorded motion the solution explains: 100% is a perfect fit, and 0% means it explains nothing. This limit is generous. Lata passed with 0.8%, and its 45-minute Mw was 0.72 too large. Look at the waveform fits before you use a magnitude with a low variance reduction.

From +20 to +30 min, 174 additional earthquakes qualified. For the 176 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.07.

From +30 to +45 min, 20 additional earthquakes qualified. For the 350 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.03.

![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)

For every station in every fit, [one table](wphase/station_windows.tsv) gives the distance, azimuth, P time, end of the W phase and signal-to-noise ratio. [Another table](wphase/recording_networks.tsv) lists the recording networks and their DOIs.

### Processing time on one CPU

The time covers removing the instrument response, filtering and fitting, starting with the records on disk. Half of the earthquakes took less than the time in the third column, and nine out of ten less than the fourth. The first earthquake at a new depth takes longer, because its Green functions must be calculated.

| Data through | Earthquakes timed | Half took less than | Nine in ten took less than |
|---|---:|---:|---:|
| +20 min | 144 | 4.5 s | 86.6 s |
| +30 min | 286 | 4.4 s | 6.7 s |
| +45 min | 302 | 4.4 s | 6.3 s |

## Calculate a magnitude

`run_rupture_imaging --method wphase --event Tohoku --minutes 30`

The fast settings use 20 minutes and the full settings 45 minutes. For all three, add `--minutes 20 30 45`. If you run it again with a later time, it keeps the earlier estimates and downloads only the missing part of the records.

To calculate all three for the whole catalog, run `python -m resource_monitoring.wphase_catalog --jobs 4` in your copy of this repository. It skips earthquakes that are already done. Add `--offline` to use only records on your disk.

The program uses stations at 20°–90° and keeps the source at the catalog hypocenter. It searches for the best centroid time and duration, and the source may not start before the origin time.

**Two cautions.** Be careful when most stations are on one side of the earthquake. A single source can also underestimate the moment of a very long or complex rupture.

[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)
