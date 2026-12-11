# How long does an earthquake take to compute?

**On one processor core, from half a minute to about two hours,** depending on the number of stations, the size of the map and the length of the rupture. Most of the time goes into stacking.

**Looking for how soon results are ready after an earthquake?** [Timing of results after the origin time](after-origin.md)

| Example | Cores | Time | What is included |
|---|---:|---:|---|
| 2009 Vanuatu, 46 stations | 2 | 20 s, 17 s, 39 s | BP, MUSIC, or all three methods, with movies |
| 2016 Kaikōura, 51 stations | 1 | 157 s | BP, with movie |
| | 4 | 88 s | |
| 2018 Palu, 6 arrays | 4 | 172 s | BP, with movies |
| 2008 Wenchuan, largest array 574 stations | 4 | 8 min (estimate) | BP, with movies |
| 2025 Mandalay, largest array 1,339 stations | 4 | 27 min (estimate) | BP, with movies |

All times start with the seismograms on disk. [More examples, with the length of record they need](method_wall_time.tsv)

**More cores for one earthquake?** Four cores make Kaikōura less than twice as fast. So the catalog gives each earthquake one core, and runs many at once. For one urgent earthquake, more cores are worth it.

## What made it faster

None of these changes moved a peak, unless stated.

| Change | Effect |
|---|---|
| Faster station loop | Stacking 2.5 to 3 times as fast |
| Nearest sample instead of interpolation, at 50 samples per second | Palu in 176 instead of 317 s. [Is it exact enough?](../sampling/README.md) |
| One shared pulse for the point-source test | 11% less for Mandalay and 19% less for Wenchuan |
| A stack every 0.26 s instead of 0.08 s | 18% less for Wenchuan. [Test](../beam-interval/README.md) |

The first version of the program took 29 min for Wenchuan and 52 min for Mandalay.

## Where the time goes

| Earthquake | Whole earthquake | Stacking the largest array | Figures | Movies |
|---|---:|---:|---:|---:|
| Palu | 330 s | 137 s | 50 s | 38 s |
| Denali | 681 s | 439 s | 93 s | 45 s |
| Wenchuan | 1,742 s | 1,468 s | 88 s | 39 s |
| Sumatra–Andaman | 5,129 s | 4,043 s | 394 s | 188 s |

*Measured with the first version.*

<details>
<summary>All measurements</summary>

- Palu: [whole earthquake at each sampling rate](Palu-complete-sampling.tsv) · [stages](Palu-sampling-stage-times.tsv) · [point-source test, before and after](Palu-point-source-comparison.tsv)
- [Stages of the reference earthquakes](reference-event-stages.tsv) · [stacking, before and after](compiled-beam-replays.tsv) · [estimates for whole earthquakes](whole-event-estimates.tsv) · [repeated runs at 50 samples per second](50Hz-grid-repeats.tsv) · [point-source test for larger earthquakes](point-source-grid-times.tsv)
- Kaikōura with one and four cores: [stacking only](Kaikoura_stack.tsv) · [whole earthquake](Kaikoura_complete_event.tsv)

</details>

[What the catalog keeps on disk](compact-output.md) · [Time for the whole catalog](catalog-efficiency.md) · [Guide](../../guides/README.md)
