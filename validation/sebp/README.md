# Calibrating P travel times with nearby earthquakes

**In short:** Nearby earthquakes with known locations show how far an array mislocates a source. They are used to correct P travel times. The tables below leave out one earthquake at a time and ask whether the correction puts it closer to its true location. Usually it does, but not always.

First-P alignment fixes the mainshock hypocenter as a reference. A second earthquake at a known location shows how much the array mislocates a source away from that reference. Several earthquakes spread around the rupture make it possible to estimate how the P time at each station changes as the source moves north and east. The fit can change the length, direction and speed of the imaged rupture. One spatial translation could only move the whole image. [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034) · [Authors’ SEBP implementation](https://github.com/lsmeng/MUSICBP/tree/SEBP)

[Test of three correction methods](../location-corrections/README.md) compares station times, a constant map shift and a local map of shifts for six mainshocks and two arrays per event.

## Four mainshocks

![Location errors for Gorkha, Sumatra–Andaman, Tohoku and Wenchuan](Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations.png)

| Mainshock and array | Withheld location errors | Measurements |
|---|---|---|
| 2015-04-25 Gorkha · Europe (N=361) | 3/4 improved. Median error 21.7 → 11.8 km. | [Earthquake locations](../../validation/sebp/Gorkha_Europe_withheld.tsv) |
| 2004-12-26 Sumatra–Andaman · Europe (N=239) | 5/6 improved. Median error 31.1 → 10.2 km. | [Earthquake locations](../../catalog_comparisons/2004/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/full/aftershock_checks/EU_az325/withheld.tsv) |
| 2011-03-11 Tohoku · Europe (N=618) | 5/6 improved. Median error 39.9 → 8.9 km. | [Earthquake locations](../../catalog_comparisons/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/full/aftershock_checks/EU_az330/withheld.tsv) |
| 2011-03-11 Tohoku · North America (N=395 in the original test) | 3/5 improved. Median error 27.3 → 19.5 km. | [Earthquake locations](../../catalog_comparisons/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/full/aftershock_checks/NA_az040/withheld.tsv) |
| 2008-05-12 Wenchuan · Europe (N=634) | 3 measured locations. Insufficient geometry for a withheld test. | [Earthquake locations](../../catalog_comparisons/2008/2008_05_12_M7.9_Wenchuan_usp000g650/full/aftershock_checks/EU_az320/locations.tsv) |
| 2008-05-12 Wenchuan · Alaska (N=101) | 3 measured locations. Insufficient geometry for a withheld test. | [Earthquake locations](../../catalog_comparisons/2008/2008_05_12_M7.9_Wenchuan_usp000g650/full/aftershock_checks/AK_az020/locations.tsv) |

At Sumatra and Tohoku the median error decreases, although individual earthquakes can move farther from their catalog epicenters. Wenchuan Europe and Alaska retain ordinary P times. Three usable locations cannot constrain and independently test a two-dimensional correction. The distance of the first mainshock peak from its hypocenter is a separate measurement.

[Full-size figure](Gorkha_Sumatra_Tohoku_Wenchuan_withheld_locations.pdf) · [Summary table](four_event_withheld_summary.tsv)

## Effect on the mainshock image

Each pair uses the same stations, first-P shifts, weights, source grid and times. Only the P travel times change. The table gives the median distance between ordinary and corrected peak locations after 10 s. Parentheses give the number of seconds when both solutions have a single interior peak above 5% of their own maximum that fits within the point-source response. This distance measures how far the mainshock image moves. The withheld earthquakes above test whether locations improve.

| Mainshock and array | BP median shift (seconds used) | MUSIC median shift (seconds used) | Ordinary and corrected |
|---|---:|---:|---|
| 2015-04-25 Gorkha · Europe (N=361) | 18.3 km (24) | 17.1 km (21) | [BP figure](mainshock/Bharatpur_EU_az315/BP_slowness.pdf) · [BP movie](mainshock/Bharatpur_EU_az315/BP_slowness.mp4) · [MUSIC figure](mainshock/Bharatpur_EU_az315/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Bharatpur_EU_az315/MUSIC_slowness.mp4) |
| 2004-12-26 Sumatra–Andaman · Europe (N=239) | 26.3 km (67) | 21.5 km (9) | [BP figure](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.pdf) · [BP movie](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.mp4) · [MUSIC figure](mainshock/Sumatra_Andaman_EU_az325/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Sumatra_Andaman_EU_az325/MUSIC_slowness.mp4) |
| 2011-03-11 Tohoku · Europe (N=618) | 23.3 km (57) | 20.0 km (7) | [BP figure](mainshock/Tohoku_EU_az330/BP_slowness.pdf) · [BP movie](mainshock/Tohoku_EU_az330/BP_slowness.mp4) · [MUSIC figure](mainshock/Tohoku_EU_az330/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Tohoku_EU_az330/MUSIC_slowness.mp4) |
| 2011-03-11 Tohoku · North America (N=395 in the original test) | 33.2 km (95) | 34.1 km (34) | [BP figure](mainshock/Tohoku_NA_az040/BP_slowness.pdf) · [BP movie](mainshock/Tohoku_NA_az040/BP_slowness.mp4) · [MUSIC figure](mainshock/Tohoku_NA_az040/MUSIC_slowness.pdf) · [MUSIC movie](mainshock/Tohoku_NA_az040/MUSIC_slowness.mp4) |
| 2008-05-12 Wenchuan · Europe (N=634) and Alaska (N=101) | Ordinary only | Ordinary only | Three usable calibration earthquakes per array. Median ordinary location errors are 8.8 km in Europe and 5.6 km in Alaska. |

![Ordinary and corrected BP for the 2004 Sumatra–Andaman earthquake, European array](mainshock/Sumatra_Andaman_EU_az325/BP_slowness.png)

[Distances by method and source time](mainshock/paired_peak_distances.tsv)

## Withholding published locations

![European-array earthquake locations before and after calibration](Gorkha_Noto_calibration.png)

**Gorkha and Noto, European arrays.** Crosses mark independent catalog epicenters, circles the apparent locations with ordinary P times, and squares the estimates when the earthquake being tested is left out of the fit. The median error falls from 21.7 to 11.8 km at Gorkha (three of four improve) and 2.84 to 2.14 km at Noto (four of seven improve). One Gorkha error grows from 25 to 33 km. The May 2023 Noto event preceded the January 2024 mainshock. The calculation uses published apparent locations and this project's European station geometry. Its errors measure how well a correction transfers between locations. [Figure PDF](Gorkha_Noto_calibration.pdf) · [Gorkha measurements](Gorkha_Europe_withheld.tsv) · [Noto measurements](Noto_Europe_withheld.tsv) · [Gorkha Table S1](https://doi.org/10.1002/2015GL067034) · [Noto Table S2C](https://yunjunz.github.io/files/Xu-2024-NotoEQ-supp.pdf#page=39)

## Gorkha mainshock and the four calibration earthquakes

![MUSIC mainshock lobe distances and withheld calibration-earthquake errors](Gorkha_MUSIC_mainshock_and_calibration.png)

**2015-04-25 M7.8 Gorkha, Europe (N=361).** At origin time the center of the MUSIC lobe is less than 1 km from the catalog hypocenter using ordinary times and 27 km away using the correction. At +30 s the distances are 58 and 77 km. The correction includes a station offset and a horizontal gradient about the calibration centroid (27.7075°N, 85.7825°E). It can therefore change the apparent position even at the mainshock hypocenter. The four location tests used 362 European stations. The mainshock comparison uses the 361 accepted stations covered by those coefficients. The fit uses published European BP picks and leaves the mainshock hypocenter free. Three of four withheld earthquakes move closer to their catalog epicenters and one moves from 25 to 33 km away. Median error falls from 21.7 to 11.8 km. The test supports an average improvement for these nearby sources; the mainshock onset is better located with ordinary times. [Ordinary and corrected MUSIC movie](../station-treatments/Gorkha_EU_az315_MUSIC_slowness.mp4) · [Withheld locations](Gorkha_Europe_withheld.tsv) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

## Earlier earthquakes and aftershocks

For a real-time image, use earlier earthquakes. For a retrospective image, use either or both sides of the mainshock. The full preset looks back five years and forward from two hours to 90 days after origin by default. Select a time range explicitly with `--calibrators prior` or `--calibrators after`. Prior-only runs admit only measured earlier earthquakes. A retrospective run uses the catalog locations available today. Fast always uses ordinary P times.

```sh
run_rupture_imaging --method compare --event Noto --preset full --calibrators prior
```

The default is 12 nearby M5.0–6.2 earthquakes at similar depth, using up to 100 mainshock stations per array for each small event. Use `--maximum-calibrators` and `--calibration-stations` to change those limits. The earlier test below used eight candidates and at most 72 stations. The radius varies with magnitude from 90 to 550 km. The selection favors spatial coverage within that radius. There is no required 50 km separation between calibration earthquakes. Four usable locations allow at least three to fit the correction and one to test it. For automatic use the median error must decrease, most omitted earthquakes must improve and their locations must lie inside the search grid. The method is least constrained beyond the calibrating earthquakes. [USGS origins](https://earthquake.usgs.gov/fdsnws/event/1/) · [Selection and relocation](../../codes/calibrate_aftershocks.py)

For an offline catalog run, each side of the mainshock is searched separately in the saved records. A cataloged earthquake can help calibrate more than one mainshock. When that happens, the offline search reuses its saved seismograms and instrument responses by channel and checks coverage of the P arrival. If only an earlier aftershock list is on disk, those events can still test a correction. The event page records the time periods covered, the numbers of eligible earthquakes and the errors for withheld locations. A missing search has unknown coverage.

A prior-only Noto search returned five reviewed earthquakes, including the 5 May 2023 M6.2. The Wenchuan search selected one earlier earthquake and seven later ones. Wharton selected six earlier and two later. [Noto origins](Noto_nearby_events/candidate_origins.tsv) · [Wenchuan origins](Wenchuan_nearby_events/candidate_origins.tsv) · [Wharton origins](Wharton_nearby_events/candidate_origins.tsv)

![Returned and accepted European P records for nearby earthquakes at Wenchuan and Wharton](Wenchuan_Wharton_calibration_records.png)

**M7.9 Wenchuan and M8.6 Wharton Basin, European arrays.** Gray bars count the mainshock stations that returned seismograms for each nearby earthquake. Blue bars count coherent first P arrivals after alignment. The numbers on the right give the distance from the ordinary P location to its catalog epicenter. The original Wenchuan test tried eight earthquakes. Three yielded 42, 57 and 17 coherent P arrivals. Only 1, 6 and 7 stations passed the signal-to-noise threshold for three other earthquakes. For the last two, 14 and 15 stations passed that threshold, but their aligned first arrivals were inconsistent. This explains why an array with 59–71 seismograms per earthquake gave only three locations. At Wharton the two usable events both preceded the mainshock. Neither array had the four locations needed to test a correction. [Figure PDF](Wenchuan_Wharton_calibration_records.pdf) · [Wenchuan selection](Wenchuan_nearby_events/aftershock_selection.tsv) · [Wenchuan locations](Wenchuan_nearby_events/locations.tsv) · [Wharton selection](Wharton_nearby_events/aftershock_selection.tsv)

## Applying a transferred correction to mainshock waveforms

Both BP and MUSIC use every accepted mainshock station in the ordinary and corrected runs. Up to 100 of these stations are used to measure the smaller earthquakes. Once their apparent and catalog locations are known, the travel-time model gives a separate correction for every mainshock station. Its value changes across the source grid. The calibration station limit does not cap the mainshock array. Gorkha’s European array qualifies. In Alaska, 34–36 of 36 stations returned data for each of eight aftershocks, but only one event had enough coherent P arrivals to locate. The single 10.3 km offset cannot test a spatial correction. The full preset therefore uses ordinary P times for that array. [Mainshock figures and movies](../station-treatments/README.md#aftershock-slowness-correction) · [Alaskan selection](Gorkha_Alaska/aftershock_selection.tsv) · [European correction table](Gorkha_Europe_transfer_SEBP.tsv) · [Noto correction](Noto_Europe_transfer_SEBP.tsv)

## Reproducing the Maduo calculation

The authors’ three apparent locations and 141 common stations give relative P predictions within 1.2 × 10⁻¹¹ s of their Octave routine on 1,891 source locations. This checks implementation. Independent location accuracy requires a withheld earthquake. [Numerical test](Maduo_parity.tsv) · [Input origins](Maduo_calibrators.tsv) · [Maduo receiver networks](Maduo_networks.tsv) · [Authors’ data and code](https://github.com/lsmeng/MUSICBP/tree/26ca07aa73cc9602a7f7b90737ecee8ca2b1ea5c) · [Print](../../pdfs/validation/sebp/README.pdf)
