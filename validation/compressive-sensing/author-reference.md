# Compressive-sensing reference

**In short:** How the CS test for Tohoku compares with Jiuxun Yin's published program and records: which stations are the same, and which settings differ.

Jiuxun Yin released the MATLAB/CVX inversion, Tohoku seismograms, iasp91 P times and run settings. The Denolle Lab fork has the same revision, `a7cd021`. [Yin’s CSBP](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a) · [Lab fork](https://github.com/Denolle-Lab/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a) · [Original method, Yao et al. (2011)](https://doi.org/10.1029/2011GL049223)

## A common Tohoku array

The comparison matched all **465** P-aligned seismograms (4,400 samples at 20 Hz) to the response-corrected SAC records by station coordinates. **366** input stations lie at 30°–90° epicentral distance and 99 beyond 90°. [Archived waveforms](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a/data) · [Archive reader](../../codes/read_yin_csbp.py)

The 395-station pilot shares **149 stations** with this input. **148 match in network, station, location and channel.** At AZ.MONP2 the archive supplies BHZ and the pilot used HHZ. The station list identifies each station’s row in the aligned file. [Matched station list](Tohoku_Yin_common_stations.tsv) · [Pilot stations](Tohoku_CS_stations.tsv) · [Network credits](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md)

Yin’s high-frequency example fits phase at six frequencies (0.547–0.938 Hz) in 8 s windows stepped by 2 s, with an L1 data misfit and adaptive gridding. The 0.5 Hz pilot used 10 s windows, a squared-L2 misfit and a fixed grid. All 148 matching channels gave finite, nonzero 0.625 Hz spectra in windows centered at 30 and 60 s on Yin’s time axis. [Yin’s settings](https://github.com/yinjiuxun/CSBP/blob/a7cd021c9037928c745497a61fd18e399ff7f37a/CS_input_files/2011_Tohoku_HF_AG.txt) · [Single-frequency pilot](pilot.md)

In a MATLAB checkout, copy `Tohoku_event_data` into `Tohoku_HF_AG/`, initialize CVX with Step 0, then run `Step2_CSBP_AG.m` and select `2011_Tohoku_HF_AG.txt`. The release supplies no saved inversion grid. The adaptive-grid search was checked against the whole grid on the archived seismograms. The published MATLAB solver itself has not been executed here. [Numerical controls and rupture images](README.md#reference-tests) [MATLAB inversion](https://github.com/yinjiuxun/CSBP/blob/a7cd021c9037928c745497a61fd18e399ff7f37a/Step2_CSBP_AG.m)

## Published rupture comparisons

- **Illapel.** Yin, Denolle and Yao (2018), Figures 5a and 5c, use the adaptive gridding available in the release. Panels 5b and 5d also realign each window to the estimated radiator. This reference-source adjustment reduces scatter most clearly at 80–150 s in the 0.08–0.5 Hz band. The authors omitted it from the public code. [Illapel study](https://doi.org/10.1002/2017JB014265) · [Release notes](https://github.com/yinjiuxun/CSBP/blob/a7cd021c9037928c745497a61fd18e399ff7f37a/README.md)
- **Rupture migration.** Yin and Denolle (2019) tested how aperture and frequency limit resolution along a prescribed rupture front. Yin and Yao (2016) followed radiation on multiple faults during the 2012 Wharton Basin earthquake. [Kinematic tests](https://doi.org/10.1093/gji/ggz048) · [Wharton Basin](https://doi.org/10.1093/gji/ggw105)
- **Rupture extent.** Yin and Denolle (2021), Figure 1a–c, show Tohoku, Gorkha and Illapel radiation contours at 20, 40, 60 and 80% of peak power in two bands. Their separate global-depth archive contains IRIS backprojections, Slab2 and analysis scripts. [Published CS contours](https://doi.org/10.1029/2021AV000413) · [Figshare archive](https://doi.org/10.6084/m9.figshare.14794101.v1)

[Print this page](../../pdfs/validation/compressive-sensing/author-reference.pdf)
