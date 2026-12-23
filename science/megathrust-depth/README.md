# Do megathrust earthquakes radiate low frequencies shallower, and does it depend on the array?

**Yes, a little, and for three of the four methods the answer depends on the array.** With the same stations in both bands, the two methods that remove smearing put the high band (0.25–1 Hz) 2–4 km deeper on the slab than the low band (0.05–0.25 Hz). That is the sign [Yin and Denolle (2021)](https://doi.org/10.1029/2021AV000413) report.

- **BP smearing removed gives the same answer from every direction.** Its high band lies 6–7 km farther down the dip than its low band, whether the array is landward, along the strike or on the trench side.
- **BP, MUSIC and CS depend on the direction.** Their high band moves away from the array: for BP, from 5 km up the dip (arrays landward) to 11 km down the dip (arrays on the trench side).
- **Plain BP in a 10 s window gives the opposite sign** (high band 3 km shallower). The low band spreads 15 km more along the dip, and slabs steepen with depth, so its average depth comes out deeper. With a 40 s window for the low band (the same number of cycles), the spreads match and the difference is −0.2 km.

**The paper.** Yin and Denolle placed the peaks of the EarthScope BP images of 245 shallow subduction earthquakes on [Slab2](https://doi.org/10.1126/science.aat4723). They compared the low band from the GSN (0.05–0.25 Hz) with the high band from three regional arrays (0.25–1 Hz), and found the high band deeper for most earthquakes. They explain this with the free surface, using rupture simulations. Their two bands came from different stations.

## How it was tested

1. **The earthquakes:** 104 megathrust earthquakes of M7 and larger. The rule: depth at most 70 km and within 20 km of the Slab2 interface, and a thrust plane within 45° of the slab strike and 20° of its dip. The slab model is [Slab2](https://doi.org/10.5066/F7PV6JNV), the newest USGS release found (2018).
2. **Same stations, two bands, four methods:** every published array of grade A or B, plus the GSN array: 629 arrays. Each was imaged with BP, BP smearing removed, MUSIC and CS, with the published stations, P shifts, polarities and weights and the same 4 km grid. Three runs per array: the high band in a 10 s window, and the low band in a 10 s and in a 40 s window. All 1,887 runs finished.
3. **Depth:** the dots (one per second, as in the catalog; for BP smearing removed, its kept sources weighted by strength) are placed on Slab2 and averaged with their height as weight. This is the "BP centroid depth" of Yin and Denolle. Distance down the dip is measured the same way. Unlike depth, it does not move when the spread widens.
4. **Calibration:** 209 arrays located at least one nearby earthquake. The mean shift from its apparent to its catalog position is applied to both bands.
5. **Direction:** the angle between the array's direction and the slab's downdip direction at the epicenter.

![Four methods, high against low band](methods.png)

*Median over earthquakes of high minus low band, with its 95% range from resampling the earthquakes; each earthquake counts once, as the mean of its arrays. Left: low band in the 10 s window of the high band. Right: low band in a 40 s window.*

## Results

| High minus low band, median (95% range), km | BP | BP smearing removed | MUSIC | CS |
|---|---:|---:|---:|---:|
| Depth, same regional array (103–104 earthquakes) | −3.0 (−4.9 to −1.7) | **+2.1** (0.6 to 3.3) | +0.2 (−0.7 to 0.8) | **+2.8** (1.6 to 5.0) |
| Same, low band in a 40 s window | −0.2 (−2.1 to 0.8) | **+2.1** (0.6 to 3.4) | +1.0 (−0.4 to 1.9) | **+4.0** (2.5 to 5.4) |
| Down the dip, arrays landward (91–95) | −4.9 (−11.4 to 1.7) | **+6.4** (3.5 to 10.3) | +0.4 (−2.3 to 3.6) | +6.0 (2.0 to 14.1) |
| Down the dip, arrays along the strike (89–91) | +4.4 (1.0 to 10.6) | **+7.4** (2.9 to 12.1) | +5.0 (1.4 to 9.5) | +8.1 (3.6 to 17.7) |
| Down the dip, arrays on the trench side (56–58) | +10.9 (4.8 to 17.7) | +5.7 (−4.6 to 12.0) | +12.4 (5.1 to 16.4) | +17.8 (5.4 to 27.5) |
| Spread down the dip, same regional array | −15.4 | −5.6 | −14.3 | −8.0 |
| Depth, GSN in both bands (30–40) | +3.6 (0.6 to 6.6) | not run | +0.3 (−0.9 to 2.1) | +0.2 (−1.0 to 4.7) |
| Depth, as Yin and Denolle: regional high, GSN low (40) | +2.1 (0.9 to 4.5) | not run | +1.1 (−0.1 to 2.7) | +3.5 (0.4 to 6.1) |

*Positive: the high band is deeper, or farther down the dip. Low band in the 10 s window unless stated. BP smearing removed does not use the stacking window, so its two depth rows are the same; the program does not run it for the GSN.*

![Distance down the dip against the direction of the array, for each method](direction_methods.png)

*One gray point per regional array; colored: median per 30° with its 95% range. Left end of each panel: the array lies landward of the epicenter; right end: on the trench side.*

### Maps: one earthquake seen from both sides

![Nepal 2015 and Mentawai 2010, each seen from a landward array and from an array on the trench side, four methods](maps_both_sides.png)

*Each row: one array, the same stations in both bands. Blue: 0.05–0.25 Hz; red: 0.25–1 Hz; both in the 10 s window. Dots: the dots of the tables above (size: strength); crosses: their strength-weighted mean. Shading: the stack summed over the rupture, in the color of its band and scaled to its own peak: BP behind BP and behind BP smearing removed (the image the smearing is taken out of), the MUSIC pseudo-spectrum behind MUSIC. CS has no stack. Thin line: 50% of the peak. Gray: Slab2 depth; dashed purple: trench. Numbers: high minus low band, as in the tables. The two earthquakes are those whose smaller array has the most stations, among the earthquakes measured by all four methods from both sides.*

- **The low-band BP stack stretches toward the array.** At Nepal it runs north–south for the array in Alaska and northeast–southwest for the array in Africa. BP's low-band dots follow it, so BP gives −11 km down the dip from one side and +6 km from the other.
- **BP smearing removed draws the dots in.** At Nepal it gives +8 and +7 km from the two sides. At Mentawai it gives −13 and −18 km: the same sign from both sides, but up the dip.
- **CS can swing on a few dots.** Its −162 km for the Mentawai trench-side array rests on only 7 low-band dots, and 3 of them, 90–108 km deep on Slab2, hold 72% of their strength.

### Maps: the largest arrays

![Kamchatka 2025, Chignik 2021, Iquique 2014 and Illapel 2015 from their largest arrays, four methods](maps_large.png)

*Same symbols. The four earthquakes of M8.2 and larger with the largest arrays (1,048–1,535 stations). All four methods put the high band farther down the dip at Kamchatka (17–26 km), Iquique (9–46 km) and Illapel (30–63 km).*

## Calibration

| Depth, high minus low band, regional arrays | Earthquakes | BP | BP smearing removed | MUSIC | CS |
|---|---:|---:|---:|---:|---:|
| With a calibration, after the shift | 64–65 | −1.0 km | +1.7 km | −0.1 km | +3.3 km |
| Without a calibration | 87–90 | −3.4 km | +1.8 km | +0.3 km | +2.6 km |

The shift moves both bands together, so it hardly changes their difference. For the two methods that remove smearing, the result is the same with and without a calibration. The arrays with a calibration are different arrays (those that recorded nearby earthquakes well), so this is not a test of the calibration itself. No array of the catalog has passed the full P-time correction (SEBP), so only the shift is used.

## Limits

- **The differences are small next to the resolution.** BP smearing removed smears one point over 13 km in the high band and 62 km in the low band (medians over 589 arrays). A 2 km difference in depth is an average over about 100 earthquakes, not something one image shows.
- **CS has the widest ranges** in the direction rows, and its trench-side difference (+18 km) is larger than its along-strike one. Part of its result may still be the array effect seen in BP and MUSIC.
- **The high band from the GSN is sparse and aliased.** The GSN rows have the fewest earthquakes and the widest ranges.
- **Depth comes from Slab2.** A position is given the depth of Slab2 below it. BP itself cannot tell depth.

[All comparisons, four methods and both low-band windows](summary_methods.tsv) · [Print this page](../../pdfs/science/megathrust-depth/README.pdf)
