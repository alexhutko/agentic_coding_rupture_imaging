# Additional calibration earthquakes

**Do more nearby earthquakes make the location corrections better?** This test adds earthquakes from the five years before and two years after each mainshock, up to M6.7 where needed. The programs normally try 12. The catalog positions of these earthquakes have errors of their own, and the largest ones are not points.

Six mainshocks were tested, each with two arrays. Every nearby earthquake was left out once: the correction was made from the others, and the corrected position of the one left out was compared with its catalog epicenter.

![Location errors for each earthquake, array and method](withheld_location_errors.png)

Third-root BP and MUSIC locate each nearby earthquake from its first P wave, at its catalog depth. Three corrections were compared:

- **Station times:** the predicted P time of every station is changed before the mainshock is imaged.
- **One map shift:** all sources move by the same distance. The length and speed of the rupture stay the same.
- **Local shifts:** the shift changes along the rupture. Length and speed can change too.

 [Slowness-enhanced backprojection, Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

## Locations and mainshock rupture

- **2015-04-25 M7.8 Gorkha** · [Europe (N=361)](Gorkha/EU_az315/README.md) / [Australia (N=48)](Gorkha/AU_az130/README.md)
- **2008-05-12 M7.9 Wenchuan** · [Europe (N=634)](Wenchuan/EU_az320/README.md) / [Alaska (N=101)](Wenchuan/AK_az020/README.md)
- **2010-01-12 M7.0 Haiti** · [Europe (N=317)](Haiti/EU_az045/README.md) / [Alaska (N=88)](Haiti/AK_az320/README.md)
- **2011-03-11 M9.1 Tohoku** · [Europe (N=618)](Tohoku/EU_az330/README.md) / [N. America (N=394)](Tohoku/NA_az040/README.md)
- **2002-11-03 M7.9 Denali** · [Europe (N=213)](Denali/EU_az020/README.md) / [N. America (N=111)](Denali/NA_az110/README.md)
- **2025-03-28 M7.7 Mandalay** · [Europe (N=1354)](Mandalay/EU_az320/README.md) / [Alaska (N=232)](Mandalay/AK_az040/README.md)

## Earthquake spacing

![Withheld earthquake errors for two spatial smoothing lengths](calibration_earthquake_density.png)

The smoothing distance hardly matters. BP: median errors of 9.2 and 9.2 km at 50 and 100 km, from 27 earthquakes tested both ways. MUSIC: 7.6 and 8.1 km, from 26. Where nearby earthquakes are few, they say little about how the correction changes along the rupture.

**How local shifts are made.** The shift at a point is the average of the shifts of nearby earthquakes, and closer ones count more. At least three must lie within the smoothing distance of 50 or 100 km. An earthquake is set aside if its shift differs from those of its three nearest neighbors by more than 10 km and by much more than is typical (the median plus three scaled median absolute deviations). This needs six or more earthquakes. The earthquake that was left out has no part in any of these choices. A shift can come from the structure along the path, from a complex source, or from an error in the catalog.

[Station travel-time correction](../../sebp/README.md) · [Earthquake-by-earthquake measurements](withheld_summary.tsv) · [50 and 100 km tests](smoothing_lengths.tsv)

## Three corrections on the same withheld earthquakes

![Epicentral errors on identical held-out earthquakes for BP and MUSIC](same_earthquake_errors.png)

**All three corrections work about equally well.** For Tohoku from Europe (N=618), 17 earthquakes could be tested with all three. BP was off by 25.5 km without a correction, 10.0 km with station times, 10.1 km with one map shift and 9.4 km with local shifts (medians). For Haiti, Denali and Mandalay, no earthquake could be tested with all three on one array. Their array pages show the corrections that could be measured. [Full-size figure](same_earthquake_errors.pdf) · [Measurements](same_earthquake_errors.tsv)

For Tohoku, the test also selected up to six additional earthquakes in each of three 60 km circles along the coast. Their centers are the hypocenter and points 100 km north-northeast and south-southwest. The selection used catalog magnitudes and locations only. [Sampling areas and origins](Tohoku/calibration_patches.tsv)

![Spacing of Tohoku calibration earthquakes before and after adding nearby events](Tohoku/earthquake_spacing.png)

[Independent distances for each earthquake](Tohoku/earthquake_spacing.tsv) · [Full-size figure](Tohoku/earthquake_spacing.pdf)

[The original 12-candidate comparison](../README.md)
