# Imaging coherent P waves with MUSIC

MUSIC tracks the position of coherent P radiation. Allow about 13–17 s for the cached 46-station Vanuatu example.

**Method and code.** The Python calculation follows Schmidt’s MUSIC estimator and the teleseismic implementation of Meng, Inbal and Ampuero. Lingsen Meng, Han Bao and Tian Feng distribute the MATLAB MUSICBP code and example records. Our Python implementation uses NumPy/SciPy for spectral analysis and matrix operations and applies the published fixed reference window. [Schmidt (1986)](https://doi.org/10.1109/TAP.1986.1143830) · [Meng et al. (2011)](https://doi.org/10.1029/2011GL048118) · [Reference window](https://doi.org/10.5047/eps.2012.05.010) · [Authors’ MATLAB code](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

| Measurement | Fast | Full | Data after origin |
|---|---:|---:|---|
| MUSIC, Vanuatu | 13 s | 17 s | through about +15 min |

The two-CPU Vanuatu times include reading cached waveforms, alignment, imaging, figures and movie with ordinary P travel times. A historical download adds about 5 min in a broad federated search. Full may also search for calibration events. [Measured times and recording windows](../validation/timing/method_wall_time.tsv) · [Choose a method](README.md)

MUSIC estimates where the observed phase differences between stations best fit P waves from a point on the source grid. It is useful for following the rupture path and separating coherent sources in different time windows. The height of its peak has no calibration in slip or seismic moment. At Tohoku the earliest coherent P radiation dominates MUSIC even though BP power peaks much later. [Observed and synthetic timing tests](../validation/music-timing/README.md) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

The paired catalog uses the same signed first-P correlation cutoff for MUSIC and BP. It is 0.55 on regional arrays and 0.45 on the low-frequency global array. The six-event CS comparison uses 0.55 throughout. Each result publishes the accepted stations and their correlations. [First-P selection](../validation/passband-selection/README.md)

**Comparison settings.** Full is the default. The three P methods use the same accepted vertical traces. After signed first-P correlation and SNR screening, we retain the better correlated station when two are within **10 km**. The default trace treatment divides by the early P peak and assigns each station weight **1/(1 + N)**, where N counts other retained stations within **250 km**. A slowness correction is used when a calibration passes the independent location test for that earthquake, array and band. The event settings give the correction actually used. Explicit comparisons with published methods retain the authors’ stated choices. [Station selection](station-selection.md)

## Run MUSIC for an earthquake

```sh
run_rupture_imaging --method MUSIC --example --preset fast
run_rupture_imaging --method MUSIC --example --preset full
```

Fast uses a 4 km source grid and ordinary P times. Full uses a 2 km grid and tests whether nearby earthquakes support slowness corrections. Both write one map per second, the station map, MCCC-shifted P arrivals, the rupture summary, an array-response figure and a movie. Replace `--example` with `--event Wenchuan` to search all available arrays. With `--method compare`, BP, MUSIC and CS use the same seismograms, shifts, weights and travel times. [Installation and measured runtimes](README.md) · [Six-earthquake comparison](../paper/comparisons/README.md)

## Reference windows and apparent source migration

Each station contributes the same part of its seismogram throughout a spatial scan. This fixed P window suppresses the apparent motion sometimes called *swimming*. In a stationary-source test on the Tohoku geometry, a conventional beam with moving windows migrated 24 km. Both fixed-window images retained the prescribed position. We convert the center of the aligned P window to source time separately at each grid point by subtracting its mean differential P travel time. [Measured positions](../validation/music-solver/Tohoku_stationary_pulse_reference_windows.tsv) · [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010) · [Authors’ MUSICBP code](https://github.com/lsmeng/MUSICBP/blob/master/code/runteleBPmusic.m)

## Common stations and weights

The paired runs start with BP’s MCCC shifts and reject traces with poor signed first-P correlations in the imaging band. This additional check is part of this comparison workflow. The MUSIC estimator itself does not impose a universal CCC cutoff. Use `--trace-policy music` for first-30-s standard-deviation normalization and equal station weights. Use `--trace-policy bp` for early-P peak normalization and lower weights in dense clusters. Override only the weights with `--station-weights equal` or `density`. [Same-station examples and rupture movies](../validation/station-treatments/README.md) · [P arrivals before and after alignment](../validation/music-reference/palu-mccc/README.md)

## Aftershock calibration with SEBP

Meng’s group distributes an SEBP branch. Nearby earthquakes at known locations constrain horizontal travel-time gradients across the mainshock rupture. The same station corrections can be applied to BP and MUSIC. Use the full preset and `--calibrators prior` to use only earthquakes preceding the mainshock. [Calibration figure and withheld-event results](../validation/sebp/README.md) · [Authors’ SEBP branch](https://github.com/lsmeng/MUSICBP/tree/SEBP) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

## Implementation

The Python solver follows the published MUSICBP method. For each frequency it estimates a signal subspace from the station spectra and scans the source grid for phases that fit that subspace. The production comparison uses rank one. For mixed or spatially extended radiation, inspect competing lobes, the array response and a second array before assigning a rupture velocity. Palu is a useful alignment test. Tohoku and Gorkha provide published comparisons on independent arrays. [Original solver comparisons](../validation/music-solver/README.md) · [Two-array P records and maps](../validation/music-arrays/README.md) · [Source code](../codes/music.py) · [Print](../pdfs/guides/music.pdf)
