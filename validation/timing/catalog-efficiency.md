# Catalog efficiency and the Maule timing record

**In short:** A technical record of how long the catalog took to compute, with the M8.8 Maule earthquake as an example. For normal use, see the [measured times](README.md).

Twelve of the thirteen quoted event receipts already use the current stack sampling intervals of 0.26 s regionally and 1.04 s globally. Their summed one-CPU imaging times fell from 4 h 04 min to 2 h 32 min (38%) compared with the preceding 0.08 s runs. The two series used 50 Hz traces, nearest-sample delays, 10 km minimum station spacing and identical retained station IDs on each array. Host load and cache state also varied. These are sums of individual elapsed times. Catalog workers can run concurrently.

## M8.8 Maule, Chile

The 1,917.2 s receipt covers processing from seismograms on disk through six MP4s. Its process tree consumed 1,890 CPU seconds on one allocated CPU. The 30°–90° search found 1,713 stations. The acquisition receipt listed 1,110 usable stations, 1,314 waveform files and 110 stations with outstanding provider failures. The first two times below include time sharing the project's serialized request queue with other earthquakes. The log records batch start times and cache writes but lacks a per-event stopwatch for time actively transferring bytes.

| Elapsed time | Share of cached run | Processing step |
|---:|---:|---|
| 1 h 17 min 22 s | Before imaging | Search of all FDSN data centers, instrument responses and waveforms through the last successful waveform write |
| 52 min 14 s | Before imaging | Further provider attempts and waiting until the acquisition receipt closed |
| 134 s | 7.0% | Read seismograms, remove instrument response, resample, filter and check SNR |
| 66 s | 3.4% | Align the P waves by cross-correlation |
| 24 s | 1.3% | Calculate differential P travel times on the grid |
| 456 s | 23.8% | Form and average the observed linear and second-root beams |
| 164 s | 8.6% | Form and average the point-source array responses |
| ≈144 s | 7.5% | Locate peaks, measure source migration and resolution, and write per-array tables |
| ≈291 s | 15.2% | Compress and write six per-array grid files |
| ≈31 s | 1.6% | Read and combine the four qualifying regional images |
| ≈44 s | 2.3% | Compress and write the combined grid |
| ≈18 s | 0.9% | Measure the combined image and prepare the plot inputs |
| 258 s | 13.5% | Render and save the static figures |
| 280 s | 14.6% | Render frames and encode six MP4s |

Only steps exceeding 10 s are shown. The final six arrays ran in sequence on one CPU. Array times are summed, and the combined image is counted once. The approximate entries use the birth and last-write times of the grid files, the file written just before the travel-time calculation, the plotting-input record and the logged array timers. Work below 10 s and catalog bookkeeping account for about 6 s in total. The North American array had 803 stations and accounted for 367 of the 456 s spent on observed beams. The movies cover 281 one-second maps apiece, plus opening and closing integrated frames.

**From acquisition through the completed run.** On 2 December UTC, Maule's event cache was created at 08:44:45, the last waveform and response arrived at 10:02:07, and the acquisition receipt closed at 10:54:21. Acquisition spanned **2 h 09 min 35 s**, including retries and waits. Appending the measured imaging run gives **2 h 41 min 32 s** if imaging starts as soon as acquisition closes. For this particular release, the cached run started at 19:39:14 and finished at 20:11:12. The observed calendar interval from initial acquisition to this version of the results was **11 h 26 min 26 s**, including an **8 h 44 min 54 s** gap between acquisition and this reprocessing run.

**Where further savings could come from.** Observed and point-source beams together took 620 s. The seven compressed grids took about 336 s to write, and the static figures and movies took another 538 s. The grid files occupied 7.76 GB for 8.96 GB of uncompressed arrays. Halving the elapsed time for the same figures and movies would save 269 s (14.0%) for Maule. Halving grid-writing time as well would bring the saving to about 437 s (22.8%), for an imaging time near 24 min 40 s. That 437 s would reduce acquisition plus imaging by 4.5%. Halving the 52 min spent on remaining provider attempts would have saved 26 min (16% of acquisition plus imaging) in this case. The 52 min produced no additional waveforms for Maule. Neither scenario has been timed, and providers can deliver useful data on later attempts for other events. The comparison between the old and new Maule runs measured 1,842 s versus 620 s for beam formation and power averaging. Those stages account for about 20 min 22 s of the observed 27 min 18 s reduction.

The catalog retains peak histories and selected maps. [Archived output](compact-output.md)

## Across the thirteen earthquakes

The first two time columns use full Hann tapers. A positive percentage means a shorter run. The 20% taper column estimates an additional change if both windows were truncated. The final column shows the time saved if static figures and MP4s could be produced in half their recorded time with the same outputs. These two columns are independent scenarios. All times exclude the earlier network acquisition. [Machine-readable event and stage times](catalog-efficiency.tsv)

| Earthquake | Earlier run (s) | Current run (s) | Shorter | 20% taper saving (s) | Half figure and movie time, saving (s) |
|---|---:|---:|---:|---:|---:|
| Gisborne | 35.5 | 36.7 | 3% longer | <1 | 12 |
| South of Australia | 133.7 | 99.6 | 26% | <1 | 35 |
| Denali | 821.2 | 516.4 | 37% | 2 | 117 |
| Big Lagoon | 241.8 | 231.2 | 4% | <1 | 68 |
| Wenchuan | 1,301.8 | 749.0 | 42% | 3 | 134 |
| Maule | 3,555.6 | 1,917.2 | 46% | 15 | 269 |
| Tohoku | 5,615.7 | ≈3,600 | ≈36% | 27 | ≈393 |
| Wharton Basin | 3,274.6 | 1,889.9 | 42% | 12 | 278 |
| Illapel | 1,467.6 | 904.8 | 38% | 5 | 128 |
| Kaikōura / Amberley | 708.2 | 460.1 | 35% | 1 | 126 |
| Palu | 455.9 | 382.6 | 16% | <1 | 90 |
| Elbistan | 936.8 | 550.1 | 41% | <1 | 110 |
| Mandalay | 1,689.6 | 1,360.8 | 20% | 3 | 104 |

Tohoku’s 5,615.7 s receipt used a 0.08 s stack sampling interval. With other stages held fixed, the Maule and Wharton ratios give **about 60 min** at the current intervals. Regional data and point-source beams took 0.38 and 0.32 of their old times. The corresponding global ratios were both about 0.09. Tohoku’s graphics estimate uses recorded times.

The taper estimates apply six Wenchuan timing pairs to each event’s regional data and point-source beams and take the median saving. Global beams and other stages are held fixed. Wenchuan used 100 and 25 stations and 5 s and 10 s Hann windows. Other arrays have different sizes and windows. The catalog retains the full tapers. [Hann taper experiment](../hann-trimming/README.md)

The largest expense depends on the earthquake. Static figures and MP4s account for 71 s of the 100 s South of Australia run. Mandalay spent about 523 s preprocessing traces and 384 s aligning the P waves, together two-thirds of its 1,361 s run. Maule's dominant individual stage was the observed beam calculation.

**Timing records.** Sources were the catalog receipts, array timers, earlier one-CPU controls, Maule acquisition log and file timestamps. No event was rerun. [Timing experiments](README.md) · [Print copy](../../pdfs/validation/timing/catalog-efficiency.pdf)
