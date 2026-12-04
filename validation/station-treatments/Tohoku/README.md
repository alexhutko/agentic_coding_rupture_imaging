# Station selection, weights and travel times at Tohoku

2011-03-11 M9.1 Tohoku, Japan, North America. Both runs in each panel use the same 395 MCCC-shifted stations and a 2 km grid. From −10 s before origin the movies show a new source map every second. [Station table](Tohoku_NA_az040_stations.tsv) · [Lobe measurements](Tohoku_NA_az040_lobes.tsv) · [Settings](Tohoku_NA_az040_settings.tsv)

## MUSIC trace policy

![Tohoku, North America, MUSIC trace policy](Tohoku_NA_az040_MUSIC_trace_policy.png)

**2011-03-11 Tohoku, North America, N=395.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Tohoku_NA_az040_MUSIC_trace_policy.mp4) · [Figure PDF](Tohoku_NA_az040_MUSIC_trace_policy.pdf)

## BP trace policy

![Tohoku, North America, BP trace policy](Tohoku_NA_az040_BP_trace_policy.png)

**2011-03-11 Tohoku, North America, N=395.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Tohoku_NA_az040_BP_trace_policy.mp4) · [Figure PDF](Tohoku_NA_az040_BP_trace_policy.pdf)

## Station weights

**Effect of station weighting by N neighbors on MUSIC.**

![Tohoku, North America, Station weights](Tohoku_NA_az040_MUSIC_station_weights.png)

**2011-03-11 Tohoku, North America, N=395.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Tohoku_NA_az040_MUSIC_station_weights.mp4) · [Figure PDF](Tohoku_NA_az040_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Tohoku, North America, BP station weights](Tohoku_NA_az040_BP_station_weights.png)

**2011-03-11 Tohoku, North America, N=395.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Tohoku_NA_az040_BP_station_weights.mp4) · [Figure PDF](Tohoku_NA_az040_BP_station_weights.pdf)

## Aftershock slowness correction

![Tohoku, North America, Aftershock slowness correction](Tohoku_NA_az040_BP_slowness.png)

**2011-03-11 Tohoku, North America, N=395.** The same BP records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with and without slowness calibration](Tohoku_NA_az040_BP_slowness.mp4) · [Figure PDF](Tohoku_NA_az040_BP_slowness.pdf)

## MUSIC slowness correction

![Tohoku, North America, MUSIC slowness correction](Tohoku_NA_az040_MUSIC_slowness.png)

**2011-03-11 Tohoku, North America, N=395.** The same MUSIC records use ordinary or calibrated P times. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with and without slowness calibration](Tohoku_NA_az040_MUSIC_slowness.mp4) · [Figure PDF](Tohoku_NA_az040_MUSIC_slowness.pdf)

[All six earthquakes](../README.md) · [Three-method comparison](../../compressive-sensing/events/Tohoku/README.md) · [Print](../../../pdfs/validation/station-treatments/Tohoku/README.pdf)
