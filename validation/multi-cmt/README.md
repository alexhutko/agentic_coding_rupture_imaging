# Multiple centroid moment tensors

Teleseismic P waves locate coherent high-frequency radiation. Long-period displacement estimates where and when seismic moment was released. The Wharton Basin data support two episodes to the west-southwest. For most of these earthquakes the station tests provide weaker constraints on the location of a second centroid than on the total moment. [How to run an earthquake](../../guides/multi-cmt.md) · [Compare all four methods on six earthquakes](../../paper/comparisons/README.md)

The inversion is an independent implementation of published long-period methods. The five-source Sumatra, two-source Wharton and four-source Kaikōura models give direct tests. [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) · [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [First-hour Sumatra and five-source searches](source-tests/README.md)

![Wharton Basin long-period centroids, mechanisms and moment rate](events/Wharton/Wharton_centroids_and_moment.png)

**2012 Wharton Basin, M8.6.** A two-centroid source improves the independent predictions. The late position moves 143 km when the station set changes. Open symbols locate the published centroids. [Waveforms and numbers](events/Wharton/README.md) · [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017)

## Eight earthquakes

Errors compare one centroid with the waveform-selected model. Smaller is better. The original stations were divided among fitting, model selection and testing. The final column uses 94 newly downloaded event–station records, excluded from all three groups.

| Earthquake | Original + new stations | Centroids | Test error | New-station error |
|---|---:|---:|---:|---:|
| [2012 Wharton Basin, M8.6](events/Wharton/README.md) | 55 + 14 | 2 | 0.20 → 0.12 | 0.27 → 0.22 |
| [2004 Sumatra–Andaman, M9.1](events/Sumatra/README.md) | 46 + 10 | 3 | 0.49 → 0.43 | 0.51 → 0.42 |
| [2016 Kaikōura, M7.8](events/Kaikoura/README.md) | 31 + 8 | 1 | 0.27 → 0.27 | 0.18 → 0.18 |
| [2011 Tohoku, M9.1](events/Tohoku/README.md) | 49 + 13 | 3 | 0.19 → 0.20 | 0.14 → 0.12 |
| [2015 Gorkha, M7.8](events/Gorkha/README.md) | 33 + 15 | 1 | 0.43 → 0.43 | 0.17 → 0.17 |
| [2008 Wenchuan, M7.9](events/Wenchuan/README.md) | 42 + 11 | 2 | 0.23 → 0.21 | 0.25 → 0.19 |
| [2015 Illapel, M8.3](events/Illapel/README.md) | 46 + 11 | 1 | 0.15 → 0.15 | 0.07 → 0.07 |
| [2010 Maule, M8.8](events/Maule/README.md) | 56 + 12 | 2 | 0.38 → 0.35 | 0.11 → 0.06 |

## How well are the centroids located?

![Locations obtained by repeating the search on separate stations](Wharton_Wenchuan_Maule_Tohoku_Gorkha_Illapel_Kaikoura_Sumatra_station_sensitivity.png)

**Station sensitivity.** Blue beachballs show the primary mechanisms. Open squares mark locations from disjoint stations fitted at the same model order. Lines join corresponding centroids in chronological order. The depth, passband, time sampling, rules for choosing starting positions and the refinement procedure are held fixed. Each map gives the number of stations in the original and disjoint location searches, in that order. At Tohoku the two late locations move 251 and 579 km. At Wenchuan the centroid times agree within a second even though the late location moves 90 km. [Figure PDF](Wharton_Wenchuan_Maule_Tohoku_Gorkha_Illapel_Kaikoura_Sumatra_station_sensitivity.pdf) · [Earlier two-source search checks](independent_search_checks.tsv) · [Expanded search](source-tests/README.md)

## Literature checks

![Published and fitted centroid locations and moment-rate histories for three earthquakes](Wharton_Kaikoura_Sumatra_published_centroids.png)

**Comparison with published sources.** Both models place the later Wharton source to the west. At Sumatra the published source continues farther north and releases more moment after 300 s. Kaikōura illustrates the constraints that mapped faults can add. The bottom panels preserve absolute moment rates within each earthquake. [Figure PDF](Wharton_Kaikoura_Sumatra_published_centroids.pdf)

**Sumatra–Andaman.** Tsai and colleagues fitted 217 components from 81 stations and found five sources along the megathrust, totalling 1.17 × 10²³ N m. The nine-hour inversion here recovers northward migration and underestimates the total moment and northern extent. Holding their five centroids fixed raises the fitted moment to 5.6 × 10²² N m. Fitting only the first surface waves raises it to 8.0 × 10²² N m. [Observed records and orbit test](events/Sumatra/README.md) · [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813)

**Kaikōura.** The global displacement supports a dominant source northeast of the hypocenter near 55 s. The published four-source solution used mapped faults and 3-D structure. The published locations, mechanisms and moments were used to predict the recordings, and the tensors were then refitted at those locations. The eight new stations favored one freely located centroid. [Four-source test](events/Kaikoura/README.md) · [Duputel and Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004)

**Known sources.** An independent QSSP calculation with an arbitrary moment tensor and four off-grid stations tests signs, rotations and interpolation. All 12 components have correlations above 0.9998 and relative RMS errors of 0.08–3.21%. Adding measured Wharton pre-P noise to two prescribed sources gives location errors under 3 km and time errors under 0.7 s. The synthetic uses the same Earth model for generation and inversion. Earthquake station tests give much larger uncertainties. [Independent forward test](tensor_test.tsv) · [One- and two-source recovery](source_recovery.tsv) · [Global CMT reference tensors](global_cmt.tsv)

Four station records had overlapping instrument responses differing by more than 5% in the passband and were excluded. All accepted displacement samples remained identical after checking the response metadata. At Wenchuan, dropping a test station with a 3.1% discrepancy left the two-centroid prediction ahead. [Wenchuan test](events/Wenchuan/new_stations_without_WLF.tsv) · [One-second frames and movie lengths](movie_sampling.tsv)

[Machine-readable summary](summary.tsv) · [Measured runtimes and data volumes](runtime.tsv) · [Recording networks](networks.md) · [Print](../../pdfs/validation/multi-cmt/README.pdf)
