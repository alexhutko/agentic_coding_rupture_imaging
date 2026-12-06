# Which features of rupture propagation survive a change of imaging method?

The summary below reports the N=2 reference measurements. The N=3 calculations are being published by array. [Current progress](../STATUS.md).

## Abstract

We compare second-root backprojection, MUSIC and compressive sensing on two arrays for each of six large earthquakes. Independent long-period moment tensors place those P-wave observations in the context of moment release. We measure the path, extent and apparent velocity of coherent P radiation. A common-band run holds the P seismograms and station shifts fixed. A second run permits a published or array-specific band for each method. Both use the same hypocenter, map limits and source clock. Wenchuan shows northeastward migration on both arrays. At Wharton Basin the arrays resolve different portions of a multifault rupture. At Tohoku the strongest MUSIC signal occurs early, long before the maximum BP power on the same stations. These examples show why the time or position of one maximum is an inadequate measure of agreement. [Six-earthquake results](comparisons/README.md) · [Three-method images](../validation/compressive-sensing/README.md)

![BP, MUSIC and CS rupture migration on twelve arrays with the global centroid times](comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times.png)

**Figure 1.** Distance from the hypocenter along the indicated azimuth for compact P sources located by second-root BP, MUSIC and CS. The two arrays for each earthquake share the same time and distance limits. Black ticks mark long-period centroid times. Gaps identify intervals with no accepted P source. The individual maps show where the rupture departs from the projection axis. [Vector figure](comparisons/Six_earthquakes_BP_MUSIC_CS_and_CMT_times.pdf) · [Source maps, station counts and rupture movies](comparisons/README.md)

## Paths, extents and speeds

**2008-05-12 Wenchuan.** On the 56 source times accepted by both methods on both arrays, Europe (N=634) spans 134 km for BP and 141 km for MUSIC. Alaska (N=101) spans 165 and 150 km. The separate three-method Alaska comparison (N=102, 0.2–0.6 Hz) gives 2.89, 2.65 and 2.69 km/s for BP, MUSIC and CS. [Same-time comparisons](comparisons/Wenchuan/README.md) · [Passband dependence](../validation/compressive-sensing/events/Wenchuan/README.md)

**2015-09-16 Illapel and 2015-04-25 Gorkha.** Illapel’s North American array (N=690, 0.08–0.5 Hz) gives northwestward speeds of BP 2.22, MUSIC 1.43, CS 1.02 km/s on 53 shared time slices. Yin, Denolle and Yao reported 1–1.5 km/s in this band. At Gorkha the European array (N=361) resolves east-southeastward propagation. The Alaskan aperture gives a weaker constraint on speed. [Illapel](../validation/compressive-sensing/events/Illapel/README.md) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265) · [Gorkha](comparisons/Gorkha/README.md)

**2011-03-11 Tohoku.** Europe and North America both image northward and southward radiation. The low-frequency and high-frequency P waves have different source-time histories. MUSIC measures coherence in a moving window. A large early peak does not by itself establish a large early release of moment. [Timing test](../validation/music-timing/README.md) · [Source maps](../validation/compressive-sensing/events/Tohoku/README.md)

**2012-04-11 Wharton Basin and 2010-02-27 Maule.** At Wharton the Australian and European stations image bursts separated by gaps. At Maule both arrays image an extended source. A line through those bursts cannot determine the timing of a fault jump. [Wharton maps](comparisons/Wharton/README.md) · [Meng et al. (2012)](https://doi.org/10.1126/science.1224030) · [Maule maps](comparisons/Maule/README.md)

## Moment release and rupture extent

At Wharton the W-phase model favors an early and a late centroid 63 s apart. Duputel et al. found 70 s. Our separation is 303 km against their 209 km, and our late centroid moves 143 km when the stations change. Agreement in time and direction supports two episodes. A speed calculated from these centroids would depend strongly on the stations. At Tohoku the main centroid is at 60 s, between the early MUSIC maximum and the later BP maximum. In a search through five sources the two later centroids move 251 and 579 km on separate stations. Their locations give little constraint on the rupture endpoint. [Wharton](comparisons/Wharton/README.md#four-methods) · [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017) · [Tohoku](comparisons/Tohoku/README.md#four-methods)

## Station selection and interpretation

An apparent change in rupture length can arise when a weak late pulse falls below a plotting threshold or when station weights favor a competing lobe. We publish the signed first-P correlations, isolated and competing maxima, maps under a common color stretch, and contours at several levels. Changing the stretch can make a burst easier to see. It cannot move the underlying maximum or recover a burst absent from the image. These six cases do not establish that station selection explains most published disagreements. A comparison with independently chosen station sets is needed to quantify that fraction. [Station-treatment movies](../validation/station-treatments/README.md) · [Supporting information](supporting-information.md)

The three P-wave methods use iasp91. Multi-CMT uses PREM. A constant translation drops out of the relative paths. An error in a travel-time gradient can affect path length and velocity. Nearby earthquakes with independent locations give a way to test that distortion. Imaging P-wave radiation alone gives no conversion to metres of slip or seismic moment. [Withheld-earthquake calibration](../validation/sebp/README.md) · [Model sensitivity](comparisons/relative_travel_times.tsv) · [Print manuscript](../pdfs/paper/README.pdf)

## Catalog coverage

Of 401 earthquakes, 395 yielded coherent teleseismic P waves on 1,838 arrays. Six had too few usable archived waveforms to form an image. Each array has a signed second-root BP, MUSIC and compressive-sensing image. The matched calculation uses the same P records, time shifts and grid for all three methods. On 17 arrays from 11 mainshocks, nearby earthquakes supported an additional slowness correction. The six four-method reference comparisons also include independent long-period moment tensor inversions. [Matched catalog](../catalog_comparisons/README.md) · [Standalone BP](../catalog_results/README.md) · [Four-method comparisons](comparisons/README.md)

## AI effort and cost

The project ledger reports estimated active AI hours, responses and API dollars by model reasoning level and speed. It uses recorded input, cached input and output tokens. Time spent waiting for local computations is counted separately from active AI time. The estimate is refreshed every ten minutes. [Current ledger](../STATUS_detailed.md)

**Estimated AI effort through 2026-12-05 03:01 UTC.**

| Reasoning | Speed | Active hours | Estimated API dollars |
|---|---|---:|---:|
| max | standard | 20.38 | $550.80 |
| xhigh | standard | 4.50 | $109.76 |
| xhigh | fast | 0.08 | $4.46 |
| **Total** | | **24.96** | **$665.03** |

![Cumulative active AI hours and estimated API dollars by reasoning level and service tier](AI_effort.png)

**Project effort.** Each point sums the responses completed by that UTC date. Tool waits are excluded from active hours. The ledger is a token-based estimate. [Daily measurements](AI_effort.tsv) · [Vector figure](AI_effort.pdf)
