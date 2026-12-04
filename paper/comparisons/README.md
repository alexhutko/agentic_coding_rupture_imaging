# Rupture migration and moment release

## Four methods on six earthquakes

The first three methods are second-root BP, MUSIC and compressive sensing. The main figures use a published band where it suits the array. An adjacent common-band version holds the MCCC-shifted station set fixed at Tohoku, Illapel and Wharton. At the other three events the choices coincide. Multi-CMT uses separate long-period three-component stations and estimates moment in N m. Each earthquake page has maps on the same distance scale, a movie sampled every second, and the observations behind both estimates.

![Four methods at Wenchuan](Wenchuan/Wenchuan_four_methods.png)

**2008 M7.9 Wenchuan.** Both P arrays follow northeastward migration. The later long-period centroid is also northeast of the hypocenter, but moves 90 km when different stations are fitted. A centroid pair alone would give a misleading impression of the precision of rupture speed. [Wenchuan movie](Wenchuan/Wenchuan_four_methods.mp4) · [Long-period seismograms](../../validation/multi-cmt/events/Wenchuan/README.md)

[Tohoku](Tohoku/README.md) · [Illapel](Illapel/README.md) · [Gorkha](Gorkha/README.md) · [Wharton Basin](Wharton/README.md) · [Wenchuan](Wenchuan/README.md) · [Maule](Maule/README.md) · [Run a comparison](../../guides/multi-cmt.md#compare-with-p-wave-radiation)

![Three P methods on twelve arrays, with long-period centroid times](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.png)

**Along-strike migration.** The same axis is used for both arrays and all three P methods at each earthquake. At Wharton the gaps between bursts and the changes in direction on the maps limit the interpretation of a single apparent speed. The time of each long-period centroid is marked at the top of the corresponding panels. [Vector figure](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.pdf)

## Second-root BP and MUSIC on the full arrays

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
