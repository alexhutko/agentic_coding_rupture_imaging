# MUSIC imaging of teleseismic P waves

**This project runs a Python implementation written by Codex.** The algorithm follows the published MUSICBP MATLAB implementation by Lingsen Meng, Han Bao and Tian Feng. The project supplies its own station selection, MCCC corrections and source-grid calculation. The authors supplied the Palu tutorial seismograms, saved alignments and conventional beam maxima used for the comparison. Direct runs of the authors’ program and Python now agree at every sampled grid point to within 1.4 × 10⁻¹¹ of the reference maximum when the Fourier frequencies match. The default Tohoku frequencies differed at a half-bin corner. [Two-event solver comparison](../validation/music-solver/README.md) [Project solver](../codes/music.py) · [Authors’ MATLAB solver](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/runteleBPmusic.m) · [Reference comparisons](../validation/music-reference/README.md)

MUSIC (multiple signal classification) locates coherent P-wave radiation by comparing station-to-station phase differences with predicted P travel times. The quantity mapped is a pseudospectrum. Its maximum locates the trial source whose predicted phases best fit the signal subspace. Amplitudes depend on the bandwidth, station set and assumed number of independent signals. The two reference earthquakes have public station lists, seismograms, source maps and numerical peak tables. [Schmidt (1986), MUSIC estimator](https://doi.org/10.1109/TAP.1986.1143830) · [Palu and Tohoku results](../validation/music-reference/README.md) · [Meng, Inbal & Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

The SAC records and saved Palu alignment come from the MUSICBP release by Lingsen Meng, Han Bao and Tian Feng. Their archive provides a conventional beam for the comparison. [Authors’ release](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Bao et al. (2019), Palu rupture](https://doi.org/10.1038/s41561-018-0297-z) · [Recording networks](../validation/music-reference/README.md)

## From seismograms to a source map

1. Select one vertical P seismogram per station at 30°–90°. Align the first P arrivals and inspect the station map and record section. For the independent reference reduction, require a peak signal-to-noise ratio of at least 2 and a first-P correlation of at least 0.55 with the stack of the other stations. Thin the retained stations to 10 km minimum separation. Scale each trace by its standard deviation in the first 30 s after the aligned P.
2. Pick a common window on the aligned traces. Taper and Fourier-transform that window at every station. For each frequency, the cross-spectral matrix measures the relative phases and amplitudes across the array. The leading eigenvectors span the chosen signal subspace. With one taper and one observation window there is one independent spectral estimate at each frequency. A second simultaneous source requires additional independent estimates.
3. At each grid point calculate the differential P time to each station relative to the hypocenter. Convert these times to phases at the frequency being imaged. MUSIC divides the squared length of this trial phase vector by its squared projection into the noise subspace. Sum over the selected frequencies. The companion conventional beam measures the cross-spectral power at the same point, with the same stations and frequencies. [Calculation](../codes/music.py) · [Authors’ MUSIC implementation](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/runteleBPmusic.m)
4. Read the window labels in seconds from the **aligned hypocentral P**. For a maximum away from the hypocenter, subtract the mean differential P time at that point to estimate the corresponding source-time interval. Common phase at all stations cancels in the location calculation. That same delay matters for the inferred source time. Both intervals are in the peak tables.

The independent reductions use Australian and New Caledonian P records for Palu and North American P records for Tohoku, sampled on a common 40 Hz time axis. The 0.25–1 Hz imaging band, ten-second window, one Tukey taper and alternate Fourier bins give 0.3, 0.5, 0.7 and 0.9 Hz. The point spacing is 2 km at fixed catalog depth. The Palu grid extends 320 km south of the epicenter, preserving the map bounds used for the original comparison. The authors’ 50 aligned records from 49 named stations supply a separate comparison on their original grid. [Authors’ software, SAC records and tutorial](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

## Gorkha and Tohoku on independent arrays

For Gorkha the European array recovers sustained eastward motion. A free-intercept median pairwise fit on twelve source-time pairs gives 3.09 km/s in Europe and −0.18 km/s in Alaska. The Alaskan ideal point-source footprint is thirteen times larger in area. For Tohoku both arrays image late southern radiation, while fourteen matched windows differ by a median 95 km. Use the relative location history and the point-source response before interpreting a speed. The paper by Meng and colleagues calibrated slowness with aftershocks at Gorkha. [Two-array results, P sections, movies and station lists](../validation/music-arrays/README.md) · [Meng et al., 2016](https://doi.org/10.1002/2015GL067034)

## Interpreting the results

A compact lobe at Tohoku near the hypocenter in the first ten seconds gives the same location with both estimators. At 60–70 s the maxima differ by 51 km. Agreement at onset alone establishes little about later rupture. At Palu, the first MCCC window runs from −5 to +25 s at 0.05–0.25 Hz. On the same 26 stations this recovers a common early P crest and agrees with the authors’ relative station corrections to within 0.09 s. Reopening selection retains 44 stations. To compare a ten-second interval between reductions, recover the archive’s P reference from its saved shifts and SAC timestamps. On these 44 stations its zero precedes ours by 4.383 s. Across 20 matched starts the median distance from the archived conventional maximum is 10.0 km. The later project 20–30 s maximum moves 192 km when three stations are withheld. Check aperture and pulse identity before interpreting migration. [Palu MCCC measurements](../validation/music-reference/palu-mccc/README.md) · [Maps, measured offsets and station sets](../validation/music-reference/README.md) · [Bao et al. (2019)](https://doi.org/10.1038/s41561-018-0297-z)

## Running the reference cases

With the project dependencies installed, use the two SAC directories and MATLAB files in the pinned MUSICBP release. On the shared project host, put each scientific command under the resource guard. For example, from the repository root run the following, replacing the source path with the local MUSICBP code directory.

```sh
python3 resource_monitoring/resources.py --cpus 1 --ram-gb 3 -- \
  python3 codes/run_MUSIC.py --event Palu \
  --source /path/to/MUSICBP/code --out results/music/Palu

python3 resource_monitoring/resources.py --cpus 1 --ram-gb 1 -- \
  python3 codes/check_music_reference.py \
  /path/to/MUSICBP/code results/music/Palu

python3 resource_monitoring/resources.py --cpus 1 --ram-gb 2 -- \
  python3 codes/check_palu_mccc_windows.py \
  /path/to/MUSICBP/code results/music/Palu/palu-mccc
```

Select `--event Tohoku` for the second earthquake. With data and travel times cached, the Palu reference maps, tables and figures took about 3 s on one CPU. The two-window Tohoku comparison took 13–19 s. These are short validation runs. Each public figure set occupies a few MB. The 3 GB in the command is the tested reservation. Catalog-scale runtime and peak memory estimates require full time histories on several events. [Print guide](../pdfs/guides/music.pdf)
