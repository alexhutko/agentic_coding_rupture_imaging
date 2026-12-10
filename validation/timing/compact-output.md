# Backprojection output and retention

**In short:** A technical record of what is kept on disk. The catalog keeps station lists, peak tables, figures, movies and the seismograms. It does not keep the full image at every second. To get that again, run the earthquake again from its seismograms.

The catalog archives station selections, peak histories, vector figures and movies. Complete time-dependent source grids stay in memory.

## Production retention

The catalog keeps the two peak tables, station selections, processing summaries, figures and MP4s. Plotting files exist only while the event is rendering. The December 3 cleanup removed 91 earlier full-grid archives (51.31 GB) and 1,676 compact plotting archives (28.62 GB) from the finished event directories. The local waveform and instrument-response cache is the source for future reductions. Standalone development runs can retain their plotting files for interactive redrawing.

On 3 December, the largest additional candidates were the **146.92 GB** of full BP grids in three older control series. The 25 Hz series uses 48.57 GB, the 50 Hz run preceding station thinning uses 49.39 GB, and the run preceding frequency-scaled beam sampling uses 48.96 GB. Their peak tables and timing receipts survive separately. Removing the grids would require recalculating an old control to recover an arbitrary saved snapshot. Early qualification grids for Wenchuan, Maule and Palu occupy a further **10.72 GB**. The private beam-timing and Hann-taper work areas hold about **7.66 GB** of numerical test arrays.

The 7,617 numbered local figure PNGs occupy **6.83 GB** and have vector PDF counterparts. The station-map previews, which the publication script reads, are a separate 0.15 GB. An older FDSN response cache occupies **25.51 GB** and merits a coverage comparison before removal. Current catalog MiniSEED and StationXML are the observations and calibrations needed for future methods. They use about **16.94 GB** together. These figures use allocated decimal GB.

A restricted two-array release test produced six native peak histories identical to the retained-file run, two H.264 movies and zero NPZ files. As a separate recovery check, all 36 Gorkha Alaska stations were recovered from MiniSEED and their responses. For ten traces sampling the original range of correlations, the largest difference in normalized first-P amplitude was 0.000014. This permits a new first-P figure from the station station list without a new beam calculation.

For the catalog Figure 1 color-scale correction, the saved record sections could be retained as vector artwork. The accepted-station station list and signed first-P table supplied the new map. At 150 dpi a sample comparison of the four seismogram panels had a mean absolute pixel difference of 0.00021 on a 0–255 scale. The corresponding four PNG panels were identical pixel for pixel. This also permits a station-map correction after the intermediate arrays have been removed.

## Contents of the temporary plotting files

- Both six-column peak tables retain the time, source location, peak and median observed power, and peak point-source power at every reported second.
- The plotting files contain time-integrated maps, up to six selected snapshot times with paired observed and point-source maps, the point-source footprint at maximum power, station metadata, filtered seismograms and the normalized traces, weights and travel-time table needed to reproduce the beams.
- The event run encodes the MP4 while each array is in memory. Its first and last frames show the integrated image. A single running sum in memory accumulates the qualifying regional arrays. Full grids are released between arrays. The MP4s are moved into the finished output directory after the static figures are written.
- When development runs retain these products, static figures and peak tables can be regenerated directly. A movie redraw reconstructs beam power in memory from the saved station traces. A production event can be reprocessed from the locally stored observations.

## Checks on the catalog and redraw paths

A short Wenchuan run used 70 European and 50 Alaskan stations, two CPUs, a 0–35 s window and a nominal 10 km test grid. This exercise checked file handling and figure generation. The instrument-response experiment used the full 2 km grid. Both regional arrays qualified for the combined image. The completed test directory contained two per-array plotting files and one combined file. Inspection of their keys found no full observed or synthetic time-dependent grid fields.

An independent redraw used just the compact inputs and the saved event metadata. All six native peak tables and all twelve static PNGs matched the first run byte for byte. Both MP4s matched, including all 38 decoded frames in each. The compact files occupied 14.4 MB in total for this short case. [Instrument-response experiment](../instrument-response/README.md)
