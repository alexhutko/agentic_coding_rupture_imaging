# 2012-04-11 Wharton Basin, M8.6

**This page shows the first method, used until December 10, 2026.** [Present solution](../../../../guides/multi-cmt/events/2012_04_11_M8.6_Wharton_Basin_official20120411083836720_20/README.md)

Both the W-phase inversion and the published two-source model place most of the early moment release east of the later source. The centroids found here are 303 km apart and 63 s apart. Duputel and colleagues obtained 209 km and 70 s. The second centroid moves 143 km with the station set. The direction and order of the two episodes are better constrained than their spacing or an apparent speed. [Duputel, Kanamori, Tsai, Rivera, Meng, Ampuero and Stock (2012), section 5](https://doi.org/10.1016/j.epsl.2012.07.017)

![Wharton long-period centroid mechanisms, moment rates and model comparison](Wharton_centroids_and_moment.png)

**Centroids and moment release.** Beachball area scales with scalar moment. A dagger marks a station-sensitive position. The separate moment-rate pulses integrate to the tabulated subevent moments. The model-order curves give residual energy divided by observed energy. [Figure PDF](Wharton_centroids_and_moment.pdf) · [Moment-rate movie, one-second time steps](Wharton_moment_release.mp4) · [Centroids and tensors](centroids.tsv) · [Moment rate in N m/s](moment_rate.tsv)

![Wharton long-period stations and test seismograms](Wharton_stations_and_displacement.png)

**Stations and seismograms.** The map distinguishes the 33 stations used for fitting, 11 for choosing how many centroids to retain, and 11 for independent prediction. Three test stations show the best, median and poorest fits to vertical, north and east displacement at 150–500 s. Curves in each panel share the millimetre scale. [Figure PDF](Wharton_stations_and_displacement.pdf) · [Displacement values](test_displacement.tsv) · [All original test stations](independent_stations.tsv)

## Do additional centroids predict other stations?

A value of zero is an exact fit, and 1 is the error from predicting zero displacement. The last column uses newly downloaded sites at least 2 km from every station in the original inversion. All tensors were fixed before that comparison.

| Model | Original test | New stations |
|---|---:|---:|
| 1 freely fitted | 0.198 | 0.268 |
| **2 freely fitted (selected)** | 0.122 | 0.215 |
| 3 freely fitted | 0.107 | 0.202 |
| Published positions and times, tensors refitted | 0.185 | 0.225 |
| Global CMT in PREM | 0.579 | 0.494 |

The new prediction used 14 stations. [New-station errors](new_station_predictions.tsv) · [Depth, duration and damping tests](models.tsv) · [Location changes with station set](station_sensitivity.tsv)

## Data and reproduction

[Three-component displacement](Wharton_displacement.npz) · [Channel IDs, UTC windows and sensor orientations](Wharton_displacement_channels.tsv) · [Raw waveform and response checksums](Wharton_displacement_inputs.tsv) · [New station data](Wharton_new_stations_displacement.npz) · [New station channels](Wharton_new_stations_displacement_channels.tsv) · [Run settings](settings.tsv). The compact NumPy files contain observed displacement in metres, time in seconds after origin, station coordinates and PREM P arrivals. The separate test files contain the same fields.

Fourier response and orientation were compared across overlapping StationXML epochs. The tables also identify incomplete records and conflicting instrument gains. [Channel response comparison](response_epochs.tsv) · [Original rejected records](Wharton_displacement_excluded.tsv) · [New rejected records](Wharton_new_stations_displacement_excluded.tsv)

Recording networks: G, GE, IC, II, IU, KN, NZ, PS, XV, YA, ZM. [Network operators and citations](../../networks.md) · [How to run multi-CMT](../../../../guides/multi-cmt.md) · [Four-method comparison](../../../../paper/comparisons/Wharton/README.md) · [Print](../../../../pdfs/validation/multi-cmt/events/Wharton/README.pdf)
