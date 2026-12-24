# Kaikōura: lining up a weak first P

**When the first P is weak and a later pulse is strong, stations can line up on the wrong one.** This happened for the 2016 M7.8 Kaikōura earthquake seen from Antarctica and southern South America. Two changes solved it.

![P waves before the check, after it, and the stations that failed](Kaikoura_first_arrivals.png)

*Left: the first alignment. Middle: stations that passed the check, with their new times. Right: stations that failed. Dashed line: the first P.*

**1. Check the first P in two windows.** One ends 3.7 s after the first P, the other 7 s after it. If they give different times, the station is rejected. Of 53 stations, 48 passed. One of them, in Chile, moved by 2.35 s. [Every station](onset-check.tsv)

**2. Start at longer periods.** For this array, the first alignment now uses 0.025–0.25 Hz, and allows shifts of ±7.5 s. In this test the window also had to contain at least 25% of the largest amplitude. The catalog no longer uses that last rule: since December 11, 2026, stations are matched to an evenly spread group in the middle of the array instead.

| First alignment | End of the window | Typical error left | Stations that pass, of 53 |
|---|---:|---:|---:|
| 0.05–0.25 Hz, ±5 s | 10 s | 0.39 s | 50 |
| **0.025–0.25 Hz, ±7.5 s, 25%** | 17 s | 0.37 s | 51 |
| The same, 50% | 25 s, not reached | 0.41 s | – |

With 50%, the window would reach 69 s, far into the rupture. The gain is small, and errors above 1 s remain at some stations.

![The windows, and the P waves at two stations](Kaikoura_first_pass_windows.png)

*Top: the stack at long periods, with the window in use. Bottom: P at one station in Chile and one at the South Pole.* [Print version](Kaikoura_first_pass_windows.pdf)

## The image

![Kaikōura from Antarctica](Kaikoura_fig2_summary_ANT_az160.png)

*Red: the image of a single point. It is long and narrow, so be careful with motion in that direction.* [Print version](Kaikoura_fig2_summary_ANT_az160.pdf) · [Movie](Kaikoura_anim_ANT_az160.mp4) · [Stations and P waves](Kaikoura_fig1_data_ANT_az160.png)

With the new settings, the strongest pulse comes at 66 s. [Figures and movie with the new settings](lower-frequency/README.md) Other directions see an early pulse near 18 s and a late one near 67 s. Which is stronger depends on the array. [All seven arrays](Kaikoura_early_late_pulses.png)

[Time of each first alignment](first-pass-settings.tsv) · [by station](first-pass-stations.tsv) · [USGS event page](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i) · [VanDecar and Crosson (1990), the alignment method](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [Recording networks](../network_citations.tsv)
