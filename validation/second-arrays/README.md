# Can rejected stations form a second array?

**In short:** yes, when there are enough of them. Second arrays with at least 50 stations gave images as good as the main arrays, and sometimes better. Second arrays with fewer stations were mostly poor. This is a test on six earthquakes. The catalog does not use second arrays yet.

## Why try this?

The stations of an array must all see a similar first P. The program compares each station with the stack of the others, and a dense local network can dominate that stack. Stations whose P wave looks different are then rejected, even if their records are excellent.

This happened for the 2021 M8.2 Chignik earthquake. Southern California set the pattern for North America, and most stations in the central and eastern United States were rejected.

## What was done

1. Formed each array as usual.
2. Took the stations whose P wave did not match the others. Noisy stations, incomplete records and stations closer than 10 km to a better one were left out.
3. If there were at least 20, lined them up with each other and put them through exactly the same checks.
4. Made BP, MUSIC and CS images from those that passed.

## Chignik

| | Main array | Second array |
|---|---:|---:|
| Stations | 287 | 154 |
| Width of the point-source response | 160 × 30 km | 88 × 43 km |
| Seconds with one clear BP source | 25 | 63 |
| Distance from sources seen by arrays in other directions (median) | 44 km | 35 km |

![The main North America array shows several competing peaks](Chignik_main_array_maps.png)

**Main array, 37 s after the origin time.** BP and MUSIC show several competing peaks.

![The second array shows one source](Chignik_second_array_maps.png)

**Second array, 32 s after the origin time.** BP and MUSIC show one source.

![Stations and aligned P waves of the second array](Chignik_second_array_stations.png)

**The second array** covers the central and eastern United States, the Caribbean and northwestern South America. Their first P waves agree well. Only four stations are from the Texas network (TX). Most Texas stations are still rejected, because their first P gives two different arrival times.

## All second arrays

*Clear seconds* are those with a single, isolated source. *Distance* is the median distance between the BP source of this array and that of arrays in other directions, at the same second. Smaller is better. A dash means too few seconds to compare.

| Earthquake, array | Stations, main → second | Point-source width, main → second (km) | Clear seconds, main → second | Distance, main → second (km) |
|---|---:|---:|---:|---:|
| Tohoku, North America | 394 → 382 | 123 × 62 → 63 × 51 | 100 → 89 | 92 → 58 |
| Illapel, North America | 707 → 239 | 59 × 40 → 74 × 49 | 44 → 47 | 28 → 27 |
| Chignik, North America | 287 → 154 | 160 × 30 → 88 × 43 | 25 → 63 | 44 → 35 |
| Tohoku, Europe | 618 → 79 | 70 × 39 → 113 × 59 | 75 → 74 | 60 → 71 |
| Illapel, Caribbean | 41 → 56 | 195 × 64 → 149 × 48 | 23 → 31 | 43 → 30 |
| Chignik, Europe | 1,352 → 51 | 63 × 40 → 129 × 67 | 41 → 10 | 29 → 44 |
| Wharton Basin, Europe | 747 → 30 | 66 × 42 → 107 × 46 | 39 → 33 | 41 → 49 |
| Maule, North America | 800 → 26 | 62 × 45 → 116 × 47 | 55 → 39 | 65 → 66 |
| Tohoku, Central Asia | 23 → 18 | 496 × 63 → 240 × 72 | 4 → 0 | – |
| Wharton Basin, East Africa | 68 → 17 | 62 × 40 → 679 × 226 | 60 → 18 | 74 → – |
| Maule, Pacific | 40 → 15 | 469 × 55 → 1,051 × 80 | 28 → 0 | 103 → – |
| Wenchuan, southwest Pacific | 16 → 14 | 56 × 32 → 894 × 632 | 57 → 0 | 26 → – |
| Wenchuan, Europe | 634 → 11 | 63 × 41 → 232 × 140 | 70 → 23 | 23 → 28 |

[Same table with MUSIC](second_arrays.tsv)

## What this does not show

- The main arrays come from the catalog as it was on December 10, 2026. Except for Chignik, those images were made before the downloads of December 9 and 10. The catalog images were made again on December 11.
- Agreement between arrays does not prove that a source is real. All arrays share the same origin time and Earth model.
- Two arrays in the same direction are not independent views of the rupture. Combined images should not count them as two.

**Recommendation:** use a second array when at least 50 stations pass all checks. This waits for the investigator's decision, because it changes the images of the whole catalog. [How stations are selected](../../guides/station-selection.md) · [Print this page](../../pdfs/validation/second-arrays/README.pdf)
