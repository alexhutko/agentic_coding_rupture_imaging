# Where was the moment released? Multiple centroid moment tensors

A multi-CMT solution describes a large rupture as a few sources. Each has a place, a time, a size and a mechanism. It uses waves of 100 seconds and longer, so it shows where the **moment** was released. BP, MUSIC and CS show where the **short-period P waves** came from. The two need not agree.

## One source, two, or several?

Three kinds of solution were compared for 386 earthquakes of M7.0 and larger, with the same 100 stations ([GSN+](wphase.md#number-of-stations)).

| To know | Use |
|---|---|
| The magnitude, the position or the mechanism of the whole earthquake | **[W phase](wphase.md), one source** |
| The parts of a long rupture, from about M7.7 | **Multi-CMT** |
| – | W phase with two sources: not recommended, because the two sources move too much when the stations change |

![One-source W phase, two-source W phase and multi-CMT, for 79 earthquakes of M7.7 and larger](multi-cmt/Wphase_or_multi_CMT.png)

*79 earthquakes of M7.7 and larger. Grades use the same rules for all three.*

| M7.7 and larger | W phase, one source | W phase, two sources | Multi-CMT |
|---|---:|---:|---:|
| Waves needed | 45 min | 45 min | 90 min |
| Typical error of Mw, against the Global CMT | 0.03 | 0.05 | 0.05 |
| Distance from the Global CMT position | 30 km | 33 km | 36 km |
| Grade A or B | 70% | 15% | 78% |

**These numbers are being calculated again.** For 4 of 327 earthquakes, the multi-CMT search settled half a cycle too late (December 11, 2026).

More sources do not make the magnitude better. They show how the rupture was divided. [All results: position, time, share and grade of every source](multi-cmt/results.tsv)

## How it works

1. **Records:** the W phase and the first surface waves, in the first 90 minutes. The surface waves say more about the position.
2. **Periods** depend on the magnitude, as for the [W phase](wphase.md#two-passes).
3. **Sources:** one to five are tried. They share one mechanism. Each may turn a little away from it, as a fault bends, if that clearly helps.
4. **Another source is kept only if it passes three tests:**

| Test | Limit |
|---|---|
| It predicts stations that were left out of the fit | at least 2 percentage points better |
| Each half of the stations puts it in the same place | within 50 km below M8, 100 km for M8, 200 km for M9 |
| It matters | at least 5% of the moment |

Of 139 earthquakes of M7.5 and larger, 26 need more than one source.

## How many sources can be seen?

**About five, for the longest rupture there is.** Shorter ruptures allow two or three.

![The 2004 Sumatra earthquake with five sources, and a synthetic test with ten](multi-cmt/Sumatra_five_sources.png)

*2004 Sumatra–Andaman. The program finds five sources that climb the trench like those of [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813), without using theirs. In a synthetic test with ten sources, five come out. More sources would need waves of shorter period.*

## Grades

The same letters as for the [rupture images](grades.md). Every solution starts at A.

| Problem | Letters |
|---|---|
| Fit at left-out stations below 70%, below 50% | one, two |
| Sources move by more than half the limit above, by more than the limit | one, two |
| Fewer than 25 stations | one |
| No stations in a gap of more than 90° | one |
| Sources partly cancel: their moments add up to more than 1.3 times the total | one |

## Cautions

- **Below M7.7, extra sources are often not believable.** They may correct for the simple Earth model.
- **Both halves of the stations can be wrong in the same way.** For the 2002 Denali earthquake, the third source lies 230 km south of the fault.
- **Very shallow earthquakes:** long waves hardly feel two parts of the mechanism. It agrees less well with the Global CMT above 15 km depth.

## Run an earthquake

**The program still uses the earlier method.** It has free mechanisms, its own choice of stations, and 100–500 s for all magnitudes. The method above was run as a test for the whole catalog, and will replace it.

You need Python, FFmpeg and gfortran. [How to install](README.md#install-and-make-a-first-image) Start with Wharton Basin, where separate stations support two sources:

```sh
run_rupture_imaging --method multi-cmt --example --preset full
run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window first-hour
run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window event
```

The first command downloads the records and calculates the Green functions. The other two fit the first hour, or all nine hours, of the 2004 Sumatra earthquake. Use a different results folder for each setting you try.

| | Fast | Full |
|---|---|---|
| Number of sources tried | 1 and 2 | Up to 5 (3 for Wharton, 4 for Kaikōura) |
| Depths | One | Several |
| Repeated with separate stations | No | Yes |

| To do this | Add |
|---|---|
| Choose the largest number of sources | `--max-sources 7` |
| Use Green functions you already calculated | `--cmt-greens FOLDER` |
| Use the published displacement records | `--cmt-records FILE` |

[Inversion program](../codes/cmt_inversion.py) · [Wharton records](../validation/multi-cmt/events/Wharton/README.md#data-and-reproduction)

## Read a solution

Look in this order:

1. **The station map.** Are there stations all around the earthquake?
2. **The seismograms.** Do the predicted amplitudes and phases match on all three components, especially at the stations that were left out of the fit?
3. **The sources.** A dagger (†) marks a source that moves a lot when the stations change. Do not interpret its position.

Beachballs are lower-hemisphere projections. On the maps, their area is proportional to moment. In the movies, it is proportional to moment rate at that second. A movie frame every second does not mean that the data resolve one second.

**How many sources?** The stations are divided by azimuth into three groups: one to fit, one to choose the number of sources, and one for a final test. Another source must reduce the misfit at the second group by at least 5%. Very small sources and sources that cancel each other are limited. [Example: Tohoku](../validation/multi-cmt/events/Tohoku/README.md)

![Long-period station distribution and observed and predicted Wharton displacement](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.png)

**2012-04-11 M8.6 Wharton Basin.** The map shows which stations were used to fit the sources and which to test them. The seismograms compare observed and predicted displacement. The match at the test stations supports two sources. Their positions and their shares of the moment differ from the published solution. [Full-size figure](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.pdf) · [Movie](../validation/multi-cmt/events/Wharton/Wharton_moment_release.mp4)

<details>
<summary>Results of the earlier method, compared with published models</summary>

![Centroids and moment-rate histories from the Wharton, Kaikōura and Sumatra benchmarks](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.png)

**Sources found here and the published ones.** Squares are published locations. Beachballs are the mechanisms found here, labeled with their time. The lower panels show moment rate, with a different scale for each earthquake. [Print version](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.pdf)

| Earthquake | Sources in the paper | Sources here | What agrees and what does not |
|---|---:|---:|---|
| [Wharton Basin](../validation/multi-cmt/events/Wharton/README.md) | 2 | 2 of 3 tested | Both put the later source to the west-southwest. It is 63 s and 303 km from the first one here, and 70 s and 209 km in the paper. The first source here has 51% of the moment, against about 68%. |
| [Kaikōura](../validation/multi-cmt/events/Kaikoura/README.md) | 4 | 1 of 4 | The data show one main source, to the northeast. The authors also used mapped faults and a 3-D Earth model. These data alone cannot separate the four mechanisms. |
| [Sumatra–Andaman](../validation/multi-cmt/events/Sumatra/README.md) | 5 | 3 of 5, from nine hours | Both move northward. The solution here ends near 272 s with 4.08 × 10²² N m. The paper continues to 490 s with 1.17 × 10²³ N m. |

**Wenchuan.** Yue and Lay found seven parts, using body waves and a 300 km search along the fault. The test here tried up to seven sources at 100–450 s and still found support for only two. Seven sources fit one group of unused stations better, but only with large moments that cancel each other. [Yue & Lay (2020), Fig. 4 and Table S1](https://doi.org/10.1029/2019JB018601) · [Tests](../validation/multi-cmt/source-tests/README.md#can-wenchuan-resolve-seven-sources)

**Tohoku.** The search chose three sources out of up to five. The last two are only 2 s apart. They moved 251 and 579 km when the stations changed, so they cannot be called two separate parts of the rupture.

</details>

## Compare with P-wave radiation

```sh
run_rupture_imaging --method compare --all-methods --event Wharton --preset full
run_rupture_imaging --method compare --all-methods --event Wharton --preset full --band-policy common
```

Both commands show BP, MUSIC and CS from two arrays beside the moment release, on the same map and with the same time scale. The first uses the best band for each method. The second uses one band and one station list for all three P-wave methods. [Four methods on six earthquakes](../paper/comparisons/README.md) · [All guides](README.md)

## Credit

Tsai, Nettles, Ekström and Dziewonski used five sources for Sumatra–Andaman. Duputel and colleagues fitted two to the W phase of the 2012 Wharton Basin earthquake. Duputel and Rivera used four on known faults for Kaikōura. The inversion here is a separate Python program, not theirs. The source search and station tests were chosen for this project. [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) · [Duputel et al. (2012), §5](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [Kanamori & Rivera, W phase](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259) · [QSSP program](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade) · [Print this guide](../pdfs/guides/multi-cmt.pdf)
