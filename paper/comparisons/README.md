# Six earthquakes, four methods

## Four methods on six earthquakes

**This page shows how four methods see the same six earthquakes.** Third-root BP, MUSIC and compressive sensing (CS) show where P waves came from. Multi-CMT shows where the seismic moment was released, from long-period waves at other stations.

- The main figures use the frequency band of a published study where it suits the array.
- For Tohoku, Illapel and Wharton, a second version uses one band and the same stations for all three P-wave methods. For the other three earthquakes, the two choices are the same.
- Each earthquake page has maps at the same scale, a movie with one map per second, and the seismograms.

![Four methods at Wenchuan](Wenchuan/Wenchuan_four_methods.png)

**2008-05-12 M7.9 Wenchuan.** Alaska (N=102) and Europe (N=611) supplied the P waves. Both arrays show the rupture moving northeast. Long waves support one source, 31 s after the origin time, 96 km northeast of the hypocenter (grade C). It agrees with the direction of the P sources, and cannot give a speed. [Wenchuan movie](Wenchuan/Wenchuan_four_methods.mp4) · [Long-period seismograms](../../guides/multi-cmt/events/2008_05_12_M7.9_Wenchuan_usp000g650/README.md)

[Tohoku](Tohoku/README.md) · [Illapel](Illapel/README.md) · [Gorkha](Gorkha/README.md) · [Wharton Basin](Wharton/README.md) · [Wenchuan](Wenchuan/README.md) · [Maule](Maule/README.md) · [Run a comparison](../../guides/multi-cmt.md#compare-with-p-wave-radiation)

![Three P methods on twelve arrays, with long-period centroid times](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.png)

**Distance along the rupture against time.** The three methods use the stations, frequency bands, weights and travel times of the catalog. [Station counts and source tracks](figure1_arrays.tsv). For each earthquake, distance is measured in the same direction for both arrays and all methods. At Wharton, the bursts have gaps between them and change direction, so one speed says little. Ticks at the top: times of the long-period sources. [Vector figure](Six_earthquakes_BP_MUSIC_CS_and_CMT_times.pdf)

## Distance from a shared early pulse

![The same P-wave observations referred to a common early pulse](Six_earthquakes_migration_relative_to_first_pulse.png)

**Only the starting point changes between these two figures.** Here, zero is the position of each method at the labeled early pulse. A panel is blank if the methods share no single, isolated pulse. [Vector figure](Six_earthquakes_migration_relative_to_first_pulse.pdf)

**2008-05-12 Wenchuan, Alaska.** On the 2 km grid, the 0.2–0.6 Hz calculation with 102 stations gives speeds of 2.81 / 2.65 / 2.69 km/s for BP, MUSIC and CS on 51 shared source times. The separate comparison of BP and MUSIC at 0.25–1 Hz uses 101 stations and measures distance from the early pulse. Both arrays show the rupture moving northeast. [Wenchuan, Alaska (N=102), measured tracks](../../validation/compressive-sensing/events/Wenchuan/AK_az020/HF/track.tsv) · [Independent full-station BP/MUSIC study](Six_earthquakes_rupture_migration.pdf)

## BP and MUSIC from two separate arrays

Each earthquake was imaged from two arrays that share no stations. Within an array, third-root BP and MUSIC use the same stations, time shifts, frequency band, weights, travel times, depth and map. What is compared is the path of the P-wave sources. Their strength does not give slip or moment.

**Path against time.** Every path starts from its own position at the same early pulse. Filled symbols: BP. Open symbols: MUSIC. Gaps: seconds at which no single patch could be followed. Both arrays of an earthquake have the same distance scale. [Vector figure](Six_earthquakes_rupture_migration.pdf) · [Relative coordinates](relative_coordinates.tsv)

| Earthquake | Stations on each array | Result |
|---|---|---|
| [2011-03-11 M9.1 Tohoku, Japan](Tohoku/README.md) | Europe (N=618), North America (N=395) | Both arrays show sources moving north and south. |
| [2015-04-25 M7.8 Gorkha, Nepal](Gorkha/README.md) | Alaska (N=36), Europe (N=361) | Europe shows the rupture moving east-southeast. |
| [2010-02-27 M8.8 Maule, Chile](Maule/README.md) | Antarctica (N=51), North America (N=800) | Both methods find a long rupture. |
| [2012-04-11 M8.6 Wharton Basin, Indian Ocean](Wharton/README.md) | Australia (N=64), Europe (N=747) | The path is much longer from Europe, when each array is measured at its own seconds. |
| [2008-05-12 M7.9 Wenchuan, China](Wenchuan/README.md) | Alaska (N=101), Europe (N=634) | Both arrays show the rupture moving northeast. |
| [2015-09-16 M8.3 Illapel, Chile](Illapel/README.md) | Antarctica (N=94), North America (N=707) | North America shows a branch to the northwest. The earthquake page gives its speed for each method. |

[Three-method comparison for the same six earthquakes](../../validation/compressive-sensing/README.md) · [Station and travel-time options](../../validation/station-treatments/README.md) · [Both arrays on identical source times](common_array_tracks.tsv) · [Per-array spans and speeds](rupture_tracks.tsv) · [Point-source model check](relative_travel_times.tsv) · [Threshold sensitivity](dot_counts.tsv) · [Peak diagnostics](Six_earthquakes_peak_diagnostics.pdf) · [Print](../../pdfs/paper/comparisons/README.pdf)
