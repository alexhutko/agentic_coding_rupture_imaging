# MUSIC images of Palu and Tohoku, compared with published ones

**Palu agrees well. For Tohoku, MUSIC and ordinary stacking agree at the start, and differ later.** Both tests use the example records that Meng, Bao and Feng share with their program [MUSICBP](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5), but stations and alignment were chosen again here.

| Earthquake | Stations | Result |
|---|---:|---|
| 2018 M7.5 Palu, from Australia | 44 | Typically 10 km from the authors' backprojection peak, over 20 time windows |
| 2011 M9.1 Tohoku, from North America | 103 | MUSIC and ordinary stacking: same point at 0–10 s, 51 km apart at 60–70 s |

## Palu

![Palu maps from MUSIC and ordinary stacking](Palu_MUSIC_source_windows.png)

*Top: MUSIC. Bottom: ordinary stacking. Circle: strongest point. Diamond: the authors' peak. Arrow: toward the stations.* [Print version](Palu_MUSIC_source_windows.pdf) · [Stations and P waves](Palu_MUSIC_stations_and_P.png)

**Be careful with the last window.** Leaving out three eastern stations moves its peak by 192 km. Its position says little about the rupture. [Test with stations left out](palu-mccc/Palu_MUSIC_station_sensitivity.tsv)

**With the authors' own aligned records,** the peaks are 15 km apart (median) and at most 32 km. [All 20 windows](Palu_MUSIC_archived_alignment.png)

## Tohoku

![Tohoku maps from MUSIC and ordinary stacking](Tohoku_MUSIC_source_windows.png)

*The same for Tohoku.* [Print version](Tohoku_MUSIC_source_windows.pdf) · [Stations and P waves](Tohoku_MUSIC_stations_and_P.png)

At 60 to 70 s, several places radiate together. The two methods then choose different ones.

<details>
<summary>Measurements, station lists and networks</summary>

- Peaks: [Palu](Palu_MUSIC_peaks.tsv) · [Tohoku](Tohoku_MUSIC_peaks.tsv) · [Palu with the authors' alignment](Palu_archived_alignment.tsv)
- Why each station was accepted or not: [Palu](Palu_MUSIC_stations.tsv) · [Tohoku](Tohoku_MUSIC_stations.tsv)
- [How the P waves of Palu were aligned](palu-mccc/README.md) · [The check as a program](../../codes/check_music_reference.py)
- Networks: [AU](https://doi.org/10.26186/144675) · [S1](https://doi.org/10.7914/SN/S1) · [IU](https://doi.org/10.7914/SN/IU) · [II](https://doi.org/10.7914/SN/II) · [ND](https://doi.org/10.15778/RESIF.ND) · [TA](https://doi.org/10.7914/SN/TA) · [US](https://doi.org/10.7914/SN/US)

</details>

[Is the program itself right? Yes](../music-solver/README.md) · [Bao et al. (2019), Palu](https://doi.org/10.1038/s41561-018-0297-z) · [Meng et al. (2011), Tohoku](https://doi.org/10.1029/2011GL048118) · [Print this page](../../pdfs/validation/music-reference/README.pdf)
