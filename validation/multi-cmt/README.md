# Multiple centroid moment tensors: tests of the first method

**These tests belong to the first method, used until December 10, 2026.** The present method keeps its sources in place much better. [Present method](../../guides/multi-cmt.md) · [Present solutions](../../guides/multi-cmt/events/README.md)

**The lesson from eight earthquakes:** the total moment is well known, but the place of a second source often is not. Only the Wharton Basin clearly needs two sources.

![Wharton Basin sources, mechanisms and moment rate](events/Wharton/Wharton_centroids_and_moment.png)

*2012 M8.6 Wharton Basin. Open symbols: the sources of [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017).*

## Eight earthquakes

*Error: how badly the solution predicts stations that were not used, first with one source and then with the chosen number. 0 is perfect, and 1 is no better than no prediction. The last column uses stations that were downloaded later.*

| Earthquake | Sources | Error at test stations | Error at new stations |
|---|---:|---:|---:|
| [2012 Wharton Basin, M8.6](events/Wharton/README.md) | 2 | 0.20 → 0.12 | 0.27 → 0.22 |
| [2004 Sumatra–Andaman, M9.1](events/Sumatra/README.md) | 3 | 0.49 → 0.43 | 0.51 → 0.42 |
| [2016 Kaikōura, M7.8](events/Kaikoura/README.md) | 1 | 0.27 | 0.18 |
| [2011 Tohoku, M9.1](events/Tohoku/README.md) | 3 | 0.19 → 0.20 | 0.14 → 0.12 |
| [2015 Gorkha, M7.8](events/Gorkha/README.md) | 1 | 0.43 | 0.17 |
| [2008 Wenchuan, M7.9](events/Wenchuan/README.md) | 2 | 0.23 → 0.21 | 0.25 → 0.19 |
| [2015 Illapel, M8.3](events/Illapel/README.md) | 1 | 0.15 | 0.07 |
| [2010 Maule, M8.8](events/Maule/README.md) | 2 | 0.38 → 0.35 | 0.11 → 0.06 |

## How well are the sources located?

![Positions from separate groups of stations](Wharton_Wenchuan_Maule_Tohoku_Gorkha_Illapel_Kaikoura_Sumatra_station_sensitivity.png)

*Beachballs: the solution. Open squares: the same source from other stations. Long lines mean uncertain positions.* [Print version](Wharton_Wenchuan_Maule_Tohoku_Gorkha_Illapel_Kaikoura_Sumatra_station_sensitivity.pdf)

The late sources move by 251 and 579 km for Tohoku, 143 km for Wharton and 90 km for Wenchuan.

## Compared with published sources

![Published sources and the ones found here, for three earthquakes](Wharton_Kaikoura_Sumatra_published_centroids.png)

- **Wharton:** both put the later source to the west.
- **Sumatra:** [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) follow the rupture farther north, and find more moment after 300 s. [Tests of the record length and of five sources](source-tests/README.md)
- **Kaikōura:** [Duputel and Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) used four sources on mapped faults. Without the faults, the data support only one.

**Is the program right?** Yes: synthetic seismograms from a separate program are matched within 0.1 to 3%. Two known sources with real noise are found within 3 km and 0.7 s. The real uncertainty is larger, because the Earth is not as simple as the model. [Comparison of the seismograms](tensor_test.tsv) · [Known sources](source_recovery.tsv)

[Summary table](summary.tsv) · [Computing times](runtime.tsv) · [Recording networks](networks.md) · [Global CMT solutions used](global_cmt.tsv) · [All four methods on six earthquakes](../../paper/comparisons/README.md) · [Print this page](../../pdfs/validation/multi-cmt/README.pdf)
