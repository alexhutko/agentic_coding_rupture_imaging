# Reference earthquake results

All nine development earthquakes have observed direct-P backprojections. Each array has its own station ledger, observed waveforms, source-time table, resolution experiment, figures and printed waveform atlas. The catalog has 392 additional production earthquakes. These results are the reference series used to judge the method.

| Earthquake | Array images | Strongest source in the first array listed |
|---|---|---|
| [Maule, Chile](2010_02_27_M8.8_Maule_official20100227063411530_30/README.md) | NA, GSN, AZ000, AZ045, AZ225 | 91.0 s, 98.0 km east, 210.0 km north |
| [Tohoku, Japan](2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md) | EU, NA, GSN, AZ135 | 70.0 s, -58.0 km east, 84.0 km north |
| [Wenchuan, China](2008_05_12_M7.9_Wenchuan_usp000g650/README.md) | EU, AU, NA, AZ090 | 56.5 s, 100.0 km east, 94.0 km north |
| [Palu, Indonesia](2018_09_28_M7.5_Palu_us1000h3p4/README.md) | AU | 9.0 s, 2.0 km east, -16.0 km north |
| [Sumatra–Andaman](2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/README.md) | AU, EU | 406.0 s, -292.0 km east, 812.0 km north |
| [Wharton Basin, Indian Ocean](2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20/README.md) | AU | 27.5 s, 28.0 km east, -20.0 km north |
| [Illapel, Chile](2015_09_16_M8.3_Illapel_us20003k7a/README.md) | NA | 26.0 s, 52.0 km east, 28.0 km north |
| [Elbistan, Türkiye](2023_02_06_M7.5_Elbistan_Turkiye_us6000jlqa/README.md) | AF, AK, JP | 19.0 s, -114.0 km east, -22.0 km north |
| [Mandalay, Myanmar](2025_03_28_M7.7_Mandalay_Myanmar_us7000pn9s/README.md) | AU | 50.0 s, -2.0 km east, -218.0 km north |

Searches counted all epoch-matched vertical BHZ and HHZ channels from 30° through 90°. Each earthquake page lists counts in eight azimuthal sectors and which sectors contributed observed data. The first regional waveforms came from previously staged public raw bulk responses. Some of those original requests selected only BHZ. Five additional sector acquisitions requested both bands before waveform QC. More sectors remain available for testing.

[How the beam is calculated](../guides/source-tracking.md) · [Direct comparisons and CPU timings](../validation/fine-grid/README.md) · [Current questions](../Current_sticking_points.md)

## Reading the full power fields

Every array includes the entire observed power field and both injected pulses under `power-grids/`. Files are gzip-compressed plain text. The header gives east and north coordinates and the full map size. Each source time begins a two-dimensional matrix. Multiply integers by 0.0001 to get power relative to the strongest cell in the array’s own full space–time cube. The value −1 marks an unavailable trial. Missing masks and every stored value were checked against the floating-point calculation after decompressing each file. The checksum manifest records the maximum rounding error for every time block. The peak tables and competing-lobe measurements retain higher precision.

Each array also has a competing-peaks table. It gives the next strongest separate local maximum at least one measured half-power width from the primary. This diagnostic keeps an edge flag and the ratio of the two powers. At 51 s the Wenchuan European 2 km grid has two interior maxima 197 km apart with a power ratio of 0.9967.
