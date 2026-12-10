# Interstation spacing and P-wave source locations

**In short:** How close together may stations be? Only one station is kept within 10 km. On three arrays, this moved the strongest and a weaker pulse by less than 3 km, and their times did not change. The point-source response is tens of kilometers wide or more, so such shifts are small.

The catalog uses **10 km minimum interstation spacing** after waveform quality control. On three continental arrays, this was the largest tested spacing for which the two source positions remained within 3 km of the unthinned control and within one second at every finer spacing. When each station set is compared directly with the next denser set, all six locations stayed within 3 km starting at 5 km spacing. The experiment measures the repeatability of a beam maximum. The point-source responses are tens to more than 100 km wide.

## Observed sources

| Earthquake and array | Epicentral distances | Stations before → after | Strongest pulse | Weaker pulse | Position shift, strongest / weaker |
|---|---|---:|---:|---:|---:|
| M7.5 Elbistan, Europe | 30.2°–48.6° | 176 → 116 | 16 s | 3 s, 33% | 0.00 / 1.27 km |
| M8.3 Illapel, North America | 70.0°–89.8° | 635 → 524 | 28 s | 14 s, 25% | 0.00 / 0.00 km |
| M7.7 Mandalay, Europe | 70.0°–89.5° | 834 → 663 | 30 s | 18 s, 21% | 0.00 / 2.70 km |

Times are seconds after origin. The percentages are relative to the maximum unthinned signed second-root beam power on that array. The table uses a 0.25 km refinement of the source grid. All six pulse times stayed unchanged to the one-second output interval. Both pulses on each array remained single-lobed at half power. At 10 km, the epicentral-distance ranges retained their endpoints in all three cases. The greatest change in an azimuth endpoint was 0.06°. The half-power widths at the strongest instant of the synthetic response changed by less than 1 km along either principal axis. [Elbistan measurements](Elbistan-quarter-km.tsv) · [Illapel measurements](Illapel-quarter-km.tsv) · [Mandalay measurements](Mandalay-quarter-km.tsv)

![Station maps, retained counts and displacement of two sources for Elbistan, Illapel and Mandalay](Elbistan_Illapel_Mandalay_station_spacing.png)

**Figure 1.** Station selection and P-wave source sensitivity for the M7.5 Elbistan, M8.3 Illapel and M7.7 Mandalay earthquakes. The top maps show stations retained at 10 km in red and omitted stations in gray. The middle panels give the number retained at each tested spacing. The lower panels show the distance between the unthinned source and the source at the local power maximum after thinning, using a 0.5 km refinement. The legend identifies each pulse by its time after origin and percentage of peak unthinned power. The dotted line marks 3 km. The vertical line marks the 10 km catalog setting. Spacings are shown at equal horizontal intervals for legibility. [Vector figure](Elbistan_Illapel_Mandalay_station_spacing.pdf) · [Caption](Elbistan_Illapel_Mandalay_station_spacing.txt) · [Printable report](../../pdfs/validation/station-spacing/README.pdf)

## Comparison between successive station spacings

Changing minimum station spacing from 20 to 10 km gave the following epicentral separations between the two estimates of each source. Distances were measured directly between peak coordinates on the 0.25 km refinement. All six pulse times agreed to the 1 s output interval.

| Earthquake and array | Stations at 20 → 10 km | Strongest pulse | Position change | Weaker pulse | Position change |
|---|---:|---:|---:|---:|---:|
| Elbistan, Europe | 109 → 116 | 16 s | 1.41 km | 3 s | 0.00 km |
| Illapel, North America | 464 → 524 | 28 s | 0.00 km | 14 s | 1.58 km |
| Mandalay, Europe | 537 → 663 | 30 s | 2.50 km | 18 s | 5.27 km |

Mandalay’s 18 s pulse moved another 4.07 km when spacing decreased from 10 to 5 km. At 5, 2 and 1 km it occupied the same refined grid cell. Using all 834 quality-passed stations moved it 1.58 km from the 1 km result. Across all six pulses, the largest change in any of the last three steps (5 → 2 → 1 → 0 km) was 2.50 km. These distances describe the maximum within a much broader beam. Mandalay’s half-power point-source response was approximately 109 by 77 km. [Successive peak coordinates compared at both grid refinements](successive-peak-shifts.tsv)

### Number of stations retained

The first three columns of counts give the arrays used for the source-location comparison. The two archive columns apply the same spacing rule to the wider 30°–90° European arrays used for timing. Those earlier runs had already thinned dense clusters. Of their original 574 Wenchuan and 1,339 Mandalay stations, 567 and 1,295 passed the additional P-stack correlation check. Zero spacing keeps every station that passed the checks for that experiment.

| Minimum spacing (km) | Elbistan, Europe | Illapel, North America | Mandalay, Europe | Wenchuan archive | Mandalay archive |
|---:|---:|---:|---:|---:|---:|
| 200 | 22 | 79 | 47 | 91 | 131 |
| 100 | 50 | 182 | 129 | 209 | 323 |
| 50 | 86 | 311 | 275 | 391 | 665 |
| 30 | 99 | 405 | 419 | 487 | 960 |
| 20 | 109 | 464 | 537 | 519 | 1,138 |
| 10 | 116 | 524 | 663 | 539 | 1,233 |
| 5 | 136 | 572 | 725 | 542 | 1,256 |
| 2 | 148 | 584 | 760 | 544 | 1,266 |
| 1 | 158 | 590 | 775 | 544 | 1,269 |
| 0 | 176 | 635 | 834 | 567 | 1,295 |

The 20 → 10 km changes were net gains of 7, 60 and 126 stations for Elbistan, Illapel and the distant Mandalay array. The corresponding gains for the two timing arrays were 20 and 95 stations. [Station counts for all five arrays](station-counts.tsv)

## Station selection and controls

Each array used one vertical seismogram per station, 0.25–1 Hz filtering and 50 samples/s. To pass the initial SNR test, the peak P amplitude had to exceed twice the peak noise amplitude. MCCC supplied the station corrections. An independent two-window first-P check rejected ambiguous delays. Each polarity-corrected and aligned first P was correlated with the stack of the other accepted stations in the imaging band. The regional threshold was 0.55. The surviving stations were considered in descending correlation order, breaking ties by SNR and then station ID. Each retained station excluded lower-ranked neighbors within the specified radius. Every omitted station lay within that radius of a retained station. Stations without a nearby neighbor were preserved. For each subset the test recalculated the normalization window and counted neighbors among the retained stations using a fixed 250 km radius. A station with K neighbors received weight 1/(1 + K). The observed and synthetic beams used the same weights, normalized to sum to one. [Elbistan station list](Elbistan-stations.tsv) · [Illapel station list](Illapel-stations.tsv) · [Mandalay station list](Mandalay-stations.tsv)

Elbistan and Illapel were aligned and imaged within their respective distance bands. For Mandalay, 1,040 stations passed the first alignment in a distant-only European array, but the broadband first-P detector found no sustained onset. That failure was retained. The test then used the usual 30°–90° European alignment, selected only its quality-passed 70°–90° records, and ran both the unthinned and thinned beams on those records. The nearer records contributed to the alignment reference only. The narrower Mandalay distance interval therefore tests a different alignment condition from Illapel.

Before thinning, the test selected the strongest source-time maximum and a distinct local maximum between 20% and 50% of that power. Among weaker maxima with a single half-power lobe, it chose the strongest. It scanned the full 2 km grid over each pulse, up to five seconds on either side, bounded by the neighboring minima in the unthinned power history. Both centered averaging windows were included. It recorded the peak at the original second and at the strongest interior local maximum of the same pulse after thinning. It searched again on a 0.5 km grid around every region reaching 98% of the coarse peak. At 20, 10, 5, 2 and 1 km station spacing the test repeated the location search at 0.25 km. Every unthinned replay reproduced the archived full-grid power within 0.005% of the pulse peak. Changes of a few kilometers should be interpreted alongside the much broader array response.

At 200 km the two Elbistan locations moved 11.4 and 5.0 km, the weaker Illapel source moved 4.0 km, and the two Mandalay sources moved 15.1 and 10.1 km. At 100 km all six moved less than 3 km. At 50, 30 and 20 km, Mandalay’s strongest pulse moved 4.7 km on the 0.5 km refinement. At 20 km, refining to 0.25 km placed that shift at 2.5 km and the weaker source shift at 4.3 km. At Illapel, 30 and 50 km also broadened the weaker observed lobe sufficiently to change its isolation flag. A denser subset can change which of several nearby cells carries the most power. No other event times are certified by this two-pulse test. [Elbistan sweep](Elbistan-peaks.tsv) · [Illapel sweep](Illapel-peaks.tsv) · [Mandalay sweep](Mandalay-peaks.tsv)

Complete reruns through the event driver reproduced the station IDs and the two local maxima in the 10 km Elbistan case and in the 100 km Elbistan and Illapel cases. The strongest source remained the global maximum of the complete time history in all three reruns. [Whole-array replays](whole-array-replays.tsv)

## Effect on elapsed time for a complete earthquake

| Earthquake | Recorded event time | European stations at 10 km | Projected event saving at 10 km | European stations at 100 km | Projected event saving at 100 km |
|---|---:|---:|---:|---:|---:|
| Wenchuan | 926 s | 574 → 539 | 7 s, 0.7% | 574 → 209 | 115 s, 12.4% |
| Mandalay | 1,738 s | 1,339 → 1,233 | 25 s, 1.4% | 1,339 → 323 | 195 s, 11.2% |

A separate test replayed the European arrays from the earlier one-CPU, 50 Hz Wenchuan and Mandalay runs. Those station sets had already undergone the previous dense-cluster selection. Each replay used roughly 2,000 evenly spaced grid points, the entire original sequence of time slices, and the production code for the observed beams and shared-pulse array response. The two settings ran in alternating order, and each measured time ratio was applied to its own stage in the recorded event. All other arrays, preprocessing, alignment, plotting and movies kept their measured time. These projections isolate the effect of further thinning the archived array.

The 10 km estimates are small relative to run-to-run variability on a shared host. Only the more aggressive 100 km option projected a saving above 10% on these complete events. At a given trial location and source time, removing half the stations removes half the weighted additions. The power averaging, movie rendering and much of the shared point-source calculation have different costs. [Wenchuan at 10 km](Wenchuan-10-timing.tsv) · [Mandalay at 10 km](Mandalay-10-timing.tsv) · [Wenchuan at 100 km](Wenchuan-100-timing.tsv) · [Mandalay at 100 km](Mandalay-100-timing.tsv)

## Reproducing the experiment

Use the catalog event origin and seismograms on disk with `codes/run_BP.py`. For an unthinned control, add `-minspacing 0 -save-spacing-input -narrays 1 -nolf -noanim -prepared` and use a separate output directory. For Elbistan set `-dmin 30 -dmax 50`. For Illapel set `-dmin 70 -dmax 90`. For Mandalay set `-dmin 30 -dmax 90 -stack-distance 70 90`. Then run `python codes/check_station_spacing.py EVENT_DIRECTORY EVENT_NAME OUTPUT_DIRECTORY`. The optional `--subdivisions 8 --spacing 20 10 5 2 1` produces the quarter-kilometer repeats. The station lists give every quality-passed station, its measured correlation and SNR, and its inclusion at each spacing. [Spacing experiment](../../codes/check_station_spacing.py) · [Whole-event timing replay](../../codes/benchmark_station_spacing.py)

The station counts and peak displacements are measurements made here on three earthquakes. The origins used to construct the source grids are from ComCat. [Elbistan](https://earthquake.usgs.gov/earthquakes/eventpage/us6000jlqa) · [Illapel](https://earthquake.usgs.gov/earthquakes/eventpage/us20003k7a) · [Mandalay](https://earthquake.usgs.gov/earthquakes/eventpage/us7000pn9s) · [Network datasets for the published station tables](../network_citations.tsv)
