# Source-tracking validation

**Outcome.** The rewritten delay-and-sum calculation locates two off-grid synthetic pulses. Wenchuan and Maule reproduce published features that distinguish source positions and times. Tohoku retains a material disagreement with the historical regional-array peak times. This release supports examining those individual observations. The 392-event production run awaits further qualification. [Reference-event gallery](../../reference_results/README.md) · [Method and sampling](../../guides/source-tracking.md)

## Fixed records and separate earthquake comparisons

Palu supplies an identical-input test. We used the same 36 response-corrected, onset-aligned records, native trial coordinates and 5 and 10 s windows as the pinned EarthScope solver. Over the first 66 integer source seconds, the two calculations agreed on the same strongest cell in the main pulse. The native envelope peaked at 9 s and the rewritten one at 8 s. At 8 s the native envelope was already at 99.6% of its maximum. Among 28 common seconds above 15% power, the median separation of the two source positions was zero, the largest was 15.7 km, and the median correlation between the two power maps was 0.9985. Fractional-delay interpolation and the treatment of missing edge samples differ between the programs. [Identical-input comparison by time](palu-identical-inputs.tsv)

On the new Palu 2 km grid, using the same event clock as the 2018 archive, the strongest source occurs at 9 s, 10.4 km from the archived location. For Tohoku the European and North American short-window envelopes correlate 0.39 and 0.46 with the archive. On shared integer seconds the strongest positions are 135 and 160 km away respectively. The earlier Palu reproducibility result alone did not establish this behavior. [Archive comparison by array](earthscope-archive.tsv)

## What changed the result

| Tohoku array | Waveform preparation | Hann widths (s) | Strongest new time (s) | Archived time (s) |
|---|---|---:|---:|---:|
| Europe | Project SNR/MCCC and density selection | 2, 4 | 70 | 112 |
| Europe | Same records and delays | 5, 20 | 31 | 112 |
| Europe | EarthScope preparation on the frozen receipts | 5, 20 | 67 | 112 |
| North America | Project SNR/MCCC and density selection | 2, 4 | 87.5 | 106 |
| North America | Same records and delays | 5, 20 | 119 | 106 |
| North America | EarthScope preparation on the frozen receipts | 5, 20 | 88.5 | 106 |

Changing the averaging alone can change which burst is strongest. Changing the station selection and empirical alignment together changes it again. These trials do not assign the historical discrepancy to a single cause. The North American regional image gives a late source southwest of the origin on both preparations. The lack of a unique maximum prevents interpreting its timestamp as a definitive rupture milestone. [Positions and correlations](tohoku-sensitivity.tsv) · [Published multiple-array study](https://doi.org/10.1029/2011GL048118)

The 1 km reruns expose unresolved alternatives. For Wenchuan, at 90% of the qualifying times the peak shift was 2.24 km or less between the 1 and 2 km grids. At 51 s, the 1 km maximum was 171 km east, 28 km north. The 2 km maximum was 4 km east, 132 km north. Sampling the fine image at that second position gives 99.26% of the fine-grid maximum. The choice of one point is unstable. For Palu the corresponding 90th-percentile shift was 3.61 km, with a maximum of 5 km. [One- versus two-kilometre coordinates and competing power](one-versus-two-km.tsv)

## How many stations

The nested arrays retain a broad footprint. Onset corrections stay fixed, and the weight of an omitted receiver transfers to its nearest retained neighbor. We compared all full-array source times above 15% of maximum with complete map coverage. For Maule the strongest source remains near 91 s from 25 through 594 stations. With 100 stations, 90% of the positions are within 8.25 km of the full calculation, yet an individual time moves by 114 km. With 150 stations the largest shift is 44 km. Wenchuan and Tohoku also show individual large switches after the overall power history has stabilized. There is no supported universal cutoff at 50 or 100 stations. [Maule subsets](station-counts-maule-NA.tsv) · [Wenchuan subsets](station-counts-wenchuan-EU.tsv) · [Tohoku subsets](station-counts-tohoku-NA.tsv)

## CPU, memory, disk and travel times

| Dataset, same grid and traces in each run | 1 CPU scan | 4 CPU scan | Speedup |
|---|---:|---:|---:|
| Palu AU, 36 stations, 11,817 trial sources | 0.472 s | 0.201 s | 2.35× |
| Wenchuan EU, 228 stations, 46,225 trial sources | 15.65 s | 3.82 s | 4.09× |

These are medians of three warm scans on a shared machine, with separately constrained CPU allocations. The SHA-256 of every power value in each array’s cube was identical at one and four workers. A separate timer measured the travel times. The serial EarthScope experiment that took 522 s in both configurations did no parallel work in its source loop. The old job and the new scan have different grids and processing boundaries. [All benchmark measurements and digests](cpu-benchmark.tsv)

Across the 22 new array images, the imaging jobs used 0.19–1.56 GB peak RAM. Retained numerical-image directories used 9–432 MB per array, separate from raw data, PDFs and shared caching. These are measurements of this reference set. Some arrays share public input. The table lists individual batch sizes so shared inputs can be accounted for once. Eight distinct source depths were also checked against direct TauP evaluations at up to 53 independent angles each. [Measured array resources](array-resources.tsv) · [Travel-time interpolation test](travel-time-interpolation.tsv)

## Files for each earthquake

Each event page gives the full station searches, receiver sets used and available movies. Each array page contains beam power versus source time, coordinates, boundary flags, fixed-depth grid settings, both injected pulses, rejected stations where the project processed waveforms, and raw-input checksums. Small or single-array cases are development results. The number of printed decimal places records the calculation and does not establish geophysical accuracy. [All event and array measurements](event-arrays.tsv) · [Nine event pages](../../reference_results/README.md)

## Full spatial fields and competing maxima

All 513,083,934 trial-source/time values and coverage masks in the 22 observed and 22 synthetic cubes were preserved as compressed text rounded to 0.0001 of each cube’s maximum. The maximum absolute difference after decoding was 0.00005 of that maximum. The 99 gzip files total 371.2 MB. On the Wenchuan European 2 km grid, the independent spatial search finds two interior peaks at 51 s, 197 km apart, with a relative power ratio of 0.9967. That is distinct from the 0.9926 ratio evaluated on the 1 km grid. [Every competing Wenchuan peak](../../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/EU/competing-peaks.tsv) · [Complete Wenchuan power grids](../../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/EU/power-grids/files.tsv)
