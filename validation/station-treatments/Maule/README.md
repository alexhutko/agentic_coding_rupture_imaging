# Station selection, weights and travel times at Maule

2010-02-27 M8.8 Maule, Chile, North America. Both runs in each panel use the same 800 MCCC-shifted stations and a 2 km grid. From −10 s before origin the movies show a new source map every second. [Station table](Maule_NA_az345_stations.tsv) · [Lobe measurements](Maule_NA_az345_lobes.tsv) · [Settings](Maule_NA_az345_settings.tsv)

## MUSIC trace policy

![Maule, North America, MUSIC trace policy](Maule_NA_az345_MUSIC_trace_policy.png)

**2010-02-27 Maule, North America, N=800.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Maule_NA_az345_MUSIC_trace_policy.mp4) · [Figure PDF](Maule_NA_az345_MUSIC_trace_policy.pdf)

## BP trace policy

![Maule, North America, BP trace policy](Maule_NA_az345_BP_trace_policy.png)

**2010-02-27 Maule, North America, N=800.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Maule_NA_az345_BP_trace_policy.mp4) · [Figure PDF](Maule_NA_az345_BP_trace_policy.pdf)

## Station weights

**Effect of station weighting by N neighbors on MUSIC.**

![Maule, North America, Station weights](Maule_NA_az345_MUSIC_station_weights.png)

**2010-02-27 Maule, North America, N=800.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Maule_NA_az345_MUSIC_station_weights.mp4) · [Figure PDF](Maule_NA_az345_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Maule, North America, BP station weights](Maule_NA_az345_BP_station_weights.png)

**2010-02-27 Maule, North America, N=800.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Maule_NA_az345_BP_station_weights.mp4) · [Figure PDF](Maule_NA_az345_BP_station_weights.pdf)

## Travel-time calibration

Withheld locations do not establish an improvement. Ordinary P times were used.

[All six earthquakes](../README.md) · [Three-method comparison](../../compressive-sensing/events/Maule/README.md) · [Print](../../../pdfs/validation/station-treatments/Maule/README.pdf)
