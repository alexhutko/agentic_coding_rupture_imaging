# Backprojection output and graphics time

New event runs form the linear and signed second-root beams and both point-source responses in memory. Earlier runs wrote four numerical power values per grid point per second to disk for every array and the regional combination. For M8.8 Maule those seven archives occupied 7.76 GB. Writing them took about 336 s of the 1,917 s cached event. The new output keeps the information used to examine or redraw the results. [Earlier Maule timing record](catalog-efficiency.md) · [Print report](../../pdfs/validation/timing/compact-output.pdf)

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

The six Maule movies took 280 s in the earlier event. A separate test sent 20 representative North American frames to FFmpeg at the original 880 × 692 dimensions, 6 frames/s, H.264 veryfast, CRF 18. The current renderer took 3.68 s to draw, pipe and finish those frames. A prototype that cached the fixed Matplotlib page took 4.41 s for the same work. Including setup and the array updates, the short trials took 9.93 and 9.80 s. This test does not support a 50% reduction from caching the page. The new event path already supplies movie frames from memory, avoiding another complete archive read. The production encoder, dimensions and frame count were preserved.

**Expected event saving.** The earlier full-grid writes accounted for 5 min 36 s (17.5%) of the cached event, before the cost of writing the smaller products. The demonstrated figure saving of 38.6 s covers one of six arrays. If it transferred to all six, static plots would save about 3 min 52 s more. The indicated cached time would be roughly 22½–26½ min, compared with 32 min before, depending on how well the graphics timing transfers and the cost of compact output. These are projections from the existing receipts and a single-array benchmark. No complete Maule rerun was made.

## What an event stores

- Both six-column peak tables retain the time, source location, peak and median observed power, and peak point-source power at every reported second.
- The plotting files contain time-integrated maps, up to six selected snapshot times with paired observed and point-source maps, the point-source footprint at maximum power, station metadata, filtered seismograms and the normalized traces, weights and travel-time table needed to reproduce the beams.
- The event run encodes the MP4 while each array is in memory. Its first and last frames show the integrated image. A single running sum in memory accumulates the qualifying regional arrays. Full grids are released between arrays. The MP4s are moved into the finished output directory after the static figures are written.
- Static figures and peak tables can be regenerated from the compact products. A later movie redraw reconstructs beam power in memory from the saved station traces. Earlier event archives remain readable. The catalog need not reacquire seismograms to redraw either format.

## Checks on the catalog and redraw paths

A short Wenchuan run used 70 European and 50 Alaskan stations, two CPUs, a 0–35 s window and a nominal 10 km test grid. This exercise checked file handling and figure generation. The instrument-response experiment used the full 2 km grid. Both regional arrays qualified for the combined image. The completed test directory contained two per-array plotting files and one combined file. Inspection of their keys found no full observed or synthetic time-dependent grid fields.

An independent redraw used just the compact inputs and the saved event metadata. All six native peak tables and all twelve static PNGs matched the first run byte for byte. Both MP4s matched, including all 38 decoded frames in each. The compact files occupied 14.4 MB in total for this short case. [Instrument-response experiment](../instrument-response/README.md)
