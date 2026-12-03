# MUSIC imaging of teleseismic P waves

MUSIC (multiple signal classification) locates coherent P-wave radiation by comparing station-to-station phase differences with predicted P travel times. The quantity mapped is a pseudospectrum. Its maximum locates the trial source whose predicted phases best fit the signal subspace. Amplitudes depend on the bandwidth, station set and assumed number of independent signals. The two reference earthquakes have public station lists, seismograms, source maps and numerical peak tables. [Schmidt (1986), MUSIC estimator](https://doi.org/10.1109/TAP.1986.1143830) · [Palu and Tohoku results](../validation/music-reference/README.md) · [Meng, Inbal & Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

The SAC records and saved Palu alignment come from the MUSICBP release by Lingsen Meng, Han Bao and Tian Feng. Their archive provides a conventional beam for the comparison. [Authors’ release](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Bao et al. (2019), Palu rupture](https://doi.org/10.1038/s41561-018-0297-z) · [Recording networks](../validation/music-reference/README.md)

## From seismograms to a source map

1. Select one vertical P seismogram per station at 30°–90°. Align the first P arrivals and inspect the station map and record section. For the independent reference reduction, require a peak signal-to-noise ratio of at least 2 and a first-P correlation of at least 0.55 with the stack of the other stations. Thin the retained stations to 10 km minimum separation. Scale each trace by its standard deviation in the first 30 s after the aligned P.
2. Pick a common window on the aligned traces. Taper and Fourier-transform that window at every station. For each frequency, the cross-spectral matrix measures the relative phases and amplitudes across the array. The leading eigenvectors span the chosen signal subspace. With one taper and one observation window there is one independent spectral estimate at each frequency. A second simultaneous source requires additional independent estimates.
3. At each grid point calculate the differential P time to each station relative to the hypocenter. Convert these times to phases at the frequency being imaged. MUSIC divides the squared length of this trial phase vector by its squared projection into the noise subspace. Sum over the selected frequencies. The companion conventional beam measures the cross-spectral power at the same point, with the same stations and frequencies. [Calculation](../codes/music.py) · [Authors’ MUSIC implementation](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/runteleBPmusic.m)
4. Read the window labels in seconds from the **aligned hypocentral P**. For a maximum away from the hypocenter, subtract the mean differential P time at that point to estimate the corresponding source-time interval. Common phase at all stations cancels in the location calculation. That same delay matters for the inferred source time. Both intervals are in the peak tables.

The independent reductions use Australian P records for Palu and North American P records for Tohoku, sampled on a common 40 Hz time axis. The 0.25–1 Hz imaging band, ten-second window, one Tukey taper and alternate Fourier bins give 0.3, 0.5, 0.7 and 0.9 Hz. The point spacing is 2 km at fixed catalog depth. Palu required a larger southern extent after the late maximum reached the original map edge. The authors’ aligned 50-station Palu example supplies a separate comparison on their original grid. [Authors’ software, SAC records and tutorial](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

## Interpreting the results

A compact lobe at Tohoku near the hypocenter in the first ten seconds gives the same location with both estimators. At 60–70 s the maxima differ by 51 km. Agreement at onset alone establishes little about later rupture. The independent 26-station Palu maps have been withdrawn from rupture interpretation. The investigator identified two apparent arrival groups separated by about 5–6 s in the shifted record section. Both windows depend on these station corrections. The two estimators can agree closely with one another while both select a displaced lobe. Inspect the array aperture, alternate bands, source-time correction and an independent array before deriving a rupture speed. [Maps, measured offsets and station sets](../validation/music-reference/README.md) · [Bao et al. (2019)](https://doi.org/10.1038/s41561-018-0297-z)

## Running the reference cases

With the project dependencies installed, use the two SAC directories and MATLAB files in the pinned MUSICBP release. On the shared project host, put each scientific command under the resource guard. For example, from the repository root run the following, replacing the source path with the local MUSICBP code directory.

```sh
python3 resource_monitoring/resources.py --cpus 1 --ram-gb 3 -- \
  python3 codes/run_MUSIC.py --event Palu \
  --source /path/to/MUSICBP/code --out results/music/Palu

python3 resource_monitoring/resources.py --cpus 1 --ram-gb 1 -- \
  python3 codes/check_music_reference.py \
  /path/to/MUSICBP/code results/music/Palu
```

Select `--event Tohoku` for the second earthquake. With the SAC files and travel-time table on disk, the two-window run including the figures took about 3 s for Palu and 17–19 s for Tohoku on one CPU. The public figures and tables for each event occupy a few MB. The Tohoku grid and its 103 stations require more working memory than the 26-station Palu calculation. The 3 GB in the command is the tested reservation. Catalog-scale runtime and peak memory estimates require full time histories on several events. [Print guide](../pdfs/guides/music.pdf)
