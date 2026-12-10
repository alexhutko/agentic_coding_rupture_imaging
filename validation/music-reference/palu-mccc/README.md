# Palu P-wave alignment and source-window checks

**In short:** For Palu seen from Australia, the first alignment window ended too early. It caught the first pulse at near stations but not at far ones, and put the two groups 4.35 s apart. A 30 s window reduced this to 0.01 s.

At M7.5 Palu, the original first MCCC window ended 5.64 s after predicted P. An early positive crest fell inside that window at all 11 nearer stations and beyond its end at 14 of the 15 more distant stations. The resulting shifts placed the two groups 4.35 s apart. Extending the first window to 30 s reduced that difference to 0.01 s on exactly the same channels. [Station times and shifts](Palu_MCCC_station_delays.tsv) · [Original project record section](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/d03e8863334dbf27883870700d9995ad67ad9fc8/validation/music-reference/Palu_MUSIC_stations_and_P.png)

![Original and revised shifts on 26 labeled Palu seismograms](Palu_MCCC_window_comparison.png)

**Figure 1.** Shading marks the OOD template in the unshifted panel and the first MCCC window in each aligned panel. Vertical P seismograms at 0.25–1 Hz. The circles follow one positive crest through all three panels. The 11 nearer and 15 more distant stations have median crest delays of 0.95 s before alignment, 4.35 s with the original MCCC shifts and 0.01 s with the revised shifts, distant minus near. Both AU and S1 occur in both groups. Traces retain their polarity and their amplitude scale across panels. [Vector figure](Palu_MCCC_window_comparison.pdf) · [Palu network credits](../README.md#palu-indonesia)

## What was measured

The initial comparison retains all 325 pairs among the original 26 stations. It varies only the length of the first 0.05–0.25 Hz MCCC window, starting at −5 s, with a ±4 s pairwise lag search. A second pass measures residual delays on traces shifted by the first pass. To measure the crest independently, the test matched the signed, unshifted −1 to +7 s waveform at OOD against each station at 0.25–1 Hz, then read the nearest positive crest. All 26 template correlations exceeded 0.93. The crest is a timing landmark several seconds into the P wave. [Reproduction code](../../../codes/check_palu_mccc_windows.py) · [VanDecar and Crosson (1990), MCCC](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)

| First window (s) | Largest relative timing error after low-frequency MCCC, fixed 26 (s) | Stations retained from 70 after all checks |
|---:|---:|---:|
| 8 | 4.12 | 39 |
| 10.64 | 4.12 | 26 |
| 12 | 4.22 | 36 |
| 15 | 0.38 | 41 |
| 18 | 4.58 | 36 |
| 20 | 2.11 | 42 |
| 25 | 0.41 | 44 |
| **30** | **0.52** | **44** |
| 35 | 0.54 | 44 |
| 40 | 0.54 | 44 |

The timing errors above use the authors’ station corrections after removing one common median offset. After the narrower 0.25–1 Hz alignment, broadband onset check and correlation with the stack of the other stations, the 30 s result agrees with the archive to within **0.09 s on every one of the original 26**. The 25–40 s trials all retain 44 stations when selection is reopened. One station is exchanged between the 30 s selection and each of the other three. This array uses 30 s. The MUSICBP example also specifies 30 s for its first 0.1–0.25 Hz alignment. [Full window-length comparison](Palu_MCCC_window_lengths.tsv) · [Authors’ alignment parameters](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/alignband.m)

## Matching the archive in time

MCCC measures relative delays. The authors’ aligned time zero precedes the project’s by 4.314 s on the fixed 26 and 4.383 s on the reselected 44. This offset was measured from SAC timestamps, the first decimated sample, the published station shift and the archive’s sample index for P. Reconstructing 20 s of each uniquely matched 0.5–1 Hz archived waveform from raw SAC gave a zero-lag correlation of at least 0.9999. Relative corrections agree within 0.19 s at all 40 uniquely matched stations in the 44-station set. The common offset is rounded to the nearest sample on the project’s 40 Hz time axis. [Station checks](Palu_MCCC_reselected_stations.tsv) · [Timing conversion](../../../codes/check_music_reference.py)

| Array and alignment | Start (s) | MUSIC (km) | Conventional (km) |
|---|---:|---:|---:|
| Project records, original 26 stations | 15.675 | 8.58 | 8.58 |
| Project records, reselected 44 stations | 15.625 | 5.82 | 5.07 |
| Authors’ aligned records restricted to the original 26 | 20.000 | 12.25 | 7.54 |
| Authors’ 50 aligned records at 49 named stations | 20.000 | 5.07 | 5.07 |

The table compares the authors’ 20–30 s interval. Start is measured on each set of records. Separations are great-circle distances from the archived conventional maximum at 0.82207° S, 119.72983° E. The independent reductions use the 0.25–1 Hz band, 20 km catalog depth and a 2 km grid. The last two rows use the authors’ stored 0.5–1 Hz seismograms, 10 km depth and grid. Their archived conventional maximum uses 0.5–2 Hz. With corrected station shifts but **both window starts set to the numerical value 20**, the MUSIC separations are 167 and 155 km on 26 and 44 stations. Those later project windows sample a different wave packet. [Matched and unmatched controls](Palu_MUSIC_window_clock.tsv) · [Fixed 26 maps](fixed-26/Palu_MUSIC_source_windows.pdf) · [Fixed 26 station map and P section](fixed-26/Palu_MUSIC_stations_and_P.pdf) · [Fixed 26 peak table](fixed-26/Palu_MUSIC_peaks.tsv) · [Reselected 44 maps](../Palu_MUSIC_source_windows.pdf)

![Separation from the archived maximum at all 20 window starts](Palu_MUSIC_matched_windows.png)

**Figure 2.** Each project solution uses its independently determined shifts throughout the 20 matched ten-second windows. The windows start one second apart. With 26 stations the MUSIC separation has a median of 11.2 km and a maximum of 26.3 km. With 44 stations the median is 10.0 km and the maximum is 42.3 km. Both largest separations occur at the archive’s 16 s start. The 44-station conventional median is 9.0 km. These distances describe agreement with a reference estimate on substantially overlapping observations. [Vector figure](Palu_MUSIC_matched_windows.pdf) · [All 80 measured maxima](Palu_MUSIC_matched_windows.tsv)

## Station choice and the later maximum

The 44-station selection retains 25 of the original 26. AUPKL passes the timing checks and is removed by the 10 km spacing rule. Three eastern Australian stations differ enough in pulse shape that an unrestricted OOD template matches an earlier cycle at CTAO and yields ambiguous picks at AUAYR and AUNRC. Their aligned seismograms show a common positive crest at 5.775 s. Both archived CTAO records give a timing offset within 0.10 s of the array median. The archive omits their location codes, so CTAO is excluded from the 40 uniquely matched corrections. [Station decisions](../Palu_MUSIC_stations.tsv) · [CTAO archive checks](Palu_CTAO_archive_records.tsv) · [All revised crest readings](Palu_MCCC_reselected_stations.tsv)

![Four aligned P seismograms showing differences in pulse shape](Palu_MCCC_eastern_stations.png)

**Figure 3.** Shading marks the aligned first-P correlation window. The three eastern Australian traces with signed OOD template correlation below 0.85, alongside OOD. The circles mark the local positive maximum nearest the original stations’ median in the 44-station reduction. This second reading uses the aligned section to identify the pulse. [Vector figure](Palu_MCCC_eastern_stations.pdf)

Withholding these three stations while preserving all other corrections and the time reference leaves the onset MUSIC maximum on the same grid point. The archive-matched maximum moves 4.5 km. The **later project 20–30 s maximum moves 192 km**, from 0.553° N to 1.119° S. Its position is too sensitive to aperture for a rupture-speed estimate. [Paired positions for 44 and 41 stations](Palu_MUSIC_station_sensitivity.tsv) · [Bao et al. (2019), Palu rupture study](https://doi.org/10.1038/s41561-018-0297-z) · [Print report](../../../pdfs/validation/music-reference/palu-mccc/README.pdf)
