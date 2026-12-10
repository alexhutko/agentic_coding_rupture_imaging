# Waveform sampling and source location

**In short:** The program reads each seismogram at 50 samples per second and uses the nearest sample. Is that fine enough? Yes. On two well-recorded arrays, rounding moves a peak by far less than the width of the point-source response. 25 samples per second would allow timing errors up to 20 ms, 50 allows 10 ms and 100 allows 5 ms.

The catalog uses 50 Hz waveforms and the nearest sample at each station. A comparison on observed seismograms tests how rounding the delay changes the position and strength of a local maximum. The MCCC shifts, station list, weights based on neighboring stations, filter and all time slices were held fixed. At 25 Hz the largest possible rounding error is 20 ms. A 50 Hz lookup halves it and a 100 Hz lookup reduces it to 5 ms. These lookup tests interpolate the normalized seismogram and its signed root once per station before stacking. A separate complete Palu comparison resamples from the archived waveforms and repeats MCCC and station selection. [Complete-event elapsed times](../timing/Palu-complete-sampling.tsv) · [Palu locations after waveform reprocessing](Palu-reprocessed-rates.tsv)

## Well-resolved European array images

The European arrays span 296°–345° azimuth from Wenchuan and 296°–343° from Mandalay. The 0.25–1 Hz P waves have one half-power lobe in both selected frames. The synthetic half-power widths are 76 × 48 km for Wenchuan and 74 × 51 km for Mandalay. The full 2 km grid was searched independently for both methods. Refinement covers every coarse cell within 2% of either peak, with a margin that expands if the maximum falls on its edge. The final 100 Hz comparison uses a nominal 0.0625 km search interval. The two observations in each pair share most of their temporal averaging windows.

| Event | N stations | Time after origin | Relative power | Shift with 100 Hz lookup |
|---|---:|---|---|---|
| Wenchuan, China | 574 | 6, 7 s | 49%, 50% | 1.18, 0.35 km |
| Mandalay, Myanmar | 1,336 | 51, 52 s | 43%, 53% | 0.59, 0.31 km |

The archived power maps and filtered waveforms suffice to repeat the comparison. The command checks the original grid before refining the two peaks. Add `--save-maps EVENT.npz` to keep these two time slices for the [figure script](../../codes/plot_delay_sampling.py).

```sh
python codes/check_fractional_delays.py EVENT_DIRECTORY EU_az320 paired.tsv \
  --lookup-hz 100 --isolated --subdivisions 32
```

**Kaikōura cross-correlations.** The same native-rate P seismograms were compared at 25, 40 and 50 Hz after antialiasing. Nine station pairs passed the correlation threshold. The largest lag change from 50 to 25 Hz was 0.000198 s. See the [method and interpretation](../../guides/backprojection.md), [station-pair measurements](station-pair-lags.tsv) and [direct-P slowness calculations](direct-P-slowness.tsv).

![Wenchuan and Mandalay paired backprojection maps](Wenchuan_Mandalay_paired_snapshots.png)

**Figure 1.** 12 May 2008 M7.9 Wenchuan (574 stations) and 28 March 2025 M7.7 Mandalay (1,336 stations), recorded in Europe at 32.0°–89.3° and 31.6°–89.5°, respectively. Colors give second-root beam power relative to the strongest power of the interpolated earthquake image across all grid points and times. The solid white and dashed black contours enclose half the peak power of each snapshot for fractional delays and 100 Hz lookup, respectively. Crosses and open circles mark the two refined maxima. The arrows point toward Europe. Coordinates are in kilometers from each epicenter. [Vector figure](Wenchuan_Mandalay_paired_snapshots.pdf) · [Paired second-root measurements](paired-source-maxima.tsv)

The contours nearly coincide even where the summit shifts by about a kilometer. Refining from 0.25 to 0.0625 km changes which local sample ranks highest in the rounded-delay field. Peak positions should be quoted at a precision consistent with the array response. At +19 and +20 s the 44-station Palu Australian array had multiple half-power lobes. Its 7.2 km shift at +20 s illustrates peak ambiguity. The separate 0.5–2 Hz Palu test used 51 stations at 30.19°–43.52° and 50 Hz waveforms. At +2 and +3 s both observed peaks had one half-power lobe. Rounding to 50 Hz shifted the signed-root peaks 1.79 and 0.56 km, respectively, on the 0.25 km refinement.

The source coordinates and timings use USGS origins and direct-P times in iasp91. [Wenchuan](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Mandalay](https://earthquake.usgs.gov/earthquakes/eventpage/us7000pn9s) · [Kaikōura](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i) · [Kennett and Engdahl (1991)](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [Network datasets for the published station tables](../network_citations.tsv)
