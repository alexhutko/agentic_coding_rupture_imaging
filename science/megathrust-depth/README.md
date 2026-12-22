# Do megathrust earthquakes radiate low frequencies shallower, and does it depend on the array?

**Partly, and yes.** The comparison Yin and Denolle made puts the high band deeper than the low band, by about 2 km in 72% of 40 earthquakes. With the same stations in both bands, two effects of the imaging dominate, and both depend on where the array is:

- **A wider spread.** The low band spreads about 15 km more along the dip. Slabs steepen with depth, so the low band's average depth comes out deeper.
- **A shift away from the array.** Relative to the low band, the high band lies away from the array: up the dip for arrays on the landward side, down the dip for arrays on the trench side.

Arrays along the strike avoid both effects. There, the high band is 4 km farther down the dip than the low band (1 to 11 km). That is the sign Yin and Denolle report, but it is small: one point already smears over 10–20 km in the high band, and several times more in the low band.

**The paper.** [Yin and Denolle (2021)](https://doi.org/10.1029/2021AV000413) placed the peaks of the EarthScope BP images of 245 shallow subduction earthquakes on [Slab2](https://doi.org/10.1126/science.aat4723). They compared the low band from the GSN (0.05–0.25 Hz) with the high band from three regional arrays (0.25–1 Hz), and found the high band deeper for most earthquakes. They explain this with the free surface, using rupture simulations. The two bands came from different stations.

## How it was tested

1. **The earthquakes:** 104 megathrust earthquakes of M7 and larger. The rule: depth at most 70 km and within 20 km of the Slab2 interface, and a thrust plane within 45° of the slab strike and 20° of its dip. The slab model is [Slab2](https://doi.org/10.5066/F7PV6JNV), the newest USGS release found (2018).
2. **Same stations, two bands:** every published array of grade A or B, plus the GSN array, 629 arrays in all. Each was imaged at 0.05–0.25 Hz and at 0.25–1 Hz with the published stations, P shifts, polarities and weights, the same 10 s window and the same 4 km grid. Only the band changes. The high-band reruns reproduce the published dots within 1.7 km (median).
3. **Depth:** the dots (one per second, as in the catalog) are placed on Slab2 and averaged with their height as weight. This is the "BP centroid depth" of Yin and Denolle.
4. **Calibration:** 209 arrays located at least one nearby earthquake. The mean shift from its apparent to its catalog position is applied to both bands.
5. **Direction:** the angle between the array's direction and the slab's downdip direction at the epicenter.

![High against low band, on the same stations and as Yin and Denolle compared them](depth_bands.png)

*One point per array, left and middle; one per earthquake, right. Above the line: the high band is deeper.*

## Results

| Comparison | High minus low band, median over earthquakes | 95% range | High band deeper |
|---|---:|---:|---:|
| **As Yin and Denolle:** regional high band, GSN low band (40 earthquakes) | +2.1 km | 0.8 to 4.3 | 72% |
| GSN in both bands (40) | +3.6 km | 0.6 to 6.8 | 70% |
| Regional array in both bands, BP (103) | −3.0 km | −4.9 to −1.7 | 29% |
| Regional array in both bands, MUSIC (103) | +0.2 km | −0.7 to 0.8 | 52% |
| Regional arrays on the landward side (91) | −4.6 km | −7.5 to −2.8 | 26% |
| Regional arrays along the strike (89) | +0.4 km | −0.2 to 2.1 | 56% |
| Regional arrays on the trench side (56) | −3.5 km | −7.4 to −0.1 | 36% |

*Each earthquake counts once, as the mean of its arrays. 95% range: from resampling the earthquakes.*

![The difference between the bands against the direction of the array](direction.png)

*Left: depth on the slab. Right: distance down the dip, which a wider spread does not move. The black line is the median per 30°.*

| Distance down the dip, high minus low band | Median | 95% range |
|---|---:|---:|
| Regional arrays on the landward side | −4.9 km | −11.4 to 1.7 |
| Regional arrays along the strike | **+4.4 km** | 1.0 to 10.6 |
| Regional arrays on the trench side | +10.9 km | 4.8 to 17.7 |
| GSN | +6.6 km | 0.6 to 14.9 |
| Spread down the dip, all regional arrays | −15.4 km | −17.5 to −12.7 |

![Four earthquakes in two bands](maps.png)

*Each panel shows one array in both bands. Gray lines: Slab2 depth.*

## Calibration

| Regional arrays | Earthquakes | High minus low depth | 95% range |
|---|---:|---:|---:|
| With a calibration, before the shift | 64 | −0.6 km | −3.4 to 1.0 |
| With a calibration, after the shift | 64 | −1.0 km | −3.5 to 1.8 |
| Without a calibration | 87 | −3.4 km | −5.0 to −2.3 |

The shift moves both bands together, so it hardly changes their difference. The arrays with a calibration show a smaller difference. They are different arrays, though (those that recorded nearby earthquakes well), so this is not a test of the calibration itself. No array of the catalog has passed the full P-time correction (SEBP), so only the shift is used.

## Limits

- The 10 s window is short for the low band (periods of 4 to 20 s). It is the same in both bands on purpose. Yin and Denolle used the EarthScope products, which have their own windows.
- The high band from the GSN is sparse and aliased. The GSN result has the widest range.
- A position is given the depth of Slab2 below it. BP itself cannot tell depth.
- By magnitude: M7.0–7.5 −4.0 km, M7.5–8.0 −0.9 km, M8 and larger −0.6 km (16 earthquakes).

[All comparisons](summary.tsv) · [Print this page](../../pdfs/science/megathrust-depth/README.pdf)
