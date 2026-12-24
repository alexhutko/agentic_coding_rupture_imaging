# Do different imaging methods show the same rupture?

*Summary of the results on six well-studied earthquakes. It is a working draft, written by AI and directed by the investigator. It has not been reviewed or submitted.*

## Short answer

Three methods were compared: third-root backprojection (BP), MUSIC and compressive sensing (CS). Each imaged six large earthquakes from two arrays.

- **The direction of the rupture is the most reliable result.** At Wenchuan, both arrays and all three methods show it moving northeast.
- **Different arrays can see different parts of a rupture.** At Wharton Basin, where several faults broke, Europe and Australia do.
- **The time of the strongest peak is not reliable.** At Tohoku, MUSIC is strongest early, long before BP is, with the same stations.

So one maximum, in time or in place, is a poor way to compare two images. The whole path is a better one. [Results for the six earthquakes](comparisons/README.md) · [Images from the three methods](../validation/compressive-sensing/README.md)

![BP, MUSIC and CS rupture migration on twelve arrays with the global centroid times](comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times.png)

**Figure 1.** Distance along the rupture against time, for two arrays and six earthquakes. The three methods use the same stations, a map with points every 2 km, and one map per second. Each point is the center of a single, isolated bright patch. Black ticks: times of the long-period sources (multi-CMT). [Print version](comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times.pdf) · [Station counts, frequency bands and positions](comparisons/figure1_arrays.tsv) · [Each earthquake](comparisons/README.md)

## How the comparison was made

- **Same input.** Within an array, all three methods use the same seismograms, time shifts, hypocenter and map.
- **Two choices of frequency band.** One run uses the same band for all methods. A second run gives each method the band that suits it, or the band of a published study.
- **An independent view.** Multiple centroid moment tensors (multi-CMT) from long-period waves show where and when the moment was released.

## Path, length and speed

**Wenchuan, 12 May 2008.** The sources stretch over nearly the same distance from both arrays, at the 53 seconds that both methods resolve on both:

| Array | Stations | BP | MUSIC |
|---|---:|---:|---:|
| Europe | 634 | 133 km | 137 km |
| Alaska | 101 | 152 km | 148 km |

With all three methods on 102 stations in Alaska at 0.2–0.6 Hz, the speed is 2.81 km/s for BP, 2.65 for MUSIC and 2.69 for CS. [Comparison at the same seconds](comparisons/Wenchuan/README.md) · [Effect of the frequency band](../validation/compressive-sensing/events/Wenchuan/README.md)

**Illapel, 16 September 2015.** Here the methods disagree about the speed. From 690 stations in North America at 0.08–0.5 Hz, at 53 shared seconds from 13 to 99 s, the speed toward the northwest is 2.09 km/s for BP, 1.43 for MUSIC and 1.02 for CS. Yin, Denolle and Yao reported 1–1.5 km/s in this band. [Illapel](../validation/compressive-sensing/events/Illapel/README.md) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265)

**Gorkha, 25 April 2015.** The European array (361 stations) shows the rupture moving east-southeast. The array in Alaska says less about the speed. [Gorkha](comparisons/Gorkha/README.md)

**Tohoku, 11 March 2011.** Europe and North America both show sources to the north and to the south. Low and high frequencies are strong at different times. MUSIC measures how well the stations agree, so a large early peak does not mean that much moment was released early. [Timing test](../validation/music-timing/README.md) · [Maps](../validation/compressive-sensing/events/Tohoku/README.md)

**Wharton Basin, 11 April 2012, and Maule, 27 February 2010.** At Wharton, both arrays show bursts with gaps between them. A straight line through the bursts does not tell when the rupture jumped to another fault. At Maule, both arrays show a long source. [Wharton](comparisons/Wharton/README.md) · [Meng et al. (2012)](https://doi.org/10.1126/science.1224030) · [Maule](comparisons/Maule/README.md)

## Compared with the moment release

| Earthquake | Long-period result | How sure? |
|---|---|---|
| Wharton Basin | An early source with 77% of the moment, and a late one 90 s later and 240 km farther west. Duputel et al. found 70 s and 209 km. | Grade A. Both studies find two episodes in the same direction. The first method of this project gave 63 s and 303 km, so a speed from these two points would not be reliable. |
| Tohoku | One source, at 60 s. In North America, MUSIC peaks at 6 s and BP at 91 s. | Grade A. Long waves do not show more than one source. In a test with five, the two latest moved by 251 and 579 km when the stations changed. |

[How multi-CMT works, and its grades](../guides/multi-cmt.md) · [Test of the first method](../validation/multi-cmt/README.md) · [Wharton, four methods](comparisons/Wharton/README.md#four-methods) · [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017) · [Tohoku, four methods](comparisons/Tohoku/README.md#four-methods)

## What can go wrong

- **The choice of stations and of the plotting threshold.** A weak late pulse can fall below the threshold, or the station weights can favor another peak. Then the rupture looks shorter or longer. These six earthquakes do not show how often this explains differences between published studies. That needs station sets chosen independently. [Movies with different station choices](../validation/station-treatments/README.md)
- **The color scale.** It can make a burst easier to see. It cannot move a peak, or bring back a burst that is not in the image. All values and rejected peaks are published with the maps.
- **The Earth model.** The P-wave methods use iasp91, and multi-CMT uses PREM. An error that is the same everywhere drops out of the relative paths. An error that changes across the source region changes the length and the speed. Nearby earthquakes with known positions can test this. [Test with nearby earthquakes](../validation/sebp/README.md) · [Test with another Earth model](comparisons/relative_travel_times.tsv)
- **P waves are not slip.** An image of P waves alone cannot be turned into meters of slip or into moment.

[Methods in detail](supporting-information.md) · [Print this page](../pdfs/paper/README.pdf)

## The whole catalog

All 401 earthquakes were processed. The first catalog, with BP alone, imaged 395 earthquakes. The current catalog, with third-root BP, MUSIC and CS, imaged 398 on 2,826 arrays. The other three had too few usable stations. Nearby earthquakes supported slowness corrections on 9 arrays from 7 mainshocks. [Catalog with three methods](../catalog_comparisons/README.md) · [BP alone](../catalog_results/README.md) · [Six earthquakes with four methods](comparisons/README.md)

## AI effort and cost

The project ledger reports estimated active AI hours, responses and API dollars by model reasoning level and speed. It uses recorded input, cached input and output tokens. Time spent waiting for local computations is counted separately from active AI time. The estimate is refreshed every ten minutes. [Current ledger](../STATUS_detailed.md)

**Estimated AI effort through 2026-12-06 09:09 UTC.**

| Reasoning | Speed | Active hours | Estimated API dollars |
|---|---|---:|---:|
| max | standard | 24.58 | $709.34 |
| xhigh | standard | 4.50 | $109.76 |
| xhigh | fast | 0.08 | $4.46 |
| **Total** | | **29.16** | **$823.57** |

![Cumulative active AI hours and estimated API dollars by reasoning level and service tier](AI_effort.png)

**Project effort.** Each point sums the responses completed by that UTC date. Tool waits are excluded from active hours. The ledger is a token-based estimate. [Daily measurements](AI_effort.tsv) · [Vector figure](AI_effort.pdf)
