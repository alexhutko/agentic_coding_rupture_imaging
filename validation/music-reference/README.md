# MUSIC reference results for Palu and Tohoku

**In short:** How close are these MUSIC images to the published ones for Palu and Tohoku? For Palu, with independently chosen stations, the peaks are 10 km (median) from the authors' backprojection peaks. For Tohoku, MUSIC and ordinary stacking agree at the start and differ by 51 km at 60–70 s.

The direct comparison of the original MUSICBP program with Python now covers 21 Palu and two Tohoku windows. After matching the Fourier frequencies, all grid maxima agree. [Solver comparison and source maps](../music-solver/README.md)

MUSIC is in reference development. At M7.5 Palu, a 30 s low-frequency alignment window recovered the same early P pulse across the Australian array. On 44 independently selected stations, the median separation between the project's MUSIC maximum and the authors’ conventional maximum was 10.0 km across 20 matched window starts. At M9.1 Tohoku the onset maxima from MUSIC and conventional beamforming coincide, while their 60–70 s maxima differ by 51 km. [Palu timing experiment](palu-mccc/README.md) · [Method and reproduction](../../guides/music.md)

Meng, Bao and Feng distribute the public SAC records and conventional Palu comparison in MUSICBP. The test used the vertical records as distributed, with independent station selection and alignment, a 0.25–1 Hz imaging band, a 2 km grid and catalog depths of 20 km for Palu and 29 km for Tohoku. No additional StationXML deconvolution was applied. Separate numerical tests recover an injected source and reproduce a full covariance calculation for two simulated sources. [MUSICBP release](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Numerical tests](../../codes/test_music.py)

| Case and window | Stations | MUSIC maximum | Interpretation |
|---|---:|---|---|
| Palu, project 0–10 s | 44 | 0.328° S, 119.846° E | 8 km south of the catalog epicenter. |
| Palu, archive 20–30 s | 44 | 0.778° S, 119.702° E | 5.8 km from the archived conventional maximum. The corresponding project window starts at 15.625 s. |
| Palu, project 20–30 s | 44 | 0.553° N, 119.522° E | Sensitive to station selection. Withholding three eastern stations moves this maximum 192 km. |
| Tohoku, project 0–10 s | 103 | 38.243° N, 142.396° E | Both estimators select the same grid point. |
| Tohoku, project 60–70 s | 103 | 38.585° N, 142.281° E | The two estimators select different lobes. |

Project window labels are seconds from MCCC-shifted hypocentral P. The peak tables also give the inferred source interval after correcting for the mean differential P travel time from each maximum. The reported separations measure agreement between estimates. Absolute location uncertainties require independent source constraints. [Palu peak table](Palu_MUSIC_peaks.tsv) · [Tohoku peak table](Tohoku_MUSIC_peaks.tsv)

## Palu, Indonesia

![Palu MUSIC and conventional source maps](Palu_MUSIC_source_windows.png)

**Figure 1.** M7.5 Palu, 0.25–1 Hz, N stations = 44. Rows show MUSIC and conventional beam power on the same grid. Each panel spans its own minimum and maximum. The circle marks the maximum and the arrow points toward the array. The middle column matches the authors’ 20–30 s interval. Diamonds mark their archived 0.5–2 Hz conventional maximum. The last column samples the waveforms 4.375 s later. Its MUSIC maximum changes lobes when three stations are withheld. The station-removal test limits the interpretation of migration in that window. [Vector figure](Palu_MUSIC_source_windows.pdf) · [Station-removal measurements](palu-mccc/Palu_MUSIC_station_sensitivity.tsv) · [Original 26 stations with revised shifts](palu-mccc/fixed-26/Palu_MUSIC_source_windows.pdf)

![Palu station map and the 44 MCCC-shifted P seismograms](Palu_MUSIC_stations_and_P.png)

**Figure 2.** N stations = 44 in Australia and New Caledonia. The section shows every retained vertical P seismogram in order of epicentral distance. Each trace is normalized by peak amplitude. From 70 SAC inputs, the reduction retained 23 AU, 18 S1, one IU, one II and one ND station. The archive’s single-letter S code matches the S1 channel, location and coordinates in the event-date federated inventory at each of the 19 schools stations used across the two station sets. [Vector figure](Palu_MUSIC_stations_and_P.pdf) · [All station decisions](Palu_MUSIC_stations.tsv) · [Station identifier crosswalk](Palu_station_identifiers.tsv)

The station operators supplied the observations. Dataset credits are the Australian National Seismograph Network, Australian Seismometers in Schools, the two Global Seismograph Network deployments, and the New Caledonia Broadband Seismic Network. [AU](https://doi.org/10.26186/144675) · [S1](https://doi.org/10.7914/SN/S1) · [IU](https://doi.org/10.7914/SN/IU) · [II](https://doi.org/10.7914/SN/II) · [ND](https://doi.org/10.15778/RESIF.ND)

### Check with the authors’ original station corrections

The Palu workspace contains the conventional time-domain beam at 0.5–2 Hz and 50 aligned 0.5–1 Hz records from 49 named stations. CTAO appears twice. Using these records, the authors’ 10 Hz sampling, travel-time table, 10 km depth and 60 × 60 grid, the test compared each ten-second window to the archived conventional maximum. The MUSIC separation is 5.1 km at the 20 s window start, with a median of 14.6 km and a maximum of 32.0 km over 20 starts. The authors archived the filtered alignment records and the conventional beam maxima. Full-band comparisons require a new reduction of the raw seismograms. [Window measurements](Palu_archived_alignment.tsv) · [Station geometry](Palu_archived_stations.tsv) · [Reproduction code](../../codes/check_music_reference.py) · [Authors’ archive](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code)

![Palu locations and distance from the archived conventional beam in 20 windows](Palu_MUSIC_archived_alignment.png)

**Figure 3.** M7.5 Palu. The left panel shows the conventional maxima distributed by Meng, Bao and Feng and the reimaged peaks on their grid. The right panel gives the great-circle distance at each window start. Bao et al. report the earthquake’s rupture history from independent observations. [Vector figure](Palu_MUSIC_archived_alignment.pdf) · [Bao et al. (2019)](https://doi.org/10.1038/s41561-018-0297-z)

## Tohoku, Japan

![Tohoku MUSIC and conventional source maps](Tohoku_MUSIC_source_windows.png)

**Figure 4.** North American P waves at 0.25–1 Hz, N stations = 103. The coincident onset maxima and the separated late maxima were measured on identical station records, map bounds and grid points. Window labels use the aligned hypocentral P. [Vector figure](Tohoku_MUSIC_source_windows.pdf)

![Tohoku stations and aligned seismograms](Tohoku_MUSIC_stations_and_P.png)

**Figure 5.** North American stations used for M9.1 Tohoku. The section displays 30 of 103 seismograms, sampled in epicentral-distance order. All accepted stations contribute to both maps. The vertical records come from USArray Transportable Array and the United States National Seismic Network, distributed with MUSICBP. [TA](https://doi.org/10.7914/SN/TA) · [US](https://doi.org/10.7914/SN/US) · [Meng et al. (2011), Tohoku study](https://doi.org/10.1029/2011GL048118). [Station decisions](Tohoku_MUSIC_stations.tsv) · [Vector figure](Tohoku_MUSIC_stations_and_P.pdf) · [Print report](../../pdfs/validation/music-reference/README.pdf)
