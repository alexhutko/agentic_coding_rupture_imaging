# Palu P-wave alignment and source-window checks

**In short:** For the 2018 M7.5 Palu earthquake seen from Australia, the first alignment window ended too early. It caught the first pulse at near stations but not at far ones, and put the two groups 4.35 s apart. A 30 s window reduced this to 0.01 s.

The records are aligned by cross-correlation of all pairs of stations (MCCC). At first, the window for this ended 5.64 s after the predicted P time. An early peak of the P wave was inside the window at all 11 near stations, but came after its end at 14 of the 15 far stations. So the program matched different parts of the wave. [Station times and shifts](Palu_MCCC_station_delays.tsv) · [Original project record section](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/d03e8863334dbf27883870700d9995ad67ad9fc8/validation/music-reference/Palu_MUSIC_stations_and_P.png)

![Original and revised shifts on 26 labeled Palu seismograms](Palu_MCCC_window_comparison.png)

**Figure 1.** Vertical P waves at 0.25–1 Hz. Circles follow the same peak in all three panels. Far stations minus near ones (medians): 0.95 s before alignment, 4.35 s with the first window, and 0.01 s with the longer one. Shading: the part of station OOD used to find the peak (left), and the correlation window (the other two). Both groups have stations of networks AU and S1. Polarity and amplitude scale are the same in all panels. [Vector figure](Palu_MCCC_window_comparison.pdf) · [Palu network credits](../README.md#palu)

## What was measured

- **Only the length of the first window changes.** It starts at −5 s, uses 0.05–0.25 Hz, and allows shifts of ±4 s. All 325 pairs of the 26 stations are used. A second pass then measures what is left.
- **The peak is read independently of this.** The first seconds of the P wave at station OOD (−1 to +7 s, 0.25–1 Hz) are matched with every other station, and the nearest peak is read. All 26 correlations are above 0.93. [Reproduction code](../../../codes/check_palu_mccc_windows.py) · [VanDecar and Crosson (1990), MCCC](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)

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

The table compares with the station corrections of the authors of MUSICBP, after removing one offset common to all stations. After all steps of the alignment, the 30 s window agrees with theirs to within **0.09 s at each of the 26 stations**. Windows of 25–40 s all keep 44 stations, and the lists differ by one station. This array uses 30 s, like the MUSICBP example in its first step at 0.1–0.25 Hz. [Full window-length comparison](Palu_MCCC_window_lengths.tsv) · [Authors’ alignment parameters](https://github.com/lsmeng/MUSICBP/blob/3c415db41fcb7e478e9c440676b8b7936c97afa5/code/alignband.m)

## Comparing with the authors’ result at the same time

Correlation gives times relative to other stations, so the two results can have different zero times. The authors’ zero is 4.314 s earlier than the one here with 26 stations, and 4.383 s earlier with 44. This was measured from the time stamps of their SAC files. As a check, their filtered seismograms (0.5–1 Hz, 20 s) were made again from the raw files: the correlation is at least 0.9999. At the 40 stations that could be matched without doubt, the relative corrections agree within 0.19 s. The offset is rounded to the nearest sample at 40 Hz. [Station checks](Palu_MCCC_reselected_stations.tsv) · [Timing conversion](../../../codes/check_music_reference.py)

| Array and alignment | Start (s) | MUSIC (km) | Conventional (km) |
|---|---:|---:|---:|
| Project records, original 26 stations | 15.675 | 8.58 | 8.58 |
| Project records, reselected 44 stations | 15.625 | 5.82 | 5.07 |
| Authors’ aligned records restricted to the original 26 | 20.000 | 12.25 | 7.54 |
| Authors’ 50 aligned records at 49 named stations | 20.000 | 5.07 | 5.07 |

**Distance from the authors’ BP maximum** (0.82207° S, 119.72983° E, made at 0.5–2 Hz), for their interval of 20–30 s. The start is the same moment, given on the clock of each set of records.

- **First two rows:** 0.25–1 Hz, catalog depth of 20 km, map points every 2 km.
- **Last two rows:** the authors’ own seismograms at 0.5–1 Hz, with their depth of 10 km and their map points.

The clocks matter: if both start at the number 20, without the offset, MUSIC differs by 167 and 155 km (26 and 44 stations), because the windows then hold different parts of the wave. [Matched and unmatched controls](Palu_MUSIC_window_clock.tsv) · [Fixed 26 maps](fixed-26/Palu_MUSIC_source_windows.pdf) · [Fixed 26 station map and P section](fixed-26/Palu_MUSIC_stations_and_P.pdf) · [Fixed 26 peak table](fixed-26/Palu_MUSIC_peaks.tsv) · [Reselected 44 maps](../Palu_MUSIC_source_windows.pdf)

![Separation from the archived maximum at all 20 window starts](Palu_MUSIC_matched_windows.png)

**Figure 2.** Twenty windows of ten seconds, starting one second apart, with the station shifts found here. MUSIC: median distance 11.2 km and at most 26.3 km with 26 stations; 10.0 and 42.3 km with 44. Both largest values are for the window at 16 s. BP with 44 stations: median 9.0 km. Both studies use mostly the same records, so this shows that the programs agree, not that the positions are right. [Vector figure](Palu_MUSIC_matched_windows.pdf) · [All 80 measured maxima](Palu_MUSIC_matched_windows.tsv)

## Which stations, and how much the later source depends on them

The 44 stations include 25 of the first 26. AUPKL is left out because another station is closer than 10 km. At three stations in eastern Australia (CTAO, AUAYR and AUNRC) the pulse looks different, so the match with OOD is uncertain there. After alignment they show the same peak, at 5.775 s. The authors’ files have two CTAO records without location codes; both agree with the median of the array within 0.10 s, but CTAO is not counted among the 40 stations matched without doubt. [Station decisions](../Palu_MUSIC_stations.tsv) · [CTAO archive checks](Palu_CTAO_archive_records.tsv) · [All revised crest readings](Palu_MCCC_reselected_stations.tsv)

![Four aligned P seismograms showing differences in pulse shape](Palu_MCCC_eastern_stations.png)

**Figure 3.** The three stations in eastern Australia whose correlation with OOD is below 0.85, and OOD. Circles: the peak nearest to the median of the other stations, read after alignment. Shading: the correlation window. [Vector figure](Palu_MCCC_eastern_stations.pdf)

Without these three stations, the first MUSIC source stays at the same map point, and the one compared with the authors moves by 4.5 km. But the **later source, at 20–30 s on the clock used here, moves by 192 km**, from 0.553° N to 1.119° S. It depends too much on the choice of stations to give a rupture speed. [Paired positions for 44 and 41 stations](Palu_MUSIC_station_sensitivity.tsv) · [Bao et al. (2019), Palu rupture study](https://doi.org/10.1038/s41561-018-0297-z) · [Print report](../../../pdfs/validation/music-reference/palu-mccc/README.pdf)
