# Where was the moment released? Multiple centroid moment tensors

A multi-CMT solution describes a large rupture as a few sources. Each has a place, a time, a size and a mechanism. It uses waves of 100 seconds and longer, so it shows where the **moment** was released. BP, MUSIC and CS show where the **short-period P waves** came from. The two need not agree.

**[Solutions for 130 earthquakes of M7.5 and larger](multi-cmt/events/README.md)**

## One source, two, or several?

Three kinds of solution were compared for 386 earthquakes, with the same 100 stations ([GSN+](wphase.md#number-of-stations)).

| Magnitude | Mw and mechanism | Position | Parts of the rupture |
|---|---|---|---|
| **7.0–7.4** | [W phase](wphase.md), one source | Hypocenter | No. The earthquake is too small |
| **7.5–7.6** | W phase, one source | Hypocenter or W phase: equally good | Multi-CMT, only as a hint |
| **7.7 and larger** | W phase, one source | W phase, one source | **Multi-CMT** |

![Error of Mw, distance from the Global CMT, and grades, by magnitude, for three kinds of solution](multi-cmt/by_magnitude.png)

*Medians, compared with the Global CMT. Small numbers: earthquakes. Grades use the same rules for all three.*

- **More sources do not make the magnitude or the position better.** They show how the rupture was divided.
- **The W phase with two sources is not recommended.** Its sources typically move 130 to 430 km when the stations change. One exception, for the magnitude only: from Mw 8.5 the [W-phase program](wphase.md) keeps a second source if it clearly helps, as for 2004 Sumatra.
- [All results of the comparison](multi-cmt/results.tsv)

## How it works

1. **Records:** the W phase and the first surface waves, in the first 90 minutes. The surface waves say more about the position.
2. **Periods** depend on the magnitude, as for the [W phase](wphase.md#two-passes).
3. **Sources:** one to three are tried, and up to five from Mw 8.4. They share one mechanism. Each may turn a little away from it, as a fault bends, if that clearly helps.
4. **The stations are divided into two halves,** neighbors in different halves. Everything is calculated with all stations, and again with each half.
5. **Another source is kept only if it passes three tests:**

| Test | Limit |
|---|---|
| Each half predicts the stations of the other half better | by at least 2 percentage points |
| Both halves put it in the same place | within 50 km below M8, 100 km for M8, 200 km for M9 |
| It matters | at least 5% of the moment |

The fit at left-out stations also counts for the grade below. It helped to choose the number of sources, so it is a little better than for stations that were never used.

No published solution is used in the search. **29 of 139 earthquakes of M7.5 and larger need more than one source.**

![Kamchatka 2025: two sources, their moment rate, and the test of their number](multi-cmt/events/2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60/2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60_multi_cmt.png)

*2025 Kamchatka, M8.8: two sources, the second about 200 km farther southwest and 65 s later. White circles: the same source from each half of the stations. Diamond: Global CMT. Lower right: with a second source, each half predicts the other much better. More sources add almost nothing.* [The whole page](multi-cmt/events/2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60/README.md)

## How many sources can be seen?

**About five, for the longest rupture there is.** Shorter ruptures allow two or three.

![The 2004 Sumatra earthquake with five sources, and a synthetic test with ten](multi-cmt/Sumatra_five_sources.png)

*2004 Sumatra–Andaman. The program finds five sources that climb the trench like those of [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813), without using theirs. In a synthetic test with ten sources, five come out. More sources would need waves of shorter period.*

## Grades

The same letters as for the [rupture images](grades.md). Every solution starts at A. **Grade D is left out.**

| Problem | Letters |
|---|---|
| Fit at left-out stations below 70%, below 50% | one, two |
| A source moves by more than half the limit above, by more than the limit | one, two |
| Fewer than 25 stations | one |
| No stations in a gap of more than 90° | one |
| Sources partly cancel: their moments add up to more than 1.3 times the total | one |

| Grade | Earthquakes | Typical distance from the Global CMT |
|---|---:|---:|
| A | 54 | 32 km |
| B | 51 | 33 km |
| C | 25 | 41 km |
| D, left out | 9 | 68 km |

Five more earthquakes have too few clear records, mostly because a larger earthquake came shortly before.

## Cautions

- **Below M7.7, extra sources are often not real.** For 9 of 12 such solutions the sources partly cancel. They may correct for the simple Earth model.
- **A solution near a limit can change.** When all 139 earthquakes were calculated a second time with small differences in the program, 5 got a different number of sources, and 11 a different grade, mostly by one letter.
- **Both halves of the stations can be wrong in the same way,** because both use the same Earth model.
- **Shallow strike-slip earthquakes:** long waves hardly feel two parts of a shallow mechanism, so a vertical fault can look tilted. The 2002 Denali and 2025 Mandalay earthquakes are examples.

## Run an earthquake

You need Python, FFmpeg and gfortran. [How to install](README.md#install-and-make-a-first-image) The first earthquake takes longer, because the program for the Green functions must be built.

```sh
run_rupture_imaging --method multi-cmt --example --cpus 3
run_rupture_imaging --method multi-cmt --event Sumatra --cpus 3
```

The example is the 2012 Wharton Basin earthquake. The program downloads the records of the GSN+ stations, calculates the Green functions for the depth, and writes two figures, a movie and tables. With three processors, the calculation takes about 45 seconds for an M7.7 earthquake, and two minutes for an M8.6.

| | Fast | Full |
|---|---|---|
| Number of sources tried | 1 and 2 | 1 to 3, or 1 to 5 from Mw 8.4 |
| Search | A few starting points | More starting points, refined longer |

| To do this | Add |
|---|---|
| Choose the largest number of sources | `--max-sources 4` |
| Use Green functions you already calculated | `--cmt-greens FOLDER` |
| Use displacement records you already prepared | `--cmt-records FILE` |

[The method as a program](../codes/cmt_sources.py) · [The inversion](../codes/cmt_inversion.py) · [Tests of the first method, used until December 10, 2026](../validation/multi-cmt/README.md)

## Read a solution

1. **The grade,** and why letters were lost.
2. **The white circles.** If they are far from the beachball, do not interpret its position.
3. **Lower right:** does the curve rise clearly up to the circled number of sources, and stay flat after it?
4. **The seismograms.** They are predicted from the other half of the stations. Do they match at the middle station, not only at the best one?

Beachballs are lower-hemisphere projections. On the maps, their area is proportional to moment. In the movies, it is proportional to moment rate at that second.

## Compare with P-wave radiation

```sh
run_rupture_imaging --method compare --all-methods --event Wharton --preset full
run_rupture_imaging --method compare --all-methods --event Wharton --preset full --band-policy common
```

Both commands show BP, MUSIC and CS from two arrays beside the moment release, on the same map and with the same time scale. The first uses the best band for each method. The second uses one band and one station list for all three P-wave methods. [Four methods on six earthquakes](../paper/comparisons/README.md) · [All guides](README.md)

## Credit

Tsai, Nettles, Ekström and Dziewonski used five sources for Sumatra–Andaman. Duputel and colleagues fitted two to the W phase of the 2012 Wharton Basin earthquake. Duputel and Rivera used four on known faults for Kaikōura. The inversion here is a separate Python program, not theirs. The shared mechanism, the source search, the station tests and the grades were developed for this project. [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) · [Duputel et al. (2012), §5](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [Kanamori & Rivera, W phase](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259) · [QSSP program](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade) · [Print this guide](../pdfs/guides/multi-cmt.pdf)
