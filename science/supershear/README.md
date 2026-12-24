# Do all large strike-slip earthquakes rupture faster than the S wave?

**Not all, but some do over part of their length.** All four P-wave methods were used, and each array was tested on its own. Of 74 strike-slip earthquakes of M7 and larger, 7 show a supershear segment of at least 50 km: Carlsberg Ridge 2003, Nicobar Islands 2010, Scotia Sea 2013, northern Mid-Atlantic Ridge 2015, Sofifi 2019, Mandalay 2025 and Attu Station 2026. Ruptures at 3.5 km/s would give about 3 such calls by chance. Another 11 are "possibly", about what chance alone gives. A looser rule, tuned to ruptures at 3.0 km/s, calls 15 of 74.

- **Of the 11 supershear earthquakes named by Bao and others, none is called by the strict rule** and 2 are "possibly" (Biak 2010, Palu 2018). The looser rule calls 4 (Denali, Biak, Komandorski, Palu).
- **The test misses many supershear segments.** On synthetic ruptures with 100 km at 4.5 km/s after a slower start, the strict rule calls 23%. "Not shown" does not mean slower than the S wave.

**The papers.** [Wang, Mori and Koketsu (2016)](https://doi.org/10.1016/j.epsl.2016.02.022) reported fast rupture for large strike-slip earthquakes, from BP. Their full text could not be opened from this computer, so their magnitude limit and event list are not compared here. [Bao and others (2022)](https://doi.org/10.1038/s41561-022-01055-5) searched all 86 shallow strike-slip earthquakes of M6.7 and larger from 2000 to 2020. They used slowness-corrected BP and Rayleigh Mach waves, and found 12 supershear, 14%, each with at least 50 km of supershear rupture. They name 11 of them in the text; all 11 are in this catalog.

## How it was tested

1. **The earthquakes:** depth at most 50 km and both USGS fault planes dipping 70° or more, as in Bao and others. Also kept: earthquakes whose steeper plane dips 60° or more and slips within 45° of horizontal (the USGS mechanisms of Kunlun, Denali, Craig and Palu have one plane dipping 63–67°). The fault is the USGS plane whose strike follows the long axis of the dots.
2. **Four methods, every array:** the catalog dots of BP, BP smearing removed, MUSIC and CS, for every array of grade A or B: 387 arrays, 1,100 array-methods.
3. **A segment, not the whole rupture:** distance along the fault against time, through the leading dots (those that reach farther than every earlier dot). The speed is that of the fastest straight stretch spanning at least 50 km and 4 leading dots, as Bao and others require 50 km. The stretch must be one front: a step longer than 15 km and faster than 7 km/s is a jump to another bright spot, and ends it. A stretch faster than 7 km/s (the P wave of the lower crust, 6.5 km/s, plus scatter) is not a rupture front and is skipped. 538 of the 1,100 array-methods have such a stretch.
4. **One good array can be enough.** Each array gets the limit of its class: where it lies from the rupture (ahead of it, beside it or behind it) and its size (100 stations or more, or fewer). The limit is the 99th percentile of the fastest stretch that slow synthetic ruptures give on the arrays of that class.
5. **The earthquake:** a supershear segment if one array passes its limit with two methods or more, or two arrays pass with any method. Possibly, if one array passes with one method. Two or three arrays are never required to agree.

**Tested on synthetic ruptures.** Each of the 437 arrays of these 75 earthquakes recorded synthetic ruptures along its fault, in both directions, with real noise, P-time errors and scattered waves. The stations agree with each other as much as on the real records (median 0.78 against 0.76). Slow ruptures: 150 km at 3.0 or 3.5 km/s. Supershear segments: 50 km at 2.75 km/s, then 100 km at 4.5 or 5.5 km/s. Half of the cases add a stronger source 15–30 km behind the front, as when slip goes on behind it. Every case was measured exactly as the real data.

![Measured against true speed of the fastest part, synthetic ruptures](calibration_segments.png)

*Boxes: 25–75% of the arrays and cases, whiskers 5–95%. Numbers at the bottom: the share of cases with a stretch of 50 km. Shaded: the range of the limits over the array classes.*

| Limit (km/s), 99th percentile of slow ruptures | BP | BP smearing removed | MUSIC | CS |
|---|---:|---:|---:|---:|
| Array beside the rupture, 100+ stations | 5.54 | **4.94** | **4.66** | 5.52 |
| Array beside the rupture, fewer | 5.93 | 5.56 | 5.34 | 5.86 |
| Array behind the rupture, 100+ stations | 5.52 | 5.37 | 5.07 | 5.38 |
| Array behind the rupture, fewer | 5.79 | 5.56 | 5.13 | 5.76 |
| Array ahead of the rupture, 100+ stations | 6.24 | 5.01 | 5.00 | 5.56 |
| Array ahead of the rupture, fewer | 6.37 | 5.32 | 6.27 | 5.75 |

*For BP smearing removed and MUSIC, large arrays beside the rupture have the lowest limits: the rupture moves across their beam, where they resolve it best. BP from arrays ahead of the rupture has the highest.*

| Synthetic earthquakes called | Strict rule: supershear | Strict: supershear or possibly | Looser rule: supershear | Looser: supershear or possibly |
|---|---:|---:|---:|---:|
| 3.0 km/s throughout | 0.3% | 8% | 3% | 22% |
| 3.5 km/s throughout | **4%** | 22% | 18% | 49% |
| 50 km at 2.75, then 100 km at 4.5 km/s | 23% | 53% | 57% | 82% |
| 50 km at 2.75, then 100 km at 5.5 km/s | 44% | 73% | 73% | 88% |

*Strict rule: the limits above, chosen so that ruptures at 3.5 km/s are called in at most 5% of earthquakes. Looser rule: the 97th percentile, which keeps ruptures at 3.0 km/s below 5%. Each synthetic earthquake is judged with all of its arrays together, as the real ones.*

## The catalog

![Fastest stretch of every array and method](catalog_segments.png)

*One symbol per array and method at its fastest stretch; filled when it passes its limit (strict rule). Earthquakes without symbols have no stretch of 50 km. Dashed: S wave of the upper and lower crust of iasp91; dotted: P wave of the lower crust.*

| Earthquake | Arrays and methods that pass (fastest stretch) |
|---|---|
| [2003 M7.6 Carlsberg Ridge](../../catalog_results/2003/2003_07_15_M7.6_Carlsberg_Ridge_usp000c2ka/README.md) | EA_az048: BP, MUSIC (6.7 km/s); EU_az330: MUSIC (4.9); NEC_az050: CS, MUSIC (6.4) |
| [2010 M7.5 Nicobar Islands](../../catalog_results/2010/2010_06_12_M7.5_Nicobar_Islands_India_region_usp000hdwb/README.md) | EA_az034: BP, MUSIC (7.0); JK_az039: BP smearing removed (5.7) |
| [2013 M7.7 Scotia Sea](../../catalog_results/2013/2013_11_17_M7.7_Scotia_Sea_usb000l0gq/README.md) | AF_az100: BP smearing removed, MUSIC (6.0); CAR_az335: BP smearing removed (5.6) |
| [2015 M7.1 northern Mid-Atlantic Ridge](../../catalog_results/2015/2015_02_13_M7.1_Northern_Mid_Atlantic_Ridge_usb000tp5q/README.md) | AK_az335: MUSIC (4.9); NA_az285: BP (6.9) |
| [2019 M7.2 Sofifi, Indonesia](../../catalog_results/2019/2019_07_14_M7.2_Sofifi_Indonesia_us70004jyv/README.md) | AK_az015: MUSIC (5.8); AU_az145: BP smearing removed (5.7) |
| [2025 M7.7 Mandalay, Myanmar](../../catalog_results/2025/2025_03_28_M7.7_Mandalay_Myanmar_us7000pn9s/README.md) | AK_az040: BP, MUSIC (6.7); AU_az140: BP smearing removed, MUSIC (5.5); AU_az141: MUSIC (5.7) |
| [2026 M7.4 Attu Station, Alaska](../../catalog_results/2026/2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5/README.md) | JP_az235: CS (6.2); NA_az015: BP (6.6) |

*Strict rule. By magnitude: 3 of 42 earthquakes of M7.0–7.4, and 4 of 32 of M7.5 and larger. Several of these speeds are close to the P wave, so some may be jumps between faults rather than one fast front.*

![Four earthquakes, four methods](examples_segments.png)

*One array per earthquake. Dots: the catalog dots within 40 km of the fault line (size: strength); black rings: the leading dots; red: the fastest stretch, and whether it passes the limit of its method and array class. Gray: 2.5, 3.5, 4.5 and 5.5 km/s from the epicenter. Mandalay and Scotia Sea pass with two methods. Denali falls just below the strict limits with three methods; the CS stretch of Komandorski (5.4 km/s) is below its limit (5.9).*

## Compared with Bao and others (2022)

| Earthquake | Bao and others (2022) | BP | BP smearing removed | MUSIC | CS | Strict rule | Looser rule |
|---|---|---:|---:|---:|---:|---|---|
| [2001 M7.8 Kunlun](../../catalog_results/2001/2001_11_14_M7.8_Southern_Qinghai_China_usp000asvm/README.md) | supershear, reported before | 3.5 (1) | 3.2 (2) | 3.5 (1) | 3.8 (1) | not shown | not shown |
| [2002 M7.9 Denali](../../catalog_results/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/README.md) | supershear, reported before | 6.1 (4) | 4.8 (3) | 4.7 (2) | 5.7 (6) | not shown | **supershear** |
| [2009 M7.3 Swan Islands](../../catalog_results/2009/2009_05_28_M7.3_Guanaja_Honduras_usp000gxkj/README.md) | 100 km at 5.5–6.3 km/s, then 130 km at 3.8–5.4 | 4.9 (2) | 2.5 (3) | 3.1 (3) | 5.2 (2) | not shown | possibly |
| [2010 M7.0 Papua (Biak)](../../catalog_results/2010/2010_06_16_M7.0_Biak_Indonesia_usp000he3f/README.md) | 100 km at 5.0–6.1 km/s | 6.6 (1) | – | 4.6 (1) | 1.4 (1) | possibly | **supershear** |
| [2013 M7.5 Craig](../../catalog_results/2013/2013_01_05_M7.5_Edna_Bay_Alaska_ak0138esnzr/README.md) | supershear, reported before | 4.1 (3) | 4.6 (1) | 4.5 (2) | 3.0 (1) | not shown | possibly |
| [2013 M7.3 South Sandwich Islands](../../catalog_results/2013/2013_07_15_M7.3_South_Sandwich_Islands_region_usb000ief9/README.md) | 4.9–6.2 km/s for 100 km after 20 s | 1.3 (1) | – | – | 4.2 (1) | not shown | not shown |
| [2016 M7.1 Romanche](../../catalog_results/2016/2016_08_29_M7.1_North_of_Ascension_Island_us20006uy6/README.md) | supershear toward the west, after a slower start toward the east | 3.6 (1) | – | 0.8 (1) | 1.2 (3) | not shown | not shown |
| [2017 M7.7 Komandorski](../../catalog_results/2017/2017_07_17_M7.7_Komandorskiye_Ostrova_Russia_region_us20009x42/README.md) | 50 km slower than the Rayleigh wave, then 4.5–4.9 km/s over 200 km | 3.3 (5) | 5.0 (5) | 3.5 (5) | 5.4 (7) | not shown | **supershear** |
| [2018 M7.5 Swan Islands](../../catalog_results/2018/2018_01_10_M7.5_Barra_Patuca_Honduras_us1000c2zy/README.md) | 150 km at 4.5–5.5 km/s | 2.8 (1) | 2.4 (4) | 2.2 (2) | 3.9 (2) | not shown | not shown |
| [2018 M7.5 Palu](../../catalog_results/2018/2018_09_28_M7.5_Palu_us1000h3p4/README.md) | supershear, reported before | 4.3 (3) | 4.1 (3) | 6.3 (4) | 5.9 (4) | possibly | **supershear** |
| [2020 M7.7 Caribbean](../../catalog_results/2020/2020_01_28_M7.7_Lucea_Jamaica_us60007idc/README.md) | 80 km at 2.2–2.6 km/s, then 170 km at 4.6–5.6 | 3.7 (4) | 4.0 (3) | 2.0 (1) | 1.4 (3) | not shown | not shown |

*Fastest stretch in km/s, the highest over the arrays, with the number of arrays that have a stretch of 50 km. –: no array has one.*

**Why the two disagree:**
- **Few arrays see a long front.** For 7 of the 11, no method has more than 3 arrays with a stretch of 50 km. Most are offshore, or early (2001) when there were fewer arrays.
- **The methods measure supershear segments too slow.** On the synthetic ruptures with 100 km at 4.5–5.5 km/s, the median measured stretch is 4.2–4.4 km/s for BP, BP smearing removed and CS, and 3.4–3.6 km/s for MUSIC. The limits must lie above the fastest slow ruptures (4.7–6.4 km/s), so many real segments fall below them.
- Bao and others corrected the P times with relocated nearby earthquakes. No array of this catalog has passed that correction.

## Limits

- **The strict rule misses most supershear segments** (23% called at 4.5 km/s, 44% at 5.5 km/s). The looser rule finds more, but also calls 18% of ruptures at 3.5 km/s.
- **"Possibly" is weak.** One array with one method passes as often in slow synthetic ruptures (22% of earthquakes at 3.5 km/s) as in the catalog (11 of 74).
- **A jump is not a front.** Rupture that jumps from one fault to the next, or a second fault set off by the P wave, can look like a fast stretch. The rules remove only jumps faster than 7 km/s.
- **The S-wave speed is that of iasp91**, not the local crust.
- **The rules changed while the results were being studied.** A first version judged the whole rupture instead of a segment, and called 3 of 73 earthquakes (Romanche 2016, New Ireland 2019, Mandalay 2025). A second version measured segments, but also counted jumps between separate bright spots as fast rupture. The present version requires one continuous front. The limits come from synthetic ruptures, not from the real earthquakes.
- **The dots choose the fault plane.** Of the two USGS planes, the one along the long axis of the dots is used. If that is the wrong plane, the speed is wrong too.
- **The analysis programs are not public yet.** The tables linked below hold every measured value.

[Every array and method, with its class, fastest stretch and limit](segment_arrays.tsv) · [Verdicts, strict rule](segment_verdicts.tsv) · [Verdicts, looser rule](segment_verdicts_sensitivity.tsv) · [Limits](limits.tsv) · [Call rates of every percentile on the synthetic ruptures](rule_calls.tsv) · [Print this page](../../pdfs/science/supershear/README.pdf)
