# How completely was each array downloaded?

Each imaged array has a window of candidate stations: the array's source azimuth ±25° at 30°–90° distance, the II, IU and IC stations for the global low-frequency array, or 1,500 km around central Alaska. For every candidate station the table gives the download outcome:

- **received**: a usable P record is on disk
- **no data**: the data center answered that it has no data for every channel
- **provider error**: requested, but the data center failed or was closed for that earthquake
- **never requested**: the earthquake's download time ran out before the station was requested

1,840 arrays from 395 earthquakes were checked. Across them, 320,378 candidate stations were received, 157,524 had no data, 224,074 had provider errors and 302,770 were never requested. **708 arrays in 173 earthquakes** have more than 5% of their candidates never requested. Those earthquakes are listed in [Current_sticking_points.md](../../Current_sticking_points.md) and are re-downloaded with the time-limit resume described in the [download guide](../../guides/data-acquisition.md).

[Every array](array_completeness.tsv)

| Earthquake | Array | Candidates | Never requested |
|---|---|---:|---:|
| 2009_08_09_M7.1_Yama_Japan_usp000h04j | AK_az030 | 1,450 | 1,430 (99%) |
| 2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj | AK_az315 | 1,119 | 1,037 (93%) |
| 2009_08_09_M7.1_Yama_Japan_usp000h04j | EU_az325 | 1,067 | 986 (92%) |
| 2025_07_20_M7.4_Eastern_Kamchatka_Russia_us7000qdyl | NA_az050 | 2,785 | 2,543 (91%) |
| 2012_09_30_M7.3_San_Agustin_Colombia_usp000jta1 | NA_az000 | 1,040 | 931 (90%) |
| 2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60 | NA_az050 | 2,814 | 2,513 (89%) |
| 2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj | EU_az020 | 625 | 555 (89%) |
| 2013_01_05_M7.5_Edna_Bay_Alaska_ak0138esnzr | NA_az095 | 1,191 | 1,055 (89%) |
| 2020_07_22_M7.8_Perryville_Alaska_us7000asvb | NA_az100 | 1,679 | 1,487 (89%) |
| 2012_10_28_M7.8_Prince_Rupert_Canada_usp000juhz | CAR_az109 | 1,125 | 991 (88%) |
| 2020_03_25_M7.5_Severo_Kurilsk_Russia_us70008fi4 | AK_az050 | 2,338 | 2,046 (88%) |
| 2012_10_28_M7.8_Prince_Rupert_Canada_usp000juhz | NA_az095 | 995 | 870 (87%) |
| 2024_01_01_M7.5_Noto_Peninsula_Japan_us6000m0xl | AK_az030 | 2,127 | 1,850 (87%) |
| 2025_09_18_M7.8_Petropavlovsk_Kamchatsky_Russia_us7000qx2g | NA_az050 | 2,814 | 2,439 (87%) |
| 2020_02_13_M7.0_Kurilsk_Russia_us70007pa9 | AK_az040 | 2,459 | 2,126 (86%) |
| 2025_12_08_M7.6_Aomori_Prefecture_Japan_us6000rtdt | AK_az035 | 2,954 | 2,551 (86%) |
| 2021_02_13_M7.1_Namie_Japan_us6000dher | AK_az035 | 2,142 | 1,847 (86%) |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | NA_az080 | 1,476 | 1,258 (85%) |
| 2025_09_13_M7.4_Petropavlovsk_Kamchatsky_Russia_us7000qvw5 | NA_az050 | 2,824 | 2,404 (85%) |
| 2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm | NA_az105 | 1,490 | 1,267 (85%) |
| 2014_10_09_M7.0_Southern_East_Pacific_Rise_usb000sk6k | CAR_az046 | 901 | 765 (85%) |
| 2014_10_09_M7.0_Southern_East_Pacific_Rise_usb000sk6k | SA_az040 | 1,222 | 1,033 (84%) |
| 2020_10_19_M7.6_Sand_Point_Alaska_us6000c9hg | NA_az080 | 1,595 | 1,347 (84%) |
| 2021_08_14_M7.2_Nippes_Haiti_us6000f65h | SA_az160 | 307 | 257 (84%) |
| 2026_06_24_M7.2_San_Felipe_Venezuela_us6000t7zc | AK_az320 | 2,979 | 2,472 (83%) |
| 2024_08_17_M7.0_Petropavlovsk_Kamchatsky_Russia_us7000n7n8 | NA_az050 | 2,704 | 2,239 (83%) |
| 2014_04_03_M7.7_Iquique_Chile_usc000p27i | CAR_az359 | 1,349 | 1,114 (83%) |
| 2021_03_20_M7.0_Ishinomaki_Japan_us7000dl6y | AK_az030 | 1,759 | 1,428 (81%) |
| 2020_03_25_M7.5_Severo_Kurilsk_Russia_us70008fi4 | AS_az245 | 174 | 141 (81%) |
| 2013_08_30_M7.0_Atka_Alaska_usb000jdt7 | NA_az070 | 2,075 | 1,675 (81%) |
| 2018_01_23_M7.9_Chiniak_Alaska_us2000cmy3 | CAR_az095 | 1,323 | 1,065 (80%) |
| 2020_10_19_M7.6_Sand_Point_Alaska_us6000c9hg | NA_az100 | 1,650 | 1,325 (80%) |
| 2023_07_16_M7.2_Sand_Point_Alaska_us7000kg30 | NA_az090 | 2,196 | 1,757 (80%) |
| 2025_12_06_M7.0_Hubbard_Glacier_us6000rsy1 | CAR_az106 | 1,407 | 1,126 (80%) |
| 2024_07_19_M7.4_San_Pedro_de_Atacama_Chile_us7000n05d | NA_az350 | 1,960 | 1,563 (80%) |
| 2013_02_06_M7.0_Lata_Solomon_Islands_usc000f1ts | NEC_az340 | 156 | 124 (80%) |
| 2018_01_23_M7.9_Chiniak_Alaska_us2000cmy3 | NA_az125 | 676 | 536 (79%) |
| 2025_12_06_M7.0_Hubbard_Glacier_us6000rsy1 | NA_az100 | 1,369 | 1,086 (79%) |
| 2018_01_23_M7.9_Chiniak_Alaska_us2000cmy3 | NA_az085 | 1,272 | 1,006 (79%) |
| 2018_12_20_M7.3_Ust_Kamchatsk_Staryy_Russia_us2000ivfw | NA_az055 | 2,072 | 1,632 (79%) |
| … 668 more in the table | | | |
