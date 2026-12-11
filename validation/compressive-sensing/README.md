# BP, MUSIC and CS on the same seismograms

**Six earthquakes, each from two arrays.** Within an array, all three methods use the same stations, time shifts, frequency band, map and seconds. So differences between the images come from the methods.

![Illapel from North America with all three methods](events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.png)

*2015 M8.3 Illapel from North America (690 stations), 0.08–0.5 Hz. Contours at 20, 50 and 80% of each method's maximum.* [Movie](events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.mp4)

| Earthquake | Arrays (stations) | Rupture speed, BP / MUSIC / CS (km/s) |
|---|---|---|
| [2011 M9.1 Tohoku](events/Tohoku/README.md) | Europe (616), North America (148) | – |
| [2015 M8.3 Illapel](events/Illapel/README.md) | North America (690), 0.08–0.5 Hz | 2.1 / 1.4 / 1.0 |
| | Antarctica (94) | 0.9 / 0.6 / –, in the opposite direction |
| [2015 M7.8 Gorkha](events/Gorkha/README.md) | Europe (362) | – / 2.1 / 2.4 |
| | Alaska (36) | – |
| [2012 M8.6 Wharton Basin](events/Wharton/README.md) | Europe (744), Australia (64) | – |
| [2008 M7.9 Wenchuan](events/Wenchuan/README.md) | Europe (611) | 2.8 / 2.9 / 3.0 |
| | Alaska (102) | 2.8 / 2.7 / 2.7 |
| [2010 M8.8 Maule](events/Maule/README.md) | North America (794), Antarctica (47) | – |

*A dash means that the source does not move steadily enough for a speed.* [All 25 runs](common_stations_and_migration.tsv)

- **Wenchuan is the best case:** three methods and two directions agree within 0.3 km/s.
- **Illapel is a warning:** the three methods differ by a factor of two, on the same seismograms.
- The strength of a source means something different in each method. None of them measures slip.

[The same earthquakes with the long-period moment release](../../paper/comparisons/README.md#four-methods-on-six-earthquakes)

## Reference tests

The CS program follows [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) and the [MATLAB program](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a) of Jiuxun Yin. For Illapel it uses the bands of [Yin et al. (2018)](https://doi.org/10.1002/2017JB014265).

| Question | Answer |
|---|---|
| Does the solver find the best solution? | [Yes](reference-tests/independent_solver.tsv), compared with a second solver |
| Does it find the same source as a search of every map point? | [Yes](reference-tests/Tohoku_adaptive_grid.tsv), for the released Tohoku records |
| Does it find a known moving source? | [Nearly](reference-tests/Illapel_known_rupture.tsv): 123 of 126 km long, at 1.99 instead of 2.10 km/s. Single positions are off by 18 to 27 km |
| Which penalty predicts stations that were left out best? | [0.4 times the number of stations](reference-tests/withheld_penalty.tsv), a little better than 0.6 |

Settings and sources for the published Illapel bands: [low](reference-tests/Illapel-NA_az345-LF-reference/sources.tsv) and [high](reference-tests/Illapel-NA_az345-HF-reference/sources.tsv) frequency. [Comparison with the authors' program](author-reference.md) · [First test at one frequency](pilot.md) · [The program](../../codes/run_CS.py) · [CS guide](../../guides/compressive-sensing.md) · [Print this page](../../pdfs/validation/compressive-sensing/README.pdf)
