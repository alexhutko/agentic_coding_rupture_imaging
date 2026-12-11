# How close together may stations be?

**Only one station is kept within 10 km.** Closer stations add computing time and hardly change the image.

Tested on three arrays. From the full array, stations were removed until none were closer than a given distance, and two pulses of each earthquake were located again.

| Earthquake and array | Stations, all → 10 km | Shift of the strongest pulse | Shift of a weaker pulse |
|---|---:|---:|---:|
| 2023 M7.5 Elbistan, Europe | 176 → 116 | 0 km | 1.3 km |
| 2015 M8.3 Illapel, North America | 635 → 524 | 0 km | 0 km |
| 2025 M7.7 Mandalay, Europe | 834 → 663 | 0 km | 2.7 km |

No pulse changed its time. The image of a single point is much wider than these shifts: 109 × 77 km for Mandalay.

![Stations kept at 10 km, number of stations, and shift of two pulses at each spacing](Elbistan_Illapel_Mandalay_station_spacing.png)

*Top: stations kept (red) and removed (gray) at 10 km. Middle: number of stations kept. Bottom: how far two pulses move from their place in the full array. Dotted line: 3 km. Vertical line: the 10 km used here.* [Print version](Elbistan_Illapel_Mandalay_station_spacing.pdf)

**Wider spacing?**

- At 20 to 100 km, most pulses still stay within 5 km.
- At 200 km, some move by 10 to 15 km.
- 10 km saves only about 1% of the time for a whole earthquake, and 100 km saves 11 to 12%.

So there is little to gain from fewer stations. Where two stations are too close, the one whose first P matches the others better is kept.

<details>
<summary>Measurements and how to repeat the test</summary>

- [Number of stations at each spacing](station-counts.tsv) · [shift between one spacing and the next](successive-peak-shifts.tsv)
- Peaks at each spacing: [Elbistan](Elbistan-peaks.tsv) · [Illapel](Illapel-peaks.tsv) · [Mandalay](Mandalay-peaks.tsv)
- Station lists: [Elbistan](Elbistan-stations.tsv) · [Illapel](Illapel-stations.tsv) · [Mandalay](Mandalay-stations.tsv)
- Computing time for [Wenchuan](Wenchuan-100-timing.tsv) and [Mandalay](Mandalay-100-timing.tsv) at 100 km
- Run the earthquake with `-minspacing 0 -save-spacing-input -narrays 1 -nolf -noanim -prepared`, then `python codes/check_station_spacing.py EVENT_DIRECTORY EVENT_NAME OUTPUT_DIRECTORY`

</details>

USGS: [Elbistan](https://earthquake.usgs.gov/earthquakes/eventpage/us6000jlqa) · [Illapel](https://earthquake.usgs.gov/earthquakes/eventpage/us20003k7a) · [Mandalay](https://earthquake.usgs.gov/earthquakes/eventpage/us7000pn9s) · [Recording networks](../network_citations.tsv) · [Print this page](../../pdfs/validation/station-spacing/README.pdf)
