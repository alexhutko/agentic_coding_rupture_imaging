# Current sticking points

**Gorkha, European array.** Aftershock slowness corrections reduced the median location error from **21.8 to 11.8 km**. Three of four withheld aftershocks improved. The strongest second-root mainshock BP peak shifted **15.6 km at 30 s**. Its true location is unknown. [Aftershock results](validation/sebp/README.md#withholding-published-locations) · [Mainshock measurements](validation/sebp/mainshock_calibration_transfer.tsv)

**Calibration question for the investigator.** Published tables cover Gorkha–Europe and Noto–Europe. For the other arrays, should we try nearby earthquakes and use a correction only where independent, withheld locations improve, or run ordinary full-resolution imaging? The proposed choice is to try nearby earthquakes. The fast catalog can proceed in either case.

The two MUSIC solvers select the same grid point in all 23 tested windows when they sum the same Fourier frequencies. Tohoku’s 0.25 Hz lower corner exposed a difference in default bin selection. [Direct solver comparison](validation/music-solver/README.md)

| Issue | Measured effect and action |
|---|---|
| Catalog first arrivals | Review begins with 285 imaged arrays whose first-P alignment or waveform coherence changes across the station or window tests. The 97 small arrays are shown separately. [Visual review](validation/mccc-review/README.md) |
| Mandalay, Europe | The revised first-P selection reduces the fraction of stations below CCC 0.70 from 2.5% to 1.3%. Later arrivals still vary across Europe. [Original and revised record sections](validation/mandalay-selection/README.md) |
| Gorkha MUSIC migration | Twelve time-matched windows give an eastward slope of 3.09 km/s in Europe and −0.18 km/s in Alaska. The Alaskan point-source response is too broad to confirm the European speed. [Independent array tests](validation/music-arrays/README.md) |
| Tohoku, Alaska | On 72 fixed stations the 101 s higher-band maxima move 119 km and occupy separate half-power lobes. The early pulse agrees across bands. Alaska alone gives insufficient resolution for a rupture speed. [Source maps, MCCC and three-band test](validation/tohoku-alaska/README.md) |
| Kaikōura first-arrival alignment | The 25% low-frequency window ends at +17.12 s. A 50% threshold would reach the later rupture at +68.56 s. The full calculation retained 51 of 57 stations. Residuals above a second persist for some pairs, so the broadband onset test remains in use. |
| Wenchuan pulse timing | Several arrays recover northeastward migration. The European result reaches maximum power at 57 s and the EarthScope European result at 26.4 s. The time ranking of these pulses remains array dependent. |
| Federated waveform requests | Each event checks a known EarthScope waveform minute before using the network. A single host-wide queue paces every center. Three consecutive inconclusive EarthScope controls hold new earthquakes until a shared service check verifies the known minute. Events reaching a time or provider limit can proceed with their usable stations and a record of the gaps. [Limits and receipts](guides/data-acquisition.md) |
| First P at Palu, Australian MUSIC array | A 30 s first alignment window reduces the timing split from 4.35 to 0.01 s on the same 26 stations. The complete station selection retains 44. [Station-by-station comparison](validation/music-reference/palu-mccc/README.md) |
| MUSIC source positions | For the 44-station Palu array, 20 time-matched windows have a median separation of 10 km from the archived conventional maxima and a largest separation of 42 km. The later project 20–30 s maximum moves 192 km when three eastern stations are withheld. A rupture history needs independent array geometry and checks on the number of resolvable sources. [Matched windows and sensitivity](validation/music-reference/palu-mccc/README.md#matching-the-archive-in-time) |
| Palu conventional backprojection | The provisional northwestern array and the Australian array give different onset and peak locations. The spatial extent and array response are being checked before quoting a rupture speed. |

[Kaikōura first-pass comparison](validation/kaikoura/README.md) · [Wenchuan results](reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/README.md) · [Live operating status](STATUS.txt)
