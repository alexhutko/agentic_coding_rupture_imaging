# 2008-05-12 M7.9 Wenchuan, China

## Four methods

![Four methods on both P arrays and the global long-period records at Wenchuan](Wenchuan_four_methods.png)

**Relative radiation and absolute moment release.** 2008-05-12 Wenchuan. P-wave station counts in BP / MUSIC / CS order are Alaska (N=102) and Europe (N=611). Long-period inversion (N=42). Both P arrays follow northeastward rupture at about 3 km/s. Moment release also progresses northeastward. The late centroid moves 90 km when the long-period stations change. Color gives source time after origin. All maps have common limits. Beachballs show focal mechanisms. Their area gives moment on the integrated maps and moment rate in each time slice. A dagger marks a station-sensitive position. [PDF](Wenchuan_four_methods.pdf) · [Rupture migration from BP, MUSIC and CS alongside CMT moment release](Wenchuan_four_methods.mp4) · [Time slices](Wenchuan_four_methods_times.tsv) · [Long-period stations and waveform fits](../../../validation/multi-cmt/events/Wenchuan/README.md) · [P stations and seismograms](../../../validation/compressive-sensing/events/Wenchuan/README.md)

The waveform comparisons support the same regional band for all three P methods on these arrays. Each panel gives the accepted station count. [Station overlap and passbands](Wenchuan_band_stations.tsv)

## Second-root BP and MUSIC

At 56 source times accepted by both P methods on both arrays, Alaska (N=101) spans 165 / 150 km and Europe (N=634) spans 134 / 141 km. Spans are the 5th–95th percentiles along strike in BP / MUSIC order. Both arrays use ordinary iasp91 P times. [Xu et al. (2009)](https://doi.org/10.1029/2008GC002335)

This test uses 0.25–1 Hz on both arrays. In the four-method figure above, Alaska uses 0.2–0.6 Hz and Europe uses 0.3–1 Hz. Changing the passband changes the accepted stations. The two-method paths below are measured from the same early pulse at 21 s in Alaska. [Effect of changing the distance origin](../README.md#distance-from-a-shared-early-pulse)

![Relative radiation paths for Wenchuan](Wenchuan_relative_radiation_paths.png)

**Rupture path.** Each method is referred to its centroid at the same early pulse. Open symbols show MUSIC, filled symbols second-root BP. Lines join consecutive one-second observations. Outline width is one measure of the array’s ability to separate neighboring sources. [Vector figure](Wenchuan_relative_radiation_paths.pdf)

![Two station arrays recording Wenchuan](Wenchuan_station_arrays.png)

**Station coverage.** 2008-05-12 Wenchuan, Alaska (N=101) and Europe (N=634). Colors distinguish the two arrays. Rings mark 30°, 60° and 90° epicentral distance. [Station map](Wenchuan_station_arrays.pdf)

| Array | Common times within array | Span, BP / MUSIC (km) | Speed, BP / MUSIC (km/s) |
|---|---:|---|---|
| Alaska (N=101) | 90 | 285 / 271 | 2.84 / 2.81 |
| Europe (N=634) | 62 | 135 / 147 | 2.72 / 2.82 |

The span is the 5th to 95th percentile of projected positions at times with one resolved interior patch in both methods. A dash marks a velocity the common observations cannot constrain.

## Alaska (N=101) · 0.25–1 Hz

![MCCC-shifted accepted stations and P seismograms for Wenchuan, Alaska](AK_az020/Wenchuan_AK_az020_stations_and_P.png)

**N stations = 101.** Both methods use these shifts, polarities, trace divisors and station weights. The seismograms span the accepted first-P correlations in the imaging band. [Stations and CCC](AK_az020/Wenchuan_AK_az020_stations.tsv) · [Settings](AK_az020/Wenchuan_AK_az020_settings.tsv)

![Wenchuan, Alaska, comparisons on the same source grid](AK_az020/Wenchuan_AK_az020_source_maps.png)

**Source maps.** Both methods are shown at the same BP pulse on the same 2 km grid. Compare the positions and widths of the dominant patches before interpreting a difference in relative height. [Rupture migration through time](AK_az020/Wenchuan_AK_az020_comparison.mp4) · [Image PDF](AK_az020/Wenchuan_AK_az020_source_maps.pdf) · [Point-source response](AK_az020/Wenchuan_AK_az020_BP_fig4_resolution.pdf) · [Effect of time-dot thresholds](AK_az020/Wenchuan_AK_az020_peak_thresholds.png) · [Lobe positions and areas](AK_az020/Wenchuan_AK_az020_lobes.tsv)

## Europe (N=634) · 0.25–1 Hz

![MCCC-shifted accepted stations and P seismograms for Wenchuan, Europe](EU_az320/Wenchuan_EU_az320_stations_and_P.png)

**N stations = 634.** Both methods use these shifts, polarities, trace divisors and station weights. The seismograms span the accepted first-P correlations in the imaging band. [Stations and CCC](EU_az320/Wenchuan_EU_az320_stations.tsv) · [Settings](EU_az320/Wenchuan_EU_az320_settings.tsv)

![Wenchuan, Europe, comparisons on the same source grid](EU_az320/Wenchuan_EU_az320_source_maps.png)

**Source maps.** Both methods are shown at the same BP pulse on the same 2 km grid. Compare the positions and widths of the dominant patches before interpreting a difference in relative height. [Rupture migration through time](EU_az320/Wenchuan_EU_az320_comparison.mp4) · [Image PDF](EU_az320/Wenchuan_EU_az320_source_maps.pdf) · [Point-source response](EU_az320/Wenchuan_EU_az320_BP_fig4_resolution.pdf) · [Effect of time-dot thresholds](EU_az320/Wenchuan_EU_az320_peak_thresholds.png) · [Lobe positions and areas](EU_az320/Wenchuan_EU_az320_lobes.tsv)

[Three methods on two arrays](../../../validation/compressive-sensing/events/Wenchuan/README.md) · [All six earthquakes](../README.md) · [Print](../../../pdfs/paper/comparisons/Wenchuan/README.pdf)
