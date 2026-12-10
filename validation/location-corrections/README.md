# Correcting rupture locations with nearby earthquakes

**In short:** This test compared three ways to correct source locations: correcting the P time at each station, shifting the whole map, and shifting each part of the map differently. A shift of the whole map cannot change the length or speed of a rupture. The other two can.

Each of the six mainshocks was tested with two arrays. Each calibration earthquake was removed in turn before fitting the corrections or identifying unusual locations. Its catalog epicenter provides an independent check.

![Location errors for each earthquake, array and method](withheld_location_errors.png)

Third-root BP and MUSIC image the first P from each nearby earthquake at its catalog depth. The station travel-time correction changes the predicted arrival at each station before the mainshock is imaged. A single map shift translates all ordinary source locations equally. A smoothed map lets the translation change along the rupture. A single shift preserves rupture extent and speed exactly. A spatially varying correction can change both. [Slowness-enhanced backprojection, Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

The default search used 12 candidate earthquakes for each mainshock and up to 100 stations per small earthquake. The mainshock station list is unchanged. Fewer than eight coherent P arrivals or a first-P image at the search boundary excludes a small earthquake.

## Locations and mainshock rupture

- **2015-04-25 M7.8 Gorkha** · [Europe (N=361)](Gorkha/EU_az315/README.md) / [Australia (N=48)](Gorkha/AU_az130/README.md)
- **2008-05-12 M7.9 Wenchuan** · [Europe (N=634)](Wenchuan/EU_az320/README.md) / [Alaska (N=101)](Wenchuan/AK_az020/README.md)
- **2010-01-12 M7.0 Haiti** · [Europe (N=317)](Haiti/EU_az045/README.md) / [Alaska (N=88)](Haiti/AK_az320/README.md)
- **2011-03-11 M9.1 Tohoku** · [Europe (N=618)](Tohoku/EU_az330/README.md) / [N. America (N=394)](Tohoku/NA_az040/README.md)
- **2002-11-03 M7.9 Denali** · [Europe (N=213)](Denali/EU_az020/README.md) / [N. America (N=111)](Denali/NA_az110/README.md)
- **2025-03-28 M7.7 Mandalay** · [Europe (N=1354)](Mandalay/EU_az320/README.md) / [Alaska (N=232)](Mandalay/AK_az040/README.md)

## Earthquake spacing

![Withheld earthquake errors for two spatial smoothing lengths](calibration_earthquake_density.png)

BP had 1 paired tests, with median errors of 2.1 and 2.3 km at 50 and 100 km. MUSIC had no withheld locations supported at both distances. The plotted errors measure agreement with the catalog. A sparse array of calibration earthquakes gives little evidence about how path corrections vary along the rupture.

For Tohoku the test checked records from 18 additional earthquakes. The European array located 13 of the 30 earthquakes tested, and North America located 11. When each was withheld, none had three others within 100 km. [Distance to the third earthquake](Tohoku/additional_recordings/earthquake_spacing.png) · [Individual distances](Tohoku/additional_recordings/earthquake_spacing.tsv)

The local map averages apparent-to-catalog displacement vectors with Gaussian weights. At least three other earthquakes must lie within the smoothing distance. The 50 or 100 km distance is chosen on the training earthquakes alone. With six or more training events, a vector is flagged if its disagreement with its three nearest neighbors exceeds both 10 km and the median disagreement plus three scaled median absolute deviations. The held-out earthquake never influences that decision. Measured offsets can include path structure, source complexity and catalog error.

[Station travel-time correction](../sebp/README.md) · [Earthquake-by-earthquake measurements](withheld_summary.tsv) · [50 and 100 km tests](smoothing_lengths.tsv)

· [Additional Maule calibration](Maule/NA_az345/README.md)
· [Additional Wharton calibration](Wharton/EU_az325/README.md)
· [Additional Illapel calibration](Illapel/NA_az345/README.md)

[Additional recorded earthquakes and the wider calibration search](extended/README.md)
