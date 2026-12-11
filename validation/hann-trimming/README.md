# Can the averaging windows be cut short to save time?

**No. It saves less than half a percent, and it moves peaks.** The full windows are kept.

The power is averaged over two bell-shaped (Hann) windows, 5 s and 10 s long. Their ends count for little. This test cuts the ends off, for the 2008 M7.9 Wenchuan earthquake with 100 and 25 stations in Europe and in Alaska.

| Cut where the window is below | Peaks moved by more than 4 km, of 31 | Largest shift | New false peaks | Time saved |
|---:|---:|---:|---:|---:|
| no cut | 0 | – | 0 | – |
| 10% of its maximum | 0 | 0 km | 0 | 0.04% |
| 20% | 1 | 4.5 km | 1 | 0.5% |
| 30% | 5 | 8.8 km | 3 | 0.3% |
| 50% | 7 | 8.8 km | 6 | 0.3% |

![Beam power with the full windows, and cut at 20% and 50%](Wenchuan_Hann_taper_comparison.png)

*Top: Alaska, 27 s after the origin time. Bottom: a close view from Europe at 99 s. Circles mark the strongest point. Crosses mark where it was with the full windows.* [Print version](Wenchuan_Hann_taper_comparison.pdf) · Movies of every cut: [Europe](Wenchuan_EU_Hann_tapers.mp4), [Alaska](Wenchuan_AK_Hann_tapers.mp4)

The rupture speed hardly changes, even at 50%. Little time is saved because the stations must be added up for every moment anyway, and the averages are quick.

<details>
<summary>Measurements and how to repeat the test</summary>

[Every peak](Wenchuan_peak_shifts.tsv) · [results by array](Wenchuan_summary.tsv) · [rupture speeds](Wenchuan_speeds.tsv) · [time saved](Wenchuan_whole_event_time.tsv) · [background in the movies](Wenchuan_frame_background.tsv)

Prepare the same stations as for the [stack interval test](../beam-interval/README.md). Then:

```sh
python codes/check_hann_tapers.py INPUTS WORK --workers 4
python codes/time_hann_tapers.py INPUTS WORK --workers 4
python codes/compare_hann_tapers.py INPUTS WORK REPORT EVENT --workers 4
python codes/plot_hann_tapers.py INPUTS WORK REPORT --workers 2
```

</details>

[USGS event page](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Recording networks](../network_citations.tsv) · [Print this page](../../pdfs/validation/hann-trimming/README.pdf)
