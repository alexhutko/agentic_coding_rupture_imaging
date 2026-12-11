# How often must the stack be calculated?

**Every 0.26 of the shortest period.** That is 0.26 s for regional arrays (0.25–1 Hz) and 1.04 s for the global array (0.05–0.25 Hz). It saves about 18% of the time for each earthquake.

Tested on the 2008 M7.9 Wenchuan earthquake: seven sets of 25 to 399 stations in Europe and Alaska, 23 intervals, and the same seismograms each time. The reference is a stack every 0.08 s.

![Peak power, shift of the peaks, and migration for each interval](Wenchuan_beam_interval.png)

*Top: peak power in each second. Middle: largest shift of a peak, with a dashed line at 3 km. Bottom: position along the rupture, for 0.08 s (open) and 0.26 s (filled).* [Print version](Wenchuan_beam_interval.pdf)

| Interval | Peaks within 1 s and 3 km, of 54 | Largest shift | More background before the P wave | Time saved |
|---:|---:|---:|---:|---:|
| 0.08 s | 54 | reference | reference | reference |
| 0.20 s | 51 | 5.6 km | 5% | 16% |
| **0.26 s** | **49** | **5.9 km** | **8%** | **18%** |
| 0.40 s | 32 | 7.1 km | 27% | 21% |
| 1.20 s | 12 | 15.9 km | 124% | 23% |

**What stays the same at 0.26 s**

- All 54 pulses keep their time within 1 s.
- The apparent rupture speed changes by less than 0.7%. It is 2.3–2.4 km/s from Europe and 2.5 km/s from Alaska.
- For the global array, the strongest pulse stays in the same place, and the others move by 4 km or less.

**Why not slower?** Squaring and rooting the seismograms creates faster fluctuations than the 1 Hz limit. A slow stack misses them, and the background grows.

**Limits of the test:** one earthquake, and one frequency band for the regional arrays. [Xu et al. (2009)](https://doi.org/10.1029/2008GC002335) found about 2.8 km/s over a longer part of the rupture.

<details>
<summary>Measurements and how to repeat the test</summary>

- [All intervals and station counts](Wenchuan_summary.tsv) · [every peak, with its position and shift](Wenchuan_peaks.tsv) · [peaks by number of stations](Wenchuan_root_peak_shifts.md) · [rupture speeds](Wenchuan_joint_velocity.tsv) · [global array](Wenchuan_GSN_peak_comparison.tsv) · [estimated time for the whole earthquake](Wenchuan_event_time.tsv)
- [Map of the stations](Wenchuan_beam_interval_stations.png) · [stations in Europe](Wenchuan_EU_stations.tsv) · [stations in Alaska](Wenchuan_AK_stations.tsv)
- First run Wenchuan with `-prepared -minspacing 0 -save-spacing-input -narrays 2 -nolf -beamfraction 0.08`. Then use `prepare` and `scan` in [check_beam_interval.py](../../codes/check_beam_interval.py), and [compare_beam_intervals.py](../../codes/compare_beam_intervals.py).

</details>

[USGS event page](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Recording networks](../network_citations.tsv) · [Print this page](../../pdfs/validation/beam-interval/README.pdf)
