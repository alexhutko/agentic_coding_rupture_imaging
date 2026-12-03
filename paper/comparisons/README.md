# Four earthquakes on common stations

Each array has five runs with four estimators, giving 160 method–array–treatment combinations. The baseline uses equal weights and standard-deviation normalization. The same 0.25–1 Hz traces and catalog clock are used throughout. Each event page contains an array map, P seismograms, maps of all four estimates, peak-threshold comparisons, movies and the station-level inputs.

| Earthquake | Array and station counts, original → CCC ≥ 0.85 | Seconds after origin |
|---|---|---|
| [M9.1 Tohoku, Japan](Tohoku/README.md) | North America 395 → 322 · Europe 620 → 617 | 0–200 |
| [M7.8 Gorkha, Nepal](Gorkha/README.md) | Europe 362 → 326 · Alaska 36 → 33 | 0–70 |
| [M7.9 Wenchuan, China](Wenchuan/README.md) | Europe 634 → 632 · Alaska 102 → 98 | 0–120 |
| [M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Europe 747 → 689 · Australia 64 → 53 | 0–180 |

There are 236 source times across the eight arrays. The table of within-array medians uses the 111 array–time observations that pass all seven contrasts. The comparison between continents has its own common times for each event and method. The full peak tables also retain weak and boundary maxima.

![Eight arrays and their method differences](Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.png)

**Figure 1.** Tohoku, Gorkha, Wenchuan and Wharton Basin. Left, median change in source position for each indicated change of method or station treatment. Right, spatial rank correlation and intersection divided by union of the highest decile, comparing the spectral beam and MUSIC. Parentheses give the number of eligible source times. [Vector figure](Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.pdf)

[Within-array medians](summary.tsv) · [Eligible times](eligible_times.tsv) · [Counts and stations](station_counts.tsv) · [Changes between continents](independent_arrays.tsv) · [Dot thresholds](dot_counts.tsv)

[Paper draft](../README.md) · [Run these comparisons](../../guides/README.md) · [Print results index](../../pdfs/paper/comparisons/README.pdf)
