# 2015-09-16 M8.3 Illapel

North America (N=707). Each pair uses the same MCCC-shifted stations, full 2 km grid and one-second output. BP uses N=3. Experimental station correction from 4 nearby first-P images. The catalog uses ordinary times for this array unless the independent earthquake test passes.

## BP trace normalization and weights

![BP trace normalization and weights · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_BP_trace_policy.png)

Peak-P normalization and density weighting are compared with normalization by the standard deviation of the first 30 s and equal weights. [Movie](Illapel_NA_az345_BP_trace_policy.mp4) · [Figure](Illapel_NA_az345_BP_trace_policy.pdf)

## MUSIC trace normalization and weights

![MUSIC trace normalization and weights · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_MUSIC_trace_policy.png)

The same two trace treatments are applied before MUSIC estimates the cross-spectral signal subspace. [Movie](Illapel_NA_az345_MUSIC_trace_policy.mp4) · [Figure](Illapel_NA_az345_MUSIC_trace_policy.pdf)

## BP station weights

![BP station weights · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_BP_station_weights.png)

Peak-P amplitudes are held fixed while station weights change. Density weighting gives each station 1/(1 + N neighbors within 250 km), using inter-station distance alone. [Movie](Illapel_NA_az345_BP_station_weights.mp4) · [Figure](Illapel_NA_az345_BP_station_weights.pdf)

## MUSIC station weights

![MUSIC station weights · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_MUSIC_station_weights.png)

First-30-s standard deviations are held fixed while station weights change. Equal weights follow the MUSIC authors. The BP treatment reduces the weight of dense station clusters. [Movie](Illapel_NA_az345_MUSIC_station_weights.mp4) · [Figure](Illapel_NA_az345_MUSIC_station_weights.pdf)

## BP with ordinary and calibrated P times

![BP with ordinary and calibrated P times · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_BP_slowness.png)

Station corrections change the P delay used to stack each trace at each source grid point. [Movie](Illapel_NA_az345_BP_slowness.mp4) · [Figure](Illapel_NA_az345_BP_slowness.pdf)

## MUSIC with ordinary and calibrated P times

![MUSIC with ordinary and calibrated P times · 2015-09-16 M8.3 Illapel](Illapel_NA_az345_MUSIC_slowness.png)

MUSIC uses the same corrected P delays to predict the phase at each station at each Fourier frequency. The first-P shifts, station list, weights and analysis windows are held fixed. [Movie](Illapel_NA_az345_MUSIC_slowness.mp4) · [Figure](Illapel_NA_az345_MUSIC_slowness.pdf)

[All six earthquakes](../README.md) · [Station selection and alignment](../../../guides/station-selection.md)
