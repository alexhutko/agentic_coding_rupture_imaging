# How several arrays are combined

Each array sees the rupture from one direction, with its own smearing. Where several good arrays agree, the result is safer than any one of them. The catalog combines arrays in two ways.

| | Combined positions | Combined BP map |
|---|---|---|
| **What is combined** | The position of the source in each second | The BP power at each point of the map |
| **For** | BP, MUSIC and CS, each alone | BP only |
| **Weights** | By quality, see below | Every array counts the same |
| **Which arrays** | **Only grade A** | **Only grade A.** An array that shares stations with another is left out |
| **On the event pages** | "Combined arrays" and its movies | "Combined regional arrays" |

## Combined positions

**Only arrays with grade A take part** (since December 10, 2026), for each method by its own grade. With fewer than two such arrays there is no combined result, and the best single array has to do.

In each second, every array that sees one clear source has a vote on where it was. The result is the weighted median of the positions. At least two arrays must vote.

**The weight of an array is the product of four things:**

| | Counts for more when | How it is measured |
|---|---|---|
| **Clear source** | most active seconds show one source | seconds with one clear source, divided by all seconds above 5% of the maximum |
| **Quiet start** | little is seen before the earthquake | one minus the typical height before the origin time |
| **Own stations** | its stations are not in other arrays | a station used by two arrays counts half in each |
| **Sharp image** | the array smears a single point only a little | one divided by the radius of the array response function (ARF) |

**Array response function (ARF):** the BP image of a synthetic point source at the epicenter, made with the same stations and weights. Its radius is measured on the contour at 50% of its peak. An array gets no vote if this contour runs off the map. The number of stations is not used directly: many stations help only if they make the image sharper or clearer.

### Example: the 2002 Denali earthquake

The surface rupture was mapped in the field, so the answer is known.

![Positions from each array, from the arrays of grade A combined, and the same with more stations](combined-arrays/denali.png)

*BP, the first 100 seconds. Brown: mapped surface rupture ([Haeussler, USGS, 2009](https://doi.org/10.3133/ds422)). Star: epicenter. Left and middle: images of December 6, 2026. Right: with all stations downloaded by December 10.*

| BP positions, distance from the mapped rupture | Arrays | Seconds | Median | Worst tenth, at least |
|---|---:|---:|---:|---:|
| Equal votes, all arrays | 6 | 44 | 13 km | 36 km |
| Weighted, grades A and B (the rule before) | 5 | 43 | 11 km | 26 km |
| **Weighted, only grade A** | 3 | 21 | 17 km | 28 km |
| **Weighted, only grade A, with more stations** | 6 | 46 | 12 km | 28 km |

**With few stations, the strict rule has a price:** three arrays are left, and the second half of the rupture is lost. With more stations, all six arrays have an A, and the rupture is nearly complete again.

| Array with grade A, December 6 | Stations | Seconds with one clear source, of active seconds | Radius of the ARF | Weight |
|---|---:|---:|---:|---:|
| Europe (azimuth 20°) | 213 | 16 of 16 | 23 km | 37% |
| Asia (azimuth 305°) | 105 | 27 of 30 | 24 km | 32% |
| North America (azimuth 110°) | 111 | 47 of 62 | 21 km | 31% |

### What the rule means for the catalog

| Earthquakes with at least two arrays of grade A | BP | MUSIC | CS |
|---|---:|---:|---:|
| Images of December 6 (395 earthquakes) | 53% | 64% | 42% |
| The same, if grade B were allowed | 71% | 79% | 68% |
| **With more stations (400 earthquakes)** | **89%** | **92%** | **73%** |

The arrays also agree better: the typical scatter of BP falls from 15 to 13 km when the arrays with grade B are left out (100 earthquakes).

## Combined BP map

Each array's power is divided by its own maximum, and the maps are added. Points that do not receive a direct P at every array are left blank. No array counts more than another, so one weak array can add smearing. Only grade A takes part for that reason.

## Cautions

- **Two arrays can be wrong in the same way.** A wrong origin time or depth moves all of them.
- With only two arrays, the median lies between them. There is no way to tell which is right.
- The frequency band is the same for all regional arrays. The global low-frequency array is not combined with them.

**The images now in the catalog were made on December 6, 2026.** Their combined positions still include all arrays, also grades B to D, and the global array. [Grades](grades.md) · [The calculation](../codes/review_array_tracks.py) · [Print this page](../pdfs/guides/combined-arrays.pdf)
