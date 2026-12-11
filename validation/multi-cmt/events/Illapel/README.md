# 2015-09-16 Illapel, M8.3

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2015_09_16_M8.3_Illapel_us20003k7a/README.md)

One long-period centroid lies about 82 km north of the hypocenter at 45 s. Its position changes by 33 km in a disjoint station fit. Both P arrays image northward propagation and the details depend on the band. The long-period solution supplies a moment centroid for that distributed radiation.

![Illapel long-period centroid mechanisms, moment rates and model comparison](Illapel_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Illapel_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Illapel_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Illapel long-period stations and test seismograms](Illapel_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 27 stations used for fitting, 9 for choosing how many centroids to retain, and 10 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 120–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Illapel_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| **1 freely fitted (selected)** | 0.152 | 0.067 |
| 2 freely fitted | 0.210 | 0.072 |
| 3 freely fitted | 0.187 | 0.068 |
| 4 freely fitted | 0.170 | 0.069 |
| 5 freely fitted | 0.164 | 0.066 |
| Global CMT in PREM | 0.276 | 0.147 |

The new prediction used 11 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Illapel_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Illapel_displacement_channels.tsv) · [Raw waveform and response checksums](Illapel_displacement_inputs.tsv) · [New station data](Illapel_new_stations_displacement.npz) · [New station channels](Illapel_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Illapel_displacement_excluded.tsv) · [New rejected records](Illapel_new_stations_displacement_excluded.tsv)

Recording networks: 6E, AW, C1, CU, G, II, IU, LD, N4, NU, NZ, PM, PS, TA, US, WM, YT, ZJ. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Illapel/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Illapel/README.pdf)
