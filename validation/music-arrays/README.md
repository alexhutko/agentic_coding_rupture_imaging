# MUSIC on independent arrays at Gorkha and Tohoku

These two published MUSIC earthquakes test whether independent arrays recover the same radiation. Each source map is evaluated on a 2 km grid at one-second intervals with a 10 s fixed window at 0.5–1 Hz. This band tests the published method. The six-earthquake comparisons also include wider and lower regional bands. [Six-earthquake comparison](../../paper/comparisons/README.md) · [Frequency tests](../passband-selection/README.md) · [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010)

## M7.8 Gorkha, Nepal

![Rupture positions and time histories at Gorkha](Gorkha/Gorkha_MUSIC_array_comparison.png)

**Europe, 361 stations, and Alaska, 35.** The independent arrays share 26 accepted source times from 20 to 45 s. The eastward slopes are 2.59 and 1.37 km/s, respectively. Using all Alaskan detections in the fit gives 3.50 km/s. This sensitivity and Alaska’s broad point-source response limit its velocity estimate. Both arrays use the same source time at each comparison. [Map PDF](Gorkha/Gorkha_MUSIC_array_comparison.pdf) · [Measurements](Gorkha/Gorkha_array_comparison.tsv) · [Published Gorkha calibration](https://doi.org/10.1002/2015GL067034)

| Array | Accepted MCCC-shifted P | Movie | Point-source response |
|---|---|---|---|
| Europe | [Seismograms](Gorkha/Gorkha_MUSIC_EU_az315_data.pdf) | [One-second MUSIC](Gorkha/Gorkha_MUSIC_EU_az315.mp4) | [Resolution](Gorkha/Gorkha_MUSIC_EU_az315_point_sources.tsv) |
| Alaska | [Seismograms](Gorkha/Gorkha_MUSIC_AK_az035_data.pdf) | [One-second MUSIC](Gorkha/Gorkha_MUSIC_AK_az035.mp4) | [Resolution](Gorkha/Gorkha_MUSIC_AK_az035_point_sources.tsv) |

## M9.1 Tohoku, Japan

![Rupture positions and time histories at Tohoku](Tohoku/Tohoku_MUSIC_array_comparison.png)

**North America, 386 stations, and Europe, 607.** At 79 common source times the median distance between the two MUSIC maxima is 87 km, with a maximum of 228 km. Both arrays image late southern radiation. A single peak location at an earlier time can differ substantially between arrays. Triangles in the station figures identify the accepted channels for each array. [Map PDF](Tohoku/Tohoku_MUSIC_array_comparison.pdf) · [Measurements](Tohoku/Tohoku_array_comparison.tsv) · [Why early MUSIC is strong](../music-timing/README.md) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

| Array | Accepted MCCC-shifted P | Movie | Point-source response |
|---|---|---|---|
| North America | [Seismograms](Tohoku/Tohoku_MUSIC_NA_az040_data.pdf) | [One-second MUSIC](Tohoku/Tohoku_MUSIC_NA_az040.mp4) | [Resolution](Tohoku/Tohoku_MUSIC_NA_az040_point_sources.tsv) |
| Europe | [Seismograms](Tohoku/Tohoku_MUSIC_EU_az330_data.pdf) | [One-second MUSIC](Tohoku/Tohoku_MUSIC_EU_az330.mp4) | [Resolution](Tohoku/Tohoku_MUSIC_EU_az330_point_sources.tsv) |

Source maps start 10 s before origin. Each station retains its MCCC shift and polarity. A circle marks a MUSIC peak whose conventional spectral power there reaches 20% of the strongest observed power on the array. A dot marks weaker peaks. Each movie opens and closes with the integrated image. [MUSIC software](../../codes/compare_music_arrays.py) · [Gorkha recording networks](../../catalog_results/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/networks.tsv) · [Tohoku recording networks](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/networks.tsv) · [Print](../../pdfs/validation/music-arrays/README.pdf)
