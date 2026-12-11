# 2008-05-12 Wenchuan, China, M7.9

Both P arrays follow northeastward rupture at about 3 km/s. Long waves support one source, 31 s after the origin time, 96 km northeast of the hypocenter (grade C). [Four-method figure and movie](../../../../paper/comparisons/Wenchuan/README.md#four-methods) · [Long-period moment tensors](../../../../guides/multi-cmt/events/2008_05_12_M7.9_Wenchuan_usp000g650/README.md)

Alaska (N=102, 0.2–0.6 Hz) has 51 shared source times. Speeds are 2.81 / 2.65 / 2.69 km/s in BP / MUSIC / CS order. Europe (N=611, 0.3–1 Hz) has 49 shared source times. Speeds are 2.76 / 2.90 / 3.01 km/s in BP / MUSIC / CS order.

![Wenchuan, accepted stations and aligned P arrivals](Wenchuan_station_arrays_and_P.png)

**Stations and MCCC-shifted P seismograms.** Each panel samples the accepted station correlations from low to high. The numbers are signed correlations with the stack of the other stations in the band shown. Shading marks the correlation window. The same traces enter all three images. [Figure PDF](Wenchuan_station_arrays_and_P.pdf) · [Recording networks](../../../../catalog_results/2008/2008_05_12_M7.9_Wenchuan_usp000g650/README.md)

## Migration measured on the same source times

Distances are the 10th to 90th percentiles of positions projected along the indicated direction. Read the three values as third-root BP / MUSIC / CS. A dash indicates insufficient coverage or an unresolved velocity. Neighboring one-second images share waveform samples.

| Array and band | N stations | Shared times | Time after origin (s) | Span, BP / MUSIC / CS (km) | Speed, BP / MUSIC / CS (km/s) |
|---|---:|---:|---:|---|---|
| Alaska, 0.2–0.6 Hz | 102 | 51 | 16–100 | 191 / 167 / 165 | 2.81 / 2.65 / 2.69 |
| Europe, 0.3–1 Hz | 611 | 49 | 10–63 | 125 / 131 / 141 | 2.76 / 2.90 / 3.01 |

## Alaska (N=102), 0.2–0.6 Hz

![Wenchuan, Alaska, 0.2–0.6 Hz, rupture extent and migration](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.png)

**2008-05-12 Wenchuan, Alaska (N=102).** Maps show the time-integrated radiation at 20%, 50% and 80% of each method’s peak. Circles locate isolated bursts. The lower panels compare distance along the indicated direction and relative peak strength from ten seconds before origin. [Map and time histories](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.pdf) · [Rupture migration from BP, MUSIC and CS](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.mp4) · [Aligned P seismograms](AK_az020/HF/Wenchuan_station_arrays_and_P.png) · [Accepted stations, shifts, CCC and SNR](AK_az020/HF/stations.tsv) · [Rejected stations](AK_az020/HF/rejected_stations.tsv) · [Positions and strength](AK_az020/HF/track.tsv) · [Settings](AK_az020/HF/settings.tsv)

[Extent](AK_az020/HF/extent.tsv) · [Velocity](AK_az020/HF/migration.tsv) · [Grid coverage](AK_az020/HF/coverage.tsv) · [CS coefficients](AK_az020/HF/sources.tsv) · [Withheld-station error](AK_az020/HF/withheld.tsv)

## Europe (N=611), 0.3–1 Hz

![Wenchuan, Europe, 0.3–1 Hz, rupture extent and migration](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.png)

**2008-05-12 Wenchuan, Europe (N=611).** Maps show the time-integrated radiation at 20%, 50% and 80% of each method’s peak. Circles locate isolated bursts. The lower panels compare distance along the indicated direction and relative peak strength from ten seconds before origin. [Map and time histories](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.pdf) · [Rupture migration from BP, MUSIC and CS](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.mp4) · [Aligned P seismograms](EU_az320/HF/Wenchuan_station_arrays_and_P.png) · [Accepted stations, shifts, CCC and SNR](EU_az320/HF/stations.tsv) · [Rejected stations](EU_az320/HF/rejected_stations.tsv) · [Positions and strength](EU_az320/HF/track.tsv) · [Settings](EU_az320/HF/settings.tsv)

[Extent](EU_az320/HF/extent.tsv) · [Velocity](EU_az320/HF/migration.tsv) · [Grid coverage](EU_az320/HF/coverage.tsv) · [CS coefficients](EU_az320/HF/sources.tsv) · [Withheld-station error](EU_az320/HF/withheld.tsv)

## Frequency and damping tests

**2008-05-12 Wenchuan, Alaska (N=102).** Wider regional band, 0.3–1 Hz. [Map and time histories](AK_az020/wide/Wenchuan_AK_az020_wide_rupture.pdf) · [Rupture migration from BP, MUSIC and CS](AK_az020/wide/Wenchuan_AK_az020_wide_rupture.mp4) · [Aligned P seismograms](AK_az020/wide/Wenchuan_station_arrays_and_P.png) · [Accepted stations, shifts, CCC and SNR](AK_az020/wide/stations.tsv) · [Rejected stations](AK_az020/wide/rejected_stations.tsv) · [Positions and strength](AK_az020/wide/track.tsv) · [Settings](AK_az020/wide/settings.tsv)


**2008-05-12 Wenchuan, Europe (N=611).** Reduced CS damping (0.4), 0.3–1 Hz. On the same 611 stations, reducing damping from 0.6 to 0.4 times the station count changes the CS speed from 3.02 to 2.96 km/s. The number of times with an isolated source in all three methods rises from 48 to 55. [Default damping](EU_az320/HF/migration.tsv) · [Reduced damping](EU_az320/HF-lambda04/migration.tsv) · [Map and time histories](EU_az320/HF-lambda04/Wenchuan_EU_az320_HF-lambda04_rupture.pdf) · [Rupture migration from BP, MUSIC and CS](EU_az320/HF-lambda04/Wenchuan_EU_az320_HF-lambda04_rupture.mp4) · [Aligned P seismograms](EU_az320/HF-lambda04/Wenchuan_station_arrays_and_P.png) · [Accepted stations, shifts, CCC and SNR](EU_az320/HF-lambda04/stations.tsv) · [Rejected stations](EU_az320/HF-lambda04/rejected_stations.tsv) · [Positions and strength](EU_az320/HF-lambda04/track.tsv) · [Settings](EU_az320/HF-lambda04/settings.tsv)


[Six-earthquake comparison](../../README.md) · [Print this page](../../../../pdfs/validation/compressive-sensing/events/Wenchuan/README.pdf)
