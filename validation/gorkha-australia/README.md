# 2015-04-25 M7.8 Gorkha · Australian stations

The original event log contains 49 AU station requests. All 49 were in requests that timed out waiting for EarthScope to send waveform data. The original catalog run returned no Australian records. A later search recovered 16 full records from other networks in Australia. Fifteen passed the SNR screen and 13 passed first-P selection.

A new EarthScope-first test requested one minute around P for 119 BHZ and HHZ channels at 98 AU stations at 30°–90°. The live IU.MAJO control returned its known waveform before each experiment. FDSN metadata alone do not show which channel returned the earthquake. [Australian National Seismograph Network](https://www.fdsn.org/networks/detail/AU/) · [AusPass archive guidance for AU](https://www.auspass.edu.au/xwiki/bin/view/Data/AusPass%20Data/)

| Connect / idle read / request deadline | AU stations returning P | Returned BHZ | Returned HHZ |
|---|---:|---:|---:|
| 10 / 20 / 40 s | 43 | 43 | 0 |
| 20 / 40 / 80 s | 71 | 71 | 0 |
| 30 / 60 / 120 s | 59 | 59 | 0 |

Longer read limits recovered additional stations. The 280 s event budget also mattered: the 3× trial reached it before visiting every channel. These historical requests reused the same earthquake minute. The three-day weekly survey uses distinct assignments to reduce archive-cache bias.

![Australian records returned for Gorkha](Gorkha_Australia_waveform_downloads.png)

[Waveform outcomes by channel](AU_one_minute_waveforms.tsv) · [Full-size map](Gorkha_Australia_waveform_downloads.pdf)

## Initial 13-station image

The original Australian image uses ordinary iasp91 P times and the same 13 stations for BP, MUSIC and CS at 0.25–1 Hz. The mean array azimuth is 133°.
![All Gorkha arrays including Australia](Gorkha_including_Australia_station_arrays.png)

![Australian stations and aligned P records](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_stations_and_P.png)

[BP rupture and velocity](backprojection/Gorkha_fig3_velocity_AU_az133.378.pdf) · [BP point-source response](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_BP_fig4_resolution.pdf) · [BP time and peak locations](backprojection/Gorkha_AU_az133.378_PeakAmps.txt)

[BP](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_BP_fig2_summary.pdf) · [MUSIC](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_MUSIC_fig2_summary.pdf) · [CS](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_CS_fig2_summary.pdf) · [Matched station list](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_stations.tsv)

[Maps](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_comparison.mp4) · [Maps and velocity](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_comparison_velocity.mp4) · [Zoom](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_comparison_zoom.mp4) · [Zoom and velocity](matched/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az133.378_comparison_zoom_velocity.mp4)

[Methods and citations](../../guides/README.md) · [Original event and all arrays](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/README.md)

**Recording networks.** G, II, IU, S1. [FDSN dataset credits](networks.tsv)
