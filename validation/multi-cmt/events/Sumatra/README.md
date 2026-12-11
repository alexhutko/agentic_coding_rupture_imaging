# 2004-12-26 Sumatra–Andaman, M9.1

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/README.md)

The inversion recovers a north-northwestward progression. The three selected centroids span 658 km over 172 s. Tsai and colleagues followed the rupture farther north, to 13.29°N at 490 s. Their five sources sum to 1.17 × 10²³ N m. The three found here sum to about 4.0 × 10²² N m. Even at their five fixed centroids the inversion recovers only 5.6 × 10²² N m from the nine-hour records. Fitting the minor-arc waves at those same five centroids gives 8.0 × 10²² N m. The later mantle-wave orbits change the moment estimate substantially. The length and moment of the published rupture remain under-recovered with this one-dimensional model. [Tsai, Nettles, Ekström and Dziewonski (2005), Tables 1 and 2](https://doi.org/10.1029/2005GL023813)

![Sumatra long-period centroid mechanisms, moment rates and model comparison](Sumatra_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Sumatra_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Sumatra_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Sumatra long-period stations and test seismograms](Sumatra_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 27 stations used for fitting, 9 for choosing how many centroids to retain, and 10 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 200–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Sumatra_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

The same earthquake also has an independent inversion cut at one hour, with the same seven new stations predicting both early and late waves. [First hour versus nine hours](../../source-tests/README.md#how-much-record-does-sumatra-need)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.485 | 0.508 |
| 2 freely fitted | 0.445 | 0.456 |
| **3 freely fitted (selected)** | 0.427 | 0.419 |
| 4 freely fitted | 0.423 | 0.400 |
| 5 freely fitted | 0.406 | 0.387 |
| Published positions and times, tensors refitted | 0.400 | 0.387 |
| Published double couples in PREM | 0.592 | 0.563 |
| Global CMT in PREM | 0.690 | 0.725 |

The new prediction used 10 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv) · [Minor-arc and nine-hour comparison](minor_arc.tsv)

## Data and reproduction

[Three-component displacement](Sumatra_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Sumatra_displacement_channels.tsv) · [Raw waveform and response checksums](Sumatra_displacement_inputs.tsv) · [New station data](Sumatra_new_stations_displacement.npz) · [New station channels](Sumatra_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Sumatra_displacement_excluded.tsv) · [New rejected records](Sumatra_new_stations_displacement_excluded.tsv)

Recording networks: AT, G, GE, IC, II, IU, KN, PS, TW, XR. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Sumatra/README.pdf)
