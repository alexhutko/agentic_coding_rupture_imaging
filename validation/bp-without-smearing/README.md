# BP sources without smearing, compared with BP, MUSIC and CS

**It finds the most sources that other arrays confirm, and is confirmed as often as BP.** MUSIC is confirmed more often but finds fewer sources, mostly near the epicenter. CS finds the fewest confirmed sources. The new method is still in development: on about four arrays in ten, fewer of its dots are on the fault than of BP's.

All four methods were run on the same seismograms of **2,379 arrays of grade A or B from 394 earthquakes**. [How BP sources without smearing are found](../../guides/deconvolution.md)

![Confirmed dots per array, share confirmed, and share on the USGS fault, for the four methods](all-arrays.png)

| Method | Dots per array | Confirmed dots per array | Confirmed | By chance | On the USGS fault | Dots beyond 200 km per array |
|---|---:|---:|---:|---:|---:|---:|
| BP | 26 | 21 | 85% | 44% | 69% | 0.9 |
| **BP without smearing** | **34** | **27** | **85%** | 48% | **72%** | 0.8 |
| MUSIC | 23 | 20 | 93% | 54% | 83% | 0.2 |
| CS | 26 | 16 | 78% | 34% | 62% | 2.3 |

*A dot is a source at one time. **Confirmed:** a grade A array in another region has a BP dot within 40 km and 3 s. **By chance:** the same, with the times of the other array shifted, so a method whose dots stay near the epicenter scores high by chance too. **On the USGS fault:** within 20 km of the slip of the USGS finite fault, on 1,434 arrays of 219 earthquakes that have one.*

## Highlights

- **More of the rupture.** 27 confirmed dots per array against 21 for BP. The gain grows with magnitude: 23 against 18 below M7.5, and 44 against 33 for M8 and larger.
- **Long ruptures are followed to the end.** Wenchuan from Australia has 79 confirmed dots against 28 for BP, and all of them are on the fault.
- **A stripe becomes a fault.** For Palu from Australia, BP dots run 200 km to the southeast, past the end of the rupture, and 41% are on the fault. Without the smearing, 87% are on the fault.
- **MUSIC is the safest, but sees less.** 93% of its dots are confirmed, but 54% would be by chance, because most stay near the epicenter.

![Wenchuan from Australia, Palu from Australia, and Pazarcık from Alaska](highlights-1.png)

![Tohoku from Alaska, Kamchatka from Europe, and Chignik from East Asia](highlights-2.png)

## By magnitude

| Magnitude | Arrays | Confirmed dots per array: BP · without smearing · MUSIC · CS | On the USGS fault: BP · without smearing · MUSIC · CS |
|---|---:|---|---|
| M7.0–7.4 | 1,535 | 18 · **23** · 18 · 14 | 67% · 71% · **82%** · 59% |
| M7.5–7.9 | 693 | 24 · **32** · 23 · 18 | 72% · 72% · **85%** · 64% |
| M8.0 and larger | 151 | 33 · **44** · 27 · 26 | 76% · 76% · **88%** · 70% |

## Where it does worse

Of the 1,434 arrays with a USGS fault, the new method has a larger share of its dots on the fault than BP on 52%, and a smaller share on 39%. This happens at every magnitude, and a little more often on arrays of 30 stations or fewer (46%). The examples show two kinds of failure: one source split into scattered dots (Kimbe), and late dots far from the fault, as with CS (Rat Islands).

![Pedernales from Antarctica, Rat Islands from East Asia, and Kimbe from Alaska](where-it-does-worse.png)

**Limits of this test.** Confirmed means that BP from another direction agrees, so it favors methods that resemble BP. The USGS finite fault is a model from other data and has its own errors. On synthetic ruptures, where the truth is known, BP without smearing found 69–92% of the true sources and BP 24–71%. [The synthetic test](../../guides/deconvolution.md)

[All numbers](summary.tsv) · [Print this page](../../pdfs/validation/bp-without-smearing/README.pdf)
