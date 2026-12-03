# Rupture migration on common stations

**The comparison uses signed second-root backprojection (N = 2) and MUSIC.** At each earthquake, two independent arrays recorded the rupture. Within an array both methods use the same accepted vertical P seismograms, first-P shifts, polarities, weights, 0.25–1 Hz band, 2 km grid, and catalog source clock. We compare the direction, length and apparent speed of the radiating patch at times observed by both methods. Each event page includes the two-dimensional paths, station map, seismograms, two-method maps, movies and numerical results.

![Rupture migration for BP with N = 2 and MUSIC on eight arrays](Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.png)

**Figure 1.** Migration of coherent P radiation relative to its position at an early pulse common to both arrays. Filled circles show second-root BP and open circles show MUSIC. Distance follows the centroid of the connected half-height patch at 5 s intervals. Gaps mark times when one or both images did not resolve a single interior patch. The two arrays share axis limits for each earthquake. [Vector figure](Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.pdf) · [Track coordinates and origin of each path](relative_coordinates.tsv)

| Earthquake | Stations, baseline → first-P CCC ≥ 0.85 | Rupture feature |
|---|---|---|
| [M7.9 Wenchuan, China](Wenchuan/README.md) | Europe 634 → 632 · Alaska 102 → 98 | At ten times observed by both arrays, the along-strike spans are 144/145 km in Europe and 146/131 km in Alaska (BP/MUSIC). |
| [M7.8 Gorkha, Nepal](Gorkha/README.md) | Europe 362 → 326 · Alaska 36 → 33 | European BP switches between distant patches. The Alaskan aperture gives insufficient along-strike resolution to measure a common speed. |
| [M9.1 Tohoku, Japan](Tohoku/README.md) | Europe 620 → 617 · North America 395 → 322 | At 14 common times, Europe records a larger north–south span than North America in both methods. |
| [M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Europe 747 → 689 · Australia 64 → 53 | Late radiation lies west of the early pulses. Gaps in the common time coverage leave the timing and route between branches unresolved. |

Eight arrays, five station treatments and two methods give 80 results. The treatments vary trace normalization, station-density weights and the first-P correlation cutoff. Each array also has a signed second-root point-source test with the actual station weights. The four mainshock comparisons use uncalibrated iasp91 travel times. [Path lengths and velocities by array](rupture_tracks.tsv) · [Exactly the same times in both arrays](common_array_tracks.tsv) · [Travel-time model test](relative_travel_times.tsv)

For single-map diagnostics, the tables retain the position of every sampled peak before thresholding. They also show what changes when maps use a spatial percentile or when a dot requires a compact half-power lobe. [Peak and map comparisons](summary.tsv) · [Peak diagnostics figure](Tohoku_Gorkha_Wenchuan_Wharton_peak_diagnostics.pdf) · [Threshold counts](dot_counts.tsv) · [Station counts](station_counts.tsv)

[Manuscript](../README.md) · [How to run these methods](../../guides/README.md) · [Print comparison index](../../pdfs/paper/comparisons/README.pdf)
