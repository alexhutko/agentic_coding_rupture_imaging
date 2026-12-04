# Which features of rupture propagation survive a change of imaging method?

## Abstract

We compare second-root backprojection, MUSIC and compressive sensing on two arrays for each of six large earthquakes. Independent long-period moment tensors place those P-wave observations in the context of moment release. We measure the path, extent and apparent velocity of coherent P radiation. Within each P array the three radiation methods share seismograms, alignment, frequency band, source grid and time axis. Wenchuan shows northeastward migration on both arrays. At Wharton Basin the arrays resolve different portions of a multifault rupture. At Tohoku the strongest MUSIC signal occurs early, long before the maximum BP power on the same stations. These examples show why the time or position of one maximum is an inadequate measure of agreement. [Six-earthquake results](comparisons/README.md) · [Three-method images](../validation/compressive-sensing/README.md)

![Rupture migration relative to the same early pulse on two independent arrays per earthquake](comparisons/Six_earthquakes_rupture_migration.png)

**Figure 1.** Centroids of the half-height patch of coherent radiation, measured along the direction indicated. BP and MUSIC share a 2 km source grid. Each curve is translated once to its position at an early pulse observed by both arrays. Gaps show where the same patch could not be followed. [Vector figure and one-second movies](comparisons/README.md)

## Paths, extents and speeds

**Wenchuan.** On 48 source times resolved by both BP and MUSIC on both arrays, the along-strike spans are 133 and 138 km in Europe and 146 and 131 km in Alaska. In a separate three-method experiment the lower-frequency Alaska data give 2.81–3.06 km/s while Europe gives 2.81–2.97 km/s. Timing and extent are better resolved than the detailed pattern of peaks. [Same-time comparisons](comparisons/Wenchuan/README.md) · [Passband dependence](../validation/compressive-sensing/events/Wenchuan/README.md)

**Illapel and Gorkha.** The North American low-frequency Illapel data give northwestward apparent speeds of 1.17, 2.07 and 1.34 km/s for CS, BP and MUSIC. The published low-frequency estimate is 1–1.5 km/s. At Gorkha European seismograms resolve east-southeastward motion, but the Alaskan aperture does not independently constrain the speed. [Illapel](../validation/compressive-sensing/events/Illapel/README.md) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265) · [Gorkha](comparisons/Gorkha/README.md)

**Tohoku.** At 0.3–1 Hz on 148 North American records, MUSIC peaks at 5 s and BP at 98 s. The along-strike spans still agree to within 24 km across all three methods. The prescribed-pulse timing test excludes a uniform clock offset of this size. Median station SNR was 8.8 at the MUSIC peak and 236 at the BP peak. The fraction of spectral energy matching the source phases fell from 0.89 to 0.43 between those times. [Timing test](../validation/music-timing/README.md) · [Source maps](../validation/compressive-sensing/events/Tohoku/README.md)

**Wharton Basin and Maule.** In the Wharton Basin the Australian 0.2–0.6 Hz records resolve the early sequence. European data extend later, with long gaps. A straight line between separated bursts cannot establish the time of a fault jump. At Maule both methods image a long rupture. On 55 times common to the two arrays, the spans are 277–279 km in North America and 343–346 km in Antarctica. [Wharton maps](comparisons/Wharton/README.md) · [Meng et al. (2012)](https://doi.org/10.1126/science.1224030) · [Maule maps](comparisons/Maule/README.md)

## Moment release and rupture extent

At Wharton the W-phase model favors an early and a late centroid 63 s apart. Duputel et al. found 70 s. Our separation is 303 km against their 209 km, and our late centroid moves 143 km when the stations change. Agreement in time and direction supports two episodes. A speed calculated from these centroids would depend strongly on the stations. At Tohoku the principal centroid is at 62 s, between the early MUSIC maximum and the later BP maximum. The second long-period centroid moves 382 km in a separate fit and gives an unreliable rupture endpoint. [Wharton](comparisons/Wharton/README.md#four-methods) · [Duputel et al. (2012)](https://doi.org/10.1016/j.epsl.2012.07.017) · [Tohoku](comparisons/Tohoku/README.md#four-methods)

## Station selection and interpretation

An apparent change in rupture length can arise when a weak late pulse falls below a plotting threshold or when station weights favor a competing lobe. We publish the signed first-P correlations, isolated and competing maxima, maps under a common color stretch, and contours at several levels. Changing the stretch can make a burst easier to see. It cannot move the underlying maximum or recover a burst absent from the image. These six cases do not establish that station selection explains most published disagreements. A comparison with independently chosen station sets is needed to quantify that fraction. [Station-treatment movies](../validation/station-treatments/README.md) · [Supporting information](supporting-information.md)

The three P-wave methods use iasp91. Multi-CMT uses PREM. A constant translation drops out of the relative paths. An error in a travel-time gradient can affect path length and velocity. Nearby earthquakes with independent locations give a way to test that distortion. Imaging P-wave radiation alone gives no conversion to metres of slip or seismic moment. [Withheld-earthquake calibration](../validation/sebp/README.md) · [Model sensitivity](comparisons/relative_travel_times.tsv) · [Print manuscript](../pdfs/paper/README.pdf)
