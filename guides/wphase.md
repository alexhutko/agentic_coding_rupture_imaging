# W-phase moment magnitude

The W phase is a long-period wave that arrives soon after P. It gives a quick and stable estimate of the moment of a large earthquake. The program here fits one moment tensor, with no volume change, to ground displacement on three components. Kanamori and Rivera introduced the method, and Duputel and colleagues tested it on many large earthquakes. The program was written for this project and uses the PREM Earth model and Wang's program QSSP. [Kanamori & Rivera (2008)](https://academic.oup.com/gji/article/175/1/222/717584) · [Duputel et al. (2012)](https://pubs.usgs.gov/publication/70045140) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259)

## Two passes

1. **First pass.** The source stays at the hypocenter. Periods of 100–500 s give a first Mw.
2. **Second pass.** The periods depend on the first Mw. Larger earthquakes last longer, so they need longer periods. The table is from Duputel et al. (2012).

| First Mw | Periods in the second pass | May the source move? |
|---|---|---|
| 8.0 or more | 200–1000 s | Yes |
| 7.5 to 8.0 | 150–500 s | Yes |
| 7.0 to 7.5 | 120–500 s | No |
| Below 7.0 | 100–250 s | No |

The stations are always the same 100, called GSN+ here. They were chosen once for good long-period records and even spacing. [Why the source may move, and the largest earthquakes](#why-the-source-may-move)

![The 100 GSN+ stations by network, and the other candidates](wphase/GSN_plus_stations.png)

**GSN+.** Colored triangles are the 100 stations, by network; gray triangles are the other candidates that passed the tests for uptime and noise. All 100 are archived at EarthScope, also the GEOSCOPE (G) and China (IC) stations, and come in one request. If EarthScope returns no record for a station, the program does not yet ask another data center.

**One source is enough for the magnitude.** Two sources give no better magnitude, and they move when the stations change. To see the parts of a long rupture, use [multi-CMT](multi-cmt.md#one-source-two-or-several).

## Results

**How soon do you need the magnitude?** Choose 20, 30 or 45 minutes after the origin time. An earlier estimate can use only the closer stations, because the W phase has not yet ended at the others. To imitate a real earthquake, the raw records are cut at that time before any processing.

| Data through | Earthquakes with a magnitude | Poor fit or poor azimuth coverage | Too few records | Data center not available |
|---|---:|---:|---:|---:|
| +20 min | 255/401 (64%) | 6 | 140 | 0 |
| +30 min | 379/401 (95%) | 1 | 21 | 0 |
| +45 min | 393/401 (98%) | 0 | 8 | 0 |

| Data through | Earthquakes compared with USGS Mw | Within ±0.4 | Within ±0.2 | Median difference (this project − USGS) | Median number of stations |
|---|---:|---:|---:|---:|---:|
| +20 min | 255 | 100% | 94% | -0.01 | 10 |
| +30 min | 379 | 99% | 96% | -0.01 | 22 |
| +45 min | 393 | 99% | 96% | -0.01 | 32 |

The second table includes only earthquakes with a magnitude reported here. The comparison is not fully independent, because the USGS may have used some of the same seismograms.

The earthquake pages also show the published W-phase magnitude (Mww) next to the one calculated here, and the agency that calculated it. [Published W-phase magnitudes and sources](wphase/usgs_wphase.tsv)

![W-phase magnitude residuals by earthquake and elapsed time](wphase/W_phase_elapsed_time_residuals.png)

Movie titles that show a calculated Mw use the 45-minute value. **Movies and figures made before December 10, 2026 show the value of the earlier one-pass method.** Page headings use the USGS catalog magnitude. The catalog table below gives, for every earthquake, the number of stations, the largest azimuth gap, the distance range, the position and time of the source, the periods, the variance reduction and the type of magnitude.

[Station maps and waveform fits by earthquake](wphase/events/README.md) · [Catalog table](wphase/catalog.tsv) · [Full-size residual figure](wphase/W_phase_elapsed_time_residuals.pdf)

**Two aftershocks give large errors.** At +45 min Lebu gave Mw 8.89 (USGS 7.4), 87 min after the Mw 8.8 Maule mainshock. Lata gave Mw 7.77 (USGS 7.1), 11 min after the Mw 8.0 Santa Cruz mainshock. The two fits explain only 8% and 1.9% of the waveform variance. Long-period waves from the mainshocks may still have been present. [USGS Lebu](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h7sq) · [USGS Lata](https://earthquake.usgs.gov/earthquakes/eventpage/usc000f1se)

The 2021 M7.5 South Sandwich Islands earthquake is also far too large here (Mw 8.13 at +45 min), probably because an M8.1 followed within three minutes.

## How long to wait

The figure below shows how long you must wait for a station at each distance. The curves mark the end of the W phase (P plus 15 s per degree) plus 100 s for the filter.

A magnitude is reported only if there are at least eight stations, the largest gap in azimuth is 200° or less, and the variance reduction is above zero.

**Variance reduction** says how much of the recorded motion the solution explains: 100% is a perfect fit, and 0% means it explains nothing. The earthquake pages also give it in words:

| Fit quality | Variance reduction |
|---|---|
| Good | 60% or more |
| Decent | 40 to 60% |
| Poor | Below 40% |

These limits are those of Clinton et al. (2006) for moment tensors in southern California. Look at the waveform fits before you use a magnitude with a poor fit. [Clinton et al. (2006)](https://doi.org/10.1785/0120050241)

From +20 to +30 min, 124 additional earthquakes qualified. For the 255 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.07.

From +30 to +45 min, 14 additional earthquakes qualified. For the 379 earthquakes with both estimates, the median absolute change in Mw was 0.01 and the 90th percentile was 0.03.

![Record length and farthest accepted station at three deadlines](wphase/W_phase_data_by_distance.png)

For every station in every fit, [one table](wphase/station_windows.tsv) gives the distance, azimuth, P time, end of the W phase and signal-to-noise ratio. [Another table](wphase/recording_networks.tsv) lists the recording networks and their DOIs.

### Processing time on one CPU

The time covers removing the instrument response, filtering and fitting, starting with the records on disk. Half of the earthquakes took less than the time in the third column, and nine out of ten less than the fourth. The first earthquake at a new depth takes longer, because its Green functions must be calculated.

| Data through | Earthquakes timed | Half took less than | Nine in ten took less than |
|---|---:|---:|---:|
| +20 min | 255 | 5.1 s | 17.3 s |
| +30 min | 379 | 5.0 s | 15.5 s |
| +45 min | 393 | 5.4 s | 15.6 s |

## Calculate a magnitude

`run_rupture_imaging --method wphase --event Tohoku --minutes 30`

The fast settings use 20 minutes and the full settings 45 minutes. For all three, add `--minutes 20 30 45`. If you run it again with a later time, it keeps the earlier estimates and downloads only the missing part of the records.

To calculate all three for the whole catalog, run `python -m resource_monitoring.wphase_catalog --jobs 4` in your copy of this repository. It skips earthquakes that are already done. Add `--offline` to use only records on your disk.

The program uses stations at 20°–90°. It searches for the best center time and duration, and the source may not start before the origin time. Be careful when most stations are on one side of the earthquake.

## Why the source may move

The hypocenter is where the rupture starts. The W phase sees the middle of the whole rupture, which can be more than 100 km away. Duputel et al. (2012) search for this position too.

- The search starts at the hypocenter. It can go up to 450 km sideways, and 25 km or 30% of the depth up or down, whichever is more. The depth stays at 12 km or more.
- **No published position is used,** so the method works in real time.
- For M8.0 and larger, the result is closer to the [Global CMT](https://doi.org/10.1016/j.pepi.2012.04.002) position than the hypocenter is. Below M7.5 it is not, so the source stays fixed there.

![Distance from the Global CMT position, with the source fixed and free](wphase/W_phase_source_position.png)

## The largest earthquakes

![Magnitudes of all earthquakes of M8.0 and larger](wphase/W_phase_M8_and_larger.png)

*Gray: source fixed, 100–500 s, the earlier method. Orange: one source, free to move, 200–1000 s. Green: two sources. Green rows: the second source helps, by the percentage points shown.*

From Mw 8.5, two sources are tried. The second is kept only if it predicts stations left out of the fit at least 2 percentage points better. This limit was set after seeing these results.

[Nealy and Hayes (2015)](https://doi.org/10.1016/j.pepi.2015.09.005) choose between one and two sources with the Akaike test. It was tried here, based on the abstract of their paper. It chose two sources for 26 of 28 earthquakes, also where the left-out stations showed no gain. The likely reason is that most of the misfit here comes from the simple Earth model and is not random, as the test assumes.

## Number of stations

| Stations in the list | Mw off by more than 0.15 (of 190 earthquakes) |
|---:|---:|
| 50 | 25 |
| **100** | **22** |
| 150 | 21 |
| 200 | 21 |

This test used the more difficult earthquakes on purpose. The source was free to move. The table counts the 190 earthquakes that had, with every list, at least 8 usable stations and no gap in direction larger than 200°.

![Maps of the station lists with 50, 100, 150 and 200 stations](wphase/GSN_plus_station_counts.png)

**The four lists.** 50 and 100 are the first stations of GSN+. The lists of 150 and 200 add the next stations of the same ranking, allowing 1° between stations instead of 4°. Most of them are in the United States, so they add little new direction.

[Multiple-centroid inversion](multi-cmt.md) · [Settings and examples](README.md) · [Print guide](../pdfs/guides/wphase.pdf)
