# What was set by hand, and what to be careful with

**Almost every earthquake is treated by the same rules.** This page lists the exceptions, and the choices that can make the results look better than they are.

## Settings for one earthquake

| Earthquake | What is different | Why | In the catalog? |
|---|---|---|---|
| 2004 M9.1 Sumatra | The map reaches 1,320 km north | The rupture was about 1,300 km long | Yes |
| 2001 M7.8 Kunlun, 2013 M7.7 Scotia Sea, 2025 M7.7 Mandalay | The map is longer on one side | The USGS finite fault is longer than the usual map for this magnitude | Yes |
| 2011 M9.1 Tohoku | Images run to 240 s after the origin time | Long rupture | Yes |
| 2011 M9.1 Tohoku, Alaska | Stations within 1,500 km of central Alaska, instead of a range of azimuths | Alaska and the western United States lie in nearly the same direction from Japan | No, [separate test](../validation/tohoku-alaska/README.md) |
| 2016 M7.8 Kaikōura, arrays with stations south of 60°S | The first alignment uses 0.025–0.25 Hz and allows shifts of ±7.5 s | [A weak first P before a strong pulse](../validation/kaikoura/README.md) | Yes |
| 2025 M7.7 Mandalay, Europe | The first P must also correlate by at least 0.55 at 0.02–1 Hz | [Some stations matched only at high frequency](../validation/mandalay-selection/README.md) | Yes |
| Tohoku, Illapel, Gorkha, Wharton Basin, Wenchuan and Maule | Map limits, and the direction along which distance is measured, are set by hand | The maps cover the published ruptures and are the same for all methods. For Wenchuan and Gorkha the direction is that of the mapped fault | Only on the [six-earthquake pages](../paper/comparisons/README.md) |
| Wharton Basin from Australia, Wenchuan from Alaska | CS, BP and MUSIC use 0.2–0.6 Hz and a 12 s window, instead of 0.3–1 Hz and 10 s | The reason was not written down when this was chosen. Wenchuan is [also shown at 0.3–1 Hz](../validation/compressive-sensing/events/Wenchuan/README.md) | Only on the six-earthquake pages |

The values are in the programs: [maps and lengths](../codes/bp_params.py), [first alignment](../codes/run_BP.py), [Mandalay](../catalog/array_alignment.tsv), [bands](../codes/run_CS.py), [directions](../codes/compare_rupture_tracks.py).

## Choices that can flatter the results

- **Weak arrays are left out.** An array gets grade D, and does not appear in the catalog, when its image is cluttered or when BP and MUSIC never agree. So part of the agreement between methods in the catalog comes from this choice. [Grades](grades.md)
- **The limits of the grades were chosen on the same earthquakes** that are used to test them. [The test](grades.md)
- **Slowness corrections are used only where they help.** An array is corrected when nearby earthquakes, left out of the fit, move closer to their known locations. That was the case for 9 of 2,826 arrays. [The test](../validation/sebp/README.md)
- **The second W-phase source** is kept from an improvement of 2 percentage points. That limit was set after seeing the results. [W phase](wphase.md)
- **Supershear and subduction results** depend on rules that were changed while the results were being studied. Each page says which. [Supershear](../science/supershear/README.md) · [Subduction earthquakes](../science/megathrust-depth/README.md)

## What the images cannot show

- **They are not maps of slip or seismic moment.** They show where high-frequency P waves came from.
- **A bright spot is blurred by the array.** The red oval on each map shows by how much.
- **Several arrays can be wrong in the same way.** All use the same origin time, hypocenter and Earth model.
- **A gap in the image is not a gap in the rupture.** Weak sources next to strong ones can be missed.

No seismogram, station or result was made up or filled in. Synthetic earthquakes are used only to test the methods, and are always labeled as synthetic.

[Choose a method](README.md) · [Grades](grades.md) · [All tests](../validation/README.md) · [Print this page](../pdfs/guides/special-cases.pdf)
