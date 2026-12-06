# Rupture migration and moment release

The summary below reports the N=2 reference measurements. The N=3 calculations are being published by array. [Current progress](../../STATUS.md).

## Four methods on six earthquakes

The first three methods are second-root BP, MUSIC and compressive sensing. The main figures use a published band where it suits the array. An adjacent common-band version holds the MCCC-shifted station set fixed at Tohoku, Illapel and Wharton. At the other three events the choices coincide. Multi-CMT uses separate long-period three-component stations and estimates moment in N m. Each earthquake page has maps on the same distance scale, a movie sampled every second, and the observations behind both estimates.

![Four methods at Wenchuan](Wenchuan/Wenchuan_four_methods.png)

**2008-05-12 M7.9 Wenchuan.** Alaska (N=102) and Europe (N=611) supplied the P waves. Both P arrays follow northeastward migration. The later long-period centroid is also northeast of the hypocenter, but moves 90 km when different stations are fitted. A centroid pair alone would give a misleading impression of the precision of rupture speed. [Wenchuan movie](Wenchuan/Wenchuan_four_methods.mp4) · [Long-period seismograms](../../validation/multi-cmt/events/Wenchuan/README.md)

[Tohoku](Tohoku/README.md) · [Illapel](Illapel/README.md) · [Gorkha](Gorkha/README.md) · [Wharton Basin](Wharton/README.md) · [Wenchuan](Wenchuan/README.md) · [Maule](Maule/README.md) · [Run a comparison](../../guides/multi-cmt.md#compare-with-p-wave-radiation)

![Three P methods on twelve arrays, with long-period centroid times](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.png)

**Along-strike migration.** The same axis is used for both arrays and all three P methods at each earthquake. At Wharton the gaps between bursts and the changes in direction on the maps limit the interpretation of a single apparent speed. The time of each long-period centroid is marked at the top of the corresponding panels. [Vector figure](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.pdf)

## Distance from a shared early pulse

![The same P-wave observations referred to a common early pulse](Six_earthquakes_migration_relative_to_first_pulse.png)

**Only the distance origin changes between these two figures.** Each method uses its position at the labeled pulse as zero. A panel without a shared, isolated pulse is left blank. Dates, station counts, passbands, detections and source times follow the preceding figure. [Vector figure](Six_earthquakes_migration_relative_to_first_pulse.pdf)

**2008-05-12 Wenchuan, Alaska.** The earlier three-method figure used 0.2–0.6 Hz, 102 stations, a 4 km grid and distance from the hypocenter. The separate BP/MUSIC study used 0.25–1 Hz, 101 stations and a 2 km grid. It set each track to zero at 21 s and displayed only times accepted by both methods. For BP, subtracting the 21 s position alone moves the distance origin about 37 km northeast. Both comparisons found northeastward migration. In the current 2 km, 0.2–0.6 Hz run the same 51 accepted times give BP 2.89, MUSIC 2.65 and CS 2.69 km/s. [Wenchuan, Alaska (N=102), measured tracks](../../validation/compressive-sensing/events/Wenchuan/AK_az020/HF/track.tsv) · [Independent full-station BP/MUSIC study](Six_earthquakes_rupture_migration.pdf)

## Independent BP and MUSIC station-set experiment

Six earthquakes were recorded on two independent arrays each. Within an array, second-root BP and MUSIC share the station list, MCCC shifts, band, weights, P travel times, depth and 2 km grid. Where nearby earthquakes validate a slowness correction, the two methods share it. The quantity compared here is the path of coherent P radiation. Its strength does not give slip or moment.

**Rupture migration.** Each array and method is referred to its position at the same early pulse. Filled symbols give BP, open symbols MUSIC. Gaps separate the times when the dominant patch could be followed. The same distance limits apply to both arrays of each event. [Vector figure](Six_earthquakes_rupture_migration.pdf) · [Relative coordinates](relative_coordinates.tsv)

| Earthquake | Stations on each array | Result |
|---|---|---|
| [2011-03-11 M9.1 Tohoku, Japan](Tohoku/README.md) | Europe (N=618), North America (N=395) | Both arrays resolve substantial north–south migration. |
| [2015-04-25 M7.8 Gorkha, Nepal](Gorkha/README.md) | Alaska (N=36), Europe (N=361) | Europe follows east-southeastward radiation. |
| [2010-02-27 M8.8 Maule, Chile](Maule/README.md) | Antarctica (N=51), North America (N=800) | Both methods find an extended rupture. |
| [2012-04-11 M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Australia (N=64), Europe (N=747) | Europe has a substantially longer track when either array may contribute times independently. |
| [2008-05-12 M7.9 Wenchuan, China](Wenchuan/README.md) | Alaska (N=101), Europe (N=634) | Both arrays resolve northeastward propagation. |
| [2015-09-16 M8.3 Illapel, Chile](Illapel/README.md) | Antarctica (N=94), North America (N=707) | North America gives about 1.9 km/s toward the northwest over its resolved regional-band sequence. |

[Three-method comparison for the same six earthquakes](../../validation/compressive-sensing/README.md) · [Station and travel-time options](../../validation/station-treatments/README.md) · [Both arrays on identical source times](common_array_tracks.tsv) · [Per-array spans and speeds](rupture_tracks.tsv) · [Point-source model check](relative_travel_times.tsv) · [Threshold sensitivity](dot_counts.tsv) · [Peak diagnostics](Six_earthquakes_peak_diagnostics.pdf) · [Print](../../pdfs/paper/comparisons/README.pdf)
