# Backprojection elapsed time

**In short:** How long does an earthquake take to process? Small examples take 15–40 s. Large earthquakes with hundreds of stations take minutes to tens of minutes, mostly for stacking on the map. This page records how the programs were made faster without changing the images.

The Vanuatu example on 46 stations and two CPUs took 15/20 s for BP, 13/17 s for MUSIC and 31/39 s for BP + MUSIC + CS (fast/full). Each starts with local raw seismograms. For one-CPU multi-CMT on prepared records, the difference reached 113 s for the long Sumatra test. [Measured times, with required record lengths](method_wall_time.tsv) · [Method and preset guide](../../guides/README.md)

The catalog retains selected maps, station seismograms and peak histories. [Output and retention](compact-output.md)

The earlier catalog timing audit follows Maule from downloading seismograms from FDSN centers to the six finished MP4s and compares the elapsed times of thirteen earthquakes. [Maule and catalog efficiency](catalog-efficiency.md)

## Complete Palu processing

Five regional arrays and one global array were processed from the same Palu seismograms on disk on four CPUs. Each run includes instrument correction, filtering, MCCC, station selection, both observed beams, point-source tests, figures and movies. The stopwatch enclosed the entire event process. Fetching the waveforms preceded these measurements. There was one complete run per setting on a shared host.

| Waveform and beam calculation | Elapsed time | Change from the preceding comparable run |
|---|---:|---|
| 25 Hz, original fractional interpolation | 316.7 s | Initial control |
| 25 Hz, vectorized fractional interpolation | 179.5 s | 43% less elapsed time, all 28 power fields exactly identical |
| 50 Hz, nearest sample | 175.5 s | 2.2% less than vectorized 25 Hz interpolation |
| 100 Hz, nearest sample | 217.0 s | 21% longer than vectorized 25 Hz interpolation |
| 50 Hz, nearest sample, shared point-source pulse | 172.1 s | 2.0% less than repeating the pulse for every station at 50 Hz |

The source-time spacing and smoothing windows were identical across runs. Reprocessing the waveforms at 50 Hz changed the retained station counts from 129 to 131 in Alaska and from 167 to 168 in Asia. The 50 Hz catalog setting is an investigator decision. At that rate the peak timing error due to rounding is 0.010 s. [Complete-event measurements](Palu-complete-sampling.tsv) · [Peak-location sensitivity](../sampling/README.md)

## Palu at the same beam sampling interval

For the 168-station Asian array, the 9.7 s at 50 Hz and 19.0 s at 100 Hz measure elapsed computer time to calculate the linear and signed second-root beams from the earthquake seismograms, square them, and smooth their power across the source grid. Both runs formed beams every 0.08 s and reported power every second. These times exclude waveform preparation, MCCC, differential travel-time calculation, the synthetic array response and plotting. In the same two event runs, preprocessing took 44.0 and 47.8 s, MCCC took 4.8 and 12.8 s, and the original station-by-station point-source scan took 9.5 and 21.0 s. The six arrays ran concurrently under the same four-CPU event budget. The 44-station Australian array took about 11 s for both scans combined at either rate. [Stage times for each array](Palu-sampling-stage-times.tsv)

A separate one-CPU replay used the same 168 stations, MCCC delays, station weights, 7,833 source locations and 2,441 time slices. It used real seismograms preprocessed at each rate, warmed the compiled code, and reversed the order of the two runs between pairs. In four repeats per rate, the median station summation time increased from 1.54 s at 50 Hz to 2.14 s at 100 Hz. Median power averaging took 0.77 and 0.78 s. Median elapsed scan times were 2.35 and 2.98 s. At each source and time the program read one sample per station at either rate. The arrays holding seismogram amplitudes and their signed roots occupied 12.82 and 25.65 MiB. The larger working set is a plausible cause of the extra time in station summation. Hardware cache misses were not measured. [Alternating timing repeats](Palu-fixed-cadence.tsv) · [Replay program](../../codes/benchmark_sample_rate.py)

## Where the original event runtime went

Arrays overlap in time. The column for beam calculation is the time spent on the longest array computing differential P times and both observed and point-source scans. Figures and movies start after the parallel array stage. Other work includes preprocessing, MCCC, checking peak shapes, writing the grids and combining the arrays.

| Earthquake | Whole event | Longest array, station count | Beam calculation | Static figures | Movies |
|---|---:|---|---:|---:|---:|
| Denali | 681 s | Europe, 168 | 439 s | 93 s | 45 s |
| Sumatra–Andaman | 5,129 s | Europe, 213 | 4,043 s | 394 s | 188 s |
| Wenchuan | 1,742 s | Europe, 574 | 1,468 s | 88 s | 39 s |
| Illapel | 3,010 s | North America, 596 | 2,566 s | 105 s | 51 s |
| Kaikōura | 381 s | Australia, 80 | 171 s | 86 s | 41 s |
| Palu | 330 s | Asia, 167 | 137 s | 50 s | 38 s |
| Elbistan | 527 s | North America, 374 | 299 s | 59 s | 39 s |
| Mandalay | 3,135 s | Europe, 1,336 | 2,040 s | 73 s | 39 s |

The original program compiled the station loops, but read successive source times with a stride known only at run time. Specifying the common stride let the processor handle eight times in a vector instruction. The revised code also computes each signed-root seismogram once per array. The same fixed-input Sumatra scan went from 25.2 to 8.5 s. In Mandalay it went from 66.8 to 26.4 s. Both comparisons include the linear and signed-root beams from observations and synthetic P pulses. Both retain all original stations and source times on a sample of grid points across the original search area. [Event records](reference-event-stages.tsv) · [Repeats and scientific field checksums](compiled-beam-replays.tsv)

## Point-source calculation

At each station the array-response test starts with the same filtered P pulse. The nearest-sample solver adds the original observed station weights within each group of identical sample delays. Summing one pulse per occupied delay then gives the linear beam and the signed-root beam. On the complete six-array Palu replay all observed fields remained identical. The largest absolute difference in array-response power was below one millionth of its maximum. Across the six arrays and combined image, none of the 421 peak grid cells at times above 5% of maximum changed. All station files and per-array observed peak classifications matched. [Complete Palu field comparison](Palu-point-source-comparison.tsv) · [Array-response timings on larger events](point-source-grid-times.tsv)

## Whole-event estimates for the approved 50 Hz settings

The following estimates replace just the computation on the array that determines event completion. The 50 Hz station-by-station and shared-pulse columns use the same waveforms, MCCC shifts and station weights. Both include the original figures and movies.

| Event | N stations in critical array at 50 Hz | 50 Hz with one pulse per station | 50 Hz with one shared pulse | Estimated whole-event saving |
|---|---:|---:|---:|---:|
| Wenchuan, Europe | 574 | 10.1 min | 8.2 min | 1.9 min (18.6%) |
| Mandalay, Europe | 1,339 | 29.9 min | 26.6 min | 3.3 min (11.1%) |

The original 25 Hz implementation took 29.0 min for Wenchuan and 52.3 min for Mandalay. Higher-rate preprocessing was appreciable for the dense Mandalay array. Preparing and aligning that array took 493 s at 25 Hz and 745 s at 50 Hz, timed before the source scan. Mandalay's estimate lies close to the 10% criterion, and variation in host load can affect it. Palu, above, is a complete-event stopwatch measurement.

The forecast starts with the original event elapsed time. It replaces the longest array's historical travel-time and scanning block and adds the measured difference in waveform preparation at 25 and 50 Hz. The test measured both beams on a distributed sample of the original 2 km grid with every retained station and the entire source-time axis, including the overlapping smoothing windows. Trace preparation occurs once. The remaining scanning time scales with the number of grid points. An independent timing sample supplies the cost of differential travel times. Figure and movie times, writing the results and the other event work stay in the total. The forecast assumes the same array controls completion, four CPUs per event, seismograms on disk and comparable host load. It does not multiply the time for one smoothed snapshot by the number of output times, which would count overlapping windows repeatedly. [Whole-event estimates and inputs](whole-event-estimates.tsv) · [50 Hz repeated scan measurements](50Hz-grid-repeats.tsv)

When acquisition is part of the elapsed interval, add its elapsed time to both alternatives. The resulting percentage saving depends on the responding providers and cache coverage.

## Kaikōura beam calculation on one and four CPUs

The same 48 observed station seismograms were stacked at 10,201 locations, 2 km apart, for 46 one-second output times. Trial positions were distributed among the available CPU threads. The median of three warmed runs was 2.107 s with one CPU and 1.097 s with four, a speedup of 1.92. Both complete power fields were exactly identical in all six runs. These measurements exclude waveform downloads, response removal, drawing and movie encoding. The separate fixed-input run took 86 s end to end with six CPUs reserved. [Measurements and checksums](Kaikoura_stack.tsv)

Four CPUs saved 1.010 s per call and used approximately 3.11 CPU-seconds, compared with 2.11 CPU-seconds on one core. For an isolated call the saving is negligible. The catalog default is one CPU per event, with spare CPUs assigned to other earthquakes. Multiple CPUs within an event can be worthwhile when the same calculation is repeated or several independent arrays dominate elapsed time. Measure the complete event including seismogram processing, point-source tests, figures and movie encoding before reserving additional CPUs.

## Complete 51-station calculation

The revised Kaikōura Antarctic-array calculation included response removal, both MCCC passes, the broadband arrival check, the observed and point-source scans, the figures and the 183-frame movie. The following runs used the same observations and settings. Each observed and point-source scan used 281 × 281 grid points at 2 km spacing and produced 181 one-second images. Network acquisition was excluded.

| CPUs | Complete event (s) | Observed and point-source scans (s) | Conditions |
|---:|---:|---:|---|
| 1 | 150 | 97.5 | First run with these settings |
| 1 | 157 | 109.1 | Cached travel-time table |
| 4 | 88 | 43.9 | Same cached table |

On the two runs that read the same table, all four complete power fields were exactly identical. Four CPUs saved 69 s per event against that one-CPU run. The first one-CPU run gave the same reported peak and station count. Small field differences arose because the earlier travel-time writer rounded to four decimal places on disk. The current writer preserves full precision. These are single measurements on a shared host. Four CPUs can reduce latency for a repeated full-grid reference calculation. For many independent earthquakes, assign one CPU to each by default. [Timings and checksums](Kaikoura_complete_event.tsv) · [Resulting images](../kaikoura/lower-frequency/README.md)

These elapsed times were measured on the project host with the station sets and processing options identified above. The reference origins are from ComCat. [USGS ComCat](https://doi.org/10.5066/F7MS3QZH) · [Backprojection implementation and data sources](../../REFERENCES.md)
