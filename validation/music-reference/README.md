# MUSIC reference results for Palu and Tohoku

**Palu alignment under review.** The investigator identified two groups separated by roughly 5–6 s in the 26 shifted Australian seismograms. Both independent Palu windows are withdrawn from source-location and rupture-speed interpretation. Their original maps, shifts and peak values remain available to diagnose the discrepancy. The group separation is a visual estimate. Its cause and the true first-P times still need to be measured. The 50-station archived-alignment comparison below uses a separate input.

**MUSIC is in reference development.** The first comparison uses the public vertical SAC files distributed with MUSICBP, with independent station selection and P alignment, at the catalog hypocentral depths of 20 km for Palu and 29 km for Tohoku. A second Palu experiment uses the authors’ saved 50-station alignment. The independent SAC reduction reads the records as distributed and applies no additional StationXML deconvolution. The numerical tests locate an injected delayed P signal and resolve two independent simulated sources. A direct eigendecomposition of the full cross-spectral matrix reproduces both calculated fields in the latter test. [Method and reproduction](../../guides/music.md) · [Numerical tests](../../codes/test_music.py) · [MUSICBP release used](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

| Event and P window | Accepted stations | MUSIC peak | Comparison |
|---|---:|---|---|
| M7.5 Palu, Australia, 0–10 s | 26 of 70 vertical records | 0.526° S, 119.864° E | Conventional maximum 29 km away. |
| Palu, 20–30 s | 26 | 2.576° S, 120.746° E | Both estimators peak southeast of the archived conventional maximum. The MUSIC offset from the archived conventional peak is 224 km. |
| M9.1 Tohoku, North America, 0–10 s | 103 of 110 vertical records | 38.243° N, 142.396° E | Both estimators select the same 2 km grid point, near the hypocenter. |
| Tohoku, 60–70 s | 103 | 38.585° N, 142.281° E | Conventional maximum 51 km away. The two maps have different lobe shapes. |

The windows are measured from aligned hypocentral P. At Palu the mean differential time at the late MUSIC peak is −20.0 s, giving a source interval of 40–50 s. At Tohoku it is −0.87 s for the later MUSIC peak. The large southward displacement at Palu, the weak contrast of its MUSIC maximum over the rest of the map, and its sensitivity to station selection preclude a speed estimate from these two windows. Text tables give each time correction and the unscaled map minimum and maximum. [Palu peaks](Palu_MUSIC_peaks.tsv) · [Tohoku peaks](Tohoku_MUSIC_peaks.tsv) · [Comparison with the archived Palu location](Palu_archived_comparison.tsv)

## Palu, Indonesia

![Palu MUSIC and conventional source maps](Palu_MUSIC_source_windows.png)

**Figure 1. Diagnostic only.** Australian P waves at 0.25–1 Hz, N stations = 26. Circles mark the maxima on both methods’ 2 km source grids and the star marks the catalog epicenter. A diamond marks the 50-station conventional maximum in the late window saved by the MUSICBP authors. [MUSICBP](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code). The southern edge was extended to 320 km from the epicenter after both maxima reached the edge of the original map. Colors span each map’s own minimum and maximum. [Vector figure](Palu_MUSIC_source_windows.pdf)

![Palu stations and aligned seismograms](Palu_MUSIC_stations_and_P.png)

**Figure 2.** Stations in Australia and the accepted P seismograms for M7.5 Palu. Traces are ordered by epicentral distance and normalized by peak amplitude in the displayed window. The investigator identified an apparent second arrival group about 5–6 s away. The 26 retained records comprise 15 Australian National Seismograph Network stations and 11 Australian Seismometers in Schools stations. For all eleven, station name, BHZ channel, location code and coordinates in the tutorial match the 28 September 2018 federated inventory for `S1` within 0.001° in latitude and longitude. Whether those stations form one of the apparent timing groups remains unmeasured. The station table preserves the tutorial identifiers. [Australian National Seismograph Network](https://doi.org/10.26186/144675) · [Australian Seismometers in Schools](https://doi.org/10.7914/SN/S1) · [Station identifier crosswalk](Palu_station_identifiers.tsv). [Station decisions](Palu_MUSIC_stations.tsv) · [Vector figure](Palu_MUSIC_stations_and_P.pdf)

### Effect of the published station selection and P alignment

Meng, Bao and Feng distribute the example seismograms and saved alignment in MUSICBP. Bao et al. (2019) give the scientific interpretation of the Palu earthquake. [Tutorial archive](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code) · [Palu study](https://doi.org/10.1038/s41561-018-0297-z)

The distributed Palu MATLAB workspace contains the conventional time-domain beam for 50 stations at 0.5–2 Hz. Both the stored peak value and the geographic coordinates agree with the saved final conventional map. It also retains the 50 aligned records from the final 0.5–1 Hz alignment pass. We used those records, the authors’ native 10 Hz sampling, travel-time table, 10 km focal depth, 60 × 60 grid and 20 consecutive ten-second windows starting one second apart. Their unfiltered aligned array is absent from that workspace. Differences between this calculation and the archived beam include frequency band and estimator.

At the 20 s window start, the MUSIC maximum moved to within **5.1 km** of the archived conventional maximum. This measures agreement between estimators on the authors’ station set. It cannot establish which first arrival was selected in our independent 26-station run. Across all 20 windows the median separation was **14.6 km** and the largest was **32.0 km**. The 26-station run and this check differ in alignment, aperture, bandwidth, focal depth and grid. The improvement does not isolate the contribution of any one change. Full matched-band comparisons, additional arrays and tests of rank are still needed before a catalog MUSIC interpretation. [Window-by-window measurements](Palu_archived_alignment.tsv) · [Archived station geometry](Palu_archived_stations.tsv) · [Reproduction code](../../codes/check_music_reference.py)

![Palu locations and the separation from the authors’ conventional beam at each of 20 window starts](Palu_MUSIC_archived_alignment.png)

**Figure 3.** Palu peak locations on the authors’ grid at 20 window starts. The right panel measures the great-circle distance to the archived conventional maximum at the same window start. The source map and distance history include every measured window. The comparison coordinates and station corrections come from the authors’ saved conventional-beam workspace in MUSICBP. [Archived example](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code) [Vector figure](Palu_MUSIC_archived_alignment.pdf)

## Tohoku, Japan

![Tohoku MUSIC and conventional source maps](Tohoku_MUSIC_source_windows.png)

**Figure 4.** North American P waves at 0.25–1 Hz, N stations = 103. The coincident onset maxima and the separated late maxima were measured on identical station records, map bounds and grid points. Window labels use the aligned hypocentral P. [Vector figure](Tohoku_MUSIC_source_windows.pdf)

![Tohoku stations and aligned seismograms](Tohoku_MUSIC_stations_and_P.png)

**Figure 5.** North American stations used for M9.1 Tohoku. The section displays 30 of 103 seismograms, sampled in epicentral-distance order. All accepted stations contribute to both maps. The vertical records come from USArray Transportable Array and the United States National Seismic Network, distributed with MUSICBP. [TA](https://doi.org/10.7914/SN/TA) · [US](https://doi.org/10.7914/SN/US) · [Meng et al. (2011), Tohoku study](https://doi.org/10.1029/2011GL048118). [Station decisions](Tohoku_MUSIC_stations.tsv) · [Vector figure](Tohoku_MUSIC_stations_and_P.pdf) · [Print report](../../pdfs/validation/music-reference/README.pdf)
