# How good is an image? Grades A to D

Every image gets a grade, for each array and each method. **Grade D is left out. Only grade A is used when [several arrays are combined](combined-arrays.md).** The grade says whether the image can be trusted, not whether the rupture is interesting.

![One example for each BP grade, with the BP, MUSIC and CS maps](grades/examples.png)

*Power summed over the whole rupture. Circles: one for each second with one clear source, colored by time. Red oval on the BP maps: the contour at 50% of the peak of the array response function (ARF). The ARF is the BP image of a synthetic point source at the star, made with the same stations and weights. The arrow points to the array.*

## BP

Every image starts at A and loses letters.

| | One letter | Two letters | Left out |
|---|---|---|---|
| **Stations** | 12 to 19 | 10 or 11 | fewer than 10 |
| **Distance range** | 10 to 15° | 8 to 10° | below 8° |
| **Azimuth range** | 8 to 15° | below 8° | – |
| **Clutter** above 20% | if BP, MUSIC and CS agree | | if they do not |
| **BP and MUSIC agree** | for less than 5 s | | never |
| **One point fills the map** | | | the ARF (red oval, 50% contour) is larger than the map |
| P waves match poorly, weak signal, many bright spots, source at the edge of the map, second alignment failed | each | | |

Three lost letters make a D.

**Words used here**

- **Distance range and azimuth range:** the spread of the stations, seen from the earthquake.
- **Clutter:** the share of the map that is brighter than 20% of its maximum.
- **Agree:** two methods put the source within 50 km of each other in the same second. For a cluttered map, all three pairs must agree for at least 6 seconds, and both ranges must be at least 15°.

### Why these limits?

- **Distance matters more than azimuth.** When all stations are at nearly the same distance, the array cannot tell a change of position from a change of time, and the image smears into a stripe. A narrow azimuth range blurs the image, but the source usually stays in the right place. So azimuth alone never removes an array.
- **One point fills the map:** if the ARF, the image of a single synthetic point source, runs off the map at 50% of its peak (red oval above), the array cannot show where the source is. In the images with more stations (225 earthquakes so far), 27 of 117 such arrays agreed with the largest array (23%), against 65% for grade C.
- **Clutter is measured on a map at least 560 km wide,** also where the figure shows a smaller one. Otherwise the same blur would count more for small earthquakes.
- **Agreement is the best sign of a good image.** It needs no other array.

## MUSIC and CS

Each is checked against a second method that uses the same stations.

| | MUSIC | CS |
|---|---|---|
| Fewer than 20 stations | one letter | one letter |
| Distance or azimuth range below 15°, below 10° | one, two | one, two |
| Seconds with one clear source | below 10: one. Below 5: two | below 15: one. Below 10: two |
| Agreement with the second method | with BP, below 5 s: one | with MUSIC, below 8 s: one. Below 3 s: two |
| **Never agrees with it** | **left out** | **left out** |

Clutter is not used here. A MUSIC map always has a bright background, and a CS map has none.

## Do the grades work?

**Test:** does the array see the source where the largest array, in another direction, sees it at the same time? "The same" means within 50 km, for at least five seconds. The grade itself does not use the largest array.

![Share of arrays that see the same source as the largest array, by grade](grades/test.png)

- **The clear step is between C and D,** for BP and MUSIC.
- **CS is the least certain of the three,** even at grade A.
- **The start of the rupture is the easy part.** Every array is aligned on the first P wave, so all arrays put the start at the hypocenter. White lines: the share when only seconds later than 10 s count. It is much lower, partly because smaller earthquakes have few clear seconds after 10 s. Where two arrays of grade A or B do have five or more such seconds in common, 79% of the BP images agree, and their sources are typically 32 km apart.
- 32% of the BP images with a D do agree. Most of them are cluttered.

The limits were chosen with these same images. The next images, from many more stations, will be an independent test.

## What it means for the catalog

| Regional arrays | A | B | C | D, left out |
|---|---:|---:|---:|---:|
| BP | 700 | 280 | 100 | 560 |
| MUSIC | 832 | 341 | 132 | 335 |
| CS | 554 | 390 | 244 | 452 |

**The images now in the catalog were made on December 6, 2026, before these rules.** Until they are made again, look up an array in the [table of all arrays](grades/arrays.tsv): its three grades, stations, ranges, clutter, agreement, and why letters were lost. [The rules as a program](../codes/grades.py) · [How arrays are combined](combined-arrays.md) · [Print this page](../pdfs/guides/grades.pdf)
