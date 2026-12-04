# Station selection and P alignment

Stations at 30°–90° epicentral distance record direct P. We request both HHZ and BHZ from the federated archives and keep one vertical channel at each station, preferring HHZ. We group stations by direction from the earthquake. Each regional array is imaged separately. An azimuth window can include stations on more than one continent. The map gives its actual aperture. A global array can use a lower frequency band.

![Accepted stations and MCCC-shifted P arrivals for the Wenchuan earthquake recorded in Alaska](../validation/compressive-sensing/events/Wenchuan/AK_az020/HF/Wenchuan_station_arrays_and_P.png)

**2008-05-12, M7.9 Wenchuan, Alaska.** The map shows the stations used. Traces are shifted to the first P arrival and normalized by peak amplitude. Shading marks the correlation window. The number beside each trace gives its correlation with the stack of the other accepted traces. The plotted traces span the range of accepted correlations. The title gives the full station count. [Wenchuan results](../validation/compressive-sensing/events/Wenchuan/README.md)

We screen for signal above the pre-P noise, align the first pulse using multichannel cross-correlation (MCCC), and check the signed correlation in the imaging band against a stack that excludes the station being tested. The usual regional cutoff is 0.55. Where two accepted stations are within 10 km, we retain the better correlated record. The aperture and epicentral distance range matter along with the number of stations. [VanDecar and Crosson (1990), BSSA 80, 150–169; author’s account, chapter 2](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) The matched catalog requires a signed first-P CCC of at least 0.55 on regional arrays and 0.45 for the global low-frequency stack. The station map starts its color scale at the lowest accepted CCC.

![Regional P arrivals on the same stations in two bands](../validation/passband-selection/Wharton_Wenchuan_P_passbands.png)

**Frequency choice.** Compare the shaded first P with the preceding noise at the same stations. An array with a distinct low-frequency first arrival can lose coherence at higher frequencies. The high-frequency trace set can therefore shrink even though the geographic aperture is similar. [Band choices and individual arrays](../validation/compressive-sensing/README.md) · [Catalog record sections](../validation/mccc-review/README.md)

**Weights.** BP gives each accepted station weight 1/(1 + N), where N is the number of other retained stations within 250 km. This reduces the influence of dense clusters. The original MUSIC treatment gives all stations equal weight. A matched comparison changes either the trace normalization or the station weights while holding the stations fixed. [Effects on imaged rupture paths](../validation/station-treatments/README.md)
