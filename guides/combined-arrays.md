# How several arrays are combined

Each array sees the rupture from one direction, with its own blur. Where several good arrays agree, the result is safer than any one of them. The catalog combines arrays in two ways.

| | Combined positions | Combined BP map |
|---|---|---|
| **What is combined** | The position of the source in each second | The BP power at each point of the map |
| **For** | BP, MUSIC and CS, each alone | BP only |
| **Weights** | By quality, see below | Every array counts the same |
| **Which arrays** | Grades A and B | Grades A and B. An array that shares stations with another is left out |
| **On the event pages** | "Combined arrays" and its movies | "Combined regional arrays" |

## Combined positions

In each second, every array that sees one clear source has a vote on where it was. The result is the weighted median of the positions. At least two arrays must vote.

**The weight of an array is the product of four things:**

| | Counts for more when | How it is measured |
|---|---|---|
| **Clear source** | most active seconds show one source | seconds with one clear source, divided by all seconds above 5% of the maximum |
| **Quiet start** | little is seen before the earthquake | one minus the typical height before the origin time |
| **Own stations** | its stations are not in other arrays | a station used by two arrays counts half in each |
| **Sharp image** | the image of a single point is small | one divided by the radius of the point-source response |

An array gets no vote if its point-source response runs off the map. The number of stations is not used directly: many stations help only if they make the image sharper or clearer.

### Example: the 2002 Denali earthquake

The surface rupture was mapped in the field, so the answer is known.

![Positions from each array, from equal votes, and from weighted votes of grades A and B](combined-arrays/denali.png)

*BP, the first 100 seconds. Brown: mapped surface rupture ([Haeussler, USGS, 2009](https://doi.org/10.3133/ds422)). Star: epicenter.*

| Array | Grade | Stations | Seconds with one clear source, of active seconds | Radius of the point-source response | Weight |
|---|---|---:|---:|---:|---:|
| Europe (azimuth 20°) | A | 213 | 16 of 16 | 23 km | 31% |
| Asia (azimuth 305°) | A | 105 | 27 of 30 | 24 km | 27% |
| North America (azimuth 110°) | A | 111 | 47 of 62 | 21 km | 25% |
| North America (azimuth 60°) | B | 15 | 30 of 90 | 23 km | 10% |
| Pacific (azimuth 160°) | B | 22 | 23 of 104 | 21 km | 7% |

| BP positions, distance from the mapped rupture | Median | Worst tenth, at least |
|---|---:|---:|
| Equal votes, all six arrays | 13 km | 40 km |
| Weighted, all six arrays | 13 km | 30 km |
| **Weighted, grades A and B** | **11 km** | **27 km** |

**Over the catalog,** leaving out grades C and D lowers the typical scatter between arrays from 17 to 14 km (134 earthquakes that have at least three arrays of grade A or B, and others that are worse).

## Combined BP map

Each array's power is divided by its own maximum, and the maps are added. Points that do not receive a direct P at every array are left blank. No array counts more than another, so one weak array can add blur. Only grades A and B take part for that reason.

## Cautions

- **Two arrays can be wrong in the same way.** A wrong origin time or depth moves all of them.
- With only two arrays, the median lies between them. There is no way to tell which is right.
- The frequency band is the same for all regional arrays. The global low-frequency array is not combined with them.

**The images now in the catalog were made on December 6, 2026.** Their combined positions still include all arrays, also grades C and D, and the global array. [Grades](grades.md) · [The calculation](../codes/review_array_tracks.py) · [Print this page](../pdfs/guides/combined-arrays.pdf)
