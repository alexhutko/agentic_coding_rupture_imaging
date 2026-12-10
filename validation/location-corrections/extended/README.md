# Additional calibration earthquakes

This retrospective check adds previously recorded earthquakes and, where necessary, larger earthquakes up to M6.7 from the five years before and two years after a mainshock. The default search still attempts 12 events. Additional catalog earthquakes tested here have finite location errors and the largest can have a finite rupture length.

Each of the six mainshocks was tested with two arrays. Each calibration earthquake was removed in turn before fitting the corrections or identifying unusual locations. Its catalog epicenter provides an independent check.

![Location errors for each earthquake, array and method](withheld_location_errors.png)

Third-root BP and MUSIC image the first P from each nearby earthquake at its catalog depth. The station travel-time correction changes the predicted arrival at each station before the mainshock is imaged. A single map shift translates all ordinary source locations equally. A smoothed map lets the translation change along the rupture. A single shift preserves rupture extent and speed exactly. A spatially varying correction can change both. [Slowness-enhanced backprojection, Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

## Locations and mainshock rupture

- **2015-04-25 M7.8 Gorkha** · [Europe (N=361)](Gorkha/EU_az315/README.md) / [Australia (N=48)](Gorkha/AU_az130/README.md)
- **2008-05-12 M7.9 Wenchuan** · [Europe (N=634)](Wenchuan/EU_az320/README.md) / [Alaska (N=101)](Wenchuan/AK_az020/README.md)
- **2010-01-12 M7.0 Haiti** · [Europe (N=317)](Haiti/EU_az045/README.md) / [Alaska (N=88)](Haiti/AK_az320/README.md)
- **2011-03-11 M9.1 Tohoku** · [Europe (N=618)](Tohoku/EU_az330/README.md) / [N. America (N=394)](Tohoku/NA_az040/README.md)
- **2002-11-03 M7.9 Denali** · [Europe (N=213)](Denali/EU_az020/README.md) / [N. America (N=111)](Denali/NA_az110/README.md)
- **2025-03-28 M7.7 Mandalay** · [Europe (N=1354)](Mandalay/EU_az320/README.md) / [Alaska (N=232)](Mandalay/AK_az040/README.md)

## Earthquake spacing

![Withheld earthquake errors for two spatial smoothing lengths](calibration_earthquake_density.png)

BP had 27 paired tests, with median errors of 9.2 and 9.2 km at 50 and 100 km. MUSIC had 26 paired tests, with median errors of 7.6 and 8.1 km at 50 and 100 km. The plotted errors measure agreement with the catalog. A sparse array of calibration earthquakes gives little evidence about how path corrections vary along the rupture.

The local map averages apparent-to-catalog displacement vectors with Gaussian weights. At least three other earthquakes must lie within the smoothing distance. The 50 or 100 km distance is chosen on the training earthquakes alone. With six or more training events, a vector is flagged if its disagreement with its three nearest neighbors exceeds both 10 km and the median disagreement plus three scaled median absolute deviations. The held-out earthquake never influences that decision. Measured offsets can include path structure, source complexity and catalog error.

[Station travel-time correction](../../sebp/README.md) · [Earthquake-by-earthquake measurements](withheld_summary.tsv) · [50 and 100 km tests](smoothing_lengths.tsv)

## Three corrections on the same withheld earthquakes

![Epicentral errors on identical held-out earthquakes for BP and MUSIC](same_earthquake_errors.png)

For Tohoku, Europe (N=618), 17 withheld BP earthquakes supported all three corrections. Median epicentral errors were 25.5 km with ordinary P times, 10.0 km with station-specific times, 10.1 km with one map shift and 9.4 km with local shifts. Haiti, Denali and Mandalay had no withheld earthquake with all three corrections on the same array. Their array pages show the corrections that could be measured. [Full-size figure](same_earthquake_errors.pdf) · [Measurements](same_earthquake_errors.tsv)

For Tohoku, the test also selected up to six additional earthquakes in each of three 60 km circles along the coast. Their centers are the hypocenter and points 100 km north-northeast and south-southwest. The selection used catalog magnitudes and locations only. [Sampling areas and origins](Tohoku/calibration_patches.tsv)

![Spacing of Tohoku calibration earthquakes before and after adding nearby events](Tohoku/earthquake_spacing.png)

[Independent distances for each earthquake](Tohoku/earthquake_spacing.tsv) · [Full-size figure](Tohoku/earthquake_spacing.pdf)

[The original 12-candidate comparison](../README.md)
