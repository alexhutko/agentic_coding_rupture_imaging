# Effects of station weights, normalization and travel-time corrections

**In short:** What do station weights, trace scaling and travel-time corrections do to an image? Each link below compares two choices with everything else the same: same stations, same time shifts, same map.

Each earthquake has the same six comparisons. BP uses a signed third-root stack (N=3). MUSIC measures cross-spectral coherence. It has no stacking-root parameter. Both methods use the same accepted, MCCC-shifted P seismograms and a 2 km source grid. [BP method](../../guides/backprojection.md) · [MUSIC method](../../guides/music.md)

| Date and earthquake | Array | Trace treatment | Station weights | Station travel times |
|---|---|---|---|---|
| [2011-03-11 M9.1 Tohoku](Tohoku/README.md) | North America (N=394) | [BP](Tohoku/Tohoku_NA_az040_BP_trace_policy.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_trace_policy.mp4) | [BP](Tohoku/Tohoku_NA_az040_BP_station_weights.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_station_weights.mp4) | [BP](Tohoku/Tohoku_NA_az040_BP_slowness.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| [2008-05-12 M7.9 Wenchuan](Wenchuan/README.md) | Europe (N=634) | [BP](Wenchuan/Wenchuan_EU_az320_BP_trace_policy.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_trace_policy.mp4) | [BP](Wenchuan/Wenchuan_EU_az320_BP_station_weights.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_station_weights.mp4) | [BP](Wenchuan/Wenchuan_EU_az320_BP_slowness.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_slowness.mp4) |
| [2012-04-11 M8.6 Wharton](Wharton/README.md) | Europe (N=747) | [BP](Wharton/Wharton_EU_az325_BP_trace_policy.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_trace_policy.mp4) | [BP](Wharton/Wharton_EU_az325_BP_station_weights.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_station_weights.mp4) | [BP](Wharton/Wharton_EU_az325_BP_slowness.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_slowness.mp4) |
| [2010-02-27 M8.8 Maule](Maule/README.md) | North America (N=800) | [BP](Maule/Maule_NA_az345_BP_trace_policy.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_trace_policy.mp4) | [BP](Maule/Maule_NA_az345_BP_station_weights.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_station_weights.mp4) | [BP](Maule/Maule_NA_az345_BP_slowness.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_slowness.mp4) |
| [2015-09-16 M8.3 Illapel](Illapel/README.md) | North America (N=707) | [BP](Illapel/Illapel_NA_az345_BP_trace_policy.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_trace_policy.mp4) | [BP](Illapel/Illapel_NA_az345_BP_station_weights.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_station_weights.mp4) | [BP](Illapel/Illapel_NA_az345_BP_slowness.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_slowness.mp4) |
| [2015-04-25 M7.8 Gorkha](Gorkha/README.md) | Europe (N=361) | [BP](Gorkha_EU_az315_BP_trace_policy.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_trace_policy.mp4) | [BP](Gorkha_EU_az315_BP_station_weights.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_station_weights.mp4) | [BP](Gorkha_EU_az315_BP_slowness.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_slowness.mp4) |

## Station weights

EarthScope BP downweights clusters using station separation and azimuth. This implementation uses **inter-station distance alone**. Each accepted station receives weight 1/(1 + N other accepted stations within 250 km). The original MUSIC implementation gives all stations equal weight. These tests hold trace normalization fixed while changing the weights. [EarthScope station weighting](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L357-L412) · [Meng and colleagues’ MUSIC code](https://github.com/lsmeng/MUSICBP)

## Aftershock slowness correction

![Tohoku BP before and after calibration](Tohoku/Tohoku_NA_az040_BP_slowness.png)

**2011-03-11 M9.1 Tohoku, North America (N=394).** The figure compares ordinary and calibrated P times on the same mainshock records. Earlier earthquakes and aftershocks supply independently known locations. Their apparent locations in the array image determine a time correction and two horizontal gradients for each station. BP changes the delay applied to each trace at each grid point. [BP movie](Tohoku/Tohoku_NA_az040_BP_slowness.mp4) · [Independent earthquake tests](../sebp/README.md)

## MUSIC slowness correction

![Tohoku MUSIC before and after calibration](Tohoku/Tohoku_NA_az040_MUSIC_slowness.png)

**Tohoku, North America (N=394).** MUSIC uses a station’s corrected travel time to calculate its expected phase at every analysis frequency and candidate source location. The cross-spectral data are identical in both panels. Changing the expected phases can move the peak relative to the hypocenter. [MUSIC movie](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4)

Gorkha was an application in the original slowness-enhanced backprojection study. On the European array used here calibration moves the early MUSIC peak farther from the mainshock hypocenter. A mainshock onset and independently located calibration earthquakes test different things. [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034) · [Gorkha mainshock and withheld earthquakes](../sebp/README.md#gorkha-mainshock-and-the-four-calibration-earthquakes)

[All correction tests](../sebp/README.md) · [Six earthquakes on common stations](../../paper/comparisons/README.md) · [Print](../../pdfs/validation/station-treatments/README.pdf)
