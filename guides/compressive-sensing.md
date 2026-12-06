# Image a rupture with compressive sensing

Use CS to test whether a few compact sources explain the station spectra. The 148-station Tohoku example takes about 35 s on fast or 75 s on full, including its comparisons with BP and MUSIC.

**Method and code.** Yao, Gerstoft, Shearer and Mecklenbräuker introduced compressive seismic imaging for Tohoku. Yin, Denolle and Yao developed the Illapel method. Jiuxun Yin released the MATLAB CSBP code and Tohoku records. This Python implementation uses their spectral observation and sparse-source objective, with a Clarabel complex L1 solve and a check against the complete grid. [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) · [Yin et al. (2018)](https://doi.org/10.1002/2017JB014265) · [Author’s MATLAB code and data](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

| Measurement | Fast | Full | Data after origin |
|---|---:|---:|---|
| CS + BP + MUSIC, Tohoku | 35 s | 75 s | archived P records, +about 17 min for live equivalents |

The two-CPU Tohoku times start with the released seismograms on disk and include the three-method figures and movie. A historical download adds about 5 min in a broad federated search. Full may also search for calibration events. [Measured times and recording windows](../validation/timing/method_wall_time.tsv) · [Choose a method](README.md)

Compressive sensing (CS) estimates where a small number of P-wave sources can explain the phases recorded across a teleseismic array. Run it alongside second-root BP and MUSIC to compare rupture direction, extent and apparent speed on the same seismograms. Each comparison writes three maps, a migration history, an animation and plain-text tables. [Six earthquakes with worked results](../validation/compressive-sensing/README.md) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265)

**Comparison settings.** Full is the default. The three P methods use the same accepted vertical traces. After signed first-P correlation and SNR screening, we retain the better correlated station when two are within **10 km**. The default trace treatment divides by the early P peak and assigns each station weight **1/(1 + N)**, where N counts other retained stations within **250 km**. A slowness correction is used when a calibration passes the independent location test for that earthquake, array and band. The event settings give the correction actually used. Explicit comparisons with published methods retain the authors’ stated choices. [Station selection](station-selection.md)

## Start with Tohoku

After installation, the first command downloads the authors’ released P seismograms at the revision used here. Later calls reuse them. [Installation](README.md#install-and-make-a-first-image) · [Authors’ archive](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

```sh
run_rupture_imaging --method CS --example --work work --preset fast
run_rupture_imaging --method CS --example --work work --preset full
```

The Tohoku example uses 148 North American stations. Fast took **35 s** on a 4 km grid. Full took **75 s** on a 2 km grid. Both measurements used two reserved cores. Both include first-P selection, three-method figures and a movie from −10 to 174 s, with one source map per second. The authors’ seismograms were on disk before timing. Open the station figure first, then compare the migration in the three maps. [Tohoku results](../validation/compressive-sensing/events/Tohoku/README.md)

![Illapel source maps and along-strike migration at 0.08–0.5 Hz](../validation/compressive-sensing/events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.png)

**2015-09-16 M8.3 Illapel, North America (N=690).** The same accepted P records are imaged with each estimator. Compare the direction and span of the rupture and the time spent at each part of the track. Map strengths are normalized within each method. [Rupture migration from BP, MUSIC and CS](../validation/compressive-sensing/events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.mp4) · [Observed and published results](../validation/compressive-sensing/events/Illapel/README.md)

For another earthquake or a geographic array outside the reference suite, use the ordinary earthquake name or origin. Each viable array receives a CS image and matching BP and MUSIC figures. For example, `run_rupture_imaging --method CS --event Mandalay --array WA --p-band 0.25 1 --preset full` selects West Asia. [Five regional array tests](../validation/regional-arrays/README.md)

## Change band, array or duration

The default regional band is 0.3–1 Hz. Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz. Use `--cs-band LF` for regional Tohoku at 0.1–0.2 Hz or Illapel at 0.08–0.5 Hz. To reproduce the study passbands select `published-HF` (0.5–1 Hz) or `published-LF` (0.05–0.2 Hz at Tohoku). All methods share the accepted station set within each band. The default CS damping is 0.6 times the station count. Use `--cs-penalty 0.4` to admit weaker sources. This writes a second set of outputs alongside the default. The Wenchuan example uses Europe (N=611) on the same stations in both runs. [Default damping, 0.6](../validation/compressive-sensing/events/Wenchuan/EU_az320/HF/Wenchuan_EU_az320_HF_rupture.mp4) · [Reduced damping, 0.4](../validation/compressive-sensing/events/Wenchuan/EU_az320/HF-lambda04/Wenchuan_EU_az320_HF-lambda04_rupture.mp4). [Passband comparison](../validation/passband-selection/README.md) · [Damping and published settings](../validation/compressive-sensing/README.md#reference-tests)

The command reads the prepared P records from the checkout or retrieves the published observations and verifies their checksum. If you already have the original BP archive in your work directory, it can also read the local station and waveform files. The published suite includes Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. With `--event` alone, CS tries the two reference arrays listed for that earthquake.

```sh
run_rupture_imaging --method CS --event Illapel --array NA --cs-band LF --work work --preset full
run_rupture_imaging --method CS --event Wenchuan --array EU --cs-penalty 0.4 \
  --work work --preset full --out work/wenchuan-weaker-bursts
```

In the tables, `sources.tsv` contains the nonzero CS coefficients and their source times. `track.tsv` gives the position, relative strength and acceptance reason at each source time for each method. `extent.tsv` gives the extent at three contour levels. `migration.tsv` measures the common branch. The settings table gives the weights, normalization and travel-time correction actually used. The published-data control uses equal station weights. Full comparisons use BP station weighting and check for a tested slowness correction in the selected band. [Aftershock calibration](../validation/sebp/README.md) · [Print guide](../pdfs/guides/compressive-sensing.pdf)

A local catalog contributes every station that passes the P-wave tests and 10 km minimum spacing. The named Tohoku example starts with the authors’ North American records. Distributed examples preserve their published station lists. [Station selection](station-selection.md)

## Can two independent station sets recover the same source?

Divide the accepted stations into two groups of similar geographic extent. Fit CS separately to each group using the catalog P shifts, frequency band, grid, penalty and weighting rule. This tests the location after alignment. Compare the locations only when each half yields an isolated interior peak. At Kablalan (West Asia, N=53), both halves had isolated peaks in 22 of 90 active full-array time slices. Eight of those 22 agreed within the 49 km point-source radius. For Denali, the CS locations agreed in Europe (7/9 jointly isolated slices, N=213), Asia (21/31, N=105), and North America (8/12, N=111). The Pacific array (N=10) agreed in 0/17, with 147 active slices. One isolated spot in a CS map is insufficient evidence for its location. [Station-half comparison](../decisions/figures/Kablalan_Denali_independent_station_halves.png) · [Measurements](../decisions/figures/Subarray_repeatability.tsv)
