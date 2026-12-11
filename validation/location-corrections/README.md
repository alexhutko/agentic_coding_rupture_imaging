# Three ways to correct positions with nearby earthquakes

| Correction | Can it change the length or speed of a rupture? |
|---|---|
| **P time at each station** (SEBP) | Yes |
| **Shift of the whole map** | No. It only moves the rupture |
| **A shift that changes across the map** | Yes |

Six mainshocks were tested, with two arrays each. Each nearby earthquake was left out once, then located with the correction from the others. Its catalog position is the check.

![Errors of the positions for each earthquake, array and correction](withheld_location_errors.png)

**No correction wins everywhere.** The program uses the P-time correction, and only where it passes its own test. [When it is used](../sebp/README.md#when-is-a-correction-used)

**Are there enough nearby earthquakes for a detailed map?** No. For Tohoku, 30 were tried. Europe could locate 13 of them and North America 11. None had three others within 100 km. [Figure](calibration_earthquake_density.png) · [Distances for Tohoku](Tohoku/additional_recordings/earthquake_spacing.tsv)

## Each mainshock

- **2015-04-25 M7.8 Gorkha** · [Europe (N=361)](Gorkha/EU_az315/README.md) / [Australia (N=48)](Gorkha/AU_az130/README.md)
- **2008-05-12 M7.9 Wenchuan** · [Europe (N=634)](Wenchuan/EU_az320/README.md) / [Alaska (N=101)](Wenchuan/AK_az020/README.md)
- **2010-01-12 M7.0 Haiti** · [Europe (N=317)](Haiti/EU_az045/README.md) / [Alaska (N=88)](Haiti/AK_az320/README.md)
- **2011-03-11 M9.1 Tohoku** · [Europe (N=618)](Tohoku/EU_az330/README.md) / [N. America (N=394)](Tohoku/NA_az040/README.md)
- **2002-11-03 M7.9 Denali** · [Europe (N=213)](Denali/EU_az020/README.md) / [N. America (N=111)](Denali/NA_az110/README.md)
- **2025-03-28 M7.7 Mandalay** · [Europe (N=1354)](Mandalay/EU_az320/README.md) / [Alaska (N=232)](Mandalay/AK_az040/README.md)

More earthquakes: [Maule](Maule/NA_az345/README.md) · [Wharton](Wharton/EU_az325/README.md) · [Illapel](Illapel/NA_az345/README.md) · [A wider search](extended/README.md)

[All measurements](withheld_summary.tsv) · [Smoothing over 50 and 100 km](smoothing_lengths.tsv) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)
