# Backprojecting P waves to track a rupture

Start with the seismograms. A pulse emitted 20 s after the earthquake began will appear at different clock times at different stations. At a trial source, predict the P travel time to each station and read the recorded velocity at the predicted arrival of that pulse. If the trial position and time are right, the waves add coherently. Repeating this calculation over the map produces an image for each source time. The maximum locates the strongest coherent P radiation seen by that array, at its passband and assumed depth. A rupture can radiate from two places simultaneously. A table containing one maximum per time can jump between them.

**The function that does backprojection is named `backproject`.** Its three loops visit a trial source, a receiver, and a succession of source times. The innermost operation reads the two recorded samples on either side of a predicted arrival and interpolates between them. The source loop is independent and runs on multiple CPU cores. [Beam calculation](../rupture_imaging/backprojection.py) · [Earthquake results and movies](../reference_results/README.md)

## From a station record to an image

1. Search the full 30°–90° annulus for BHZ and HHZ channels at the event epoch. Search eight 45° azimuth intervals and the lower-frequency GSN separately. Record the provider and actual UTC sample intervals. Regional arrays inherited from an earlier fetch are labeled by name. The event pages show which additional azimuths supplied waveforms. [Federated waveform acquisition](../rupture_imaging/acquire_arrays.py)
2. Remove the instrument response to velocity. Reject gaps across the required window, inadequate time coverage and traces with P-to-noise RMS ratio below two. Compare the observed first P waves pairwise. A delay measured between stations supplies one equation for their relative time corrections. Fit the equations jointly, reject inconsistent pairs and set the median station correction to zero. Select the stronger usable vertical at duplicate sites. The worldwide trial permits a relative polarity reversal when negative correlation is supported in two consecutive windows. The station ledger records each applied sign. [P-wave preparation and multichannel cross-correlation](../rupture_imaging/prepare_seismograms.py)
3. Measure density among the stations that passed waveform screening. Estimate the neighborhood radius separately for each array from the median distance to the fourth-nearest station, bounded at 10 and 120 km. Give each receiver inverse local-count weight. Thin only unusually dense patches, preferentially keep stations with higher onset correlation, and transfer the omitted weights to nearby retained stations. The GSN retains all qualifying stations. The subset experiments measure what happens when the remaining count is reduced further. [Station-count comparison](../rupture_imaging/compare_station_subsets.py)
4. For station *i*, let *dᵢ* be its empirical delay and *T₀ᵢ* the predicted P time from the hypocenter. Its aligned trace starts from the clock *recorded UTC − origin UTC − T₀ᵢ − dᵢ*. At trial source *x* and source time *t* read that trace at *t + T(x,i) − T₀ᵢ*. For example, if P from *x* reaches one receiver 1.3 s earlier than P from the hypocenter, its contribution to the 20 s image is the sample at 18.7 s on the aligned trace. Travel times use the first direct P in iasp91 and WGS84 epicentral distances. Depth is held fixed.
5. Normalize each observed trace by the peak absolute velocity near its P onset and multiply by its station weight. For a square-root stack take the signed square root of each shifted sample, sum over receivers, and square the sum. Apply two centered Hann averages, then square the averaged value to obtain the EarthScope relative beam-power measure. The plotted histories are divided by the strongest value in their respective array. This is a measure of coherent radiation. The normalization removes absolute amplitude information. The linear comparator squares the ordinary coherent sum before averaging.
6. Keep the same receiver set through each calculation. A trial source and time needs a full record at every receiver for both centered windows. Tables report the number of usable trial positions. Maps displaying source locations omit frames with incomplete map coverage, boundary maxima or less than 15% of the peak. The underlying table retains those times and indicates which ones reached the boundary. The strongest location in an individual weak time step can be far from the fault.

## Sampling and physical resolution

| Calculation | Source-grid spacing | Source-time sampling | Centered averages |
|---|---:|---:|---|
| Maule, Tohoku, Wenchuan and other regional cases except those below | 2 km | 0.25 s in beam, 0.5 s in tables | 2 and 4 s |
| Palu matched-array comparison | 2 km | 0.25 s in beam, 0.5 s in tables | 5 and 10 s |
| Sumatra–Andaman and Wharton Basin | 4 km | 0.25 s in beam, 0.5 s in tables | 2 and 4 s |
| Worldwide GSN | 2 km in these cases | 0.25 s in beam, 0.5 s in tables | 5 and 15 s |
| Palu and Wenchuan grid sensitivity | 1 km | Same as their 2 km run | Same receiver set and averages |

The factor-one EarthScope program uses 0.1° latitude spacing at Mw 7.5, about 11 km, and adjusts longitude spacing for latitude. The pinned configuration uses larger latitude intervals for several higher magnitude ranges. The archived Palu table itself has 0.1° coordinate steps. For a 40 km rupture, the new 2 km grid supplies 20 intervals. Whether the array can distinguish two sources within that length depends on the measured response. [EarthScope grid parameters](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/param/back_projection_param.py#L359-L374) · [EarthScope grid construction](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L855-L885)

For Palu, two off-grid pulses 43.5 km apart and 28 s apart were recovered within 1.8 km at their intended times. The first pulse alone spread across 27.1 km east–west and 29.7 km north–south at half power, with a 4.2 s half-power duration at a fixed point. The inputs were noiseless filtered pulses. The older 5 s triangular input gave different widths. These experiments measure the array, passband, pulse and averaging together. They do not establish the location error of an earthquake pulse or the ability to separate two simultaneous sources. [Palu control](../reference_results/2018_09_28_M7.5_Palu_us1000h3p4/AU/moving-source.tsv)

## Reading a source history

**A feature that several arrays see.** For Wenchuan the European array images strong pulses at 23 and 56.5 s. The North American array places corresponding pulses near the same two positions at 21 and 53 s. Both positions progress northeast. The published teleseismic analysis found strong pulses at 23 and 57 s. Power ranking varies by array. [Wenchuan figures and movie](../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/README.md) · [Xu et al. (2009)](https://doi.org/10.1029/2008GC002335)

**A feature to leave unresolved.** At 51 s Wenchuan’s European array gives nearly equal power at two distant locations. Reducing the spacing from 2 to 1 km moves the winning position 196.7 km. The competing peak retains 99.26% of the maximum. Drawing a line between those locations would imply a rupture jump that the data do not distinguish. For Tohoku the timing of maximum power also changes with alignment and averaging. The late southwestward radiation has better support than a unique time of maximum power. [Grid sensitivity](../validation/fine-grid/one-versus-two-km.tsv) · [Tohoku comparisons](../validation/fine-grid/README.md)

![Source position and beam power in the European Wenchuan array](../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/EU/source-motion.png)

**Figure 1. Wenchuan, 12 May 2008, European array, 228 stations, 0.25–1 Hz.** The star marks the epicenter. Colored circles locate the most powerful trial source every 2 s for complete maps with an interior maximum above 15% of the event peak. The upper curve follows that peak through time. The lower panel gives the east and north coordinates at every qualifying half-second. The open interval between strong pulses is important when inferring propagation.

![Recovery of two injected sources with the Wenchuan European array](../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/EU/resolution.png)

**Figure 2. Source recovery with the Wenchuan European geometry.** The same 228 receivers image two filtered P pulses 43.5 km and 28 s apart. The white plus and circle show the injected and recovered source. The cyan contour is half the panel maximum. A narrow grid samples this contour densely. The spread in the array response sets a different spatial scale.

## Running an event

From the checkout, install the Python dependencies listed in pyproject.toml and make FFmpeg available for movies. The following example uses the project host's resource governor and discovers regional arrays and the GSN. Each array has its own output and reason for failure if too few coherent stations survive. To repeat the calculation with already downloaded input, add `--staged`. To select individual sectors, add for example `--sectors AZ090 AZ135 GSN`. Sector AZ090 covers azimuths from 90° up to 135° measured clockwise from north.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=4 \
  python3 operations/resources.py --cpus 4 --ram-gb 6 -- \
  .status/science-env/bin/python -m rupture_imaging event wenchuan \
  --workers 4 --output ../results/earthquakes
```

The separate `acquire`, `prepare`, `image`, `plot`, `movie` and `benchmark` commands expose the individual stages. `earthscope-reference` runs the published program itself for an independent comparison. For a new geometry, inspect the complete receiver map, before/after onsets, competing source positions and injected-source response before deriving a speed. [Command entry points](../rupture_imaging/__main__.py) · [Full-event driver](../rupture_imaging/run_event_arrays.py)

## Computing resources

On identical inputs the 36-station Palu scan took 0.472 s with one CPU and 0.201 s with four. The 228-station Wenchuan European scan took 15.65 and 3.82 s. These are medians of three warm scans and exclude travel times, downloads, plots and movies. Preparing Wenchuan’s travel times took another 13.24 s with one worker and 3.47 s with four. The full observed fields were byte-identical. Work grows with the numbers of source positions, stations and time samples. The waveform archive, figures, movie, scratch and aligned seismograms also need disk space. The event tables give the measured job memory, wall time and retained file sizes. [Timing runs](../validation/fine-grid/cpu-benchmark.tsv) · [Event resources](../validation/fine-grid/array-resources.tsv)
