# Correcting P travel times with nearby earthquakes

**Nearby earthquakes with known positions show how far an array puts a source from its true place.** From several of them, a correction of the P travel times can be estimated. This is called slowness-enhanced backprojection (SEBP), after [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034). It can change the length, direction and speed of an imaged rupture.

**Does it help?** Usually, but not for every earthquake. To find out, each nearby earthquake was left out once, and then located with the correction from the others.

![Errors of the positions, before and after, for four mainshocks](Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations.png)

| Mainshock and array | Moved closer to the true place | Typical error, before → after |
|---|---:|---:|
| 2015 Gorkha, Europe | 3 of 4 | 22 → 12 km |
| 2004 Sumatra–Andaman, Europe | 5 of 6 | 31 → 10 km |
| 2011 Tohoku, Europe | 5 of 6 | 40 → 9 km |
| 2011 Tohoku, North America | 3 of 5 | 27 → 20 km |
| 2024 Noto, Europe | 4 of 7 | 2.8 → 2.1 km |
| 2008 Wenchuan, Europe and Alaska | – | Only three usable earthquakes: no correction |

[Table](four_event_withheld_summary.tsv) · Each earthquake: [Gorkha](Gorkha_Europe_withheld.tsv), [Noto](Noto_Europe_withheld.tsv)

## When is a correction used?

Only with the full settings, and only if it passes this test:

- At least four nearby earthquakes can be located.
- The typical error becomes smaller, and most earthquakes move closer.

In the catalog of December 11, 2026, 9 of 2,826 arrays pass, for 7 earthquakes: Nabire and Sumatra 2004, Chipinge 2006, Sungai Penuh and Bengkulu 2007, Maule 2010 and Tohoku 2011. All others use ordinary iasp91 times.

**Which earthquakes?** Up to 12, of M5.0 to 6.2, at a similar depth, from five years before to 90 days after the mainshock. For a study in real time, use `--calibrators prior`:

```sh
run_rupture_imaging --method compare --event Noto --preset full --calibrators prior
```

**Why do many arrays fail?** Small earthquakes are weak at 30° to 90°. For Wenchuan, 59 to 71 European stations returned records for each of eight earthquakes, but only three gave enough matching P waves.

![Stations with records, and with matching P waves, for each nearby earthquake](Wenchuan_Wharton_calibration_records.png)

*Gray: stations with records. Blue: stations whose first P waves match. Right: distance from the true place.*

## What it does to the mainshock

The stations, shifts and weights are the same. Only the travel times change.

| Mainshock and array | BP moves by (seconds compared) | MUSIC moves by (seconds compared) | Before and after |
|---|---:|---:|---|
| 2015-04-25 Gorkha · Europe (N=361) | 18.3 km (24) | 17.1 km (21) | [BP figure](mainshock/Bharatpur_EU_az315/BP_slowness.pdf) · [BP movie](mainshock/Bharatpur_EU_az315/BP_slowness.mp4) · [MUSIC figure](mainshock/Bharatpur_EU_az315/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Bharatpur_EU_az315/MUSIC_slowness.mp4) |
| 2004-12-26 Sumatra–Andaman · Europe (N=239) | 26.3 km (67) | 21.5 km (9) | [BP figure](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.pdf) · [BP movie](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.mp4) · [MUSIC figure](mainshock/Sumatra_Andaman_EU_az325/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Sumatra_Andaman_EU_az325/MUSIC_slowness.mp4) |
| 2011-03-11 Tohoku · Europe (N=618) | 23.3 km (57) | 20.0 km (7) | [BP figure](mainshock/Tohoku_EU_az330/BP_slowness.pdf) · [BP movie](mainshock/Tohoku_EU_az330/BP_slowness.mp4) · [MUSIC figure](mainshock/Tohoku_EU_az330/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Tohoku_EU_az330/MUSIC_slowness.mp4) |
| 2011-03-11 Tohoku · North America (N=395 in the original test) | 33.2 km (95) | 34.1 km (34) | [BP figure](mainshock/Tohoku_NA_az040/BP_slowness.pdf) · [BP movie](mainshock/Tohoku_NA_az040/BP_slowness.mp4) · [MUSIC figure](mainshock/Tohoku_NA_az040/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Tohoku_NA_az040/MUSIC_slowness.mp4) |
| 2008-05-12 Wenchuan · Europe (N=634) and Alaska (N=101) | Ordinary only | Ordinary only | Three usable calibration earthquakes per array. Median ordinary location errors are 8.8 km in Europe and 5.6 km in Alaska. |

![Sumatra from Europe, before and after](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.png)

**Moving is not the same as improving.** For Gorkha, ordinary times put the start of the rupture within 1 km of the hypocenter. With the correction it is 27 km away. The correction helps on average for the nearby earthquakes, and can still harm one place. [Gorkha in detail](Gorkha_MUSIC_mainshock_and_calibration.png) · [Every second](mainshock/paired_peak_distances.tsv)

## Aftershock slowness correction: files

- Corrections: [Gorkha, Europe](Gorkha_Europe_transfer_SEBP.tsv) · [Noto, Europe](Noto_Europe_transfer_SEBP.tsv)
- Earthquakes found for [Noto](Noto_nearby_events/candidate_origins.tsv), [Wenchuan](Wenchuan_nearby_events/candidate_origins.tsv) and [Wharton](Wharton_nearby_events/candidate_origins.tsv)
- The same numbers as the authors' program, for the [Maduo earthquake](Maduo_parity.tsv) · [its earthquakes](Maduo_calibrators.tsv) · [networks](Maduo_networks.tsv)

[Three ways to correct positions, compared](../location-corrections/README.md) · [Noto, published table S2C](https://yunjunz.github.io/files/Xu-2024-NotoEQ-supp.pdf#page=39) · [Authors' program](https://github.com/lsmeng/MUSICBP/tree/SEBP) · [The program here](../../codes/calibrate_aftershocks.py) · [Print this page](../../pdfs/validation/sebp/README.pdf)
