# How good is an image? Grades A to D

Every earthquake is imaged by several groups of stations ("arrays"), each with three methods: backprojection (BP), MUSIC and compressive sensing (CS). Some images are good and some are only smearing. So every image gets a grade.

- **A, B, C:** published. Only grade A is used when [several arrays are combined](combined-arrays.md).
- **D:** left out. An array with a D for BP is not published. The event page names it and gives the reason.
- **The grade is about the image, not the earthquake.** It comes from simple counts: stations, their spread, how much of the map is bright, and whether two methods agree.
- **An A does not prove that the rupture track is right.** [See the test below](#do-the-grades-work).

![One example for each BP grade, with the BP, MUSIC and CS maps](grades/examples.png)

*Power summed over the whole rupture. Circles: one for each second with one clear source, colored by time. Red oval on the BP maps: the contour at 25% of the peak of the array response function (ARF). The ARF is the BP image of a synthetic point source at the star, made with the same stations and weights. The arrow points to the array.*

## BP

Every image starts at A and loses letters.

| | One letter | Two letters | Left out |
|---|---|---|---|
| **Stations** | 12 to 19 | 10 or 11 | fewer than 10 |
| **Distance range** | 10 to 15° | 8 to 10° | below 8° |
| **Azimuth range** | 8 to 15° | below 8° | – |
| **Clutter** above 20% | if BP, MUSIC and CS agree | | if they do not |
| **BP and MUSIC agree** | for less than 5 s | | never |
| **One point fills the map** | | | the ARF, at 50% of its peak, is larger than the map |
| P waves match poorly, weak signal, many bright spots, source at the edge of the map, second alignment failed | each | | |

Three lost letters make a D.

**Words used here**

- **Distance range and azimuth range:** the spread of the stations, seen from the earthquake.
- **Clutter:** the share of the map that is brighter than 20% of its maximum.
- **Agree:** two methods put the source within 50 km of each other in the same second. For a cluttered map, all three pairs must agree for at least 6 seconds, and both ranges must be at least 15°.

### Why these limits?

- **Distance matters more than azimuth.** When all stations are at nearly the same distance, the array cannot tell a change of position from a change of time, and the image smears into a stripe. A narrow azimuth range smears the image, but the source usually stays in the right place. So azimuth alone never removes an array.
- **One point fills the map:** if the ARF, the image of a single synthetic point source, runs off the map at 50% of its peak, the array cannot show where the source is. Of 188 such arrays, only 19% agree with the largest array of the same earthquake, against 63% for grade C.
- **Clutter is measured on a map at least 560 km wide,** also where the figure shows a smaller one. Otherwise the same smearing would count more for small earthquakes.
- **Agreement of two methods is the most useful sign.** But BP and MUSIC use the same seismograms and the same travel times, so both can be wrong in the same way.
- **A consequence:** an array whose BP and MUSIC images never agree is always left out. So part of the good agreement between BP and MUSIC in this catalog comes from this rule.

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

**They find the bad images. They do not promise a correct rupture track.**

**The test:** does an array see the source where the largest array of the same earthquake, in another direction, sees it in the same second? The grade does not use the largest array. "Agree" means: at least five seconds in common, and typically within 50 km. The test uses 340 earthquakes whose largest array has at least 100 stations, and includes the arrays that were left out.

![Share of arrays that agree with the largest array, by grade and method](grades/test.png)

*N: number of arrays. Top: all seconds. Dashed: how often an image would pass that simply puts every source at the epicenter. Bottom: only the seconds in which the largest array sees the source more than 50 km from the epicenter.*

- **Top row: grade D is much worse than A, B and C.** That is what the grades are for.
- **But the top row is an easy test.** In 193 of the 340 earthquakes, no second array has five or more seconds in common with the largest array while that array sees the source more than 50 km from the epicenter. Every image is also aligned on the first P wave at the hypocenter. So an image that never moves passes as often as a grade A image (85% against 84% for BP).
- **Bottom row: the hard test.** Far from the epicenter, a BP image with grade A agrees with the largest array in 41% of the cases, and the two are typically 63 km apart. Grade B is the same (42%). Grades C and D are half as good (21% and 20%).
- **For MUSIC, the hard test does not separate the grades.** Few arrays can be tested. For CS, only grade A stands out.

**How to use this:** trust a source far from the epicenter only where arrays in different directions show it. One image with an A is not enough.

**The same test on older images.** The limits in the tables above were chosen on images of the same earthquakes made on December 6, 2026. So this test is a repetition, not an independent check. The images now in the catalog were made on December 11 from many more stations. For BP with grades A to D, the easy test gave 85, 82, 71 and 32% on the older images and gives 84, 74, 63 and 27% now. The program of the older test was not kept, so the two may differ in detail.

## What it means for the catalog

| Regional arrays, 398 earthquakes | A | B | C | D, left out |
|---|---:|---:|---:|---:|
| BP | 1,848 | 533 | 247 | 489 |
| MUSIC | 1,920 | 569 | 283 | 345 |
| CS | 1,269 | 754 | 468 | 626 |

*If all arrays of an earthquake have a D for BP, the best one is shown and the page says so.*

[Every array with its three grades, station count, spread, clutter, agreement and the reason for each lost letter](grades/arrays.tsv) · [The numbers behind the test figure](grades/test.tsv) · [The rules as a program](../codes/grades.py) · [How arrays are combined](combined-arrays.md) · [Print this page](../pdfs/guides/grades.pdf)
