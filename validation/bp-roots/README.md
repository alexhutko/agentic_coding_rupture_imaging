# Effect of the stacking root

EarthScope uses signed Nth-root stacking to strengthen coherent P radiation. Linear stacking (N=1), the catalog default (N=2), and N=3 below use the same aligned records, station weights, travel times, source grid and time window. Each map is normalized separately. [EarthScope backprojection software](https://github.com/iris-edu/backprojection)

| Earthquake and array | Stations | Integrated radiation, radial migration and time slices |
|---|---:|---|
| 2002-11-03 Denali · Pacific (215°) | 10 | [Figure](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.png) · [Movie](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.mp4) · [Peak locations](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.tsv) |
| 2008-05-12 Wenchuan · Alaska (20°) | 101 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.png) · [Movie](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.mp4) · [Peak locations](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.tsv) |
| 2008-05-12 Wenchuan · Europe (320°) | 634 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.png) · [Movie](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.mp4) · [Peak locations](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.tsv) |
| 2026-06-07 Kablalan · West Asia (308°) | 53 | [Figure](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.png) · [Movie](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.mp4) · [Peak locations](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.tsv) |

![Wenchuan, 12 May 2008. European stations, N=634. Integrated BP power and radial migration for three stacking roots.](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.png)

Wenchuan, 12 May 2008. Each column shows integrated BP power and epicentral distance for the same 634 European stations. The dashed line fits the radial migration after 10 s. N=1, 2 and 3 gave 15, 79 and 72 isolated peaks, respectively. All three track northeastward rupture at a similar radial speed (2.63, 2.64 and 2.60 km/s).

[Catalog comparisons for all years](catalog/README.md). All three roots use the same half-power contour of the N=2 point-source response to select map dots.

At all 247,121 time slices on 1,838 arrays, N=2 located the peak on the same grid point as the published full BP catalog. All three runs used the archived stations, P shifts and station weights.

Use `run_rupture_imaging --method compare --event Wenchuan --array Alaska --bp-root-comparison` for a new earthquake. The map dots and the radial speed fit use isolated peaks above 5%.
