# 2011-03-11 Tohoku, M9.1

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md)

The main long-period centroid lies 93 km east of the hypocenter at 60 s. Expanding the search from two to five sources selected three. The later two fall at 136 and 138 s. Changing stations moves them 251 and 579 km, and adding the third slightly worsens prediction on both independent groups relative to two. These late positions cannot locate a rupture front. [Source-count experiment](../../source-tests/README.md)

![Tohoku long-period centroid mechanisms, moment rates and model comparison](Tohoku_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Tohoku_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Tohoku_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Tohoku long-period stations and test seismograms](Tohoku_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 29 stations used for fitting, 10 for choosing how many centroids to retain, and 10 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 150–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Tohoku_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.195 | 0.138 |
| 2 freely fitted | 0.201 | 0.115 |
| **3 freely fitted (selected)** | 0.203 | 0.124 |
| 4 freely fitted | 0.208 | 0.091 |
| 5 freely fitted | 0.210 | 0.087 |
| Global CMT in PREM | 0.209 | 0.080 |

The new prediction used 13 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Tohoku_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Tohoku_displacement_channels.tsv) · [Raw waveform and response checksums](Tohoku_displacement_inputs.tsv) · [New station data](Tohoku_new_stations_displacement.npz) · [New station channels](Tohoku_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Tohoku_displacement_excluded.tsv) · [New rejected records](Tohoku_new_stations_displacement_excluded.tsv)

Recording networks: DK, G, GE, IC, II, IU, IW, MY, NZ, US, Y2. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Tohoku/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Tohoku/README.pdf)
