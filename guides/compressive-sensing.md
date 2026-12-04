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

The example uses 148 North American stations and runs to 174 s. Fast uses an 8 km grid and reports maps every 4 s. Full uses a 4 km grid and reports every 2 s. Both advance the spectral window by 2 s. On two cores with the authors’ records already on disk, the complete example, including station figure and movie, took 16 s fast and 21 s full. These are wall times for this 148-station array. The results are in `work/results/compressive-sensing/Tohoku/{fast,full}/NA_az040/HF/`. Open the rupture figure and then play the MP4 to see which bursts survive across methods. [Tohoku figures, movies and downloadable tables](../validation/compressive-sensing/events/Tohoku/README.md)

## Change band, array or duration

Use `--cs-band LF` for the published lower band at Tohoku or Illapel. Use `--end 60` for the first minute, `--no-movie` to skip FFmpeg and `--cpus 2` for two cores. The default high-frequency band is 0.5–1 Hz. The default damping is 0.6 times the station count. To examine weaker bursts use `--cs-penalty 0.4` and a separate output directory. Inspect the withheld-station errors along with the images. [Wenchuan and Illapel damping tests](../validation/compressive-sensing/README.md#reference-tests)

These examples use a working directory containing the prepared BP event archive. Each event needs its accepted station list and render state under `results/backprojection/<event>/`, and its waveform and instrument files under `data/backprojection/<event>/`. The published suite includes Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. With `--event` alone, CS tries the two reference arrays listed for that earthquake.

```sh
run_rupture_imaging --method CS --event Illapel --array NA --cs-band LF --work work --preset full
run_rupture_imaging --method CS --event Wenchuan --array EU --cs-penalty 0.4 \
  --work work --preset full --out work/wenchuan-weaker-bursts
```

In the tables, `sources.tsv` contains the nonzero CS coefficients and their source times. `track.tsv` gives the position, relative strength and acceptance reason at each source time for each method. `extent.tsv` gives the extent at three contour levels. `migration.tsv` measures the common branch. All three methods in this comparison use equal station weights and ordinary iasp91 travel times. Calibrated BP and MUSIC are available through the separate Compare command. [Aftershock calibration](../validation/sebp/README.md) · [Print guide](../pdfs/guides/compressive-sensing.pdf)
