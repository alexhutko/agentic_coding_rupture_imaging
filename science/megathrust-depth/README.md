# Do megathrust earthquakes radiate low frequencies shallower, and does it depend on the array?

**Yes, a little, and for three of the four methods the answer depends on the array.** With the same stations in both bands, the two methods that remove smearing put the high band (0.25–1 Hz) 2–4 km deeper on the slab than the low band (0.05–0.25 Hz): about 2 km for M7.0–7.4 and about 5 km for M8.0 and larger. That is the sign [Yin and Denolle (2021)](https://doi.org/10.1029/2021AV000413) report.

- **BP smearing removed gives the same answer from every direction.** Its high band lies 6–8 km farther down the dip than its low band, whether the array is landward, along the strike or on the trench side.
- **BP, MUSIC and CS depend on the direction.** Their high band moves away from the array: for BP, from 4 km up the dip (arrays landward) to 10 km down the dip (arrays on the trench side).
- **Plain BP in a 10 s window gives the opposite sign** (high band 2.5 km shallower). The low band spreads about 15 km more along the dip, and slabs steepen with depth, so its average depth comes out deeper. With a 40 s window for the low band (the same number of cycles), the spreads match and the difference is −0.3 km.

**The paper.** Yin and Denolle placed the peaks of the EarthScope BP images of 245 shallow subduction earthquakes on [Slab2](https://doi.org/10.1126/science.aat4723). They compared the low band from the GSN (0.05–0.25 Hz) with the high band from three regional arrays (0.25–1 Hz), and found the high band deeper for most earthquakes. They explain this with the free surface, using rupture simulations. Their two bands came from different stations.

## How it was tested

1. **The earthquakes:** 104 megathrust earthquakes of M7 and larger. The rule: depth at most 70 km and within 20 km of the Slab2 interface, and a thrust plane within 45° of the slab strike and 20° of its dip. The slab model is [Slab2](https://doi.org/10.5066/F7PV6JNV), the newest USGS release found (2018).
2. **Same stations, two bands, four methods:** every published array of grade A or B, plus the GSN array: 629 arrays. Each was imaged with BP, BP smearing removed, MUSIC and CS, with the published stations, P shifts, polarities and weights and the same 4 km grid. Three runs per array: the high band in a 10 s window, and the low band in a 10 s and in a 40 s window. All 1,887 runs finished.
3. **Depth:** the dots (one per second, as in the catalog; for BP smearing removed, its kept sources weighted by strength) are placed on Slab2 and averaged with their height as weight. This is the "BP centroid depth" of Yin and Denolle. Distance down the dip is measured the same way. Unlike depth, it does not move when the spread widens.
4. **Calibration:** 209 arrays located at least one nearby earthquake. The mean shift from its apparent to its catalog position is applied to both bands.
5. **Direction:** the angle between the array's direction and the slab's downdip direction at the epicenter.
6. **Lone far dots of a weaker array are ignored** (investigator decision, 23 December 2026). The best array of an earthquake is its grade A regional array with the most stations. A dot of any other array, the GSN included, that lies more than 100 km from every dot of the best array (all methods, both bands) is ignored. This drops 1–4% of the dots, depending on the method; the best array keeps all of its dots. 100 km is well beyond the median smearing radius of the low band (62 km).

### What the rows measure

![Chignik 2021, BP from the Europe array: depth, distance down the dip and spread of each band, with the low band in 10 s and in 40 s windows](how_to_read.png)

*One earthquake and one array: each BP dot at its distance down the dip from the epicenter and the Slab2 depth below it. Blue: low band; red: high band. Crosses: strength-weighted means; bars: spread down the dip. Gray: Slab2 along the downdip line through the epicenter; star: epicenter. The boxes give the three numbers this array adds to the table.*

- **Depth:** each dot gets the Slab2 depth below it, and a band's depth is the strength-weighted mean over its dots. The table gives the high band's depth minus the low band's; positive means the high band is deeper.
- **Down the dip:** each dot's distance from the epicenter in the slab's downdip direction (in map view, at right angles to the slab strike), averaged the same way. Positive means the high band lies farther down the dip.
- **Spread down the dip:** how widely a band's dots scatter along the dip, as one strength-weighted standard deviation of that distance. Negative means the high band is more compact than the low band.
- **Why spread matters:** the slab steepens with depth (gray curve), so a band that spreads more reaches deeper on the downdip side than it rises on the updip side. Its mean depth comes out deeper even when its mean position does not move. Distance down the dip does not have this bias.
- **Both bands from the same regional array:** the two bands use the same stations, so only the frequency differs.
- **Low band stacked in 40 s windows:** BP adds up the waves in a window that slides along the record in 1 s steps. The standard window is 10 s for both bands, which holds half a cycle to two and a half cycles of a 0.05–0.25 Hz wave. A 40 s window holds as many cycles at 0.25 Hz as 10 s holds at 1 Hz. In the example, it shrinks the low band's spread from 36 to 14 km.
- **Arrays landward, along the strike, on the trench side:** the angle between the direction to the array and the downdip direction is under 60°, 60–120° or over 120°.
- **GSN in both bands:** both bands from the global GSN stations. **High band from regional arrays, low band from the GSN:** the comparison of Yin and Denolle, with the two bands from different stations.

![Four methods, high against low band](methods.png)

*Median over earthquakes of high minus low band, with its 95% range from resampling the earthquakes; each earthquake counts once, as the mean of its arrays. Left: low band in the 10 s window of the high band. Right: low band in a 40 s window.*

## Results

<!-- results table: made by depthfreq_mag2.py -->
| High minus low band, median (95% range), km | Magnitude | Earthquakes / arrays | BP | BP smearing removed | MUSIC | CS |
|---|---|---:|---:|---:|---:|---:|
| Depth, both bands from the same regional array | All | 103–104 / 543–579 | **−2.5** (−3.6 to −1.4) | **+2.1** (1.1 to 3.3) | +0.2 (−0.7 to 0.8) | **+2.4** (1.4 to 3.9) |
|  | M7.0–7.4 | 62–63 / 326–357 | **−3.3** (−5.5 to −2.3) | **+1.5** (0.2 to 2.8) | +0.1 (−0.8 to 0.6) | +2.0 (−0.4 to 3.9) |
|  | M7.5–7.9 | 25 / 132–142 | −0.1 (−2.5 to 1.5) | **+2.8** (1.1 to 4.6) | +0.8 (−2.1 to 1.6) | **+3.0** (0.5 to 6.4) |
|  | M8.0+ | 16 / 80–86 | −0.5 (−5.2 to 4.7) | **+5.1** (0.1 to 8.5) | −0.3 (−1.8 to 2.4) | **+4.7** (1.1 to 7.6) |
| Same, low band stacked in 40 s windows | All | 96–104 / 458–579 | −0.3 (−1.7 to 0.5) | **+2.1** (1.1 to 3.3) | +0.8 (−0.4 to 1.9) | **+4.1** (2.6 to 5.0) |
|  | M7.0–7.4 | 55–63 / 265–357 | **−1.4** (−4.3 to −0.2) | **+1.5** (0.2 to 2.8) | +0.3 (−0.8 to 1.9) | **+3.6** (1.4 to 4.5) |
|  | M7.5–7.9 | 25 / 110–142 | +1.3 (−1.9 to 2.7) | **+2.8** (1.1 to 4.6) | +2.2 (−0.6 to 3.9) | +4.9 (−2.4 to 9.8) |
|  | M8.0+ | 16 / 80–85 | +3.4 (−1.9 to 5.6) | **+5.1** (0.1 to 8.5) | −0.3 (−3.0 to 2.0) | **+6.4** (4.1 to 11.0) |
| Down the dip, arrays landward (under 60°) | All | 91–95 / 228–246 | −4.1 (−7.9 to 1.8) | **+6.4** (4.0 to 10.3) | +0.2 (−2.3 to 3.6) | **+7.9** (1.7 to 13.3) |
|  | M7.0–7.4 | 51–55 / 127–144 | −7.2 (−13.4 to 1.5) | **+8.1** (3.0 to 11.2) | +1.0 (−3.9 to 3.3) | +7.9 (−0.1 to 13.3) |
|  | M7.5–7.9 | 25 / 64–67 | +1.8 (−9.8 to 9.5) | **+5.2** (1.3 to 12.4) | +0.4 (−3.0 to 7.9) | +6.8 (−1.6 to 24.5) |
|  | M8.0+ | 14–15 / 35–37 | −0.9 (−12.5 to 7.5) | +3.7 (−7.4 to 26.7) | −1.2 (−4.4 to 15.0) | +12.3 (−12.9 to 26.8) |
| Down the dip, arrays along the strike (60–120°) | All | 89–91 / 237–244 | +3.5 (−0.4 to 9.3) | **+7.3** (2.8 to 11.7) | **+4.9** (1.2 to 8.9) | **+8.1** (3.5 to 16.5) |
|  | M7.0–7.4 | 53–54 / 142–148 | +2.2 (−2.0 to 9.3) | **+4.8** (1.5 to 11.6) | **+7.2** (1.2 to 10.0) | **+5.5** (2.2 to 16.5) |
|  | M7.5–7.9 | 21–22 / 57–60 | +4.2 (−5.0 to 12.1) | +3.7 (−3.9 to 14.6) | +2.1 (−4.8 to 5.3) | +0.7 (−3.9 to 10.4) |
|  | M8.0+ | 15 / 36–38 | +18.7 (−8.4 to 31.2) | **+14.7** (1.8 to 29.4) | +8.6 (−6.2 to 18.6) | **+32.6** (7.8 to 48.2) |
| Down the dip, arrays on the trench side (over 120°) | All | 56–58 / 88–91 | **+10.2** (4.1 to 17.6) | +7.5 (−2.4 to 11.9) | **+9.3** (5.1 to 14.5) | **+19.9** (4.1 to 25.1) |
|  | M7.0–7.4 | 38–40 / 62–67 | +9.7 (−2.2 to 18.9) | +3.9 (−5.3 to 11.2) | **+9.3** (3.6 to 15.9) | +17.7 (−3.6 to 25.0) |
|  | M7.5–7.9 | 11 / 15 | **+16.3** (5.4 to 23.5) | +20.2 (−10.6 to 35.8) | **+13.1** (3.5 to 18.1) | +23.0 (−4.5 to 42.6) |
|  | M8.0+ | 5–7 / 9–11 | +4.8 (−1.0 to 19.2) | +25.8 (−8.5 to 41.7) | +7.9 (−3.4 to 25.3) | +23.5 (−8.3 to 66.4) |
| Spread down the dip, both bands from the same regional array | All | 103–104 / 553–581 | **−14.5** (−17.1 to −12.5) | **−5.4** (−6.8 to −2.6) | **−13.4** (−14.5 to −11.0) | **−8.5** (−10.4 to −5.4) |
|  | M7.0–7.4 | 62–63 / 331–359 | **−13.1** (−16.6 to −10.4) | −3.6 (−5.8 to 0.3) | **−11.7** (−13.9 to −9.1) | **−5.4** (−9.2 to −3.2) |
|  | M7.5–7.9 | 25 / 136–142 | **−15.4** (−21.7 to −12.5) | **−5.6** (−11.4 to −1.8) | **−14.5** (−18.4 to −10.9) | **−12.9** (−16.7 to −4.1) |
|  | M8.0+ | 16 / 80–86 | **−19.2** (−23.1 to −12.3) | **−12.0** (−20.1 to −5.9) | **−14.6** (−18.6 to −9.0) | **−10.1** (−14.1 to −5.6) |
| Depth, GSN in both bands | All | 31–40 / 31–40 | +1.1 (−0.7 to 4.1) | not run | +0.3 (−0.9 to 2.1) | +0.2 (−1.0 to 4.7) |
|  | M7.0–7.4 | 18–20 / 18–20 | +2.3 (−0.7 to 4.4) | not run | +0.2 (−2.1 to 2.3) | +1.6 (−0.4 to 5.9) |
|  | M7.5–7.9 | 9–10 / 9–10 | +1.4 (−0.9 to 5.1) | not run | +0.3 (−0.6 to 4.6) | −1.4 (−2.0 to 1.9) |
|  | M8.0+ | 4–10 / 4–10 | −1.7 (−5.2 to 8.2) | not run | – (4 eq.) | +4.1 (−3.9 to 11.2) |
| Depth, high band from regional arrays, low band from the GSN (as Yin and Denolle) | All | 40 / 270 | **+2.4** (0.9 to 4.5) | not run | +1.1 (−0.1 to 2.7) | +2.9 (0.0 to 5.8) |
|  | M7.0–7.4 | 20 / 135 | **+3.4** (0.9 to 6.7) | not run | +0.5 (−0.7 to 3.2) | **+4.7** (0.2 to 11.4) |
|  | M7.5–7.9 | 10 / 71 | +1.5 (−0.7 to 3.8) | not run | +1.1 (−0.2 to 3.1) | +0.9 (−2.6 to 3.1) |
|  | M8.0+ | 10 / 64 | +2.0 (−3.3 to 10.5) | not run | +2.2 (−0.2 to 5.8) | +1.0 (−3.6 to 12.3) |
<!-- end of results table -->

*Positive: the high band is deeper, or farther down the dip. Bold: the 95% range excludes zero. Low band in the 10 s window unless stated. Magnitude: the catalog magnitude. Earthquakes / arrays: the range over the four methods, since a method counts only where it has at least 3 dots on Slab2 in both bands; the GSN rows have one array per earthquake, and the Yin and Denolle rows count the regional arrays and the GSN. Each earthquake counts once, as the mean of its arrays. Fewer than 5 earthquakes: no number. BP smearing removed does not use the stacking window, so its two depth rows are the same; the program does not run it for the GSN.*

- **For the two methods that remove smearing, the difference grows with magnitude.** BP smearing removed puts the high band 1.5, 2.8 and 5.1 km deeper for M7.0–7.4, M7.5–7.9 and M8.0+; CS 2.0, 3.0 and 4.7 km. Larger ruptures are longer and wider, so the same pattern may simply span more kilometers.
- **M8.0+ rests on 16 earthquakes** (5–7 for arrays on the trench side), and its ranges are wide.

![Distance down the dip against the direction of the array, for each method](direction_methods.png)

*One gray point per regional array; colored: median per 30° with its 95% range. Left end of each panel: the array lies landward of the epicenter; right end: on the trench side.*

### Maps: one earthquake seen from both sides

![Petropavlovsk-Kamchatsky 2025 and Ishinomaki 2021, each seen from a landward array and from an array on the trench side, four methods](maps_both_sides.png)

*Each row: one array, the same stations in both bands. Blue: 0.05–0.25 Hz; red: 0.25–1 Hz; both in the 10 s window. Dots: the dots of the tables above (size: strength); crosses: their strength-weighted mean; gray rings: dots ignored by the rule of step 6 (none in these rows). Shading: the stack summed over the rupture, in the color of its band and scaled to its own peak: BP behind BP and behind BP smearing removed (the image the smearing is taken out of), the MUSIC pseudo-spectrum behind MUSIC. CS has no stack. Thin line: 50% of the peak. Gray: Slab2 depth; dashed purple: trench. Numbers: high minus low band, as in the tables. The two earthquakes are those whose smaller array has the most stations (1,174–1,699 stations), among the earthquakes measured by all four methods from both sides, one per region.*

- **From both sides, the high band lies farther down the dip.** BP, BP smearing removed and MUSIC give 2 to 29 km for all four arrays.
- **The low-band BP stack stretches toward the array.** At Petropavlovsk-Kamchatsky it runs northwest–southeast for the array in Europe and east-northeast for the array in North America.
- **CS can swing on a few far dots, even from the best array.** At Ishinomaki the low-band CS dots of the European array scatter 100–200 km toward the trench and give +190 km. The rule of step 6 never removes dots of the best array.

### Maps: the largest arrays

![Kamchatka 2025, Chignik 2021, Iquique 2014 and Illapel 2015 from their largest arrays, four methods](maps_large.png)

*Same symbols. The four earthquakes of M8.2 and larger with the largest arrays (1,048–1,535 stations). All four methods put the high band farther down the dip at Kamchatka (17–26 km), Iquique (9–46 km) and Illapel (30–63 km).*

## Calibration

| Depth, high minus low band, regional arrays | Earthquakes | BP | BP smearing removed | MUSIC | CS |
|---|---:|---:|---:|---:|---:|
| With a calibration, after the shift | 64–65 | −0.5 km | +1.8 km | −0.1 km | +3.2 km |
| Without a calibration | 86–90 | −3.0 km | +1.8 km | +0.1 km | +2.0 km |

The shift moves both bands together, so it hardly changes their difference. BP smearing removed gives the same result with and without a calibration (+1.8 km). CS gives +3.2 and +2.0 km, within each other's 95% ranges. The arrays with a calibration are different arrays (those that recorded nearby earthquakes well), so this is not a test of the calibration itself. No array of the catalog has passed the full P-time correction (SEBP), so only the shift is used.

## Limits

- **The differences are small next to the resolution.** BP smearing removed smears one point over 13 km in the high band and 62 km in the low band (medians over 589 arrays). A 2 km difference in depth is an average over about 100 earthquakes, not something one image shows.
- **CS has the widest ranges** in the direction rows, and its trench-side difference (+20 km) is larger than its along-strike one. Part of its result may still be the array effect seen in BP and MUSIC.
- **The high band from the GSN is sparse and aliased.** The GSN rows have the fewest earthquakes and the widest ranges. The rule of step 6 moved BP with the GSN in both bands the most, from +3.6 to +1.1 km.
- **Depth comes from Slab2.** A position is given the depth of Slab2 below it. BP itself cannot tell depth.

[All comparisons, four methods and both low-band windows](summary_methods.tsv) · [The results table by magnitude, with counts of earthquakes and arrays](summary_by_magnitude.tsv) · [Print this page](../../pdfs/science/megathrust-depth/README.pdf)
