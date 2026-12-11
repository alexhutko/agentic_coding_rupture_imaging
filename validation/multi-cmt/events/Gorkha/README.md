# 2015-04-25 Gorkha, M7.8

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/README.md)

One centroid lies 60 km southeast of the hypocenter at 25 s and moves 13 km in a fit to other stations. A second centroid does not improve the prediction on the 15 new stations. The European P records provide finer timing of east-southeastward migration than the single long-period centroid can supply.

![Gorkha long-period centroid mechanisms, moment rates and model comparison](Gorkha_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Gorkha_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Gorkha_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Gorkha long-period stations and test seismograms](Gorkha_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 19 stations used for fitting, 7 for choosing how many centroids to retain, and 7 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 100–450 s. Curves in each panel share the millimetre scale. [Figure PDF](Gorkha_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| **1 freely fitted (selected)** | 0.429 | 0.174 |
| 2 freely fitted | 0.408 | 0.178 |
| 3 freely fitted | 0.344 | 0.212 |
| 4 freely fitted | 0.375 | 0.177 |
| 5 freely fitted | 0.357 | 0.149 |
| Global CMT in PREM | 0.446 | 0.319 |

The new prediction used 15 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Gorkha_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Gorkha_displacement_channels.tsv) · [Raw waveform and response checksums](Gorkha_displacement_inputs.tsv) · [New station data](Gorkha_new_stations_displacement.npz) · [New station channels](Gorkha_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Gorkha_displacement_excluded.tsv) · [New rejected records](Gorkha_new_stations_displacement_excluded.tsv)

Recording networks: AK, DK, EI, G, GE, IC, II, IS, IU, TA, TT, XF, YB, YQ, YY. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Gorkha/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Gorkha/README.pdf)
