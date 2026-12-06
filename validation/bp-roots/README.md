# Effect of the stacking root

EarthScope uses signed Nth-root stacking to strengthen coherent P radiation. Linear stacking (N=1), the catalog default (N=2), and N=3 below use the same aligned records, station weights, travel times, source grid and time window. Each map is normalized separately. [EarthScope backprojection software](https://github.com/iris-edu/backprojection)

| Earthquake and array | Stations | Integrated radiation and radial migration |
|---|---:|---|
| 2002-11-03 Denali · PAC_az215 | 10 | [Figure](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.png) · [Peak locations](2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_BP_roots.tsv) |
| 2008-05-12 Wenchuan · AK_az020 | 101 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.png) · [Peak locations](2008_05_12_M7.9_Wenchuan_usp000g650/AK_az020/2008_05_12_M7.9_Wenchuan_usp000g650_AK_az020_BP_roots.tsv) |
| 2008-05-12 Wenchuan · EU_az320 | 634 | [Figure](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.png) · [Peak locations](2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/2008_05_12_M7.9_Wenchuan_usp000g650_EU_az320_BP_roots.tsv) |
| 2026-06-07 Kablalan · WA_az308 | 53 | [Figure](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.png) · [Peak locations](2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_BP_roots.tsv) |

[Catalog comparisons for all years](catalog/README.md). All three roots use the same half-power contour of the N=2 point-source response to select map dots.

Use `run_rupture_imaging --method compare --event Wenchuan --array Alaska --bp-root-comparison` for a new earthquake. The map dots and the radial speed fit use isolated peaks above 5%.
