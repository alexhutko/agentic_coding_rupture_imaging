# Station selection, weights and travel times at Wharton

2012-04-11 M8.6 Wharton Basin, Indian Ocean, Europe. Both runs in each panel use the same 747 MCCC-shifted stations and a 2 km grid. From −10 s before origin the movies show a new source map every second. [Station table](Wharton_EU_az325_stations.tsv) · [Lobe measurements](Wharton_EU_az325_lobes.tsv) · [Settings](Wharton_EU_az325_settings.tsv)

## MUSIC trace policy

![Wharton, Europe, MUSIC trace policy](Wharton_EU_az325_MUSIC_trace_policy.png)

**2012-04-11 Wharton, Europe, N=747.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Wharton_EU_az325_MUSIC_trace_policy.mp4) · [Figure PDF](Wharton_EU_az325_MUSIC_trace_policy.pdf)

## BP trace policy

![Wharton, Europe, BP trace policy](Wharton_EU_az325_BP_trace_policy.png)

**2012-04-11 Wharton, Europe, N=747.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Wharton_EU_az325_BP_trace_policy.mp4) · [Figure PDF](Wharton_EU_az325_BP_trace_policy.pdf)

## Station weights

**Effect of station weighting by N neighbors on MUSIC.**

![Wharton, Europe, Station weights](Wharton_EU_az325_MUSIC_station_weights.png)

**2012-04-11 Wharton, Europe, N=747.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Wharton_EU_az325_MUSIC_station_weights.mp4) · [Figure PDF](Wharton_EU_az325_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Wharton, Europe, BP station weights](Wharton_EU_az325_BP_station_weights.png)

**2012-04-11 Wharton, Europe, N=747.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Wharton_EU_az325_BP_station_weights.mp4) · [Figure PDF](Wharton_EU_az325_BP_station_weights.pdf)

## Travel-time calibration

Two of eight nearby earthquakes gave usable locations. Both preceded the mainshock. Four locations are needed to test the correction, so this array uses ordinary P times. [Counts and location errors](../../sebp/README.md#earlier-earthquakes-and-aftershocks)

[All six earthquakes](../README.md) · [Three-method comparison](../../compressive-sensing/events/Wharton/README.md) · [Print](../../../pdfs/validation/station-treatments/Wharton/README.pdf)
