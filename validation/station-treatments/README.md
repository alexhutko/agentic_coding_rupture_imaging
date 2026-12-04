# Effects of station weights, normalization and travel-time corrections

The weights and trace selections tested here apply to the P arrays. Each of these six earthquakes also has an independent long-period moment inversion. [Four-method comparison](../../paper/comparisons/README.md#four-methods-on-six-earthquakes)

Choose an earthquake to compare the relative rupture path and timing. Each movie advances one second of source time per frame. The Gorkha European examples are embedded below. All arrays use the same stations within each option pair. [Run these options](../../guides/README.md)

| Earthquake | Array | Stations | Movies |
|---|---|---:|---|
| Gorkha | Europe | 361 | [MUSIC policy](#music-trace-policy) · [BP policy](#bp-trace-policy) · [Weights](#station-weights) · [Slowness](#aftershock-slowness-correction) |
| [2011 M9.1 Tohoku, Japan](Tohoku/README.md) | North America | 395 | [MUSIC trace policy](Tohoku/Tohoku_NA_az040_MUSIC_trace_policy.mp4) · [BP trace policy](Tohoku/Tohoku_NA_az040_BP_trace_policy.mp4) · [Station weights](Tohoku/Tohoku_NA_az040_MUSIC_station_weights.mp4) · [BP station weights](Tohoku/Tohoku_NA_az040_BP_station_weights.mp4) · [Aftershock slowness correction](Tohoku/Tohoku_NA_az040_BP_slowness.mp4) · [MUSIC slowness correction](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| [2010 M8.8 Maule, Chile](Maule/README.md) | North America | 800 | [MUSIC trace policy](Maule/Maule_NA_az345_MUSIC_trace_policy.mp4) · [BP trace policy](Maule/Maule_NA_az345_BP_trace_policy.mp4) · [Station weights](Maule/Maule_NA_az345_MUSIC_station_weights.mp4) · [BP station weights](Maule/Maule_NA_az345_BP_station_weights.mp4) |
| [2012 M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Europe | 747 | [MUSIC trace policy](Wharton/Wharton_EU_az325_MUSIC_trace_policy.mp4) · [BP trace policy](Wharton/Wharton_EU_az325_BP_trace_policy.mp4) · [Station weights](Wharton/Wharton_EU_az325_MUSIC_station_weights.mp4) · [BP station weights](Wharton/Wharton_EU_az325_BP_station_weights.mp4) |
| [2008 M7.9 Wenchuan, China](Wenchuan/README.md) | Europe | 634 | [MUSIC trace policy](Wenchuan/Wenchuan_EU_az320_MUSIC_trace_policy.mp4) · [BP trace policy](Wenchuan/Wenchuan_EU_az320_BP_trace_policy.mp4) · [Station weights](Wenchuan/Wenchuan_EU_az320_MUSIC_station_weights.mp4) · [BP station weights](Wenchuan/Wenchuan_EU_az320_BP_station_weights.mp4) |
| [2015 M8.3 Illapel, Chile](Illapel/README.md) | North America | 707 | [MUSIC trace policy](Illapel/Illapel_NA_az345_MUSIC_trace_policy.mp4) · [BP trace policy](Illapel/Illapel_NA_az345_BP_trace_policy.mp4) · [Station weights](Illapel/Illapel_NA_az345_MUSIC_station_weights.mp4) · [BP station weights](Illapel/Illapel_NA_az345_BP_station_weights.mp4) |

## MUSIC trace policy

![Gorkha, Europe, MUSIC trace policy](Gorkha_EU_az315_MUSIC_trace_policy.png)

**Gorkha, Europe, N stations = 361.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_MUSIC_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_trace_policy.pdf)

## BP trace policy

![Gorkha, Europe, BP trace policy](Gorkha_EU_az315_BP_trace_policy.png)

**Gorkha, Europe, N stations = 361.** Peak-P normalization and density weights compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_BP_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_BP_trace_policy.pdf)

## Station weights

![Gorkha, Europe, Station weights](Gorkha_EU_az315_MUSIC_station_weights.png)

**Gorkha, Europe, N stations = 361.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_MUSIC_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_station_weights.pdf)

## BP station weights

![Gorkha, Europe, BP station weights](Gorkha_EU_az315_BP_station_weights.png)

**Gorkha, Europe, N stations = 361.** BP keeps its peak-P normalization while dense station clusters share weight. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_BP_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_BP_station_weights.pdf)

## Aftershock slowness correction

![Gorkha, Europe, Aftershock slowness correction](Gorkha_EU_az315_BP_slowness.png)

**Gorkha, Europe, N stations = 361.** The same BP records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_BP_slowness.mp4) · [Figure PDF](Gorkha_EU_az315_BP_slowness.pdf)

## MUSIC slowness correction

![Gorkha, Europe, MUSIC slowness correction](Gorkha_EU_az315_MUSIC_slowness.png)

**Gorkha, Europe, N stations = 361.** The same MUSIC records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [One-second movie](Gorkha_EU_az315_MUSIC_slowness.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_slowness.pdf)

[Independent calibration test](../sebp/README.md) · [Gorkha station measurements](Gorkha_EU_az315_stations.tsv) · [Six earthquakes on common stations](../../paper/comparisons/README.md) · [Print](../../pdfs/validation/station-treatments/README.pdf)
