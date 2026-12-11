# Must the instrument response be removed?

**Yes, to be safe.** For a good array it hardly matters. For a sparse array it can change which stations are accepted, and then the strongest peak can jump by more than 200 km.

Two earthquakes were imaged twice: from raw counts, and from ground velocity with the response removed.

| Earthquake and array | Time after origin | Shift, same stations | Shift, when each version chooses its own stations |
|---|---:|---:|---:|
| 2008 Wenchuan, Europe, 70 stations | 7 s | 1.1 km | 1.5 km |
| | 57 s | 2.5 km | 1.6 km |
| 2010 Maule, global array, 13 stations | 72 s | 0 km | **224 km** |
| | 129 s | 5.4 km | **246 km** |

## Wenchuan: a good array

![Wenchuan maps from counts and from velocity](Wenchuan_instrument_response.png)

*Shading: counts. Contours: half of the peak power for each version. Circle and cross: the two peaks.* [Print version](Wenchuan_instrument_response.pdf)

Four of the 70 stations fail with raw counts. They are short-period L4-3D sensors, whose response changes strongly inside the 0.25–1 Hz band and turns their first P nearly upside down.

## Maule: a sparse array

![Maule maps from counts and from velocity](Maule_instrument_response.png)

*The same for Maule at 0.05–0.25 Hz. Several places are almost equally bright.* [Print version](Maule_instrument_response.pdf)

With counts, one station enters the array and three leave it. A different bright spot then becomes the strongest. With the ten stations that both versions share, the shifts are only 2.5 and 1.6 km. So **the jump comes from the choice of stations, and is not a jump of the rupture.**

<details>
<summary>Stations, measurements and how to repeat the test</summary>

- Stations and P waves: [Wenchuan](Wenchuan_stations_and_P_waves.png) · [Maule](Maule_stations_and_P_waves.png)
- Why each station was accepted or not: [Wenchuan](Wenchuan_stations.tsv) · [Maule](Maule_stations.tsv)
- Peaks: [Wenchuan](Wenchuan_snapshots.tsv) · [Maule](Maule_snapshots.tsv). Phase of each instrument: [Wenchuan](Wenchuan_instrument_phases.tsv) · [Maule](Maule_instrument_phases.tsv)
- Raw counts would save about 9% of the time for Wenchuan, and 0.06% for Maule: [times](Wenchuan_timing.tsv)

```sh
python codes/prepare_response_comparison.py WORK REPORT
python codes/check_instrument_response.py WORK REPORT
python codes/plot_instrument_response.py WORK REPORT
```

</details>

Responses were removed with [ObsPy](https://doi.org/10.1785/gssrl.81.3.530). The Maule stations belong to the Global Seismograph Network: [II](https://doi.org/10.7914/SN/II), [IU](https://doi.org/10.7914/SN/IU). [Other networks](../network_citations.tsv) · [Print this page](../../pdfs/validation/instrument-response/README.pdf)
