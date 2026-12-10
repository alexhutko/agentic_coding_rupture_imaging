# Which CS rupture locations repeat on independent stations?

**In short:** CS always finds sources, even in poor data. To see which are real, this test splits each array into two halves and asks whether both find the source in the same place. Good arrays mostly agree. Denali from the Pacific, with ten stations, never does.

Each test divides the accepted stations into two geographically interleaved sets. Both use the published P shifts and polarities, frequency band, source grid and travel times. A reproducible location requires a compact, interior peak in both halves at the same second. Their separation must fall inside the full array’s half-power point-source contour.

![CS source locations on independent station halves](Independent_station_halves_CS_tracks.png)

| Earthquake and array | Stations in halves | Active seconds | Both peaks isolated | Agree within footprint | Median separation when both isolated |
|---|---:|---:|---:|---:|---:|
| [2002-11-03 Denali · Asia (azimuth 305°)](../../catalog_comparisons/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/full/README.md) | 53 + 52 | 59 | 31 | 20 | 15 km |
| [2002-11-03 Denali · Europe (azimuth 20°)](../../catalog_comparisons/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/full/README.md) | 107 + 106 | 36 | 9 | 6 | 16 km |
| [2002-11-03 Denali · North America (azimuth 110°)](../../catalog_comparisons/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/full/README.md) | 56 + 55 | 55 | 12 | 10 | 8 km |
| [2002-11-03 Denali · Pacific (azimuth 215°)](../../catalog_comparisons/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/full/README.md) | 5 + 5 | 147 | 17 | 0 | 283 km |
| [2026-06-07 Kablalan · West Asia (azimuth 308°)](../../catalog_comparisons/2026/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/full/README.md) | 27 + 26 | 90 | 22 | 8 | 167 km |
| [2015-09-16 Illapel · North America (azimuth 350°)](../../catalog_comparisons/2015/2015_09_16_M7.0_Illapel_Chile_us20003k7w/full/README.md) | 15 + 14 | 27 | 10 | 5 | 18 km |
| [2018-09-28 Palu · Australia (azimuth 135°)](../../catalog_comparisons/2018/2018_09_28_M7.5_Palu_us1000h3p4/full/README.md) | 11 + 10 | 66 | 0 | 0 | — |
| [2004-12-26 Sumatra–Andaman · Europe (azimuth 325°)](../../catalog_comparisons/2004/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/full/README.md) | 120 + 119 | 16 | 10 | 10 | 7 km |
| [2011-03-11 Tohoku · North America (azimuth 40°)](../../catalog_comparisons/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/full/README.md) | 197 + 197 | 111 | 37 | 37 | 7 km |
| [2008-05-12 Wenchuan · Alaska (azimuth 20°)](../../catalog_comparisons/2008/2008_05_12_M7.9_Wenchuan_usp000g650/full/README.md) | 51 + 50 | 65 | 11 | 9 | 18 km |
| [2008-05-12 Wenchuan · Europe (azimuth 320°)](../../catalog_comparisons/2008/2008_05_12_M7.9_Wenchuan_usp000g650/full/README.md) | 317 + 317 | 58 | 20 | 20 | 3 km |

The Denali Pacific station halves contain 5 and 5 stations. At 17 seconds both locate an isolated peak. At 0 of those seconds the positions agree within the point-source footprint. The median separation is 283 km.

For Tohoku recorded in North America, 37 of 37 jointly isolated seconds agree, with a median separation of 7 km. Wenchuan recorded in Europe gives agreement in 20 of 20 jointly isolated seconds. These numbers support those parts of the track. They do not establish the rupture extent during the remaining seconds.

**Reading the table.** A small count in the fourth column means the two station sets seldom resolve a peak at the same time. A large drop between the fourth and fifth columns means both produce compact peaks, but place them in different locations. A broad footprint makes agreement easier. Contour clipping, array size and the time interval with repeatable locations matter when interpreting a rupture velocity.

Use the other arrays, the original seismograms and the point-source response alongside this check. A source can radiate preferentially toward one array. A low score flags the result for review. It does not remove the array from the catalog.

[BP, MUSIC and CS measurements by array](station_splits.tsv) · [Full-size figure](Independent_station_halves_CS_tracks.pdf)
