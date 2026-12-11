# Data selection and alignment

A rupture image is only as good as the alignment of its first P waves. This page explains how stations are chosen, how their P waves are lined up, and what to check.

![Accepted stations and MCCC-shifted P arrivals for the Wenchuan earthquake recorded in Alaska](../validation/compressive-sensing/events/Wenchuan/AK_az020/HF/Wenchuan_station_arrays_and_P.png)

**2008-05-12 M7.9 Wenchuan, seen from Alaska (N=102).** The map colors show how well each station's first P matches the others. The seismograms are shifted so that the first P lines up. Shading marks the part used for the correlation. The number beside each trace is its correlation with the stack of the other accepted traces. [Wenchuan results](../validation/compressive-sensing/events/Wenchuan/README.md)

## Step by step

1. **Find stations** at 30°–90°, where P is a direct arrival. Keep one vertical channel per station, HHZ if there is one, otherwise BHZ. [Stations that returned data last week](station-availability.md)
2. **Group them by direction** from the earthquake. Each group is one array. One direction can include stations on two continents, so look at the map.
3. **Reject noisy stations**, whose first P does not stand out from the noise before it.
4. **Line up the first P** with multichannel cross-correlation (MCCC), in two steps. So a dense network cannot decide alone what the P wave looks like:
   - **The core:** stations at least 100 km apart, the clearest records first, are matched with each other. Their stack is the reference.
   - **Every station** is then compared with this stack. Its correlation must be at least 0.6.

   Both steps have two passes:
   - First at 0.05–0.25 Hz, with shifts up to ±5 s.
   - Then in the band used for the image. For 0.25–1 Hz, the second shift is at most ±1 s, which is half a period at 0.5 Hz. This limit keeps the alignment from jumping a whole cycle.
5. **Check the first P** in two time windows. The reference is the median of the core. If the two windows give different arrival times, the station is rejected as ambiguous.
6. **Compare each station with the stack of the core**, in the band used for the image. The correlation must be at least 0.55 for regional arrays, or 0.45 for the low-frequency global array.
7. **Thin dense clusters.** Where two stations are within 10 km, keep the one with the better correlation.

**What was rejected?** The station map of each earthquake shows rejected stations in gray, and a table next to it lists the reason for each one. Stations thinned in step 7 are not shown there.

[VanDecar and Crosson (1990), BSSA 80, 150–169. VanDecar's own account is in chapter 3.](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [The program](../codes/bp_align.py)

**How large are the shifts?** For the 212 accepted West Asian stations of the Mandalay earthquake, the first pass moved the traces by 0.79 s (median) and at most 2.81 s. The second pass changed that by 0.14 s (median) and at most 0.84 s. [First-P selection in each band](../validation/passband-selection/README.md)

**Two different correlations appear on these pages.** The map colors show each station against the *stack*. The *mean pairwise* correlation from MCCC compares stations two at a time. The values are not the same. Some figures also show a correlation at 0.02–1 Hz, as a separate check at longer periods. It does not change the shifts.

## Which frequency band?

![Regional P arrivals on the same stations in two bands](../validation/passband-selection/Wharton_Wenchuan_P_passbands.png)

**The same stations in two bands.** The thick bottom trace is the mean of all accepted seismograms. Compare the shaded first P with the noise before it.

Some arrays have a clear first P at low frequency but not at high frequency. Fewer stations then pass in the higher band, even if they cover the same area. [Band choices for each array](../validation/compressive-sensing/README.md) · [First-P records for the catalog](../validation/mccc-review/README.md)

## Station weights

In BP, each station has the weight 1/(1 + N), where N is the number of other accepted stations within 250 km. Dense clusters then count for less. MUSIC as originally published weights all stations equally. [What difference does it make?](../validation/station-treatments/README.md)

## First-P polarity across the focal sphere

Stations around the world can see opposite P polarities. The global array uses the IU and II stations in all directions, so its alignment may flip a trace. Regional arrays never flip a trace, because their stations should all see the same polarity.

![GSN polarity and lag controls on three large earthquakes](../decisions/figures/GSN_Maule_Tohoku_Wharton_polarity_and_windows.png)

**Does flipping help?** Here only the polarity rule and the largest allowed shift change. Allowing flips helped for Tohoku and kept fewer stations for Maule. For Wharton it depended on the window. The normal setting allows flips and shifts up to ±5 s. To compare, use `--gsn-polarity allow` or `recorded`, and `--gsn-max-lag 2` or `5`.

![Measured first-P signs against three Global CMT focal mechanisms](../decisions/figures/Maule_Tohoku_Wharton_GSN_P_polarity.png)

**Are the flips real?** For Tohoku, the published mechanism predicts both polarities at the accepted stations. Away from the nodal planes, 32 of 34 signs agree with a ±2 s search, and 32 of 33 with ±5 s. For Maule and Wharton the stations sample only one predicted sign, so they test little. If the mechanism changes along the rupture, look at the first pulse only. [Global CMT, Ekström et al. (2012)](https://doi.org/10.1016/j.pepi.2012.04.002)

## An example of what missing data can do

For the Gorkha earthquake, a longer download recovered enough Australian P records for two arrays, with 48 and 47 stations after all checks. They share some stations. [Australian P records and images](../validation/gorkha-australia/README.md) · [Print this guide](../pdfs/guides/station-selection.pdf)
