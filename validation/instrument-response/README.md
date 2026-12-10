# Instrument response in the Wenchuan and Maule backprojections

**In short:** Must the instrument response be removed? For a good array it hardly matters: Wenchuan from Europe moves by a few kilometers at most. For the sparse global array at Maule, small changes in the first P changed which stations were accepted, and the strongest peak jumped by more than 200 km. The response is always removed.

Peak-normalized counts gave nearly the same source locations as corrected velocity on the well-resolved Wenchuan European array. On the sparse Maule GSN array, using counts changed which stations passed the first-P checks. At the same source second a different lobe could then be strongest, more than 200 km from the velocity maximum. The catalog continues to correct the seismograms to ground velocity. [Print report](../../pdfs/validation/instrument-response/README.pdf)

## Two source times per earthquake

The table gives great-circle separation of the signed second-root maxima of velocity and counts at the stated second. Both calculations searched the full 2 km source grid and refined the strongest candidate locations to 0.5 km. The time shift compares interior local maxima in the same pulse window. Correlation is between the two power maps over their common direct-P coverage. The power ratio is counts divided by velocity after individual trace normalization.

| Stations and P corrections | Time after origin | Shift (km) | Time shift (s) | Map correlation | Power ratio |
|---|---:|---:|---:|---:|---:|
| Wenchuan, fixed 70 | 7 s | 1.12 | 0 | 0.9991 | 0.705 |
| Wenchuan, fixed 70 | 57 s | 2.48 | 0 | 0.9995 | 0.712 |
| Wenchuan, repeat selection, 70 / 66 | 7 s | 1.50 | 0 | 0.9999 | 1.008 |
| Wenchuan, repeat selection, 70 / 66 | 57 s | 1.58 | 0 | 0.9994 | 0.996 |
| Maule, fixed 13 | 72 s | 0.00 | 0 | 0.9962 | 1.063 |
| Maule, fixed 13 | 129 s | 5.41 | no counts peak | 0.9943 | 0.956 |
| Maule, repeat selection, 13 / 11 | 72 s | 224.34 | −3 | 0.9107 | 0.888 |
| Maule, repeat selection, 13 / 11 | 129 s | 246.25 | no counts peak | 0.8423 | 1.775 |

The two times were chosen from the calibrated data before comparing counts. The test used the largest archived pulse and sought a second local maximum at 20–50% power, favoring an isolated interior source. For the reduced Wenchuan array the test ranked the archived pulse times on a 10 km survey of the corrected seismograms. The 7 s pulse reached 63% of the 57 s pulse on the final 2 km map. Maule’s 129 s pulse reached 45% of its maximum. The local comparison intervals were 1–13 and 51–63 s at Wenchuan, 66–77 and 126–130 s at Maule. No interior local maximum of the counts curve occurred in the last interval. The 0.00 km result at 72 s means both refined maxima occupied the same sampled location. The original 2 km grid maxima were neighboring cells. [Wenchuan window histories](Wenchuan_pulse_windows.tsv) · [Maule window histories](Maule_pulse_windows.tsv)

## Wenchuan, China · Europe · 0.25–1 Hz

All 70 corrected traces passed the repeated quality checks. Four counts records were rejected for reversed first-P correlation, leaving 66. Their StationXML identifies L4-3D sensors. The forward counts-per-velocity response of these instruments changes in amplitude by a factor of about 11.4 across the imaging band and has a phase of about 137° at 0.5 Hz. The median first-P correlation between the two versions of the same trace was 0.999 across the fixed array. For these four stations it ranged from −0.574 to −0.422. Peak normalization removes a constant gain and retains this frequency-dependent effect. With all 70 traces forced into the stack, the reduction in peak power was about 29% at both seconds. After repeating selection, the two pulse powers agreed within 1%, and each map had one isolated half-power lobe. The simulated point source had a half-power footprint of about 65 × 48 km on the fixed array. [Station decisions and P corrections](Wenchuan_stations.tsv) · [Instrument responses](Wenchuan_instrument_phases.tsv) · [Second-root measurements](Wenchuan_snapshots.tsv)

![Wenchuan source maps](Wenchuan_instrument_response.png)

**Figure 1.** M7.9 Wenchuan, China, European array, 0.25–1 Hz. Shading is counts beam power divided by its snapshot maximum. Contours mark half the peak power of each calibration. Circles and crosses locate their refined maxima. Both times are seconds after origin. [Figure PDF](Wenchuan_instrument_response.pdf)

![Wenchuan station distribution and seismograms](Wenchuan_stations_and_P_waves.png)

**Figure 2.** M7.9 Wenchuan, China. Symbols locate the stations accepted with each calibration. Map color gives the median stack CCC from the reductions that accepted each station. Each seismogram is normalized by its peak in the displayed window. Shading marks the −5 to +35 s correlation between counts and velocity. The lower pair shows an L4-3D station. [Figure PDF](Wenchuan_stations_and_P_waves.pdf)

## Maule, Chile · GSN · 0.05–0.25 Hz

Of the 38 original GSN candidates, the corrected run reproduced the catalog’s 13 stations, their polarities and their P corrections. The counts run retained 11. Ten stations were common to both. II.HOPE entered the array and IU.AFI, IU.HKT and IU.SSPA left it under the broadband first-arrival consistency check. No common station changed polarity. The median change in static correction was 0.071 s among those ten. In the original 13-station set, the median counts–velocity trace correlation was 0.998, and the lowest was 0.973.

The calibrated 72 s map had three half-power lobes, and the 129 s map had fourteen. On the fixed 13-station array the calibrated point-source footprint was approximately 83 × 60 km. After repeating selection, the counts maximum at 69 s was 28 km from the corrected maximum at 72 s. At 72 s itself the two maxima were 224 km apart. Repeating both calculations on just the ten common stations, with each branch retaining its own shifts, signs and normalization window, reduced the same-second shifts to 2.47 km at 72 s and 1.58 km at 129 s. The distant jumps are sensitive to station membership. These GSN maps do not establish a rupture jump between the competing source locations. [Station decisions and P corrections](Maule_stations.tsv) · [Instrument responses](Maule_instrument_phases.tsv) · [Second-root results on fixed and reselected stations](Maule_snapshots.tsv)

![Maule GSN source maps](Maule_instrument_response.png)

**Figure 3.** M8.8 Maule, Chile, GSN, 0.05–0.25 Hz. Colors and symbols follow Figure 1. Several distinct source regions reach half maximum power in the same second. Their ranking changes with station selection. [Figure PDF](Maule_instrument_response.pdf)

![Maule GSN stations and seismograms](Maule_stations_and_P_waves.png)

**Figure 4.** M8.8 Maule, Chile. The station map distinguishes common stations from those retained only with velocity or only with counts. The lower seismograms show IU.SSPA, which passed the first-P checks with corrected velocity. Colors and shading follow Figure 2. Both traces are peak-normalized in the displayed window. [Figure PDF](Maule_stations_and_P_waves.pdf)

## Preprocessing time and controls

Four alternating pairs were timed on one CPU using local MiniSEED, with the ObsPy plugins loaded before timing. On Wenchuan’s 70 stations the medians were 6.58 s for corrected velocity and 1.44 s for counts. On Maule’s 38 GSN candidates they were 2.00 s and 0.89 s. Applying these fractions to the corresponding archived preprocessing stages gives roughly 70 s saved on Wenchuan Europe (9% of the complete 749 s event) and 1.2 s on Maule GSN (0.06% of the complete 1,917 s event). These projections cover only the tested array within each event. [Wenchuan paired timings](Wenchuan_timing.tsv) · [Maule paired timings](Maule_timing.tsv)

Both branches use the same archived verticals, detrending, taper, antialiasing, 50 Hz trace sampling, bandpass, source grid, trace normalization rule and full Hann windows. The counts branch omits StationXML loading and the catalog deconvolution to velocity, including its stabilizing prefilter. For the fixed tests, station membership, neighbor weights, shifts, signs and the normalization interval are identical. Wenchuan’s 70 records were selected from the catalog’s 634 retained European stations at a 269.45 km minimum separation for this experiment. With selection repeated, each branch uses its own accepted stations, P shifts, polarities and automatic normalization endpoint. GSN permits relative polarity reversals. Each corrected fixed-station list seismogram reproduced the archived filtered samples exactly. The Maule short-window control also reproduced the archived peak histories. Both events were checked against the full-clock solver at sampled grid points. Two snapshots do not constrain rupture velocity.

To repeat from the archived inputs, run each command under the project’s resource guard, with one CPU and the same temporary directory. The analysis writes tables to the report directory and keeps the comparison arrays in the temporary directory.

```sh
python codes/prepare_response_comparison.py WORK REPORT
python codes/check_instrument_response.py WORK REPORT
python codes/plot_instrument_response.py WORK REPORT
```

The USGS origins locate the trial sources. ObsPy applies the recorded instrument responses before stacking. The table gives the paired calculations. [Wenchuan](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Maule](https://earthquake.usgs.gov/earthquakes/eventpage/official20100227063411530_30) · [ObsPy](https://doi.org/10.1785/gssrl.81.3.530) The Maule station selections used the IRIS/IDA and IRIS/USGS Global Seismograph Network deployments. [II dataset](https://doi.org/10.7914/SN/II) · [IU dataset](https://doi.org/10.7914/SN/IU) · [Network datasets for the published station tables](../network_citations.tsv)
