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

**Only arrays with grade A take part,** for each method by its own grade. With fewer than two such arrays there is no combined result, and the best single array has to do.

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

![Positions from each array alone, and from the arrays of grade A combined](combined-arrays/denali.png)

*BP, the first 100 seconds. Brown: mapped surface rupture ([Haeussler, USGS, 2009](https://doi.org/10.3133/ds422)). Origin of the axes: epicenter.*

| BP positions, distance from the mapped rupture | Arrays | Positions | Median | Worst tenth, at least |
|---|---:|---:|---:|---:|
| Each array alone | 6 | 168 | 11 km | 30 km |
| Combined, every array counts the same | 6 | 45 | 10 km | 19 km |
| **Combined with weights (used in the catalog)** | 6 | 45 | 11 km | 27 km |

- **Combining removes the outliers** of single arrays (left panel, north and southwest of the rupture).
- **The weights do not help here.** For this earthquake, equal votes are slightly better. One earthquake cannot settle which is better in general.

| Array (all have grade A) | Stations | Seconds with one clear source, of active seconds | Radius of the ARF | Weight |
|---|---:|---:|---:|---:|
| Europe (azimuth 20°) | 213 | 16 of 16 | 24 km | 30% |
| North America (azimuth 115°) | 238 | 49 of 64 | 23 km | 23% |
| Asia (azimuth 305°) | 107 | 25 of 29 | 22 km | 21% |
| East Asia (azimuth 293°) | 51 | 31 of 43 | 27 km | 10% |
| North America (azimuth 65°) | 21 | 26 of 82 | 22 km | 10% |
| Pacific (azimuth 170°) | 21 | 21 of 91 | 23 km | 7% |

### How many earthquakes have a combined result?

| Of 398 earthquakes, share with at least two arrays of | BP | MUSIC | CS |
|---|---:|---:|---:|
| **Grade A (the rule)** | **91%** | **92%** | **73%** |
| Grade A or B | 97% | 98% | 90% |

## Combined BP map

Each array's power is divided by its own maximum, and the maps are added. Points that do not receive a direct P at every array are left blank. No array counts more than another, so one weak array can add smearing. Only grade A takes part for that reason.

## Cautions

- **Several arrays can be wrong in the same way.** A wrong origin time or depth moves all of them.
- **Grade A is not proof.** Far from the epicenter, a grade A array agrees with the largest array in only 41% of the cases ([test](grades.md#do-the-grades-work)).
- With only two arrays, the median lies between them. There is no way to tell which is right.
- The frequency band is the same for all regional arrays. The global low-frequency array is not combined with them.

[How an image gets its grade](grades.md) · [The calculation as a program](../codes/review_array_tracks.py) · [Print this page](../pdfs/guides/combined-arrays.pdf)
