# First-P station selection for Mandalay, Myanmar

**In short:** Some European stations accepted for Mandalay did not match the first P of the others. The selection was repeated with an extra check. 1,369 stations passed instead of 1,383, and 1,327 of them are the same.

The European array recorded a coherent first P during the 28 March 2025 M7.7 Mandalay earthquake. Some accepted stations had negative correlations with the original first-P stack. The complete M7.7 Mandalay backprojection was repeated, using a 30% low-frequency stack-amplitude target and an additional signed first-P correlation test for the European array at azimuth 320°. The revised selection retained **1369 of 2,464 candidates**, spanning 31.6°–89.5°. The original selection retained 1383. The two had 1327 stations in common. [Full event figures and movies](../../catalog_results/2025/2025_03_28_M7.7_Mandalay_Myanmar_us7000pn9s/README.md) · [Catalog first-P review](../mccc-review/README.md) · [Print report](../../pdfs/validation/mandalay-selection/README.pdf)

![Original and revised Mandalay European P-wave sections on matched time axes](Mandalay_Europe_first_P_before_after.png)

**Figure 1.** Top, the lower-left section from each production Figure 1. The original showed the normalized 0.02–2 Hz seismograms and their stack. The revised panel uses 0.02–1 Hz and a display comb to show differences between stations. Bottom, the same eight stations from both reductions on one 0.02–1 Hz passband, sampling the range of original first-P correlations among the common stations. Each trace is normalized by its own peak over −5 to +30 s. Lower panels have the same time and amplitude scales. Shading marks the first-P correlation window, and the numbers at right give each station’s correlation with the stack. [Vector figure](Mandalay_Europe_first_P_before_after.pdf) · [Paired trace samples](Mandalay_Europe_matched_panel.tsv) · [All station changes](Mandalay_Europe_station_changes.tsv)

| Measurement | Original | Revised |
|---|---:|---:|
| Accepted stations | 1383 | 1369 |
| First MCCC window end, seconds after predicted P | 8.40 | 11.72 |
| First-P CCC, minimum | -0.79 | 0.55 |
| First-P CCC, 10th percentile / median | 0.87 / 0.96 | 0.87 / 0.96 |
| Stations with first-P CCC below 0.70 | 2.5% | 1.3% |
| CCC at +20 to +30 s, 10th percentile / median | 0.49 / 0.84 | 0.53 / 0.84 |
| Stations with late CCC below 0.70 | 21.7% | 20.0% |
| Strongest second-root beam, seconds after origin | 29 | 28 |

The strongest beam moved **7.2 km** between the two reductions. The low-correlation tail of the first arrival shrank. The scatter later in the record persists and has a different interpretation from a first-P cycle skip. Applying a fixed shift to each seismogram can align the first pulse across Europe while later subevents arrive with a different moveout. The data alone do not identify the cause at every station. The locations and times of the strongest beam in both reductions, the array aperture and all reported CCC values are tabulated. [Paired measurements](Mandalay_Europe_selections.tsv)

## Window choices and culling

A separate 10 Hz trial repeated the station selection for four first-pass windows, beginning 5 s before predicted P. The original length ended at +8.4 s, the 30 s window at +25 s, and the 30% and 50% targets at +11.8 and +12.8 s. They retained 1,386, 1,399, 1,390 and 1,399 stations, respectively, after the imaging-band CCC and 10 km spacing tests. First-P median CCC was 0.958–0.959 across those four selections. Several accepted broad-band first motions still had negative CCC in each trial. The window-length experiment by itself gave little reason to favor a longer window. [Four candidate selections](Mandalay_Europe_window_trials.tsv)

In the final production run at 50 Hz, the low-frequency first-arrival stack reached 0.60 of its largest absolute amplitude inside the 11.72 s endpoint. The 0.02–1 Hz test then required signed CCC of at least 0.55 with the stack of the other stations, after the first-arrival checks and ahead of 10 km spatial thinning. Thirty-one traces failed this additional test. Changing the first-pass window also changes the selected stations and the order in which neighboring stations are retained. These two choices changed the production result together. The original and revised arrays share 1327 stations, with 56 original stations lost and 42 new stations gained. The lower two panels isolate changes at stations that both selections accepted. The Alaska array uses its own alignment windows. [How stations are selected and aligned](../../guides/station-selection.md) · [Network credits](../../catalog_results/2025/2025_03_28_M7.7_Mandalay_Myanmar_us7000pn9s/networks.tsv) · [VanDecar and Crosson (1990), method in VanDecar’s thesis, chapter 3](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)
