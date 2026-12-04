# 2011 Tohoku, M9.1

The largest long-period centroid lies about 108 km east of the hypocenter at 62 s. A second fitted centroid lies near southern Hokkaido at 146 s. With the same search on separate stations, it moves 382 km and its centroid time changes from 146 to 85 s. Its inclusion slightly worsens the first test and improves the new-station test. Treat its plotted position as unresolved. On the North American P records the MUSIC peak comes much earlier and the second-root BP peak later than the principal long-period centroid.

![Tohoku long-period centroid mechanisms, moment rates and model comparison](Tohoku_centroids_and_moment.png)

**Centroids and moment release.** The star is the catalog hypocenter. Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Tohoku_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Tohoku_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Tohoku long-period stations and test seismograms](Tohoku_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 29 stations used for fitting, 10 for choosing how many centroids to retain, and 10 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 150–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Tohoku_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.195 | 0.138 |
| **2 freely fitted (selected)** | 0.201 | 0.115 |
| Global CMT in PREM | 0.209 | 0.080 |

The new prediction used 13 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Tohoku_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Tohoku_displacement_channels.tsv) · [Raw waveform and response checksums](Tohoku_displacement_inputs.tsv) · [New station data](Tohoku_new_stations_displacement.npz) · [New station channels](Tohoku_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Tohoku_displacement_excluded.tsv) · [New rejected records](Tohoku_new_stations_displacement_excluded.tsv)

Recording networks: DK, G, GE, IC, II, IU, IW, MY, NZ, US, Y2. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Tohoku/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Tohoku/README.pdf)
