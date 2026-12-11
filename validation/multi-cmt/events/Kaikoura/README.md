# 2016-11-13 Kaikōura, M7.8

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2016_11_13_M7.8_Amberley_New_Zealand_us1000778i/README.md)

One freely located centroid lies about 128 km northeast of the hypocenter, at 55 s. Adding three more free centroids worsens the predictions on the eight new stations. Duputel and Rivera fixed four locations from field and satellite observations and calculated three-dimensional Green functions. At their four fixed centroids the refitted tensors improve the original test error from 0.273 to 0.230, but raise the eight-station error from 0.185 to 0.189. The independent records support a northeastward concentration of moment. They give little leverage on four separate mechanisms in this inversion. [Duputel and Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [Supplement, Tables S1–S3](https://ars.els-cdn.com/content/image/1-s2.0-S0031920117300195-mmc1.pdf)

![Kaikoura long-period centroid mechanisms, moment rates and model comparison](Kaikoura_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Kaikoura_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Kaikoura_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Kaikoura long-period stations and test seismograms](Kaikoura_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 18 stations used for fitting, 6 for choosing how many centroids to retain, and 7 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 100–450 s. Curves in each panel share the millimetre scale. [Figure PDF](Kaikoura_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| **1 freely fitted (selected)** | 0.273 | 0.185 |
| 2 freely fitted | 0.332 | 0.302 |
| 3 freely fitted | 0.290 | 0.345 |
| 4 freely fitted | 0.297 | 0.348 |
| Published positions and times, tensors refitted | 0.230 | 0.189 |
| Published double couples in PREM | 0.391 | 0.255 |
| Global CMT in PREM | 0.500 | 0.206 |

The new prediction used 8 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

The published four-model check uses the four mechanisms in Table S1 at depths of 10.5, 10.5, 19.5 and 19.5 km. The test used triangular half durations from moment scaling because Table S1 omits source durations.

## Data and reproduction

[Three-component displacement](Kaikoura_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Kaikoura_displacement_channels.tsv) · [Raw waveform and response checksums](Kaikoura_displacement_inputs.tsv) · [New station data](Kaikoura_new_stations_displacement.npz) · [New station channels](Kaikoura_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Kaikoura_displacement_excluded.tsv) · [New rejected records](Kaikoura_new_stations_displacement_excluded.tsv)

Recording networks: AW, C1, G, GE, II, IU, MY, PS, YT. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Kaikoura/README.pdf)
