# Supporting information

Details behind the [paper draft](README.md), for readers who want to check or repeat a step. The [guides](../guides/README.md) explain the same methods more simply.

| Section | Question |
|---|---|
| [Station influence](#station-influence) | How much does one station count? |
| [Station selection and preprocessing](#station-selection-and-preprocessing) | Which stations are used, and how are they prepared? |
| [Sampling, smoothing and source time](#sampling-smoothing-and-source-time) | How fine are the time steps, and what do the time windows do? |
| [Relative path, extent and velocity](#relative-path-extent-and-velocity) | How are length and speed measured? |
| [Comparing maps and plotted peaks](#comparing-maps-and-plotted-peaks) | What decides which dots are drawn? |
| [Slowness corrections from aftershocks](#slowness-corrections-from-aftershocks) | Can nearby earthquakes correct the positions? |
| [Multiple centroid moment tensors](#multiple-centroid-moment-tensors) | How is the long-period solution tested? |
| [Record length, number of sources and P band](#record-length-number-of-sources-and-p-band) | What changes with longer records? |

## Station influence

**In BP.** Let xᵢ be the shifted, scaled P sample of station i, and pᵢ its share of the array weight, with Σpᵢ = 1.

- The ordinary stack (N = 1) is Σpᵢxᵢ.
- The Nth-root stack first takes the signed Nth root of every xᵢ, then forms the weighted sum B. The amplitude is restored as sign(B)|B|ᴺ, and the power is calculated after that.

So a pulse x that only one station recorded adds px to the ordinary stack, but only pᴺx to the restored one. If all stations recorded the same sample x, both give x. Taking the root of a trace that is already weighted would be a different method. The recorded and the synthetic stacks use the same station weights. [Muirhead and Datt (1976)](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x) · [The program](../codes/bp_stack.py)

**In MUSIC.** The weights are scaled so that Σwᵢ is the number of stations, and D = diag(√wᵢ). At each frequency, the data matrix X has one row per station and one column per taper. The signal part is estimated from DX. For each map point, the predicted phases a are weighted in the same way (Da) and compared with the noise part. The MUSIC value is the squared length of Da divided by the squared length of its projection on the noise part. The ordinary beam shown beside it uses the same DX and Da.

With equal weights, the maps are the same as those of the authors' program when the Fourier frequencies match. Weighting by station density is only a matter of geometry. It does not assume anything about the noise. [Schmidt (1986)](https://doi.org/10.1109/TAP.1986.1143830) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118) · [Direct numerical comparison](../validation/music-solver/README.md)

## Station selection and preprocessing

| Question | What is done, and the test |
|---|---|
| Which stations enter an array? | All HHZ and BHZ channels at 30°–90°, where P arrives directly. One vertical channel per station, HHZ if there is one. Stations are grouped by direction, plus a global array at lower frequency where possible. How large an array can be depends on how far its stations still record the same waveform. [Station selection](../guides/backprojection.md#stations-and-p-arrival-times) |
| Are the stations lined up on the same pulse? | Noise and cross-correlation are checked, and then the first motion against the other stations. At Palu, a first window of 30 s removed a split of 4.35 s between two groups of the original 26 stations. At Kaikōura, where P starts weakly, a first pass at lower frequency helps, within limits. [Palu](../validation/music-reference/palu-mccc/README.md) · [Kaikōura](../validation/kaikoura/README.md) · [Catalog seismograms](../validation/mccc-review/README.md) |
| Are dense clusters of stations redundant? | The catalog keeps stations at least 10 km apart. With density weights, a station with K neighbors within 250 km has the weight 1/(1 + K). The spacing changes which stations are used. The weights change only how much they count. [Spacing tests](../validation/station-spacing/README.md) · [Tests of array size](../validation/station-density/README.md) |
| Does the instrument response matter once the traces are scaled? | For Wenchuan from Europe, raw counts and corrected velocity gave similar positions. For Maule from the GSN, removing the response changed which stations passed, and two competing peaks could be more than 200 km apart. Ground velocity is used. [Tests at two times](../validation/instrument-response/README.md) |
| How do scaling and correlation differ? | Scaling divides a whole seismogram by one number: its largest early P value, or its standard deviation from 0 to 30 s. The correlation (CCC) measures how similar the first P at 0.02–1 Hz is to the stack of the other stations. An extra limit of 0.85 tests this separately. [Record sections](../validation/mccc-review/README.md) |

## Sampling, smoothing and source time

**Sampling.** Seismograms have 50 samples per second. Using the nearest sample keeps the rounding error of each station below 0.01 s. The stack is calculated every 0.26 of the shortest period, which is 0.26 s at 1 Hz. The global array has longer periods and larger steps. [Tests at 25–100 samples per second](../validation/sampling/README.md) · [Stack interval and speeds for Wenchuan](../validation/beam-interval/README.md)

**Smoothing in the catalog.** At each map point, the squared stack is averaged over a 5 s Hann window (regional arrays) and then again over 10 s. The largest value on each one-second map gives the curve of peak power. Both windows are used in full length. [Test of shorter windows](../validation/hann-trimming/README.md)

**In the BP and MUSIC comparison.** The map points are 2 km apart, with one map per second. BP is a third-root stack, averaged over a 10 s Hann window at 1 Hz. MUSIC and CS use windows of 10 s, or 12 s in the lower band used for Wharton from Australia and Wenchuan from Alaska. The time in the seismogram is converted to time at the source with the mean P travel time of each map point. The comparison of all three methods also uses 2 km. [Settings for all six earthquakes](comparisons/README.md) · [Test with a known pulse](../validation/music-timing/README.md)

**One station list for all stacking roots.** Four arrays test the roots N = 1, 2 and 3 with the same stations and time shifts: Gorkha (Alaska), Maule (Antarctica), Tohoku (North America) and Wharton (Europe). The record sections show the correlation measured again from the predicted P to the end of the original window, and the station table lists both values. One Tohoku station, 2D.OBS06..BHZ, had 0.58 in the original window and 0.49 in the longer one. The reference comparison with 395 stations keeps it. The catalog limit of 0.55 applies to the longer window, which leaves 394. [Tohoku seismograms](comparisons/Tohoku/NA_az040/Tohoku_NA_az040_stations_and_P.pdf) · [Station selection and alignment](../guides/station-selection.md)

**A source that seems to move.** In ordinary BP, each map point uses its own part of the seismograms. A source that stays in place can then seem to move toward the array as its signal grows and fades. MUSIC uses one fixed window for the whole map. In a test with the Tohoku stations, the ordinary stack moved 24 km along the direction to the array. Both methods with a fixed window stayed at the true point. [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010) · [Positions in this test](../validation/music-solver/Tohoku_stationary_pulse_reference_windows.tsv)

## Relative path, extent and velocity

**What is followed.** On each map, the patch around the strongest point, down to half of its height, is followed. Its position is its center. For MUSIC, height is measured above the theoretical background of one per frequency. A patch is used only if:

- it reaches 5% of the largest value of that method for the earthquake,
- it is not cut off by the edge of the map, and
- no separate patch reaches 80% of its height.

BP and MUSIC are compared at the same accepted seconds. A second table uses only the seconds that both arrays share. The depth, the P wave, the 2 km grid and the 10 s windows are the same for all. The Gorkha map reaches ±280 km, so that broad patches are not cut off. [Results within each array](comparisons/rupture_tracks.tsv) · [Times shared by both arrays and methods](comparisons/common_array_tracks.tsv)

**A common starting point.** Within the first 30 s, the second is chosen at which the weakest of the four series is as strong as possible. Each path is then moved so that it starts from its own position at that second. No later point is used. Moving a path does not change its length or speed. The tables keep the true coordinates of the starting point. Distances are measured along N45°E for Wenchuan and N105°E for Gorkha. For Tohoku and Wharton Basin, north and east are given instead, because the direction changes. Each earthquake page also shows the paths on a map, and the patches at one time. [Coordinates of the paths](comparisons/relative_coordinates.tsv)

**Length.** The 5th to 95th percentile of the positions along the chosen direction. The tables also give the width across it, and the 90th percentile of all distances between two points. None of these is the area of slip.

**Speed.** A line is fitted to distance against time with the Theil–Sen method, which is insensitive to outliers. It uses times after 10 s, and only seconds at which both methods agree to within one width of the point-source image (at half power). A speed is given only if:

- at least five shared seconds span 20 s,
- the point-source image fits on the map,
- both paths are longer than 1.5 point-source widths, and
- distance grows with time (rank correlation of at least 0.7).

All positions are published, also those that were not used in the fit. Neighboring seconds share data, so the points are not independent. Further tests change the contour (40 or 60%), the smallest accepted height (10 or 20%), the stations and the weights. [The program](../codes/compare_rupture_tracks.py)

**The Earth model.** All six earthquakes use iasp91. To test this, sources 200 km on either side of the epicenter were given iasp91 travel times and then located with ak135. The 16 positions moved by 0.09–1.56 km. Real changes along the path, which neither model has, need nearby earthquakes to measure. [All positions](comparisons/relative_travel_times.tsv) · [iasp91](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [ak135](https://doi.org/10.1111/j.1365-246X.1995.tb03540.x)

## Comparing maps and plotted peaks

Third-root BP (N = 3) and MUSIC are compared on two color scales: the height relative to the maximum, and the rank of each map point (percentile). Stretching the colors does not move a maximum or change the order.

**What decides whether a dot is drawn:** the height limit, a second peak of similar height, and how broad the patch is. All peaks are saved before these rules are applied.

**What the array can resolve.** The same filtered triangular pulse is given to every station, as if it came from the hypocenter. Its third-root image, summed over time and with the real station weights, gives the contour at half power that both methods use for comparison. [Measurements for BP and MUSIC](comparisons/summary.tsv) · [Number of dots at each limit](comparisons/dot_counts.tsv) · [The authors' MUSIC program compared](../validation/music-solver/README.md)

## Slowness corrections from aftershocks

SEBP measures, at each station, one time offset and two horizontal changes of the P time, from aftershocks with independent locations. The same table serves BP and MUSIC.

- The Maduo workshop example checks the program.
- Gorkha and Noto test how well aftershocks left out of the fit are located, and how the mainshock image changes.
- A new selection of stations needs aftershock records at those same stations.
- The six earthquakes of the paper use uncorrected iasp91 times for all methods.

[SEBP tests](../validation/sebp/README.md) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034) · [Fan and Shearer (2017)](https://doi.org/10.1002/2017JB014495)

**One change at a time.** With the station list fixed, the weights, the scaling, or the slowness correction are changed. The table gives how far the center of the patch moves at the same seconds after 10 s. Weak patches and competing peaks can change the path. [Median and largest changes](../validation/station-treatments/centroid_changes.tsv) · [Movies](../validation/station-treatments/README.md)

## Multiple centroid moment tensors

The inversion fits ground displacement in meters on three components. Station gains are kept, and each source has its own moment tensor without volume change. The misfit is summed with the same weights as in the fit and divided by the recorded energy. Positions, times and tensors are published for every number of sources tried. The search is repeated with other stations, and the finished solutions predict stations that were not used. Tests with synthetic sources, other depths and durations, and published positions all use PREM. This describes the first method, used until December 10, 2026. [Its tests](../validation/multi-cmt/README.md) · [The present method and how to run it](../guides/multi-cmt.md)

## Record length, number of sources and P band

**Sumatra 2004 (test with the first multi-CMT method).** The first hour of W phase and nine hours of long-period waves were compared on seven independent stations. Each explains different parts best. The long record favors three sources, and the short one four. Both give little reliable moment in the north, compared with Tsai et al. **Tohoku 2011 (same method).** In a search with five sources, the two latest are only 2 s apart. [Present solutions](../guides/multi-cmt/events/README.md) [Models and misfits](../validation/multi-cmt/source-tests/README.md) · [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813)

**P bands.** Each figure with four methods names the band and the number of stations of every P-wave panel. Wharton from Europe uses a 10 s MUSIC window at 0.5–1 Hz. Illapel at low frequency uses CS at 0.08–0.5 Hz with a 14 s window. Runs with one common band show the effect of the method alone. [Six figures and movies](comparisons/README.md) · [Parameters of the Wharton study](https://tectonics.caltech.edu/slip_history/2012_Sumatra/back_projection/) · [Parameters of the Illapel study](https://doi.org/10.1002/2017JB014265)

[Paper](README.md) · [User guide](../guides/README.md) · [Print this page](../pdfs/paper/supporting-information.pdf)
