# 2015-04-25 M7.8 Gorkha · Australian stations

**In short:** The first Gorkha images had no Australian stations, because all 49 were in requests that we gave up on too early. Waiting longer recovered up to 71 stations. This test led to the present [download rules](../../guides/data-acquisition.md).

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

## Australian P seismograms and rupture images

The extended request returned 67 AU records and 16 from other networks. Of these, 81 passed the SNR and continuity checks, 78 had coherent P arrivals, and 47 continental stations remained after 10 km thinning. The broader Australian array retained 48. The two station sets overlap.

![Continental Australia, 47 accepted stations](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/AU_az134/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az134_stations_and_P.png)

[BP, MUSIC and CS on the 47 continental stations](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/AU_az134/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az134_comparison.mp4) · [Velocity](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/AU_az134/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_AU_az134_comparison_velocity.mp4) · [Five arrays, time-integrated ruptures and station coverage](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/README.md) · [Recording networks](../../catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/networks.tsv)
