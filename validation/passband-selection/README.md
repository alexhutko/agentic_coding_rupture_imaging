# Selecting P records in the imaging band

**In short:** A first P that lines up in one frequency band can be a cycle off in another. Every station is therefore lined up and tested in the band used for the image.

A first-P pick on a broadband seismogram can fall on another cycle after filtering. Each station is aligned and tested in the imaging band. BP, MUSIC and CS then use the same accepted stations. For the Wharton Basin earthquake, lowering the band admitted five more Australian stations and raised the median first-P correlation from 0.88 to 0.91.

![Frequency dependence of MCCC-aligned P at Wharton and Wenchuan](Wharton_Wenchuan_P_passbands.png)

The bold bottom trace is the arithmetic stack of every accepted first P in that panel. Only a sample of individual traces is shown.

**2012-04-11 M8.6 Wharton Basin, Australia (N=59 and 64), and 2008-05-12 M7.9 Wenchuan, Alaska (N=102 in both bands).** Each row shows the same seven stations after MCCC. Shading marks the correlation window. Numbers give each trace’s correlation with the stack of the other accepted stations. The amplitude scale is the same in both panels after peak normalization. [Figure PDF](Wharton_Wenchuan_P_passbands.pdf) · [Band measurements for twelve station sets](band_survey.tsv)

| Earthquake and array | Band (Hz) | Accepted | Median first-P CCC | Median peak SNR |
|---|---|---:|---:|---:|
| Wharton, Australia | 0.5–1 | 59/64 | 0.88 | 115 |
| | 0.2–0.6 | 64/64 | 0.91 | 92 |
| Wenchuan, Alaska | 0.5–1 | 102/102 | 0.96 | 74 |
| | 0.2–0.6 | 102/102 | 0.95 | 38 |

At Wenchuan the lower band gives similar northeastward migration on two independent arrays, despite its lower single-station SNR. The higher-band comparison remains available for judging the late background and competing sources. At Wharton the lower band admits five more stations, but the Australian array still has no sustained late track. [Wenchuan images in both regional bands](../compressive-sensing/events/Wenchuan/README.md) · [Wharton images](../compressive-sensing/events/Wharton/README.md) · [Measurements](passbands.tsv)

The early P must first reach twice the peak pre-P noise. MCCC then refines the archived station shifts by less than half a cycle at the upper corner. The median time correction stays fixed. Signed correlations below 0.55 are rejected, and the others are recomputed against the remaining stations. The published 0.5–1 Hz and 0.05–0.2 Hz Tohoku runs remain as literature controls. Regional Tohoku comparisons use 0.3–1 and 0.1–0.2 Hz. [Station selection code](../../codes/compare_first_p.py) · [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) · [Print](../../pdfs/validation/passband-selection/README.pdf)
