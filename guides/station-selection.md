# Data selection and alignment

Stations at 30°–90° epicentral distance record direct P. We request both HHZ and BHZ from the federated archives and keep one vertical channel at each station, preferring HHZ. We group stations by direction from the earthquake. Each regional array is imaged separately. An azimuth window can include stations on more than one continent. The map gives its actual aperture. A global array can use a lower frequency band. [Map of broadband stations that returned waveforms](station-availability.md)

![Accepted stations and MCCC-shifted P arrivals for the Wenchuan earthquake recorded in Alaska](../validation/compressive-sensing/events/Wenchuan/AK_az020/HF/Wenchuan_station_arrays_and_P.png)

**2008-05-12 M7.9 Wenchuan, Alaska (N=102).** The map colors each accepted station by its first-P correlation. MCCC shifts align the seismograms. Shading marks the correlation window. Traces are normalized by peak amplitude and span the range of accepted correlations. The number beside each trace gives its correlation with the stack of the other accepted traces. [Wenchuan results](../validation/compressive-sensing/events/Wenchuan/README.md)

We test the first P against pre-P noise, then align the pulse by multichannel cross-correlation (MCCC). For each station, we correlate its shifted trace with a stack of the other stations in the imaging band. The matched catalog requires a signed correlation of at least 0.55 on regional arrays or 0.45 on the low-frequency global array. Within 10 km we retain the better correlated station. The matched-array map uses the imaging-band CCC of each accepted station. Native BP Figure 1 also shows a separate 0.02–1 Hz CCC as a check on longer periods. The regional maps color stations by the imaging-band correlation with the stack. The mean pairwise MCCC coefficient is a separate quantity. [VanDecar and Crosson (1990), BSSA 80, 150–169; author’s account, chapter 3](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)


The first regional alignment searches pairwise lags up to ±5 s in the 0.05–0.25 Hz band (±7.5 s in the Kaikōura Antarctic test). The 0.02–1 Hz records in Figure 1 use those shifts for inspection. For the 0.25–1 Hz imaging band the second pass searches residual pairwise lags up to ±1 s, half the period at the geometric-mean frequency of 0.5 Hz. The first pass at Mandalay shifted West Asian stations by a median of 0.79 s (largest 2.81 s). The second pass changed those shifts by a median of 0.14 s (largest 0.84 s), for the 212 accepted stations. The median and maximum refer to absolute shifts. The independent 0.02–1 Hz display uses the final shifts and adds no shift of its own. [West Asian measurements at Mandalay](../validation/passband-selection/Mandalay_West_Asia_alignment.tsv) · [MCCC lag search](../codes/bp_align.py)

![Regional P arrivals on the same stations in two bands](../validation/passband-selection/Wharton_Wenchuan_P_passbands.png)

**Frequency choice.** The bold bottom trace is the arithmetic mean of all accepted, shifted, peak-normalized seismograms in that band. Compare the shaded first P with the preceding noise at the same stations. An array with a distinct low-frequency first arrival can lose coherence at higher frequencies. The high-frequency trace set can therefore shrink even though the geographic aperture is similar. [Band choices and individual arrays](../validation/compressive-sensing/README.md) · [Catalog record sections](../validation/mccc-review/README.md)

**Weights.** BP gives each accepted station weight 1/(1 + N), where N is the number of other retained stations within 250 km. This reduces the influence of dense clusters. The original MUSIC treatment gives all stations equal weight. A matched comparison changes either the trace normalization or the station weights while holding the stations fixed. [Effects on imaged rupture paths](../validation/station-treatments/README.md)

The GSN search tests both signs of the first P within ±5 s. Regional arrays retain the observed polarity. IU and II stations are considered across the focal sphere.

## First-P polarity across the focal sphere

Try IU and II throughout the direct-P annulus. Compare both signs at bounded lags, then require the signed trace to agree with the stack of the other stations. The figure holds the 0.05–0.25 Hz band, SNR threshold, 10 km spacing and the observed station pool fixed. Allowing reversals helped Tohoku, reduced the number retained for Maule, and depended on the window for Wharton. Use `--gsn-polarity allow` or `recorded` and `--gsn-max-lag 2` or `5` on the master command to make the comparison. The default allows reversal at up to 5 s.

![GSN polarity and lag controls on three large earthquakes](../decisions/figures/GSN_Maule_Tohoku_Wharton_polarity_and_windows.png)

At Tohoku, the published centroid mechanism predicts both P polarities among the accepted stations. Away from nodal planes, 32 of 34 signs agree at ±2 s and 32 of 33 at ±5 s. The comparable Maule and Wharton stations sample just one predicted sign, so these two events give little independent evidence for reversals. Compare the first pulse where the rupture mechanism changes along strike. [Global CMT project, Ekström et al. (2012)](https://doi.org/10.1016/j.pepi.2012.04.002) · [Station signs and takeoff angles](../decisions/figures/GSN_station_polarities.tsv)

![Measured first-P signs against three Global CMT focal mechanisms](../decisions/figures/Maule_Tohoku_Wharton_GSN_P_polarity.png)

For Gorkha, a longer download recovered enough Australian P records to form two overlapping arrays. The regional array retained 48 stations and the continental array retained 47 after quality checks and 10 km thinning. [Australian P arrivals and rupture images](../validation/gorkha-australia/README.md)
