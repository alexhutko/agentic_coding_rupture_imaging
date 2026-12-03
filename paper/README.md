# How much does the imaging method change a teleseismic rupture image?

**Working manuscript · 3 December 2026**

## Abstract

We compare four estimates of high-frequency P-wave radiation for the Wenchuan, Tohoku, Wharton Basin and Gorkha earthquakes. For each earthquake, two arrays independently recorded the rupture. Within an array, the four estimators use the same vertical seismograms, P corrections, polarities, passband and source grid. The conventional spectral beam and MUSIC also use identical Fourier coefficients. Their median separation ranges from 8 to 86 km among the eight arrays. Increasing the first-P correlation cutoff moves the median MUSIC position by 0–19 km. Changing the recording array moves it by 29–59 km. These four earthquakes show that station selection, array aperture and estimator each matter, with their relative importance varying through the rupture. The 401-event catalog supplies the conventional BP observations. This paper reports the eight matched comparisons. [Measurements](comparisons/README.md)

## Four earthquakes, four estimators

Several arrays recorded the northeastward Wenchuan rupture, the variable short-period radiation from Tohoku, the conjugate-fault rupture in the Wharton Basin, and the eastward Gorkha rupture. These events provide different tests of an imaging algorithm. The Wharton Basin event is the M8.6 mainshock of 11 April 2012 studied by Meng and colleagues. We use Europe and Australia for that event. Their study used Europe and Japan. [Xu et al., Wenchuan](https://doi.org/10.1029/2008GC002335) · [Meng et al., Tohoku](https://doi.org/10.1029/2011GL048118) · [Meng et al., Wharton Basin](https://doi.org/10.1126/science.1224030) · [Meng et al., Gorkha](https://doi.org/10.1002/2015GL067034)

We first stack the delayed seismograms linearly and by signed second root. We then calculate a conventional beam and a rank-one MUSIC pseudospectrum in the same fixed reference windows. Switching between these last two estimates changes only the estimator. Baseline traces are divided by their first 30 s standard deviation and weighted equally. Further runs change the trace divisor, the station weights, or the first-P selection. The 0.25–1 Hz passband, 2 km grid, catalog depth and source-time reference remain fixed. We report locations every 5 s. Successive 10 s windows overlap. [Reference-window formulation](https://doi.org/10.5047/eps.2012.05.010) · [MUSICBP correspondence](../validation/music-solver/README.md) · [Methods and controls](supporting-information.md)

## Locations and station influence

The matched comparison admits 111 of 236 array–time observations. Each maximum must lie inside the common direct-P grid and exceed 5% of the event maximum in every contrast. We report medians within each array. Differences in the aperture comparison are measured at times eligible in both arrays. The counts describe repeated observations of four ruptures.

![Location differences and spatial agreement for the eight arrays](comparisons/Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.png)

**Figure 1.** Median separation of source maxima after changing the estimator, density weights or first-P selection (left). Spatial rank correlation and overlap of the highest decile compare the conventional spectral beam and MUSIC (right). Parentheses give the number of common times. A 2 km grid interval describes spatial sampling. The resolving power depends on the array. [Vector figure](comparisons/Tohoku_Gorkha_Wenchuan_Wharton_method_comparison.pdf) · [All contrasts](comparisons/summary.tsv)

On the Wenchuan European array the stricter selection removed two of 634 stations. The median MUSIC shift was 0 km. Changing the estimator from conventional spectral beam to MUSIC moved the peak 10 km. On the 36-station Gorkha Alaska array, density weighting alone moved the MUSIC maximum 42 km. The conventional point-source response for this aperture is broad. Switching continents while holding MUSIC fixed gave median separations of 45 km for Gorkha, 29 km for Wenchuan, 59 km for Tohoku and 40 km for Wharton Basin. Differences between continents include propagation along different paths and the azimuthal dependence of radiation. [Station counts](comparisons/station_counts.tsv) · [Independent arrays](comparisons/independent_arrays.tsv)

## What the map shows

A strictly increasing change of color scale preserves the positions and ordering of maxima. On identical stations, the spectral beam and MUSIC give median spatial rank correlations of 0.74–0.95. The intersection divided by the union of their top-decile areas ranges from 0.43 to 0.68. Similar patterns of radiation can therefore coexist with appreciably different maxima. In Australia the two Wharton Basin maxima are 4 km apart at the strongest spectral-beam pulse, 25 s, and 182 km apart at 15 s. In Gorkha Europe the four eligible times have separations of 31, 16, 165 and 142 km. Its 86 km median is especially sensitive to the two later, weaker MUSIC peaks. [Wharton Basin maps](comparisons/Wharton/README.md) · [Gorkha maps](comparisons/Gorkha/README.md)

A dot map adds two decisions. Raising the threshold from 5% to 20% drops the number of above-background MUSIC maxima from 151 to 68 of 236. Requiring one compact half-height lobe reduces those counts to 51 and 39. Applied to the linear beam, the same compactness rule accepts zero of its 202 maxima above 5%. This rule strongly favors narrow peaks and can remove an entire rupture track from a map. Every maximum is tabulated before either test. [Counts for each method and array](comparisons/dot_counts.tsv) · [Paired maps and movies](comparisons/README.md)

## Interpretation and scope

On these arrays, changing the estimator can move a maximum tens of kilometres after fixing station selection. A more stringent onset-correlation cutoff cannot reproduce the effect of choosing another continent. Changing the display threshold can change the apparent continuity of a rupture, even when the underlying locations are identical. A trajectory has greater observational support when independent arrays recover the same sequence of pulses and their point-source responses can resolve the distances involved. The four events were chosen for their published source histories. A population estimate, calibrated locations on these exact station sets, and confidence intervals on individual pulse positions require additional observations.

**Data and credit.** The draft and comparison code were prepared by AI. The observations, earthquake catalog, reference implementations and published rupture interpretations are credited to their original providers. Each event page links to the recording networks. [Sources and acknowledgments](../REFERENCES.md) · [Reproduce the comparisons](../guides/README.md) · [Print manuscript](../pdfs/paper/README.pdf)
