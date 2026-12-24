# Image a rupture with compressive sensing

Compressive sensing (CS) asks: **which small number of point sources, radiating together, best explains the P-wave spectra at all stations?** BP and MUSIC show a smooth patch. CS shows a few separate points.

Run it together with BP and MUSIC on the same seismograms, and compare the direction, length and speed of the rupture.

**Source.** Yao and colleagues (2011) introduced the method for the Tohoku earthquake, and Yin, Denolle and Yao (2018) developed it further. The program here follows Jiuxun Yin's MATLAB program CSBP, rewritten in Python. [Papers and programs](#credit)

**One caution.** CS always returns points, even from poor data. A single point on one CS map is not enough evidence for a source. [How this is tested](#can-two-independent-station-sets-recover-the-same-source)

**Time needed.** The Tohoku example with 148 stations takes about 35 s with the fast settings and 75 s with the full settings on two processor cores. This includes BP, MUSIC, the figures and a movie, starting with seismograms on disk. The waves themselves would take about 17 minutes to arrive. Downloading an older earthquake adds about 5 minutes. [How the times were measured](../validation/timing/README.md)

## Start with Tohoku

```sh
run_rupture_imaging --method CS --example --work work --preset fast
run_rupture_imaging --method CS --example --work work --preset full
```

The first command downloads the P-wave records of 148 North American stations that Jiuxun Yin published. Later runs use the copy on your disk. Fast uses a 4 km source grid and full a 2 km grid. Both cover −10 to 174 s, with one map per second. Look at the station figure first, then compare the three maps. [How to install](README.md#install-and-make-a-first-image) · [Tohoku results](../validation/compressive-sensing/events/Tohoku/README.md) · [Published records](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

![Illapel source maps and along-strike migration at 0.08–0.5 Hz](../validation/compressive-sensing/events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.png)

**2015-09-16 M8.3 Illapel, North America (N=690).** BP, MUSIC and CS from the same seismograms. Compare the direction and length of the rupture, and how long it stays at each place. Each map has its own scale. [Movie](../validation/compressive-sensing/events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.mp4) · [Results here and published ones](../validation/compressive-sensing/events/Illapel/README.md)

## Other earthquakes

```sh
run_rupture_imaging --method CS --event Mandalay --array WA --p-band 0.25 1 --preset full
run_rupture_imaging --method CS --event Illapel --array NA --cs-band LF --work work --preset full
run_rupture_imaging --method CS --event Wenchuan --array EU --cs-penalty 0.4 \
  --work work --preset full --out work/wenchuan-weaker-bursts
```

The first line uses West Asian stations for Mandalay. The other two show the options below. Six earthquakes have ready-made station lists: Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. With only `--event`, CS uses the two arrays compared for that earthquake. For any other earthquake, every station that passes the P-wave tests is used. [Six earthquakes with results](../validation/compressive-sensing/README.md) · [Five regional arrays](../validation/regional-arrays/README.md)

## Change band, array or duration

**Frequency band.** The normal band is 0.3–1 Hz, or 0.2–0.6 Hz for Wharton from Australia and Wenchuan from Alaska. All three methods use the same stations within a band.

| Add | Band |
|---|---|
| `--cs-band LF` | 0.1–0.2 Hz for Tohoku, 0.08–0.5 Hz for Illapel |
| `--cs-band published-HF` | 0.5–1 Hz, as in the published studies |
| `--cs-band published-LF` | 0.05–0.2 Hz for Tohoku, as published |

[Comparison of bands](../validation/passband-selection/README.md)

**How many sources?** CS balances a better fit against fewer sources. A *penalty* sets that balance. Here it is 0.6 times the number of stations. A smaller value, such as `--cs-penalty 0.4`, lets in weaker sources. Compare the two for Wenchuan from Europe (N=611): [0.6](../validation/compressive-sensing/events/Wenchuan/EU_az320/HF/Wenchuan_EU_az320_HF_rupture.mp4) · [0.4](../validation/compressive-sensing/events/Wenchuan/EU_az320/HF-lambda04/Wenchuan_EU_az320_HF-lambda04_rupture.mp4) · [Tests of the penalty](../validation/compressive-sensing/README.md#reference-tests)

**An empty CS map** at some second means that no source was strong enough for that penalty.

## The result tables

| File | Contents |
|---|---|
| `sources.tsv` | Each CS source, with its strength and time |
| `track.tsv` | For each method and second: position, relative strength, and why it was kept or rejected |
| `extent.tsv` | Size of the source at three contour levels |
| `migration.tsv` | Rupture speed along the main branch |
| settings table | Station weights, scaling and travel-time correction used |

Station selection, scaling and weights are the same as for BP. When a published result is repeated, all stations have equal weight, as in that study. [Station selection](station-selection.md) · [Slowness correction](../validation/sebp/README.md)

## Can two independent station sets recover the same source?

This is the main test of a CS image. The accepted stations are split into two halves that cover a similar area, and CS runs on each half. If a source is real, both halves should find it in the same place. The comparison uses only the seconds when both halves show a single clear point.

| Earthquake and array | Stations | Seconds compared | Seconds that agree |
|---|---:|---:|---:|
| Kablalan, West Asia | 53 | 22 | 8 |
| Denali, Europe | 213 | 9 | 6 |
| Denali, Asia | 105 | 31 | 20 |
| Denali, North America | 111 | 12 | 10 |
| Denali, Pacific | 10 | 17 | 0 |

*Agree* means that the second position lies inside the image that a single point would make at the first position (its outline at half of the peak, about 44 km in radius for Kablalan). The Pacific array showed sources at 147 different seconds, but none of the 17 that could be tested agreed. [Figure](../decisions/figures/Kablalan_Denali_independent_station_halves.png)

## Credit

Yao, Gerstoft, Shearer and Mecklenbräuker introduced the method for Tohoku. Yin, Denolle and Yao developed it further for Illapel. The Python program here follows the MATLAB program CSBP that Jiuxun Yin released, and uses the solver Clarabel. A check confirms that the answer from part of the grid is also the best answer for the whole grid. [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) · [Yin et al. (2018)](https://doi.org/10.1002/2017JB014265) · [CSBP](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a) · [Print this guide](../pdfs/guides/compressive-sensing.pdf)
