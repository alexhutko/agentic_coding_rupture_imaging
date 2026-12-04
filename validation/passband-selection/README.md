# Selecting P records in the imaging band

At Wharton, 11 of 64 Australian traces had negative first-P correlations in the earlier 0.5–1 Hz display. At Wenchuan, three Alaskan traces had negative correlations. A first-P pick made on a broadband seismogram can fall on another cycle after filtering. All three rupture images now use one common list selected in the band shown.

![Frequency dependence of MCCC-aligned P at Wharton and Wenchuan](Wharton_Wenchuan_P_passbands.png)

**M8.6 Wharton Basin and M7.9 Wenchuan.** Each row shows the same seven stations in both bands after MCCC. Gray shading marks the first P used for correlation. Numbers beside the traces give correlation with the stack of the other accepted stations. Both panels use the same vertical scale after peak normalization. [Figure PDF](Wharton_Wenchuan_P_passbands.pdf) · [All twelve station sets and seven trial bands](band_survey.tsv)

| Earthquake and array | Band (Hz) | Accepted | Median first-P CCC | Median peak SNR |
|---|---|---:|---:|---:|
| Wharton, Australia | 0.5–1 | 59/64 | 0.88 | 115 |
| | 0.2–0.6 | 64/64 | 0.91 | 92 |
| Wenchuan, Alaska | 0.5–1 | 102/102 | 0.96 | 74 |
| | 0.2–0.6 | 102/102 | 0.95 | 38 |

At Wenchuan the lower band gives similar northeastward migration on two independent arrays, despite its lower single-station SNR. The higher-band comparison remains available for judging the late background and competing sources. At Wharton the lower band admits five more stations, but the Australian array still has no sustained late track. [Wenchuan images in both regional bands](../compressive-sensing/events/Wenchuan/README.md) · [Wharton images](../compressive-sensing/events/Wharton/README.md) · [Measurements](passbands.tsv)

We first require the early P to reach twice the peak pre-P noise. MCCC then refines the archived station shifts by less than half a cycle at the upper corner. The median time correction stays fixed. We reject signed correlations below 0.55 and recompute them against the remaining stations. The published 0.5–1 Hz and 0.05–0.2 Hz Tohoku runs remain as literature controls. Regional Tohoku comparisons use 0.3–1 and 0.1–0.2 Hz. [Station selection code](../../codes/compare_first_p.py) · [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) · [Print](../../pdfs/validation/passband-selection/README.pdf)
