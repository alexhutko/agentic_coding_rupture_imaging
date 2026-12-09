# How completely was each array downloaded?

Each imaged array has a window of candidate stations: the array's source azimuth ±25° at 30°–90° distance, the II, IU and IC stations for the global low-frequency array, or 1,500 km around central Alaska. For every candidate station the table gives the download outcome:

- **received**: a usable P record is on disk
- **no data**: the data center answered that it has no data for every channel
- **provider error**: the data center failed, or was skipped after three failures before this station was requested
- **never requested**: the download stopped before the station was requested

1,840 arrays from 395 earthquakes were checked. Counting a station once for each array that includes it, 612,827 candidates were received, 283,267 had no data, 102,340 had provider errors and 3,972 were never requested. **16 arrays in 4 earthquakes** have more than 5% of their candidates never requested, and **497 arrays in 249 earthquakes** lost more than 5% to data-center failures. [Open problems](../../Current_sticking_points.md) · [Download guide](../../guides/data-acquisition.md)

Before 202 earthquakes were downloaded again on December 9, 2026, 708 arrays in 173 earthquakes had more than 5% of their candidates never requested.

[Every array](array_completeness.tsv)

| Earthquake | Array | Candidates | Never requested |
|---|---|---:|---:|
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | AF_az260 | 193 | 142 (74%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | JK_az039 | 278 | 199 (72%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | NEC_az035 | 269 | 185 (69%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | EU_az325 | 1,404 | 930 (66%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | WA_az313 | 1,331 | 880 (66%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | AU_az130 | 174 | 75 (43%) |
| 2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb | GLOBAL_LF | 68 | 21 (31%) |
| 2025_12_08_M7.6_Aomori_Prefecture_Japan_us6000rtdt | WA_az312 | 3,265 | 396 (12%) |
| 2025_12_08_M7.6_Aomori_Prefecture_Japan_us6000rtdt | EU_az325 | 3,418 | 396 (12%) |
| 2014_06_23_M7.9_Rat_Islands_Aleutian_Islands_Alaska_usc000rki5 | EU_az350 | 2,015 | 203 (10%) |
| 2014_06_23_M7.9_Rat_Islands_Aleutian_Islands_Alaska_usc000rki5 | NA_az065 | 2,254 | 198 (9%) |
| 2016_01_30_M7.2_Milkovo_Russia_us20004vvx | SEA_az232 | 191 | 16 (8%) |
| 2016_01_30_M7.2_Milkovo_Russia_us20004vvx | AU_az160 | 33 | 2 (6%) |
| 2016_01_30_M7.2_Milkovo_Russia_us20004vvx | PAC_az140 | 52 | 3 (6%) |
| 2016_01_30_M7.2_Milkovo_Russia_us20004vvx | NA_az050 | 1,841 | 101 (6%) |
| 2016_01_30_M7.2_Milkovo_Russia_us20004vvx | AU_az210 | 249 | 13 (5%) |
