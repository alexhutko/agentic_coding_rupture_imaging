# 2011-03-11 M9.1 Tohoku

North America (N=394). Each pair uses the same MCCC-shifted stations, full 2 km grid and one-second output. BP uses N=3. Calibration earthquakes, 5 withheld locations, median error 27.3 to 19.5 km.

## BP trace normalization and weights

![BP trace normalization and weights · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_BP_trace_policy.png)

Peak-P normalization and density weighting are compared with normalization by the standard deviation of the first 30 s and equal weights. [Movie](Tohoku_NA_az040_BP_trace_policy.mp4) · [Figure](Tohoku_NA_az040_BP_trace_policy.pdf)

## MUSIC trace normalization and weights

![MUSIC trace normalization and weights · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_MUSIC_trace_policy.png)

The same two trace treatments are applied before MUSIC estimates the cross-spectral signal subspace. [Movie](Tohoku_NA_az040_MUSIC_trace_policy.mp4) · [Figure](Tohoku_NA_az040_MUSIC_trace_policy.pdf)

## BP station weights

![BP station weights · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_BP_station_weights.png)

Peak-P amplitudes are held fixed while station weights change. Density weighting gives each station 1/(1 + N neighbors within 250 km), using inter-station distance alone. [Movie](Tohoku_NA_az040_BP_station_weights.mp4) · [Figure](Tohoku_NA_az040_BP_station_weights.pdf)

## MUSIC station weights

![MUSIC station weights · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_MUSIC_station_weights.png)

First-30-s standard deviations are held fixed while station weights change. Equal weights follow the MUSIC authors. The BP treatment reduces the weight of dense station clusters. [Movie](Tohoku_NA_az040_MUSIC_station_weights.mp4) · [Figure](Tohoku_NA_az040_MUSIC_station_weights.pdf)

## BP with ordinary and calibrated P times

![BP with ordinary and calibrated P times · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_BP_slowness.png)

Station corrections change the P delay used to stack each trace at each source grid point. [Movie](Tohoku_NA_az040_BP_slowness.mp4) · [Figure](Tohoku_NA_az040_BP_slowness.pdf)

## MUSIC with ordinary and calibrated P times

![MUSIC with ordinary and calibrated P times · 2011-03-11 M9.1 Tohoku](Tohoku_NA_az040_MUSIC_slowness.png)

MUSIC uses the same corrected P delays to predict the phase at each station at each Fourier frequency. The first-P shifts, station list, weights and analysis windows are held fixed. [Movie](Tohoku_NA_az040_MUSIC_slowness.mp4) · [Figure](Tohoku_NA_az040_MUSIC_slowness.pdf)

[All six earthquakes](../README.md) · [Station selection and alignment](../../../guides/station-selection.md)
