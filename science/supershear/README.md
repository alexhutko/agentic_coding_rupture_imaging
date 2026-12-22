# Do all large strike-slip earthquakes rupture faster than the S wave?

**Not in these images.** Of 73 strike-slip earthquakes of M7 and larger that BP can judge, 3 are faster than the S wave: Romanche 2016, New Ireland 2019 and Mandalay 2025. Another 12 may be. Of the 31 of M7.5 and larger, 2 are faster than the S wave and 2 may be. BP misses some supershear ruptures, though, especially those that are supershear for only part of their length.

**The papers.** [Wang, Mori and Koketsu (2016)](https://doi.org/10.1016/j.epsl.2016.02.022) reported fast rupture for large strike-slip earthquakes, from BP. Their full text could not be opened from this computer, so their magnitude limit and event list are not compared here. [Bao and others (2022)](https://doi.org/10.1038/s41561-022-01055-5) searched all 86 shallow strike-slip earthquakes of M6.7 and larger from 2000 to 2020. They used slowness-corrected BP and Rayleigh Mach waves, and found 12 supershear, 14%. They name 11 of them in the text; all 11 are in this catalog.

## How the speed is measured

1. **The earthquakes:** depth at most 50 km, and both USGS fault planes dipping 70° or more, as in Bao and others. Also kept are earthquakes whose steeper plane dips 60° or more and slips within 45° of horizontal, because the USGS mechanisms of Kunlun, Denali, Craig and Palu have one plane dipping 63–67°.
2. **The fault:** the USGS plane whose strike follows the long axis of the BP dots.
3. **The speed of one array:** distance along the fault against time, through the leading dots: those that reach farther than every earlier dot. Two kinds of dot are used, the brightest point of each second (the catalog rule) and the front of the half-power area. A branch must reach 50 km.
4. **The earthquake:** the median of its arrays of grade A or B, with the range from resampling the arrays.

**Tested on synthetic ruptures.** Ruptures 150 km long were made with speeds from 2.5 to 5.5 km/s, recorded by the real arrays of these earthquakes (218 arrays of 75 earthquakes, with real noise, P-time errors and scattered waves), and measured in exactly the same way.

![Measured against true speed on synthetic ruptures](calibration.png)

*Median of an earthquake's arrays, with the 16th to 84th percentiles. Right: a stronger source radiates 15 to 30 km behind the front, as when slip goes on behind it. The brightest point then lags by about 6%.*

| Measure | Called supershear above | A 3.5 km/s rupture called supershear | A 4.0 km/s rupture | A 4.5 km/s rupture |
|---|---:|---:|---:|---:|
| Brightest point | 3.96 km/s | 5% | 51% | 82% |
| Front of the half-power area | 4.63 km/s | 5% | 11% | 33% |
| Front, later part only (two lines) | 6.37 km/s | 5% | 9% | 15% |

*Each limit is set so that a 3.5 km/s rupture passes it in only 5% of earthquakes. The later part is too uncertain to decide anything and is not used. S-wave speed: 3.36 km/s in the upper crust and 3.75 km/s in the lower crust of iasp91.*

**Supershear here** means that one of the two measures passes its limit, with at least 3 arrays, the lower end of its range above 3.36 km/s, and the other measure not below 3.36 km/s. Otherwise it is **possibly supershear**.

## The catalog

![Rupture speed of every strike-slip earthquake](catalog.png)

*Black: brightest point. Blue: front. Bars: range over the arrays. Dashed: S-wave speed of the upper and lower crust. Dotted: the limits from the synthetic test.*

## Compared with Bao and others (2022)

| Earthquake | Bao and others (2022) | Brightest point (arrays) | Front (arrays) | Here |
|---|---|---:|---:|---|
| 2001 M7.8 Kunlun | supershear, reported before | 2.95 (2) | 3.24 (2) | not shown |
| 2002 M7.9 Denali | supershear, reported before | 2.38 (5) | 3.75 (5) | not shown |
| 2009 M7.3 Swan Islands | 100 km at 5.5–6.3 km/s, then 130 km at 3.8–5.4 | 1.90 (4) | 4.04 (4) | not shown |
| 2010 M7.0 Papua | 100 km at 5.0–6.1 km/s | – (1) | 5.45 (2) | possibly |
| 2013 M7.5 Craig | supershear, reported before | 3.41 (4) | 3.92 (5) | not shown |
| 2013 M7.3 South Sandwich Islands | 4.9–6.2 km/s for 100 km after 20 s | 2.06 (2) | 3.49 (4) | not shown |
| 2016 M7.1 Romanche | supershear toward the west, after a slower start toward the east | – (1) | 5.31 (5) | **supershear** |
| 2017 M7.7 Komandorski | 50 km slower than the Rayleigh wave, then 4.5–4.9 km/s over 200 km | 2.54 (8) | 2.87 (8) | not shown |
| 2018 M7.5 Swan Islands | 150 km at 4.5–5.5 km/s | 3.21 (5) | 3.69 (6) | not shown |
| 2018 M7.5 Palu | supershear, reported before | 3.22 (6) | 3.61 (7) | not shown |
| 2020 M7.7 Caribbean | 80 km at 2.2–2.6 km/s, then 170 km at 4.6–5.6 | 3.22 (4) | 2.59 (4) | not shown |

*Speeds here in km/s, over the whole branch. Bao and others give the speed of each part.*

**Why the two disagree:**
- Most of Bao's events are slower at first, then supershear. A single speed for the whole branch averages the two, and the two-part fit was too uncertain to use.
- Bao and others corrected the P times with relocated nearby earthquakes. No array of this catalog has passed that correction, so the images here are not corrected.
- **Komandorski is a real disagreement.** Eight arrays agree here on about 2.5–2.9 km/s over 200 km. Bao and others find 4.5–4.9 km/s over the same distance.

![Distance along the fault against time](examples.png)

*Mandalay is supershear here: most arrays follow the 4.5 km/s line. For Romanche, two arrays show the front moving back toward the epicenter, like the rupture that turned back in Bao and others; arrays lying along the fault can smear an image into the same pattern. Komandorski stays near 2.5–3 km/s. Palu is between 3 and 4.5 km/s.*

## Limits

- BP finds about half of the ruptures at 4.0 km/s, and four in five at 4.5 km/s. "Not shown" does not mean slower than the S wave.
- Ridgecrest 2019, known to be slower than the S wave, is "possibly" here, from two short branches. Calls based on fewer than 3 arrays are not reliable.
- The S-wave speed is that of iasp91, not the local crust.

[All earthquakes, with every measure](supershear_final.tsv) · [Limits from the synthetic test](thresholds.tsv) · [Print this page](../../pdfs/science/supershear/README.pdf)
