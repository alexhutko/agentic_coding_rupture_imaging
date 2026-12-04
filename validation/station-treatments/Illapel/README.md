# Station selection, weights and travel times at Illapel

2015-09-16 M8.3 Illapel, Chile, North America. Both runs in each panel use the same 707 MCCC-shifted stations and a 2 km grid. From −10 s before origin the movies show a new source map every second. [Station table](Illapel_NA_az345_stations.tsv) · [Lobe measurements](Illapel_NA_az345_lobes.tsv) · [Settings](Illapel_NA_az345_settings.tsv)

## MUSIC trace policy

![Illapel, North America, MUSIC trace policy](Illapel_NA_az345_MUSIC_trace_policy.png)

**2015-09-16 Illapel, North America, N=707.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Illapel_NA_az345_MUSIC_trace_policy.mp4) · [Figure PDF](Illapel_NA_az345_MUSIC_trace_policy.pdf)

## BP trace policy

![Illapel, North America, BP trace policy](Illapel_NA_az345_BP_trace_policy.png)

**2015-09-16 Illapel, North America, N=707.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Illapel_NA_az345_BP_trace_policy.mp4) · [Figure PDF](Illapel_NA_az345_BP_trace_policy.pdf)

## Station weights

**Effect of station weighting by N neighbors on MUSIC.**

![Illapel, North America, Station weights](Illapel_NA_az345_MUSIC_station_weights.png)

**2015-09-16 Illapel, North America, N=707.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Illapel_NA_az345_MUSIC_station_weights.mp4) · [Figure PDF](Illapel_NA_az345_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Illapel, North America, BP station weights](Illapel_NA_az345_BP_station_weights.png)

**2015-09-16 Illapel, North America, N=707.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Illapel_NA_az345_BP_station_weights.mp4) · [Figure PDF](Illapel_NA_az345_BP_station_weights.pdf)

## Travel-time calibration

Usable relative P times for 3 of 8 measured aftershocks. Four usable locations are needed to test the correction. Ordinary P times were used.

[All six earthquakes](../README.md) · [Three-method comparison](../../compressive-sensing/events/Illapel/README.md) · [Print](../../../pdfs/validation/station-treatments/Illapel/README.pdf)
