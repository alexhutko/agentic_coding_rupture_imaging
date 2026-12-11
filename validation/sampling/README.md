# Are 50 samples per second enough?

**Yes.** The program takes the sample nearest to each predicted arrival time. At 50 samples per second, the error is at most 0.010 s, which is about 0.2 km on the map. The image of a single point is tens of kilometers wide.

| Samples per second | Largest timing error |
|---:|---:|
| 25 | 0.020 s |
| **50** | **0.010 s** |
| 100 | 0.005 s |

**Two large arrays,** comparing exact arrival times with the nearest of 100 samples per second:

| Earthquake, from Europe | Stations | Time | Shift of the peak |
|---|---:|---:|---:|
| 2008 Wenchuan | 574 | 6 s, 7 s | 1.2 km, 0.4 km |
| 2025 Mandalay | 1,336 | 51 s, 52 s | 0.6 km, 0.3 km |

![Wenchuan and Mandalay with exact times and with the nearest sample](Wenchuan_Mandalay_paired_snapshots.png)

*Contours at half of the peak power: exact times (white) and nearest sample (black dashes). They almost coincide. Cross and circle: the two peaks.* [Print version](Wenchuan_Mandalay_paired_snapshots.pdf)

**Where it matters more:** with 44 Australian stations, the Palu map has several spots of nearly equal brightness at 20 s. There the peak moved by 7 km. Such a peak is uncertain for other reasons too.

**Matching the P waves** is not affected either: for nine pairs of Kaikōura stations, the time difference changed by less than 0.0002 s between 25 and 50 samples per second.

<details>
<summary>Measurements and how to repeat the test</summary>

[Both peaks](paired-source-maxima.tsv) · [Kaikōura station pairs](station-pair-lags.tsv) · [P slowness by distance](direct-P-slowness.tsv) · [Palu processed again at 25, 50 and 100 samples per second](Palu-reprocessed-rates.tsv)

```sh
python codes/check_fractional_delays.py EVENT_DIRECTORY EU_az320 paired.tsv \
  --lookup-hz 100 --isolated --subdivisions 32
```

</details>

P times from iasp91: [Kennett and Engdahl (1991)](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x). [Recording networks](../network_citations.tsv)
