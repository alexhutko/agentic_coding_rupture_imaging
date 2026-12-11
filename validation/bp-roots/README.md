# Which stacking root for BP: 1, 2 or 3?

**The catalog uses the third root (N = 3).** It weakens pulses that only part of the array sees. Strong pulses keep their time and place.

Before stacking, the Nth root of each sample is taken and its sign kept. The stack is then raised to the power N again. N = 1 is an ordinary mean. [Muirhead and Datt (1976)](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x)

![Peak amplitude through time for N = 1, 2 and 3, for nine earthquakes](Reference_Haiti_Venezuela_peak_amplitudes.png)

*Each curve is divided by its own maximum. Stations, weights and shifts are the same.* [Print version](Reference_Haiti_Venezuela_peak_amplitudes.pdf)

**Examples**

- **Wharton Basin, from Europe:** a second pulse comes at 101 s with every root. Compared with the first pulse, its amplitude is 0.82 with N = 1, 0.63 with N = 2 and 0.52 with N = 3.
- **Haiti, from Europe:** N = 2 and N = 3 agree in the same second, but the farthest sources differ by 39 km. So the length of a rupture depends more on the root than the strongest pulses do.

## Second and third root compared

| Earthquake | Array (stations) | Seconds with one clear source, N=2 / 3 | Seconds in common | Typical shift (km) | Farthest sources from the epicenter, N=2 / 3 (km) | All three roots |
|---|---|---:|---:|---:|---:|---|
| 2008-05-12 Wenchuan | Europe (azimuth 320°) (634) | 79 / 72 | 68 | 2.8 | 240.2 / 228.6 | [Maps & curves](catalog/2008/2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.pdf) · [Movie](catalog/2008/2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.mp4) |
| 2010-02-27 Maule | North America (azimuth 345°) (800) | 60 / 60 | 45 | 4.0 | 280.4 / 265.0 | [Maps & curves](catalog/2010/2010_02_27_M8.8_Maule_official20100227063411530_30/NA_az345/2010_02_27_M8.8_Maule_official20100227063411530_30_NA_az345_BP_roots.pdf) · [Movie](catalog/2010/2010_02_27_M8.8_Maule_official20100227063411530_30/NA_az345/2010_02_27_M8.8_Maule_official20100227063411530_30_NA_az345_BP_roots.mp4) |
| 2011-03-11 Tohoku | North America (azimuth 40°) (394) | 90 / 102 | 85 | 4.0 | 247.1 / 242.0 | [Maps & curves](catalog/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.pdf) · [Movie](catalog/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.mp4) |
| 2012-04-11 Wharton Basin | Europe (azimuth 325°) (747) | 38 / 41 | 32 | 2.0 | 207.3 / 218.2 | [Maps & curves](catalog/2012/2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20/EU_az325/2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20_EU_az325_BP_roots.pdf) · [Movie](catalog/2012/2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20/EU_az325/2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20_EU_az325_BP_roots.mp4) |
| 2015-04-25 Gorkha | Europe (azimuth 315°) (361) | 21 / 27 | 21 | 0.0 | 112.8 / 113.8 | [Maps & curves](catalog/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/EU_az315/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_EU_az315_BP_roots.pdf) · [Movie](catalog/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/EU_az315/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_EU_az315_BP_roots.mp4) |
| 2015-09-16 Illapel | North America (azimuth 345°) (707) | 43 / 45 | 41 | 0.0 | 121.7 / 113.6 | [Maps & curves](catalog/2015/2015_09_16_M8.3_Illapel_us20003k7a/NA_az345/2015_09_16_M8.3_Illapel_us20003k7a_NA_az345_BP_roots.pdf) · [Movie](catalog/2015/2015_09_16_M8.3_Illapel_us20003k7a/NA_az345/2015_09_16_M8.3_Illapel_us20003k7a_NA_az345_BP_roots.mp4) |
| 2010-01-12 Haiti | Europe (azimuth 45°) (317) | 18 / 17 | 16 | 0.0 | 79.2 / 40.0 | [Maps & curves](catalog/2010/2010_01_12_M7.0_Leogane_Haiti_usp000h60h/EU_az045/2010_01_12_M7.0_Leogane_Haiti_usp000h60h_EU_az045_BP_roots.pdf) · [Movie](catalog/2010/2010_01_12_M7.0_Leogane_Haiti_usp000h60h/EU_az045/2010_01_12_M7.0_Leogane_Haiti_usp000h60h_EU_az045_BP_roots.mp4) |
| 2026-06-24 San Felipe, Venezuela | Europe (azimuth 35°) (545) | 19 / 17 | 17 | 2.0 | 99.6 / 101.6 | [Maps & curves](catalog/2026/2026_06_24_M7.2_San_Felipe_Venezuela_us6000t7zc/EU_az035/2026_06_24_M7.2_San_Felipe_Venezuela_us6000t7zc_EU_az035_BP_roots.pdf) · [Movie](catalog/2026/2026_06_24_M7.2_San_Felipe_Venezuela_us6000t7zc/EU_az035/2026_06_24_M7.2_San_Felipe_Venezuela_us6000t7zc_EU_az035_BP_roots.mp4) |
| 2026-06-24 Catia La Mar, Venezuela | North America (azimuth 0°) (35) | 29 / 30 | 27 | 4.0 | 100.8 / 99.3 | [Maps & curves](catalog/2026/2026_06_24_M7.5_Catia_La_Mar_Venezuela_us6000t7zp/NA_az000/2026_06_24_M7.5_Catia_La_Mar_Venezuela_us6000t7zp_NA_az000_BP_roots.pdf) · [Movie](catalog/2026/2026_06_24_M7.5_Catia_La_Mar_Venezuela_us6000t7zp/NA_az000/2026_06_24_M7.5_Catia_La_Mar_Venezuela_us6000t7zp_NA_az000_BP_roots.mp4) |

*Farthest sources: 95% of the clear sources are closer than this. Shifts use only the seconds in common.* [All arrays of these earthquakes](stacking_root_measurements.tsv)

The two Venezuela earthquakes are 32 s apart. A late pulse after the first one can belong to the second.

## More arrays

| Earthquake and array | Stations | Integrated power, rupture migration and peak amplitude |
|---|---:|---|
| 2002-11-03 M7.9 Denali · Pacific | 10 | [Figure](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.png) · [PDF](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.pdf) · [Movie](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.mp4) · [Peak measurements](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.tsv) |
| 2008-05-12 M7.9 Wenchuan · Alaska | 101 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.png) · [PDF](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.pdf) · [Movie](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.mp4) · [Peak measurements](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.tsv) |
| 2008-05-12 M7.9 Wenchuan · Europe | 634 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.png) · [PDF](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.pdf) · [Movie](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.mp4) · [Peak measurements](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.tsv) |
| 2026-06-07 M7.8 Kablalan · West Asia | 53 | [Figure](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.png) · [PDF](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.pdf) · [Movie](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.mp4) · [Peak measurements](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.tsv) |
| 2004-12-26 M9.1 Sumatra–Andaman · Europe | 239 | [Figure](2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/EU_az325/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30_EU_az325_BP_roots.png) · [PDF](2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/EU_az325/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30_EU_az325_BP_roots.pdf) · [Movie](2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/EU_az325/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30_EU_az325_BP_roots.mp4) · [Peak measurements](2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/EU_az325/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30_EU_az325_BP_roots.tsv) |
| 2011-03-11 M9.1 Tohoku · North America | 395 | [Figure](2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.png) · [PDF](2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.pdf) · [Movie](2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.mp4) · [Peak measurements](2011_03_11_M9.1_Tohoku_official20110311054624120_30/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_BP_roots.tsv) |

The top maps show the power summed over the rupture. Below are the distance from the epicenter and the peak amplitude through time.

[All earthquakes and arrays](catalog/README.md) · [BP guide](../../guides/backprojection.md)
