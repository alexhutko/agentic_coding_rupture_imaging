# Image a rupture with compressive sensing

Compressive sensing (CS) estimates where a small number of P-wave sources can explain the phases recorded across a teleseismic array. Run it alongside second-root BP and MUSIC to compare rupture direction, extent and apparent speed on the same seismograms. Each comparison writes three maps, a migration history, an animation and plain-text tables. [Six earthquakes with worked results](../validation/compressive-sensing/README.md) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265)

## Start with Tohoku

After installing this project and FFmpeg, clone the authors’ aligned P seismograms into your working directory. The checkout contains the records for this example. If you used the sparse checkout in the main guide, include the CS station rosters before installing. [Installation](README.md#install-and-make-a-first-image) · [Authors’ archive](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

```sh
mkdir -p work/data/sources
git clone https://github.com/yinjiuxun/CSBP.git work/data/sources/csbp-yin
git -C work/data/sources/csbp-yin checkout a7cd021c9037928c745497a61fd18e399ff7f37a

run_rupture_imaging --method CS --example --work work --preset fast
run_rupture_imaging --method CS --example --work work --preset full
```

The Tohoku example uses 148 North American stations. Fast took **46 s** on two cores and an 8 km grid. Full took **60 s** on a 4 km grid. Both include first-P selection, three-method figures and a movie from −10 to 174 s, with one source map per second. The authors’ seismograms were on disk before timing. Open the station figure first, then compare the migration in the three maps. [Tohoku results](../validation/compressive-sensing/events/Tohoku/README.md)

## Change band, array or duration

The default regional band is 0.3–1 Hz. Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz. Use `--cs-band LF` for regional Tohoku at 0.1–0.2 Hz or Illapel at 0.08–0.5 Hz. To reproduce the study passbands select `published-HF` (0.5–1 Hz) or `published-LF` (0.05–0.2 Hz at Tohoku). All methods share the accepted station set within each band. The default CS damping is 0.6 times the station count. At 0.4 weaker bursts may enter the solution. [Passband comparison](../validation/passband-selection/README.md) · [Damping and published settings](../validation/compressive-sensing/README.md#reference-tests)

These examples use a working directory containing the prepared BP event archive. Each event needs its accepted station list and render state under `results/backprojection/<event>/`, and its waveform and instrument files under `data/backprojection/<event>/`. The published suite includes Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. With `--event` alone, CS tries the two reference arrays listed for that earthquake.

```sh
run_rupture_imaging --method CS --event Illapel --array NA --cs-band LF --work work --preset full
run_rupture_imaging --method CS --event Wenchuan --array EU --cs-penalty 0.4 \
  --work work --preset full --out work/wenchuan-weaker-bursts
```

In the tables, `sources.tsv` contains the nonzero CS coefficients and their source times. `track.tsv` gives the position, relative strength and acceptance reason at each source time for each method. `extent.tsv` gives the extent at three contour levels. `migration.tsv` measures the common branch. All three methods in this comparison use equal station weights and ordinary iasp91 travel times. Calibrated BP and MUSIC are available through the separate Compare command. [Aftershock calibration](../validation/sebp/README.md) · [Print guide](../pdfs/guides/compressive-sensing.pdf)
