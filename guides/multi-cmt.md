# Estimate moment release with multiple centroid moment tensors

Use multi-CMT to ask whether parts of a large rupture can be told apart by their **seismic moment, timing or focal mechanism**. It fits ground displacement on three components at periods of 100–500 s. BP, MUSIC and CS show where short-period P waves came from. Multi-CMT shows where and when the moment was released. The two need not agree.

**Main limits:**

- It can separate only parts that are far apart in space or time compared with these long periods.
- A better fit to the waveforms does not prove that the extra source is real. Check whether it stays in place when the stations change.

**Time needed**, on one processor core, starting with displacement and Green functions on disk:

| Earthquake and waves fitted | Fast | Full | Data needed after the origin time |
|---|---:|---:|---|
| 2015 Gorkha, W phase | 5 s | 20 s | 1 h 25 min |
| 2012 Wharton Basin, W phase | 5 s | 13 s | 1 h 25 min |
| 2004 Sumatra, first-hour W phase | 10 s | 33 s | **1 h** |
| 2004 Sumatra, mantle waves | 14 s | 127 s | **9 h 27 min** |

Add 2½–4 minutes to download the records. The first earthquake at a new depth also needs 1–3 minutes to calculate Green functions. [Measured times](../validation/timing/method_wall_time.tsv) · [Eight earthquakes](../validation/multi-cmt/runtime.tsv)

## How it works

1. Download long-period records on three components from stations worldwide, starting 20 minutes before the origin time.
2. Remove the instrument response to get displacement.
3. Calculate Green functions for the PREM Earth model with Wang's program QSSP.
4. Fit one moment tensor, then two, then more. For each source, search its place, time and duration. The tensors have no volume change.
5. Keep another source only if it helps at stations that were not used in the fit.

**Which part of the record is fitted?** For the W phase, from P to P plus 15 seconds per degree of distance. The long Sumatra fit uses the first 9 hours.

**Which stations?** They are chosen for good azimuthal coverage and a signal at least twice the noise before P. The correlation limit, the 10 km spacing and the slowness corrections of the P-wave arrays are not used here. [The program](../codes/run_multi_cmt.py) · [Records and station tests](../validation/multi-cmt/README.md)

## How closely do the results follow the papers?

![Centroids and moment-rate histories from the Wharton, Kaikōura and Sumatra benchmarks](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.png)

**Our sources and the published ones.** Squares are published locations. Beachballs are our mechanisms, labeled with their time. The lower panels show moment rate, with a different scale for each earthquake. [Print version](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.pdf)

| Earthquake | Sources in the paper | Sources here | What agrees and what does not |
|---|---:|---:|---|
| [Wharton Basin](../validation/multi-cmt/events/Wharton/README.md) | 2 | 2 of 3 tested | Both put the later source to the west-southwest. It is 63 s and 303 km from the first one here, and 70 s and 209 km in the paper. Our first source has 51% of the moment, against about 68%. |
| [Kaikōura](../validation/multi-cmt/events/Kaikoura/README.md) | 4 | 1 of 4 | We see one main source, to the northeast. The authors also used mapped faults and a 3-D Earth model. Our data alone cannot separate the four mechanisms. |
| [Sumatra–Andaman](../validation/multi-cmt/events/Sumatra/README.md) | 5 | 3 of 5, from nine hours | Both move northward. Ours ends near 272 s with 4.08 × 10²² N m. The paper continues to 490 s with 1.17 × 10²³ N m. |

**Wenchuan.** Yue and Lay found seven parts, using body waves and a 300 km search along the fault. We tried up to seven sources at 100–450 s and still found support for only two. Seven sources fit one group of unused stations better, but only with large moments that cancel each other. [Yue & Lay (2020), Fig. 4 and Table S1](https://doi.org/10.1029/2019JB018601) · [Tests](../validation/multi-cmt/source-tests/README.md#can-wenchuan-resolve-seven-sources)

**Tohoku.** The search chose three sources out of up to five. The last two are only 2 s apart. They moved 251 and 579 km when we changed the stations, so we cannot say that they are two separate parts of the rupture.

## Run an earthquake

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
| Use our published displacement records | `--cmt-records FILE` |

[Inversion program](../codes/cmt_inversion.py) · [Wharton records](../validation/multi-cmt/events/Wharton/README.md#data-and-reproduction)

**One hour or nine?** For Sumatra, the first hour gave four sources with 7.12 × 10²² N m in total. The last one moved 1,131 km when we used separate stations. At seven stations that neither fit had used, the one-hour result predicted the W phase better and the nine-hour result predicted the later mantle waves better. Use the first hour for an early estimate of moment. Neither fit locates the northern end of the rupture well. [Comparison](../validation/multi-cmt/source-tests/README.md#how-much-record-does-sumatra-need)

## Read a solution

Look in this order:

1. **The station map.** Are there stations all around the earthquake?
2. **The seismograms.** Do the predicted amplitudes and phases match on all three components, especially at the stations that were left out of the fit?
3. **The sources.** A dagger (†) marks a source that moves a lot when the stations change. Do not interpret its position.

Beachballs are lower-hemisphere projections. On the maps, their area is proportional to moment. In the movies, it is proportional to moment rate at that second. A movie frame every second does not mean that the data resolve one second.

**How many sources?** We divide the stations by azimuth into three groups: one to fit, one to choose the number of sources, and one for a final test. Another source must reduce the misfit at the second group by at least 5%. Very small sources and sources that cancel each other are limited. [Example: sources](../validation/multi-cmt/events/Tohoku/centroids.tsv) · [Number of sources and misfit](../validation/multi-cmt/events/Tohoku/models.tsv) · [Effect of changing stations](../validation/multi-cmt/events/Tohoku/station_sensitivity.tsv)

![Long-period station distribution and observed and predicted Wharton displacement](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.png)

**2012-04-11 M8.6 Wharton Basin.** The map shows which stations were used to fit the sources and which to test them. The seismograms compare observed and predicted displacement. The match at the test stations supports two sources. Their positions and their shares of the moment differ from the published solution. [Full-size figure](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.pdf) · [Movie](../validation/multi-cmt/events/Wharton/Wharton_moment_release.mp4) · [Fit at the test stations](../validation/multi-cmt/events/Wharton/new_station_predictions.tsv)

## Compare with P-wave radiation

```sh
run_rupture_imaging --method compare --all-methods --event Wharton --preset full
run_rupture_imaging --method compare --all-methods --event Wharton --preset full --band-policy common
```

Both commands show BP, MUSIC and CS from two arrays beside the moment release, on the same map and with the same time scale. The first uses the best band for each method. The second uses one band and one station list for all three P-wave methods. [Four methods on six earthquakes](../paper/comparisons/README.md) · [All guides](README.md)

## Credit

Tsai, Nettles, Ekström and Dziewonski used five sources for Sumatra–Andaman. Duputel and colleagues fitted two to the W phase of the 2012 Wharton Basin earthquake. Duputel and Rivera used four on known faults for Kaikōura. The inversion here is our own Python program, not theirs. The source search and station tests are our choices. [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) · [Duputel et al. (2012), §5](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [Kanamori & Rivera, W phase](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259) · [QSSP program](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade) · [Print this guide](../pdfs/guides/multi-cmt.pdf)
