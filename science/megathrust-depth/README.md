# In great subduction earthquakes, do high frequencies come from deeper on the fault than low frequencies?

**Probably, but only by about 2 km on average, and only two of the four imaging methods show it.** The answer of the other two changes with the side from which the earthquake is recorded, so at least part of it comes from the imaging and not from the earthquake.

[Yin and Denolle (2021)](https://doi.org/10.1029/2021AV000413) found that the high frequencies come from deeper on the plate interface. Their low-frequency images came from the global network (GSN) and their high-frequency images from three regional arrays, so different stations looked at the two bands. This page repeats the test for 104 subduction earthquakes of M7 and larger with **the same stations in both bands**, four methods, and arrays in every direction.

## What is measured

Each method turns the P waves of one array of stations into a map of **sources**: the points on the fault that sent out the waves, one per second. This is done twice, once for low frequencies (0.05–0.25 Hz) and once for high frequencies (0.25–1 Hz). The page asks where the high-frequency sources lie compared with the low-frequency sources.

![Drawing: a section through a subduction zone with the low-frequency and high-frequency sources on the plate interface, and a map with the three groups of arrays](what_is_measured.png)

Every number on this page is **the high-frequency value minus the low-frequency value, in km**:

| | Quantity | How it is found | A positive number means |
|---|---|---|---|
| **1** | **Depth difference** | Each source is given the depth of the plate interface below it, from the [Slab2](https://doi.org/10.1126/science.aat4723) model. Each band's depth is the average over its sources | the high frequencies come from deeper |
| **2** | **Downdip distance difference** | The same average for the horizontal distance from the epicenter, measured at right angles to the strike of the slab. "Downdip" is the direction in which the plate goes down: away from the trench, toward land | the high frequencies come from farther from the trench |
| **3** | **Width difference** | How widely the sources of each band scatter around their average, in the same direction (one standard deviation) | the high-frequency sources are more spread out |

Stronger sources count more in every average.

**Why both 1 and 2?** They describe the same shift, but depth can mislead. The slab gets steeper with depth. When a group of sources is blurred, the part that moves downdip gains more depth than the part that moves updip loses. A blurred image therefore looks too deep, even when its average position is right. The low-frequency images are the more blurred ones. Downdip distance does not have this problem.

**Why the direction of the array?** Images are blurred toward and away from the array. If the answer changes from one side of the earthquake to the other, it comes at least partly from the array.

## The answer in one figure

![Depth, downdip distance and width of the high-frequency sources compared with the low-frequency sources, four methods](methods.png)

*Dot: the median over the earthquakes; bar: its 95% range, from resampling the earthquakes. Each earthquake counts once, as the average of its arrays. A bar that crosses zero means that no difference was shown.*

- **BP smearing removed** and **CS** (compressive sensing), the two methods that take the array's blur into account, put the high frequencies about 2 km deeper.
- **BP smearing removed** gives nearly the same downdip distance, 6 to 8 km, from every direction. On the trench side its range includes zero.
- **MUSIC** shows no difference in depth. **BP** (backprojection) shows the opposite, 2.5 km shallower, but only because its low-frequency image is wider. With longer time windows for the low band, the two widths are nearly equal (table 3 becomes −0.5 km), and the BP depth difference is −0.3 km, not different from zero.
- **BP and MUSIC change with the direction of the array:** seen from land they show no clear difference, and seen from the trench side the high frequencies appear 9 to 10 km farther downdip. CS may change too (8 and 20 km), but its ranges overlap.

## 1. Depth difference

<!-- table depth -->
| Low band stacked in | Magnitude | Earthquakes / arrays | BP | BP smearing removed | MUSIC | CS |
|---|---|---:|---:|---:|---:|---:|
| 10 s windows, as the high band | All | 103–104 / 543–579 | **−2.5** (−3.6 to −1.4) | **+2.1** (1.1 to 3.3) | +0.2 (−0.7 to 0.8) | **+2.4** (1.4 to 3.9) |
|  | M7.0–7.4 | 62–63 / 326–357 | **−3.3** (−5.5 to −2.3) | **+1.5** (0.2 to 2.8) | +0.1 (−0.8 to 0.6) | +2.0 (−0.4 to 3.9) |
|  | M7.5–7.9 | 25 / 132–142 | −0.1 (−2.5 to 1.5) | **+2.8** (1.1 to 4.6) | +0.8 (−2.1 to 1.6) | **+3.0** (0.5 to 6.4) |
|  | M8.0+ | 16 / 80–86 | −0.5 (−5.2 to 4.7) | **+5.1** (0.1 to 8.5) | −0.3 (−1.8 to 2.4) | **+4.7** (1.1 to 7.6) |
| 40 s windows, as many cycles as the high band | All | 96–104 / 458–579 | −0.3 (−1.7 to 0.5) | **+2.1** (1.1 to 3.3) | +0.8 (−0.4 to 1.9) | **+4.1** (2.6 to 5.0) |
|  | M7.0–7.4 | 55–63 / 265–357 | **−1.4** (−4.3 to −0.2) | **+1.5** (0.2 to 2.8) | +0.3 (−0.8 to 1.9) | **+3.6** (1.4 to 4.5) |
|  | M7.5–7.9 | 25 / 110–142 | +1.3 (−1.9 to 2.7) | **+2.8** (1.1 to 4.6) | +2.2 (−0.6 to 3.9) | +4.9 (−2.4 to 9.8) |
|  | M8.0+ | 16 / 80–85 | +3.4 (−1.9 to 5.6) | **+5.1** (0.1 to 8.5) | −0.3 (−3.0 to 2.0) | **+6.4** (4.1 to 11.0) |
<!-- end of table depth -->

*Median over the earthquakes, with its 95% range, in km. **Bold:** the range does not include zero. Earthquakes / arrays: how many were used; the count differs a little between methods, because an image needs at least 3 sources above the plate interface in both bands. Regional arrays only. "10 s windows": each image adds up 10 s of record. A wave of 0.05–0.25 Hz has only half a cycle to two and a half cycles in 10 s, so the low band was also imaged with 40 s windows. BP smearing removed does not use these windows, so its two results are the same.*

- **The difference grows with magnitude** for the two methods that show it: about 2 km for M7.0–7.4 and 5 km for M8.0 and larger. Larger ruptures are wider, so the same pattern may simply cover more kilometers.
- **Only 16 earthquakes are M8.0 or larger**, so those ranges are wide.

## 2. Downdip distance difference

<!-- table downdip -->
| Where the array is | Magnitude | Earthquakes / arrays | BP | BP smearing removed | MUSIC | CS |
|---|---|---:|---:|---:|---:|---:|
| Landward | All | 91–95 / 228–246 | −4.1 (−7.9 to 1.8) | **+6.4** (4.0 to 10.3) | +0.2 (−2.3 to 3.6) | **+7.9** (1.7 to 13.3) |
|  | M7.0–7.4 | 51–55 / 127–144 | −7.2 (−13.4 to 1.5) | **+8.1** (3.0 to 11.2) | +1.0 (−3.9 to 3.3) | +7.9 (−0.1 to 13.3) |
|  | M7.5–7.9 | 25 / 64–67 | +1.8 (−9.8 to 9.5) | **+5.2** (1.3 to 12.4) | +0.4 (−3.0 to 7.9) | +6.8 (−1.6 to 24.5) |
|  | M8.0+ | 14–15 / 35–37 | −0.9 (−12.5 to 7.5) | +3.7 (−7.4 to 26.7) | −1.2 (−4.4 to 15.0) | +12.3 (−12.9 to 26.8) |
| Along the strike | All | 89–91 / 237–244 | +3.5 (−0.4 to 9.3) | **+7.3** (2.8 to 11.7) | **+4.9** (1.2 to 8.9) | **+8.1** (3.5 to 16.5) |
|  | M7.0–7.4 | 53–54 / 142–148 | +2.2 (−2.0 to 9.3) | **+4.8** (1.5 to 11.6) | **+7.2** (1.2 to 10.0) | **+5.5** (2.2 to 16.5) |
|  | M7.5–7.9 | 21–22 / 57–60 | +4.2 (−5.0 to 12.1) | +3.7 (−3.9 to 14.6) | +2.1 (−4.8 to 5.3) | +0.7 (−3.9 to 10.4) |
|  | M8.0+ | 15 / 36–38 | +18.7 (−8.4 to 31.2) | **+14.7** (1.8 to 29.4) | +8.6 (−6.2 to 18.6) | **+32.6** (7.8 to 48.2) |
| On the trench side | All | 56–58 / 88–91 | **+10.2** (4.1 to 17.6) | +7.5 (−2.4 to 11.9) | **+9.3** (5.1 to 14.5) | **+19.9** (4.1 to 25.1) |
|  | M7.0–7.4 | 38–40 / 62–67 | +9.7 (−2.2 to 18.9) | +3.9 (−5.3 to 11.2) | **+9.3** (3.6 to 15.9) | +17.7 (−3.6 to 25.0) |
|  | M7.5–7.9 | 11 / 15 | **+16.3** (5.4 to 23.5) | +20.2 (−10.6 to 35.8) | **+13.1** (3.5 to 18.1) | +23.0 (−4.5 to 42.6) |
|  | M8.0+ | 5–7 / 9–11 | +4.8 (−1.0 to 19.2) | +25.8 (−8.5 to 41.7) | +7.9 (−3.4 to 25.3) | +23.5 (−8.3 to 66.4) |
<!-- end of table downdip -->

*As above. Landward: the direction to the array is within 60° of the downdip direction; along the strike: 60–120°; on the trench side: more than 120°. Low band in 10 s windows.*

![Downdip distance difference against the direction of the array, for each method](direction_methods.png)

*The same numbers array by array. Gray: one regional array of one earthquake. Colored: the median for each 30° of direction, with its 95% range. A few gray points lie outside the frame. If the array had no effect, the colored points would lie on a level line.*

## 3. Width difference

<!-- table width -->
| Stations | Magnitude | Earthquakes / arrays | BP | BP smearing removed | MUSIC | CS |
|---|---|---:|---:|---:|---:|---:|
| All regional arrays | All | 103–104 / 553–581 | **−14.5** (−17.1 to −12.5) | **−5.4** (−6.8 to −2.6) | **−13.4** (−14.5 to −11.0) | **−8.5** (−10.4 to −5.4) |
|  | M7.0–7.4 | 62–63 / 331–359 | **−13.1** (−16.6 to −10.4) | −3.6 (−5.8 to 0.3) | **−11.7** (−13.9 to −9.1) | **−5.4** (−9.2 to −3.2) |
|  | M7.5–7.9 | 25 / 136–142 | **−15.4** (−21.7 to −12.5) | **−5.6** (−11.4 to −1.8) | **−14.5** (−18.4 to −10.9) | **−12.9** (−16.7 to −4.1) |
|  | M8.0+ | 16 / 80–86 | **−19.2** (−23.1 to −12.3) | **−12.0** (−20.1 to −5.9) | **−14.6** (−18.6 to −9.0) | **−10.1** (−14.1 to −5.6) |
<!-- end of table width -->

*As above. Negative: the high-frequency sources are more tightly grouped. This is expected: shorter waves give sharper images.*

## Compared with Yin and Denolle

<!-- table gsn -->
| Stations | Magnitude | Earthquakes / arrays | BP | BP smearing removed | MUSIC | CS |
|---|---|---:|---:|---:|---:|---:|
| GSN for both bands | All | 31–40 / 31–40 | +1.1 (−0.7 to 4.1) | not run | +0.3 (−0.9 to 2.1) | +0.2 (−1.0 to 4.7) |
|  | M7.0–7.4 | 18–20 / 18–20 | +2.3 (−0.7 to 4.4) | not run | +0.2 (−2.1 to 2.3) | +1.6 (−0.4 to 5.9) |
|  | M7.5–7.9 | 9–10 / 9–10 | +1.4 (−0.9 to 5.1) | not run | +0.3 (−0.6 to 4.6) | −1.4 (−2.0 to 1.9) |
|  | M8.0+ | 4–10 / 4–10 | −1.7 (−5.2 to 8.2) | not run | – (4 eq.) | +4.1 (−3.9 to 11.2) |
| Regional arrays for the high band, GSN for the low band | All | 40 / 270 | **+2.4** (0.9 to 4.5) | not run | +1.1 (−0.1 to 2.7) | +2.9 (0.0 to 5.8) |
|  | M7.0–7.4 | 20 / 135 | **+3.4** (0.9 to 6.7) | not run | +0.5 (−0.7 to 3.2) | **+4.7** (0.2 to 11.4) |
|  | M7.5–7.9 | 10 / 71 | +1.5 (−0.7 to 3.8) | not run | +1.1 (−0.2 to 3.1) | +0.9 (−2.6 to 3.1) |
|  | M8.0+ | 10 / 64 | +2.0 (−3.3 to 10.5) | not run | +2.2 (−0.2 to 5.8) | +1.0 (−3.6 to 12.3) |
<!-- end of table gsn -->

*Depth difference in km, as in table 1. The second group follows their choice of stations: high band from regional arrays, low band from the GSN. For the GSN alone, each earthquake has one array; the second group counts the regional arrays and the GSN. "Not run": the program does not remove the smearing for the GSN. "–": fewer than 5 earthquakes.*

**With their choice of stations, their result is confirmed:** the high band is 2.4 km deeper in BP, for 40 earthquakes. In BP the difference disappears or changes sign when the same stations are used for both bands (table 1), so part of it comes from comparing different stations. They studied 245 earthquakes and explained the pattern with the free surface, using rupture simulations; that explanation is not tested here.

## One real example

![Chignik 2021 from the Europe array: the BP sources of both bands in section, with the low band in 10 s and in 40 s windows](how_to_read.png)

*The BP sources of the M8.2 Chignik earthquake of 2021, seen from Europe, drawn as in the left part of the drawing above. Larger dots are stronger sources. The boxes give the three numbers that this one array adds to the tables. Left: low band in 10 s windows. Right: in 40 s windows, where the low-frequency sources are grouped more tightly (width 14 km instead of 36 km).*

## Maps

### The same earthquake from two sides

![Petropavlovsk-Kamchatsky 2025 and Ishinomaki 2021, each seen from a landward array and from an array on the trench side, four methods](maps_both_sides.png)

*Each row is one earthquake seen by one array. Blue dots: low-frequency sources; red dots: high-frequency sources; larger dots are stronger. Crosses: the average position of each band. Color shading: the image behind the dots, added up over the rupture (for BP smearing removed, the BP image before the smearing was removed; CS has no image). Thin colored line: half of the image's peak. Gray lines: depth of the plate interface; dashed purple: trench; star: epicenter; arrow: direction to the array; green A: the array's [grade](../../guides/grades.md). The numbers are the depth and downdip distance differences of that map. How the two were chosen: among the earthquakes measured by all four methods from both sides, they have the largest arrays, with one earthquake per region.*

- **The low-frequency BP image (blue shading) stretches along the direction to the array**, and turns when the array is on the other side. This is the smearing.
- **BP, BP smearing removed and MUSIC put the high frequencies 2 to 29 km farther downdip** in all four rows.
- **CS can fail.** At Ishinomaki some of its low-frequency sources from the European array lie up to 160 km from any source of the other methods, which gives +190 km. Such cases stay in the tables. Medians are used so that a few of them do not decide the result.

### The largest arrays

![Kamchatka 2025, Chignik 2021, Iquique 2014 and Illapel 2015 from their largest arrays, four methods](maps_large.png)

*Same symbols. The four earthquakes of M8.2 and larger with the largest arrays (1,048–1,535 stations). All four methods put the high frequencies farther downdip at Kamchatka (17–26 km), Iquique (9–46 km) and Illapel (30–63 km). At Chignik they disagree (−1 to +27 km).*

## How it was done

1. **Earthquakes.** All 104 earthquakes of the [catalog](../../catalog_comparisons/README.md) (M7 and larger, 2000–2026) that fit the plate interface: no deeper than 70 km, within 20 km of Slab2, and a thrust plane within 45° of the slab's strike and 20° of its dip. Two depths are known for most earthquakes, from the USGS catalog and from the USGS moment tensor, and the one closer to Slab2 is used. Two of the 104 are in the list only because of the moment-tensor depth. One more earthquake fits, the M7.0 Illapel aftershock of 2015-09-16, but none of its arrays has grade A or B. [Slab2](https://doi.org/10.5066/F7PV6JNV) is the plate-interface model of the USGS (2018).
2. **Arrays.** Every array with [grade A or B](../../guides/grades.md) in the catalog, plus the GSN: 629 arrays. The grade is that of the BP image, also for the results of the other methods. The stations, P-time corrections and weights are those of the catalog.
3. **Images.** Each array was imaged three times: high band, low band in 10 s windows, and low band in 40 s windows. All 1,887 runs finished. The methods: [BP](../../guides/backprojection.md), [BP smearing removed](../../guides/deconvolution.md), [MUSIC](../../guides/music.md) and [CS](../../guides/compressive-sensing.md).
4. **Position error of the array.** For 209 arrays, nearby earthquakes with known positions show how far the array misplaces a source. Moving both bands by this shift hardly changes their difference:

| Depth difference, regional arrays, low band in 10 s windows | Earthquakes | BP | BP smearing removed | MUSIC | CS |
|---|---:|---:|---:|---:|---:|
| Arrays with this check, after the shift | 64–65 | −0.5 km | +1.8 km | −0.1 km | +3.2 km |
| Arrays without it | 86–90 | −3.0 km | +1.8 km | +0.1 km | +2.0 km |

5. **Sources that were left out.** A source is ignored when it lies more than 100 km from every source of the earthquake's best array (the grade A array with the most stations; all methods, both bands). This removes 1–4% of the sources, depending on the method.

> **This rule was added after the first results were seen** (investigator's decision, 23 December 2026). The low-frequency CS sources of one array for the 2010 Mentawai earthquake were hundreds of km from all others. What the rule changed, in km:
>
> | Depth difference | BP | BP smearing removed | MUSIC | CS |
> |---|---:|---:|---:|---:|
> | Regional arrays, before → after | −3.0 → −2.5 | +2.1 → +2.1 | +0.2 → +0.2 | +2.8 → +2.4 |
> | GSN for both bands, before → after | **+3.6 → +1.1** | not run | +0.3 → +0.3 | +0.2 → +0.2 |
> | Regional high, GSN low, before → after | +2.1 → +2.4 | not run | +1.1 → +1.1 | +3.5 → +2.9 |
>
> The answer from regional arrays stays the same. For BP with the GSN in both bands it does not: before the rule, the high band was clearly deeper (+0.6 to +6.6 km); after it, the range includes zero.

## What to be careful about

- **The differences are smaller than the blur of the images.** BP smearing removed blurs a point over 13 km in the high band and 62 km in the low band (medians of 589 arrays). A 2 km difference is an average over about 100 earthquakes. It cannot be seen in one image.
- **Depth is not measured.** Each source is placed on Slab2. P waves of distant stations say almost nothing about depth.
- **The methods disagree.** Trusting the two methods that correct for the blur is a judgment. They could share an error.
- **Many comparisons were made.** With this many table entries, a few ranges exclude zero by chance alone. The rows for all magnitudes carry the most weight.
- **The analysis scripts are not in this repository.** They are kept in the project's private review repository. The imaging program, the settings above and the tables below are public.

**Tables.** [The numbers of the four tables above](summary_by_magnitude.tsv) · [The same comparisons for all magnitudes, with both low-band windows and the position check](summary_methods.tsv) · [Print this page](../../pdfs/science/megathrust-depth/README.pdf)
