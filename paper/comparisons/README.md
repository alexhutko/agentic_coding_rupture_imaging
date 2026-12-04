# Rupture migration on the same stations

Six earthquakes were recorded on two independent arrays each. Within an array, second-root BP and MUSIC share the station list, MCCC shifts, band, weights, iasp91 P times, depth and 2 km grid. The quantity compared here is the path of coherent P radiation. Its strength does not give slip or moment.

![Relative rupture migration for six earthquakes](Six_earthquakes_rupture_migration.png)

**Rupture migration.** Each array and method is referred to its position at the same early pulse. Filled symbols give BP, open symbols MUSIC. Gaps separate the times when the dominant patch could be followed. The same distance limits apply to both arrays of each event. [Vector figure](Six_earthquakes_rupture_migration.pdf) · [Relative coordinates](relative_coordinates.tsv)

| Earthquake | Stations on each array | Result |
|---|---|---|
| [2011 M9.1 Tohoku, Japan](Tohoku/README.md) | Europe 618, North America 395 | Both arrays resolve substantial north–south migration. |
| [2015 M7.8 Gorkha, Nepal](Gorkha/README.md) | Alaska 36, Europe 361 | Europe follows east-southeastward radiation. |
| [2010 M8.8 Maule, Chile](Maule/README.md) | Antarctica 51, North America 800 | Both methods find an extended rupture. |
| [2012 M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Australia 64, Europe 747 | Europe has a substantially longer track when either array may contribute times independently. |
| [2008 M7.9 Wenchuan, China](Wenchuan/README.md) | Alaska 101, Europe 634 | Both arrays resolve northeastward propagation. |
| [2015 M8.3 Illapel, Chile](Illapel/README.md) | Antarctica 94, North America 707 | North America gives about 1.9 km/s toward the northwest over its resolved regional-band sequence. |

[Three-method comparison for the same six earthquakes](../../validation/compressive-sensing/README.md) · [Station and travel-time options](../../validation/station-treatments/README.md) · [Both arrays on identical source times](common_array_tracks.tsv) · [Per-array spans and speeds](rupture_tracks.tsv) · [Point-source model check](relative_travel_times.tsv) · [Threshold sensitivity](dot_counts.tsv) · [Peak diagnostics](Six_earthquakes_peak_diagnostics.pdf) · [Print](../../pdfs/paper/comparisons/README.pdf)
