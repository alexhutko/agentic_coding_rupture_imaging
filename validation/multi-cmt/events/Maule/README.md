# 2010-02-27 Maule, M8.8

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2010_02_27_M8.8_Maule_official20100227063411530_30/README.md)

Two centroids give lower waveform errors on both groups of independent stations. The first lies close to the hypocenter at 41 s and the second lies about 200 km north at 88 s. Changing stations moves the second centroid 80 km. Both station sets put the later centroid to the north. The 80 km difference limits the precision of a speed estimated from these two positions.

![Maule long-period centroid mechanisms, moment rates and model comparison](Maule_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Maule_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Maule_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Maule long-period stations and test seismograms](Maule_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 33 stations used for fitting, 11 for choosing how many centroids to retain, and 12 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 150–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Maule_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.383 | 0.111 |
| **2 freely fitted (selected)** | 0.347 | 0.062 |
| 3 freely fitted | 0.345 | 0.056 |
| 4 freely fitted | 0.349 | 0.053 |
| 5 freely fitted | 0.348 | 0.055 |
| Global CMT in PREM | 0.409 | 0.171 |

The new prediction used 12 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Maule_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Maule_displacement_channels.tsv) · [Raw waveform and response checksums](Maule_displacement_inputs.tsv) · [New station data](Maule_new_stations_displacement.npz) · [New station channels](Maule_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Maule_displacement_excluded.tsv) · [New rejected records](Maule_new_stations_displacement_excluded.tsv)

Recording networks: 5F, AW, CU, G, GE, II, IU, NZ, PM, TA, US, XE, YT, Z1, ZM. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Maule/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Maule/README.pdf)
