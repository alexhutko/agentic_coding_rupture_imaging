# 2008-05-12 Wenchuan, M7.9

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2008_05_12_M7.9_Wenchuan_usp000g650/README.md)

Both centroids lie northeast of the hypocenter, at 24 and 68 s. Fitting two lowers residual energy on both independent station sets. The second position moves 90 km with station selection, comparable to the separation between centroids. The two P arrays give a firmer estimate of rupture speed, near 3 km/s, on the portions of the rupture they resolve.

![Wenchuan long-period centroid mechanisms, moment rates and model comparison](Wenchuan_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Wenchuan_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Wenchuan_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Wenchuan long-period stations and test seismograms](Wenchuan_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 24 stations used for fitting, 9 for choosing how many centroids to retain, and 9 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 100–450 s. Curves in each panel share the millimetre scale. [Figure PDF](Wenchuan_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.232 | 0.251 |
| **2 freely fitted (selected)** | 0.210 | 0.188 |
| 3 freely fitted | 0.223 | 0.175 |
| 4 freely fitted | 0.219 | 0.161 |
| 5 freely fitted | 0.218 | 0.159 |
| Global CMT in PREM | 0.401 | 0.423 |

The new prediction used 11 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

Overlapping metadata for GE.WLF differed by up to 3.1% across the passband. This station was used only for independent prediction. Omitting it leaves ten stations and lowers their error from 0.218 with one centroid to 0.174 with two. [Wenchuan station test](new_stations_without_WLF.tsv)

## Data and reproduction

[Three-component displacement](Wenchuan_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Wenchuan_displacement_channels.tsv) · [Raw waveform and response checksums](Wenchuan_displacement_inputs.tsv) · [New station data](Wenchuan_new_stations_displacement.npz) · [New station channels](Wenchuan_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Wenchuan_displacement_excluded.tsv) · [New rejected records](Wenchuan_new_stations_displacement_excluded.tsv)

Recording networks: CH, FN, G, GE, IC, II, IU, MY, PS, US, Y2, YC, ZP. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Wenchuan/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Wenchuan/README.pdf)

A separate search through seven centroids still selects two on these records. The seven-source fit improves prediction on the new stations but has strongly opposing tensors. [Source-count test and comparison with Yue and Lay](../../source-tests/README.md#can-wenchuan-resolve-seven-sources)
