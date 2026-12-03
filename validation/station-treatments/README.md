# What changes when the same stations are processed differently?

These are the same 362 European stations recording the 2015 M7.8 Gorkha earthquake, with the same MCCC shifts and 0.25–1 Hz passband. The source grid is spaced at 2 km. Each movie covers 0–70 s after origin in 5 s steps. The upper maps show the time integral. The lower panels compare the path of the half-height radiation lobe and peak height through time. Each treatment has its own amplitude normalization. [Station measurements](Gorkha_EU_az315_stations.tsv) · [Lobe positions and areas](Gorkha_EU_az315_lobes.tsv) · [Settings](Gorkha_EU_az315_settings.tsv) · [Recording networks](../../catalog_results/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/README.md)

## MUSIC trace policy

MUSIC normally divides each trace by its standard deviation in the first 30 s and gives stations equal weight. With `--trace-policy bp`, it divides by early-P peak amplitude and downweights dense station clusters. Over the 11 windows with an interior, distinct lobe above 5% in both images, the median separation of their centroids is 4.0 km. The largest separation is 20.9 km. [Movie](Gorkha_EU_az315_MUSIC_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_trace_policy.pdf)

![MUSIC rupture path and time history under the BP and MUSIC trace policies](Gorkha_EU_az315_MUSIC_trace_policy.png)

## BP trace policy

Signed second-root BP uses peak normalization and density weights by default. Switching both with `--trace-policy music` changes which part of the grid carries the strongest radiation in some windows. Five windows meet the common lobe criterion. Their median separation is 47.6 km and the largest is 336 km. A separation this large warrants inspecting the competing lobes before assigning a rupture path. [Movie](Gorkha_EU_az315_BP_trace_policy.mp4) · [Figure PDF](Gorkha_EU_az315_BP_trace_policy.pdf)

![Second-root BP under its native trace policy and the MUSIC trace policy](Gorkha_EU_az315_BP_trace_policy.png)

## Station weights

Keeping MUSIC standard-deviation normalization and changing only `--station-weights equal` to `density` moves the centroid by a median 4.6 km across 11 common windows. Density weights divide each station's influence by one plus its number of accepted neighbors within 250 km. [MUSIC movie](Gorkha_EU_az315_MUSIC_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_MUSIC_station_weights.pdf)

![MUSIC with equal and density weights](Gorkha_EU_az315_MUSIC_station_weights.png)

Keeping BP peak normalization and changing only the station weights gives a median shift of 29.7 km across four common windows. At one time the dominant lobe switches by 337 km. [BP movie](Gorkha_EU_az315_BP_station_weights.mp4) · [Figure PDF](Gorkha_EU_az315_BP_station_weights.pdf)

![Second-root BP with density and equal station weights](Gorkha_EU_az315_BP_station_weights.png)

## Aftershock slowness correction

Both methods use `--trace-policy bp` here. Only the travel times change. The median shift of the half-height centroid is 18.2 km for BP (six common windows) and 21.8 km for MUSIC (eleven). The Gorkha table transfers published apparent aftershock locations to this European array. Withholding each aftershock reduced the median epicentral error from about 22 to 12 km. We lack independent locations for the individual mainshock pulses. [Withheld-event tests and original study](../sebp/README.md#withholding-published-locations) · [BP movie](Gorkha_EU_az315_BP_slowness.mp4) · [BP figure PDF](Gorkha_EU_az315_BP_slowness.pdf)

![Second-root BP with ordinary and aftershock-calibrated P travel times](Gorkha_EU_az315_BP_slowness.png)

The MUSIC comparison uses the same corrected station travel times and the same origin-time reference. [MUSIC movie](Gorkha_EU_az315_MUSIC_slowness.mp4) · [MUSIC figure PDF](Gorkha_EU_az315_MUSIC_slowness.pdf)

![MUSIC with ordinary and aftershock-calibrated P travel times](Gorkha_EU_az315_MUSIC_slowness.png)

The 80% competing-lobe cutoff, 5% relative-height cutoff and maps are identical across treatments. The number of retained windows can change. To repeat these comparisons, run the paired program with `--matrix --option-media --trace-policy bp` and the Gorkha European correction table. [Numerical comparisons](Gorkha_EU_az315_comparisons.tsv) · [Methods and command guide](../../guides/README.md) · [Print](../../pdfs/validation/station-treatments/README.pdf)
