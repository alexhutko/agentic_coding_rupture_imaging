# Direct MUSIC solver comparison at Palu and Tohoku

**In short:** Does this project's MUSIC program give the same answer as the authors' program? Yes. With the same seismograms and the same frequencies, both chose the same map point in all 23 time windows.

**With the same Fourier frequencies, the published MUSICBP program and the project Python solver selected the same grid point in all 23 ten-second windows.** The largest MUSIC difference anywhere on either source grid was 1.4 × 10⁻¹¹ of the reference map maximum or less. The programs read identical aligned seismograms and computed the maps independently. The authors’ original MATLAB-language source was run under GNU Octave 9.4.0. [MUSICBP by Lingsen Meng, Han Bao and Tian Feng](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Published source calculation](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/runteleBPmusic.m) · [Project solver](../../codes/music.py) · [Printable report](../../pdfs/validation/music-solver/README.pdf)

| Earthquake and array | Grid and windows | MUSIC with each program’s default frequencies | MUSIC result with identical frequencies |
|---|---|---|---|
| M7.5 Palu, Australia · 50 records from 49 stations | Original 60 × 60 grid. Window starts 0–20 s at 1 s intervals. | All 21 maxima agree. | All 21 maxima agree. Largest map difference 1.12 × 10⁻¹¹ of the reference maximum. |
| M9.1 Tohoku, North America · 103 stations | 61 × 61 grid at 2 km. Window starts 0 and 60 s. | Maxima are 4.0 km apart at onset and 17.9 km apart at 60 s. | Both maxima agree. Largest map difference 1.32 × 10⁻¹¹ of the reference maximum. |

## Why the Tohoku maps initially differed

At 10 samples/s, a ten-second window has Fourier bins spaced by 0.1 Hz. The 0.25 Hz lower corner lies halfway between bins. MUSICBP interpolates and rounds the bin index. Under Octave it evaluated to 3.4999999999999996 in one-based indexing, then rounded down. Taking alternate bins gave 0.2, 0.4, 0.6, 0.8 and 1.0 Hz. The project uses alternate bins inside the requested passband, giving 0.3, 0.5, 0.7 and 0.9 Hz. Both programs applied the same nominal 0.25–1 Hz Butterworth filter. Changing only the bins summed by Python reproduced the reference map for both windows. The 60–70 s default conventional-beam maximum also shifted 91.6 km and the MUSICBP conventional maximum was on the test boundary. This distance describes the window and grid used here. [Every Tohoku grid comparison](Tohoku_MUSICBP_grid_comparison.tsv) · [Tohoku P seismograms and station station list](../music-reference/README.md)

![Tohoku MUSIC source map in the late window for MUSICBP, Python defaults and matching Fourier frequencies](Tohoku_MUSICBP_matched_maps.png)

**Figure 1.** Tohoku, 60–70 s from the aligned hypocentral P. The three panels share map bounds and a color scale. The open circle marks the maximum of the MUSIC pseudospectrum at a grid point. At right the Python calculation uses the five frequencies measured in the MUSICBP calculation. [Vector figure](Tohoku_MUSICBP_matched_maps.pdf) · [Meng, Inbal and Ampuero (2011), Tohoku rupture](https://doi.org/10.1029/2011GL048118)

## Controls and interpretation

Palu used the available 0.5–1 Hz aligned array from the authors’ archive. Both solvers filtered that array again because their distributed workspace omits the aligned broadband records. One station has two archived records. The calculations use all 50 in their original order. The 0.5 Hz lower corner falls on a Fourier bin, and both programs used 0.5, 0.7 and 0.9 Hz. This is a fresh run of the published MUSIC solver, distinct from the conventional maxima distributed in the example workspace. [Every Palu grid comparison](Palu_MUSICBP_grid_comparison.tsv) · [Archived station station list](../music-reference/Palu_archived_stations.tsv) · [Bao et al. (2019), Palu rupture](https://doi.org/10.1038/s41561-018-0297-z)

![Palu MUSIC maps in the final window for MUSICBP and both Python calculations](Palu_MUSICBP_matched_maps.png)

**Figure 2.** Palu, 20–30 s from the archive’s aligned hypocentral P. This is the original geographic grid with 4.7 km north–south and 1.9 km east–west spacing near the epicenter. All three panels recover the same spatial field to numerical precision. [Vector figure](Palu_MUSICBP_matched_maps.pdf)

For Tohoku the test used the 103 previously selected SAC records, their published project station shifts and a common 10 samples/s clock. Both solvers used the MUSICBP direct-P table, a fourth-order causal Butterworth bandpass, the same 30 s station normalization, one Tukey taper and one signal eigenvector. Python calculated the station delays and spectra independently. The tables compare the **raw** MUSIC pseudospectrum and conventional power at every grid point before scaling the figures. Each map error is the largest absolute pointwise difference divided by that window’s reference maximum. Grid maxima are compared before subgrid peak fitting.

These calculations establish agreement of the single-taper, rank-one source mapping for the tested records and frequencies. They do not establish the uniqueness of a later source position, the choice of signal rank with several tapers, or agreement between independent station arrays. The Gorkha and Tohoku array comparisons address those separate observational limitations. [Independent arrays](../music-arrays/README.md) · [Gorkha slowness calibration in Meng et al. (2016)](https://doi.org/10.1002/2015GL067034)

## Reproduce

The comparison takes an event name, the pinned MUSICBP code directory, a scratch directory and an output directory. The authors’ original program writes native maps in scratch. The two text tables are sufficient to verify every peak shift and map-error maximum in this report. Octave requires its signal package. MATLAB with Signal Processing Toolbox can run the same driver with `--runtime matlab --engine matlab`. The measured rounding at 0.25 Hz is specific to the runtime and sampling configuration reported above.

```sh
python3 codes/compare_musicbp_solvers.py Palu /path/to/MUSICBP/code scratch comparison
python3 codes/compare_musicbp_solvers.py Tohoku /path/to/MUSICBP/code scratch comparison
python3 codes/plot_musicbp_solvers.py Tohoku /path/to/MUSICBP/code scratch comparison
```

Use the project resource guard on the local host. One reserved CPU and 4 GB RAM sufficed for each complete comparison. [Comparison driver](../../codes/compare_musicbp_solvers.py) · [Figure script](../../codes/plot_musicbp_solvers.py) · [MUSIC method and references](../../guides/music.md)
