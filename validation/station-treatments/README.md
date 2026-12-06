# Effects of station weights, normalization and travel-time corrections

The weights and trace selections tested here apply to the P arrays. Each of these six earthquakes also has an independent long-period moment inversion. [Four-method comparison](../../paper/comparisons/README.md#four-methods-on-six-earthquakes)

Choose an earthquake to compare the relative rupture path and timing. Each movie advances one second of source time per frame. The Gorkha European examples are embedded below. All arrays use the same stations within each option pair. [Run these options](../../guides/README.md)

| Earthquake | Array | Stations | Movies |
|---|---|---:|---|
| 2015-04-25 Gorkha | Europe (N=361) | 361 | [MUSIC with MUSIC or BP trace treatment](#music-trace-policy) · [BP with BP or MUSIC trace treatment](#bp-trace-policy) · [Weights](#station-weights) · [Slowness](#aftershock-slowness-correction) |
| [2011-03-11 M9.1 Tohoku, Japan](Tohoku/README.md) | North America (N=395) | 395 | [MUSIC with MUSIC or BP trace treatment](Tohoku/Tohoku_NA_az040_MUSIC_trace_policy.mp4) · [BP with BP or MUSIC trace treatment](Tohoku/Tohoku_NA_az040_BP_trace_policy.mp4) · [MUSIC with equal or density-weighted stations](Tohoku/Tohoku_NA_az040_MUSIC_station_weights.mp4) · [BP with equal or density-weighted stations](Tohoku/Tohoku_NA_az040_BP_station_weights.mp4) · [BP with or without a slowness correction](Tohoku/Tohoku_NA_az040_BP_slowness.mp4) · [MUSIC with or without a slowness correction](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| [2010-02-27 M8.8 Maule, Chile](Maule/README.md) | North America (N=800) | 800 | [MUSIC with MUSIC or BP trace treatment](Maule/Maule_NA_az345_MUSIC_trace_policy.mp4) · [BP with BP or MUSIC trace treatment](Maule/Maule_NA_az345_BP_trace_policy.mp4) · [MUSIC with equal or density-weighted stations](Maule/Maule_NA_az345_MUSIC_station_weights.mp4) · [BP with equal or density-weighted stations](Maule/Maule_NA_az345_BP_station_weights.mp4) |
| [2012-04-11 M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Europe (N=747) | 747 | [MUSIC with MUSIC or BP trace treatment](Wharton/Wharton_EU_az325_MUSIC_trace_policy.mp4) · [BP with BP or MUSIC trace treatment](Wharton/Wharton_EU_az325_BP_trace_policy.mp4) · [MUSIC with equal or density-weighted stations](Wharton/Wharton_EU_az325_MUSIC_station_weights.mp4) · [BP with equal or density-weighted stations](Wharton/Wharton_EU_az325_BP_station_weights.mp4) |
| [2008-05-12 M7.9 Wenchuan, China](Wenchuan/README.md) | Europe (N=634) | 634 | [MUSIC with MUSIC or BP trace treatment](Wenchuan/Wenchuan_EU_az320_MUSIC_trace_policy.mp4) · [BP with BP or MUSIC trace treatment](Wenchuan/Wenchuan_EU_az320_BP_trace_policy.mp4) · [MUSIC with equal or density-weighted stations](Wenchuan/Wenchuan_EU_az320_MUSIC_station_weights.mp4) · [BP with equal or density-weighted stations](Wenchuan/Wenchuan_EU_az320_BP_station_weights.mp4) |
| [2015-09-16 M8.3 Illapel, Chile](Illapel/README.md) | North America (N=707) | 707 | [MUSIC with MUSIC or BP trace treatment](Illapel/Illapel_NA_az345_MUSIC_trace_policy.mp4) · [BP with BP or MUSIC trace treatment](Illapel/Illapel_NA_az345_BP_trace_policy.mp4) · [MUSIC with equal or density-weighted stations](Illapel/Illapel_NA_az345_MUSIC_station_weights.mp4) · [BP with equal or density-weighted stations](Illapel/Illapel_NA_az345_BP_station_weights.mp4) |

## MUSIC trace policy

![Gorkha, Europe, MUSIC trace policy](Gorkha_EU_az315_MUSIC_trace_policy.png)

**2015-04-25 Gorkha, Europe, N=361.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Gorkha_EU_az315_MUSIC_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_trace_policy.pdf)

## BP trace policy

![Gorkha, Europe, BP trace policy](Gorkha_EU_az315_BP_trace_policy.png)

**2015-04-25 Gorkha, Europe, N=361.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Gorkha_EU_az315_BP_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_BP_trace_policy.pdf)

## Station weights

The published MUSIC implementation gives each station equal weight. EarthScope BP downweights clusters using both distance and azimuth. This implementation uses distance alone and gives a station weight of 1/(1 + N), where N is the number of other accepted stations within 250 km. [EarthScope station weights](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L357-L412) · [MUSICBP software](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

**Effect of station weighting by N neighbors on MUSIC.**

![Gorkha, Europe, Station weights](Gorkha_EU_az315_MUSIC_station_weights.png)

**2015-04-25 Gorkha, Europe, N=361.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Gorkha_EU_az315_MUSIC_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Gorkha, Europe, BP station weights](Gorkha_EU_az315_BP_station_weights.png)

**2015-04-25 Gorkha, Europe, N=361.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Gorkha_EU_az315_BP_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_BP_station_weights.pdf)

## Aftershock slowness correction

[Gorkha, Sumatra, Tohoku and Wenchuan comparisons](../sebp/README.md#effect-on-the-mainshock-image)

![Gorkha, Europe, Aftershock slowness correction](Gorkha_EU_az315_BP_slowness.png)

**2015-04-25 Gorkha, Europe, N=361.** The same BP records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with and without slowness calibration](Gorkha_EU_az315_BP_slowness.mp4) · [Figure PDF](Gorkha_EU_az315_BP_slowness.pdf)

## MUSIC slowness correction

At the origin the corrected MUSIC lobe lies 27 km from the hypocenter. The uncorrected lobe lies within 1 km. [Mainshock distances and withheld calibration errors](../sebp/README.md#gorkha-mainshock-and-the-four-calibration-earthquakes)


![Gorkha, Europe, MUSIC slowness correction](Gorkha_EU_az315_MUSIC_slowness.png)

**2015-04-25 Gorkha, Europe, N=361.** The same MUSIC records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with and without slowness calibration](Gorkha_EU_az315_MUSIC_slowness.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_slowness.pdf)

[Independent calibration test](../sebp/README.md) · [Gorkha station measurements](Gorkha_EU_az315_stations.tsv) · [Six earthquakes on common stations](../../paper/comparisons/README.md) · [Print](../../pdfs/validation/station-treatments/README.pdf)
