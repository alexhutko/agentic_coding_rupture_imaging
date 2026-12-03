# Backprojection output and graphics time

New event runs form the linear and signed second-root beams and both point-source responses in memory. Earlier runs wrote four numerical power values per grid point per second to disk for every array and the regional combination. For M8.8 Maule those seven archives occupied 7.76 GB. Writing them took about 336 s of the 1,917 s cached event. The event worker now uses smaller intermediate files to make the figures. [Earlier Maule timing record](catalog-efficiency.md) · [Print report](../../pdfs/validation/timing/compact-output.pdf)

## M8.8 Maule, Chile · North America

On one CPU, four publication figures were redrawn from the same saved calculation, at the original dimensions and resolution. Each time includes both PNG and PDF. One pass used the earlier plotting code and the 1.17 GB North American archive. The other used the compact maps and peak histories. Preparing and saving the maps and curve inputs for this test took 0.20 s and 15.9 MB, exclusive of the station seismograms. Peak histories are already calculated during an event. [Measured wall times](Maule_graphics_times.tsv)

| Figure | Earlier input (s) | Compact input (s) |
|---|---:|---:|
| Rupture maps and power histories | 9.77 | 0.94 |
| Rupture migration | 13.38 | 0.48 |
| Observed and point-source snapshots | 10.70 | 1.97 |
| Linear and second-root comparison | 9.36 | 1.22 |
| **Four figures** | **43.20** | **4.61** |

Three PNGs agreed at every pixel. In the snapshot figure, five RGB channel values across nearly seven million pixels differed by one intensity level out of 255. An additional pair of reads of the complete archive took 27.8 and 10.4 s. Working from compact maps avoids decompressing four time-dependent fields for each figure.

The six Maule movies took 280 s in the earlier event. A separate test sent 20 representative North American frames to FFmpeg at the original 880 × 692 dimensions, 6 frames/s, H.264 veryfast, CRF 18. The current renderer took 3.68 s to draw, pipe and finish those frames. A prototype that cached the fixed Matplotlib page took 4.41 s for the same work. Including setup and the array updates, the short trials took 9.93 and 9.80 s. This test does not support a 50% reduction from caching the page. The event path supplies movie frames from memory, avoiding another complete archive read. The production encoder, dimensions and frame count were preserved.

**Expected event saving.** The earlier full-grid writes accounted for 5 min 36 s (17.5%) of the cached event, before the cost of writing the smaller products. The demonstrated figure saving of 38.6 s covers one of six arrays. If it transferred to all six, static plots would save about 3 min 52 s more. The indicated cached time would be roughly 22½–26½ min, compared with 32 min before, depending on how well the graphics timing transfers and the cost of compact output. These are projections from the existing receipts and a single-array benchmark. No complete Maule rerun was made.

## Complete animation timing · 3 December

For the M8.8 Maule North American array, a complete 283-frame movie took **52.77 s** with a full Matplotlib redraw at every second and **33.56 s** with coastlines, scale bars, the epicenter, axis labels and legend drawn once. Each frame still draws both power maps, both peak symbols, the time label and the cursor. The arrays, one-second time sampling, opening and closing integrated maps, output dimensions (880 × 692), playback rate (6 frames/s), H.264 preset and quality setting were identical. The test used the same previously computed North American fields for both timings. [Full movie timing](Maule_complete_movie_times.tsv)

The saving was **19.21 s, or 36.4% of one movie**. A four-trial test on 39 frames in alternating order also favored caching the geographic features. Decoding and comparing all 283 full-length frames gave a mean absolute RGB difference of 0.023 on the 0–255 scale. Across all frames, 0.019% of pixels changed by more than eight levels in any color channel. The opening, representative source times and final frames were inspected. The largest single-channel difference was 208. Image compositing and the lossy H.264 encoder can change individual edge pixels even with identical input power maps.

Applied to the six movies that took 280 s in the earlier Maule run, that percentage would save about **102 s, or 5.3% of the 1,917 s cached event**. That event-wide figure is an extrapolation. The production movie writer uses the new rendering path. The four-figure timing above is a separate measurement.

## Production retention

The catalog keeps the two peak tables, station selections, processing summaries, figures and MP4s. Plotting files exist only while the event is rendering. The December 3 cleanup removed 91 earlier full-grid archives (51.31 GB) and 1,676 compact plotting archives (28.62 GB) from the finished event directories. The local waveform and instrument-response cache is the source for future reductions. Standalone development runs can retain their plotting files for interactive redrawing.

On 3 December, the largest additional candidates were the **146.92 GB** of full BP grids in three older control series. The 25 Hz series uses 48.57 GB, the 50 Hz run preceding station thinning uses 49.39 GB, and the run preceding frequency-scaled beam sampling uses 48.96 GB. Their peak tables and timing receipts survive separately. Removing the grids would require recalculating an old control to recover an arbitrary saved snapshot. Early qualification grids for Wenchuan, Maule and Palu occupy a further **10.72 GB**. The private beam-timing and Hann-taper work areas hold about **7.66 GB** of numerical test arrays.

The 7,617 numbered local figure PNGs occupy **6.83 GB** and have vector PDF counterparts. The station-map previews, which the publication script reads, are a separate 0.15 GB. An older FDSN response cache occupies **25.51 GB** and merits a coverage comparison before removal. Current catalog MiniSEED and StationXML are the observations and calibrations needed for future methods. They use about **16.94 GB** together. These figures use allocated decimal GB.

A restricted two-array release test produced six native peak histories identical to the retained-file run, two H.264 movies and zero NPZ files. As a separate recovery check, all 36 Gorkha Alaska stations were recovered from MiniSEED and their responses. For ten traces sampling the original range of correlations, the largest difference in normalized first-P amplitude was 0.000014. This permits a new first-P figure from the station roster without a new beam calculation.

For the catalog Figure 1 color-scale correction, the saved record sections could be retained as vector artwork. The accepted-station roster and signed first-P table supplied the new map. At 150 dpi a sample comparison of the four seismogram panels had a mean absolute pixel difference of 0.00021 on a 0–255 scale. The corresponding four PNG panels were identical pixel for pixel. This also permits a station-map correction after the intermediate arrays have been removed.

## Contents of the temporary plotting files

- Both six-column peak tables retain the time, source location, peak and median observed power, and peak point-source power at every reported second.
- The plotting files contain time-integrated maps, up to six selected snapshot times with paired observed and point-source maps, the point-source footprint at maximum power, station metadata, filtered seismograms and the normalized traces, weights and travel-time table needed to reproduce the beams.
- The event run encodes the MP4 while each array is in memory. Its first and last frames show the integrated image. A single running sum in memory accumulates the qualifying regional arrays. Full grids are released between arrays. The MP4s are moved into the finished output directory after the static figures are written.
- When development runs retain these products, static figures and peak tables can be regenerated directly. A movie redraw reconstructs beam power in memory from the saved station traces. A production event can be reprocessed from the locally stored observations.

## Checks on the catalog and redraw paths

A short Wenchuan run used 70 European and 50 Alaskan stations, two CPUs, a 0–35 s window and a nominal 10 km test grid. This exercise checked file handling and figure generation. The instrument-response experiment used the full 2 km grid. Both regional arrays qualified for the combined image. The completed test directory contained two per-array plotting files and one combined file. Inspection of their keys found no full observed or synthetic time-dependent grid fields.

An independent redraw used just the compact inputs and the saved event metadata. All six native peak tables and all twelve static PNGs matched the first run byte for byte. Both MP4s matched, including all 38 decoded frames in each. The compact files occupied 14.4 MB in total for this short case. [Instrument-response experiment](../instrument-response/README.md)
