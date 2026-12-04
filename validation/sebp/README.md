# Aftershock calibration of P travel times

**What moves in the mainshock image?** Several independently located aftershocks sample the source region. At each station we fit a constant P arrival-time residual and its eastward and northward gradients. We apply those corrections to the predicted arrivals at every mainshock grid point and recompute BP and MUSIC. Two bursts at opposite ends of a rupture can therefore move by different distances and in different directions. The full preset requires at least four usable calibrators and tests each in turn as a withheld event. Fast uses the original P travel times. [Correction applied during imaging](../../codes/sebp.py) · [Gorkha and Noto tests](#withholding-published-locations)

A biased travel-time surface can displace a coherent P source. Slowness-enhanced BP (SEBP) uses earthquakes with independent locations to estimate that bias across the source region. A fitted table can be supplied to the linear beam, signed Nth-root beam, conventional spectral beam and MUSIC. Each row specifies one event, array and vertical channel. [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034) · [UCLA workshop and original software](https://github.com/lsmeng/MUSICBP/tree/26ca07aa73cc9602a7f7b90737ecee8ca2b1ea5c) · [Run the option](../../guides/README.md#choose-corrections-and-weights)

The **fast** preset always uses ordinary P travel times. The **full** preset checks each array for calibration at its analysis band. BP and MUSIC use the same correction and keep the same stations. For automatic use we require coefficients for every retained channel and at least four independently cataloged earthquakes that can each be left out in turn. The median epicentral error must fall, a majority of the withheld locations must improve, and the solutions must lie inside the search area. These are catalog selection criteria. The estimates below show the size of the change as well as the number of earthquakes. The per-array settings identify the evidence and the table used. [Preset guide](../../guides/README.md#choose-corrections-and-weights)

## Reproducing the Maduo calculation

We used the authors' apparent and catalog positions for three Maduo aftershocks, their P travel-time table and 141 stations present in all four records. The reference station was AU.KORDA..BHZ and the source depth was 7.607 km. The offset, north gradient and east gradient from the Python fit agree with the original GNU Octave run to within 2.8 × 10⁻¹³ in their respective units. Across 1,891 trial locations the largest discrepancy in relative steering delay was 1.2 × 10⁻¹¹ s. Three aftershocks determine exactly three coefficients per station. None is available as an independent check once the three are fitted. [Fit inputs](Maduo_calibrators.tsv) · [Station coordinates](Maduo_stations.tsv) · [Recording networks](Maduo_networks.tsv) · [Usable correction table](Maduo_SEBP.tsv) · [Numerical check](Maduo_parity.tsv) · [Authors’ waveform archives](https://github.com/lsmeng/MUSICBP/tree/26ca07aa73cc9602a7f7b90737ecee8ca2b1ea5c)

To repeat the numerical comparison, put the two pinned ZIP archives in one directory and run

```sh
python codes/check_sebp_workshop.py /path/to/workshop-archives work/Maduo-check
```

This executes the original calibration routine in GNU Octave and compares it with the Python result. In the tab-separated correction file, the offset is in seconds and north/east gradients in s/km. At each grid point measure north and east offsets **toward the calibration center**, multiply by the gradients and add the intercept. Subtract that residual from the 1-D travel time and restore the original array mean. The relative phases carry the location correction. The one-dimensional mean sets the source clock. [Fitting program](../../codes/fit_sebp.py) · [Application to a source grid](../../codes/sebp.py)

## Withholding published locations

For Gorkha and Noto we withheld one published European-array apparent location at a time. The remaining location pairs determined the slowness correction. We converted the withheld apparent location into relative model P times on the project's European mainshock geometry, searched for the corrected position, then measured its distance from the catalog epicenter. This tests the spatial extrapolation of published BP picks. Aftershock seismograms were not remeasured. The Noto sequence includes a May 2023 foreshock. Both trials use the mainshock depth throughout. The four mainshock comparisons use uncalibrated travel times. [Gorkha supplementary Table S1](https://doi.org/10.1002/2015GL067034) · [Noto supplementary Table S2C](https://yunjunz.github.io/files/Xu-2024-NotoEQ-supp.pdf#page=39) · [Noto data archive](https://doi.org/10.5281/zenodo.12786109)

| Array geometry | Withheld locations | Median offset before | Median offset after | Locations improved |
|---|---:|---:|---:|---:|
| Gorkha, Europe | 4 | 21.75 km | 11.78 km | 3 of 4 |
| Noto, Europe | 7 | 2.84 km | 2.14 km | 4 of 7 |

The Gorkha M5.5 location moved from 25.2 to 33.4 km from its catalog epicenter when withheld. One Noto location improved from 20.9 to 10.3 km. A reduction in median error alone gives little assurance about a single extrapolated mainshock pulse. [Gorkha predictions](Gorkha_Europe_withheld.tsv) · [Noto predictions](Noto_Europe_withheld.tsv) · [Fan and Shearer (2017)](https://doi.org/10.1002/2017JB014495)

```sh
python codes/check_sebp_holdouts.py validation/sebp/Gorkha_Europe_calibrators.tsv \
  validation/sebp/Gorkha_Europe_stations.tsv work/Gorkha_withheld.tsv --depth-km 8.22
```

## Measuring new aftershock records in the full preset

Automatic calibration excludes aftershocks whose catalog depth lies above the iasp91 surface. For example, a Denali aftershock has a reported depth of −0.2 km. The calibration assessment records the exclusion and proceeds with the other nearby events.

On a large array the aftershock locations are measured on a geographically distributed subset of the mainshock stations. The apparent and catalog locations give a modeled correction at each station in the full mainshock roster. The withheld test uses the actual aftershock P arrivals on the measurement subset. The two mainshock images then use the same full roster.

The full run searches the reviewed USGS catalog from two hours to 90 days after the mainshock for M5.0–6.2 earthquakes at similar depths. The epicentral search radius scales with mainshock magnitude from 90 to 550 km. It tries up to eight spatially distributed candidates and up to 72 stations spread across each mainshock array. Each candidate has its own federated search, waveform control, response removal and first-P check. We subtract the mainshock station statics from the measured aftershock P delays. Every withheld location is then estimated from its measured relative times, at its catalog depth, without using that earthquake in the calibration fit. Compare the location errors with the catalog uncertainties, especially near the edge of the aftershock distribution. [USGS catalog service](https://earthquake.usgs.gov/fdsnws/event/1/) · [Measurement and relocation code](../../codes/calibrate_aftershocks.py) · [Travel-time correction method](https://doi.org/10.1002/2015GL067034)

**Gorkha, Alaska array.** Between 34 and 36 of the 36 mainshock stations returned waveforms for each of eight aftershocks. Only one aftershock gave enough coherent first-P arrivals to locate. Its 28 stations put it 10.3 km from the catalog epicenter, which has a reported horizontal uncertainty of 7.5 km. One earthquake cannot constrain and test the two horizontal slowness gradients. This array keeps ordinary P times in full, while the European array can use the published calibration. [Eight origins](Gorkha_Alaska/candidate_origins.tsv) · [Station counts after every selection step](Gorkha_Alaska/aftershock_selection.tsv) · [Measured relative times](Gorkha_Alaska/us100029rn_P.tsv) · [Location](Gorkha_Alaska/locations.tsv)

## Applying a transferred correction to mainshock waveforms

On the 362 Gorkha European mainshock records, automatic table selection reproduced the explicit-table location and height at all 15 source times for both second-root BP and MUSIC. [Calibrated BP and MUSIC figures and movies](../station-treatments/README.md#aftershock-slowness-correction)

We applied these fitted tables to our recorded European-array mainshock seismograms for Gorkha (362 stations) and Noto (524). Every estimator was run twice, with identical records and either ordinary iasp91 times or the transferred corrections. At interior times above 5% in both runs, median MUSIC peak displacements were 19.3 km at Gorkha (10 times) and 8.2 km at Noto (9 times). The corresponding linear-BP displacements were 16.1 and 20.0 km. These shifts measure sensitivity to the supplied correction. Without independent mainshock pulse locations they cannot establish which image is more accurate. The Noto response archive includes multiple matching response entries for some channels. Both runs use the same corrected waveforms. [Paired locations for all four methods](mainshock_calibration_transfer.tsv) · [Gorkha correction table](Gorkha_Europe_transfer_SEBP.tsv) · [Noto correction table](Noto_Europe_transfer_SEBP.tsv)

[Gorkha location pairs](Gorkha_Europe_calibrators.tsv) · [Noto location pairs](Noto_Europe_calibrators.tsv) · [Noto European geometry](Noto_Europe_stations.tsv) · [Gorkha network credits](../../catalog_results/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/README.md) · [Noto network credits](../../catalog_results/2024/2024_01_01_M7.5_Noto_Peninsula_Japan_us6000m0xl/README.md) · [Print](../../pdfs/validation/sebp/README.pdf)
