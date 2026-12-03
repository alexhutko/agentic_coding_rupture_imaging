# MUSIC on the Gorkha and Tohoku earthquakes

The European array images eastward migration during the 2015 Gorkha, Nepal, earthquake. Alaska places most strong sources east of the hypocenter, but the sequence of locations changes substantially with the windows selected. A rupture speed from Alaska alone would be unreliable. At Tohoku, two independent arrays identify a late southern source, while their earlier maxima disagree. These tests use public P seismograms, the catalog station selections and a newly written implementation of the Meng and Bao MUSIC tutorial. [Authors’ code and worked example](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [MUSIC guide](../../guides/music.md) · [Print report](../../pdfs/validation/music-arrays/README.pdf)

## M7.8 Gorkha, Nepal · 25 April 2015

![Independent MUSIC peak locations for Gorkha](Gorkha/Gorkha_MUSIC_array_comparison.png)

**Figure 1.** Europe and Alaska. Left, locations of the maximum at 0.5–1 Hz for strong, interior source windows. Right, easting measured from the catalog epicenter (star), plotted against corrected source time. The lines fit the same twelve pairs of source times matched within 2 s. Europe used 362 stations and Alaska used 36. [Vector figure](Gorkha/Gorkha_MUSIC_array_comparison.pdf) · [Window counts, fits and separations](Gorkha/Gorkha_array_comparison.tsv)

Meng and colleagues found roughly 150 km of predominantly eastward rupture and a propagation speed of 2.7 km/s after estimating array-specific slowness corrections from aftershocks. Their uncalibrated regional arrays disagreed. Zhang and colleagues independently imaged east-southeast propagation using Alaska, Europe and Australia. Published estimates differ with the frequency band, array and interval. The present test uses each array independently and applies hypocentral P corrections only. [Meng et al., 2016](https://doi.org/10.1002/2015GL067034) · [Zhang et al., 2016](https://doi.org/10.1002/2015GL066657)

On the twelve paired windows the European maxima moved east at **3.09 km/s**. The Alaska maxima gave **−0.18 km/s** over the same part of the rupture. With all eligible windows from 10 to 45 s on each array the corresponding slopes were **2.98 and 2.06 km/s**. These are east components measured from the MUSIC maxima. The paired locations differed by 31 km at the median and up to 47 km. The negative short-interval slope on Alaska is sensitive to which lobes dominate successive maps. Europe gives a credible directional check. These measurements do not establish a common rupture speed.

A noiseless pulse placed at the hypocenter and another 80 km east returned to their injected grid cells on both arrays. At the hypocenter the conventional half-power region covered 2,864 km² for Europe and 37,916 km² for Alaska. These are idealized results for the assumed travel times. The broad Alaskan response helps explain the observed scatter. [Europe point-source test](Gorkha/Gorkha_MUSIC_EU_az315_point_sources.tsv) · [Alaska point-source test](Gorkha/Gorkha_MUSIC_AK_az035_point_sources.tsv)

| Array | Stations and P waves | Movie | Numerical results |
|---|---|---|---|
| Europe | [Station map and seismograms](Gorkha/Gorkha_MUSIC_EU_az315_data.pdf) | [MUSIC movie](Gorkha/Gorkha_MUSIC_EU_az315.mp4) | [Peaks](Gorkha/Gorkha_MUSIC_EU_az315_peaks.tsv) · [Stations](Gorkha/Gorkha_MUSIC_EU_az315_stations.tsv) |
| Alaska | [Station map and seismograms](Gorkha/Gorkha_MUSIC_AK_az035_data.pdf) | [MUSIC movie](Gorkha/Gorkha_MUSIC_AK_az035.mp4) | [Peaks](Gorkha/Gorkha_MUSIC_AK_az035_peaks.tsv) · [Stations](Gorkha/Gorkha_MUSIC_AK_az035_stations.tsv) |

## M9.1 Tohoku, Japan · 11 March 2011

![Independent MUSIC peak locations for Tohoku](Tohoku/Tohoku_MUSIC_array_comparison.png)

**Figure 2.** North America (395 stations) and Europe (620). Colors identify the arrays. The map and source times follow Figure 1. The right panel gives distance north of the epicenter. Both arrays locate strong late radiation to the south. Their early and intermediate maxima do not follow a common trajectory. [Vector figure](Tohoku/Tohoku_MUSIC_array_comparison.pdf) · [Matched source times and separation statistics](Tohoku/Tohoku_array_comparison.tsv)

Fourteen strong windows paired within 2.5 s in corrected source time. The median separation of their maxima was **95 km** and the largest was **139 km**. An ideal point source at the hypocenter and another 80 km east returned to the injection cell on each array. The hypocentral conventional half-power area was 3,220 km² for North America and 5,816 km² for Europe. Meng, Inbal and Ampuero imaged a slow initial phase and a complex landward sequence of high-frequency sources. The agreement on late southern radiation supports that broad feature. The disagreement between the two present arrays limits a finer interpretation. [Meng, Inbal & Ampuero, 2011](https://doi.org/10.1029/2011GL048118) · [North America point-source test](Tohoku/Tohoku_MUSIC_NA_az040_point_sources.tsv) · [Europe point-source test](Tohoku/Tohoku_MUSIC_EU_az330_point_sources.tsv)

| Array | Stations and P waves | Movie | Numerical results |
|---|---|---|---|
| North America | [Station map and seismograms](Tohoku/Tohoku_MUSIC_NA_az040_data.pdf) | [MUSIC movie](Tohoku/Tohoku_MUSIC_NA_az040.mp4) | [Peaks](Tohoku/Tohoku_MUSIC_NA_az040_peaks.tsv) · [Stations](Tohoku/Tohoku_MUSIC_NA_az040_stations.tsv) |
| Europe | [Station map and seismograms](Tohoku/Tohoku_MUSIC_EU_az330_data.pdf) | [MUSIC movie](Tohoku/Tohoku_MUSIC_EU_az330.mp4) | [Peaks](Tohoku/Tohoku_MUSIC_EU_az330_peaks.tsv) · [Stations](Tohoku/Tohoku_MUSIC_EU_az330_stations.tsv) |

## Processing and data credits

The source grid has 2 km spacing at the catalog depths of 8.22 km (Gorkha) and 29 km (Tohoku). The Gorkha grid extends ±180 km east and ±140 km north of the hypocenter. The Tohoku grid extends ±320 and ±350 km. The ten-second windows advance 2 and 5 s, respectively. One Tukey taper and three Fourier frequencies (0.5, 0.7 and 0.9 Hz) give a rank-one signal model. Each source time is the window center minus the mean differential travel time at the maximum. The map colors in the movies show MUSIC contrast within each window. A circle marks a maximum whose conventional power there reaches 20% of the array’s strongest power over the full run. The maps retain weaker maxima as small dots. The first and last views show integrated contrast. [Waveform processing and array comparison](../../codes/compare_music_arrays.py) · [Source-time matching](../../codes/plot_music_array_comparison.py)

Fits use the median of pairwise slopes after excluding maxima on a map boundary and below the 20% power criterion. We paired source times one-to-one by minimizing absolute timing differences. The Gorkha fit uses 10–45 s. Overlapping windows share waveforms, so the tabulated number of windows overstates the number of independent observations. Aftershock slowness calibration and an independently justified signal rank remain open before catalog production. Network operators are identified by FDSN network code, operating epoch and available dataset DOI in the two event records. [Gorkha network credits](../../catalog_results/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/networks.tsv) · [Tohoku network credits](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/networks.tsv)
