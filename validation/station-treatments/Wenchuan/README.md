# Station selection, weights and travel times at Wenchuan

2008-05-12 M7.9 Wenchuan, China, Europe. Both runs in each panel use the same 634 MCCC-shifted stations and a 2 km grid. From −10 s before origin the movies show a new source map every second. [Station table](Wenchuan_EU_az320_stations.tsv) · [Lobe measurements](Wenchuan_EU_az320_lobes.tsv) · [Settings](Wenchuan_EU_az320_settings.tsv)

## MUSIC trace policy

![Wenchuan, Europe, MUSIC trace policy](Wenchuan_EU_az320_MUSIC_trace_policy.png)

**2008-05-12 Wenchuan, Europe, N=634.** Standard-deviation normalization and equal weights compared with peak-P normalization and density weighting. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with BP and MUSIC trace treatments](Wenchuan_EU_az320_MUSIC_trace_policy.mp4) · [Figure PDF](Wenchuan_EU_az320_MUSIC_trace_policy.pdf)

## BP trace policy

![Wenchuan, Europe, BP trace policy](Wenchuan_EU_az320_BP_trace_policy.png)

**2008-05-12 Wenchuan, Europe, N=634.** Peak-P normalization and density weighting compared with standard-deviation normalization and equal weights. Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with BP and MUSIC trace treatments](Wenchuan_EU_az320_BP_trace_policy.mp4) · [Figure PDF](Wenchuan_EU_az320_BP_trace_policy.pdf)

## Station weights

**Effect of station weighting by N neighbors on MUSIC.**

![Wenchuan, Europe, Station weights](Wenchuan_EU_az320_MUSIC_station_weights.png)

**2008-05-12 Wenchuan, Europe, N=634.** MUSIC keeps its standard-deviation normalization while station weights change from equal to density weighted. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [MUSIC with equal and density-weighted stations](Wenchuan_EU_az320_MUSIC_station_weights.mp4) · [Figure PDF](Wenchuan_EU_az320_MUSIC_station_weights.pdf)

## BP station weights

**Effect of station weighting by N neighbors on second-root BP.**

![Wenchuan, Europe, BP station weights](Wenchuan_EU_az320_BP_station_weights.png)

**2008-05-12 Wenchuan, Europe, N=634.** BP keeps its peak-P normalization while dense station clusters share weight. The MUSIC authors use equal weights. EarthScope BP downweights dense arrays. Here each station receives weight 1/(1 + N neighbors within 250 km). Upper maps integrate the displayed interval. Lower panels show along-track motion and relative strength. [BP with equal and density-weighted stations](Wenchuan_EU_az320_BP_station_weights.mp4) · [Figure PDF](Wenchuan_EU_az320_BP_station_weights.pdf)

## Travel-time calibration

Seven aftershocks and one earlier earthquake returned records at 59–71 of the 72 mainshock stations searched. Only three aftershocks had enough coherent first P arrivals to relocate. Their offsets from the catalog were 3.7–10.0 km. Four locations are needed to test the correction, so this array uses ordinary P times. [Records and locations](../../sebp/README.md#earlier-earthquakes-and-aftershocks)

[All six earthquakes](../README.md) · [Three-method comparison](../../compressive-sensing/events/Wenchuan/README.md) · [Print](../../../pdfs/validation/station-treatments/Wenchuan/README.pdf)
