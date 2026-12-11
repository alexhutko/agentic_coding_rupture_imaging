# Scaling, station weights and travel-time corrections: what does each change?

Each movie compares two choices side by side. The stations, time shifts and map are the same, so only that choice makes a difference.

| Choice | The two versions |
|---|---|
| **Scaling** of the traces | Divide by the early P peak, as in BP here. Or divide by the standard deviation of the first 30 s, as the MUSIC authors do |
| **Station weights** | Less weight in dense clusters, or equal weights |
| **Travel times** | Ordinary iasp91 times, or corrected with nearby earthquakes |

| Date and earthquake | Array | Scaling | Station weights | Travel times |
|---|---|---|---|---|
| [2011-03-11 M9.1 Tohoku](Tohoku/README.md) | North America (N=394) | [BP](Tohoku/Tohoku_NA_az040_BP_trace_policy.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_trace_policy.mp4) | [BP](Tohoku/Tohoku_NA_az040_BP_station_weights.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_station_weights.mp4) | [BP](Tohoku/Tohoku_NA_az040_BP_slowness.mp4) / [MUSIC](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| [2008-05-12 M7.9 Wenchuan](Wenchuan/README.md) | Europe (N=634) | [BP](Wenchuan/Wenchuan_EU_az320_BP_trace_policy.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_trace_policy.mp4) | [BP](Wenchuan/Wenchuan_EU_az320_BP_station_weights.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_station_weights.mp4) | [BP](Wenchuan/Wenchuan_EU_az320_BP_slowness.mp4) / [MUSIC](Wenchuan/Wenchuan_EU_az320_MUSIC_slowness.mp4) |
| [2012-04-11 M8.6 Wharton](Wharton/README.md) | Europe (N=747) | [BP](Wharton/Wharton_EU_az325_BP_trace_policy.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_trace_policy.mp4) | [BP](Wharton/Wharton_EU_az325_BP_station_weights.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_station_weights.mp4) | [BP](Wharton/Wharton_EU_az325_BP_slowness.mp4) / [MUSIC](Wharton/Wharton_EU_az325_MUSIC_slowness.mp4) |
| [2010-02-27 M8.8 Maule](Maule/README.md) | North America (N=800) | [BP](Maule/Maule_NA_az345_BP_trace_policy.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_trace_policy.mp4) | [BP](Maule/Maule_NA_az345_BP_station_weights.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_station_weights.mp4) | [BP](Maule/Maule_NA_az345_BP_slowness.mp4) / [MUSIC](Maule/Maule_NA_az345_MUSIC_slowness.mp4) |
| [2015-09-16 M8.3 Illapel](Illapel/README.md) | North America (N=707) | [BP](Illapel/Illapel_NA_az345_BP_trace_policy.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_trace_policy.mp4) | [BP](Illapel/Illapel_NA_az345_BP_station_weights.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_station_weights.mp4) | [BP](Illapel/Illapel_NA_az345_BP_slowness.mp4) / [MUSIC](Illapel/Illapel_NA_az345_MUSIC_slowness.mp4) |
| [2015-04-25 M7.8 Gorkha](Gorkha/README.md) | Europe (N=361) | [BP](Gorkha_EU_az315_BP_trace_policy.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_trace_policy.mp4) | [BP](Gorkha_EU_az315_BP_station_weights.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_station_weights.mp4) | [BP](Gorkha_EU_az315_BP_slowness.mp4) / [MUSIC](Gorkha_EU_az315_MUSIC_slowness.mp4) |

## Station weights

Here each station has the weight 1/(1 + N), where N is the number of other accepted stations within 250 km. [EarthScope's BP](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L357-L412) uses both distance and azimuth. The [MUSIC authors](https://github.com/lsmeng/MUSICBP) weight all stations equally.

## Aftershock slowness correction

![Tohoku with BP, before and after the correction](Tohoku/Tohoku_NA_az040_BP_slowness.png)

*2011 M9.1 Tohoku, North America (394 stations). Left: ordinary P times. Right: corrected with nearby earthquakes.* [Movie](Tohoku/Tohoku_NA_az040_BP_slowness.mp4)

## MUSIC slowness correction

![Tohoku with MUSIC, before and after the correction](Tohoku/Tohoku_NA_az040_MUSIC_slowness.png)

*The same for MUSIC. The correction changes the phase that is expected at each station.* [Movie](Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4)

**A correction can also make things worse.** For Gorkha from Europe, it moves the start of the rupture away from the hypocenter. [Does the correction help?](../sebp/README.md)

[BP guide](../../guides/backprojection.md) · [MUSIC guide](../../guides/music.md) · [Six earthquakes](../../paper/comparisons/README.md) · [Print this page](../../pdfs/validation/station-treatments/README.pdf)
