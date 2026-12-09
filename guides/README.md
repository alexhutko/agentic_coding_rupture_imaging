# Choose a rupture imaging method

**[Backprojection (BP)](backprojection.md)** follows coherent teleseismic P radiation on successive source maps. Signed third-root stacking (N = 3) emphasizes arrivals shared across the array. The point-source response shows how precisely the motion can be located. Allow about 15–20 s for the cached Vanuatu example. Our Python stack follows the investigator’s Backprojection implementation and the IRIS DMC algorithm. [IRIS DMC software](https://doi.org/10.17611/dp/bp.code.1) · [Koper et al.](https://doi.org/10.1029/2011JB008576)

**[MUSIC](music.md)** locates coherent P radiation from the phase differences across an array. A fixed reference window suppresses apparent source motion as the wave train changes. The peak measures coherence. The Vanuatu example takes about 13–17 s. The Python implementation follows Meng, Bao and Feng’s MATLAB MUSICBP. [Authors’ code](https://github.com/lsmeng/MUSICBP) · [Meng et al., reference windows](https://doi.org/10.5047/eps.2012.05.010)

**[Compressive sensing (CS)](compressive-sensing.md)** fits a small number of simultaneously radiating sources to the P-wave spectra. The smoothing, passband and sparse-source penalty affect how much of the rupture appears. The Tohoku tutorial takes about 35–75 s including BP, MUSIC and the movie. The Python solver follows Jiuxun Yin’s MATLAB CSBP and the complex sparse inversion of Yao and colleagues. [Released source and observations](https://github.com/yinjiuxun/CSBP) · [Yao et al.](https://doi.org/10.1029/2011GL049223) · [Yin, Denolle & Yao](https://doi.org/10.1002/2017JB014265)

**[Multiple centroid moment tensors (multi-CMT)](multi-cmt.md)** estimate when and where seismic moment was released and how the focal mechanism changed. Use long-period, three-component displacement and inspect the fit at withheld stations. Allow about 5–33 s for the shorter reference runs and up to 127 s for nine-hour Sumatra. This independent Python inversion follows the published multiple-centroid and W-phase methods and runs the original Fortran QSSP. [Tsai et al.](https://doi.org/10.1029/2005GL023813) · [Duputel et al.](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera](https://doi.org/10.1016/j.pepi.2017.02.004) · [QSSP](https://doi.org/10.1093/gji/ggx259)

**[W-phase magnitude](wphase.md)** fits a single long-period moment tensor with 20, 30 or 45 minutes of data. The fast and full estimates took a median 4.5 and 4.4 s on one CPU with downloaded records. [Catalog residuals and station coverage](wphase.md)

| Run with figures and movies | Fast | Full | Data needed after origin |
|---|---:|---:|---|
| BP, Vanuatu, 46 stations | 15 s | 20 s | about +15 min |
| MUSIC, same stations | 13 s | 17 s | about +15 min |
| Compare BP, MUSIC and CS, same stations | 31 s | 39 s | about +15 min |
| Tohoku CS tutorial, 148 stations and three methods | 35 s | 75 s | released records, about +17 min for comparable live P data |
| W-phase magnitude, catalog medians on one CPU | 4.5 s | 4.4 s | +20 or +45 min |
| Multi-CMT, Wharton Basin | 5 s | 13 s | +1 h 25 min |
| Multi-CMT, Sumatra, first-hour W phase | 10 s | 33 s | +1 h |
| Multi-CMT, Sumatra, mantle waves | 14 s | 127 s | +9 h 27 min |

The P-wave examples used two CPU cores. Vanuatu starts with raw counts and responses on disk. The Tohoku tutorial starts with the authors’ prepared P records. Multi-CMT uses one core and begins with displacement and Green functions. The data column gives recording time after origin. For historical data add about 5 min to a broad P download or 2½–4 min for long-period records. Full can also search for calibration earthquakes. [Wall times and conditions](../validation/timing/method_wall_time.tsv) · [Full event timings and download measurements](../validation/timing/README.md)

## Install and make a first image

Install Python 3.11 or later, Git and FFmpeg. Multi-CMT also uses gfortran. Use `--no-movie` for figures alone. This checkout downloads the code, maps, catalog and calibrated examples. The full figure archive stays on GitHub.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/alexhutko/agentic_coding_rupture_imaging.git
cd agentic_coding_rupture_imaging
git sparse-checkout set codes map_data catalog examples guides resource_monitoring validation/sebp validation/compressive-sensing validation/multi-cmt
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
run_rupture_imaging --method BP --example
```

The example downloads P seismograms of the 2009 M7.7 Vanuatu earthquake recorded in northeast China. It has routes for 48 geographically distributed sites. In our test, 46 stations supplied data and passed selection. Open Figure 1 for the stations and aligned P arrivals, Figure 2 for the rupture track and Figure 4 for the point-source response. The command prints the output directory. If your system lacks Python's venv package, `virtualenv .venv` also works. [Vanuatu catalog event](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h2g9) · [NECESSArray data](https://doi.org/10.7914/SN/YP_2009)

For a full-resolution comparison, use any of these commands on the same observations. The timing table below also compares the optional fast preset.

```sh
run_rupture_imaging --method BP      --example --preset full
run_rupture_imaging --method MUSIC   --example --preset full
run_rupture_imaging --method compare --example --preset full
```

Compare writes station seismograms, a source map and movie for each of BP, MUSIC and CS, plus a synchronized three-method movie. At event level, Figure 5 compares each method across arrays. The catalog uses full resolution on every array with sufficient accepted P waves. Use `--offline` to work from local observations. [Three-method regional examples](../validation/regional-arrays/README.md) · [Three-method catalog](../catalog_comparisons/README.md) · [Tillicum and Slurm](../TILLICUM.md)

For global moment as well, use `run_rupture_imaging --method compare --all-methods --example --preset full`. The example compares two regional P arrays and a global long-period inversion at Wharton Basin. Use `--band-policy common` to hold the three P bands and station lists fixed, or `--band-policy method` for published or empirically supported passbands. [Six four-method comparisons](../paper/comparisons/README.md) · [Wharton results](../paper/comparisons/Wharton/README.md)

## Choose your earthquake and array

Use a catalog name or USGS ID. The program supplies the origin, magnitude and focal depth. For an earthquake outside the catalog, enter its origin time in UTC, latitude, longitude, depth in km and magnitude. Azimuth is measured clockwise from north at the epicenter. `--azimuth 320 --azimuth-width 20` selects bearings from 300° through 340°. With no bearing specified, the program tries every populated azimuth range at 30°–90° across routed networks and a separate low-frequency global array. The bundled Vanuatu tutorial has one regional roster. Independent searches also try Japan and Korea (JK), Taiwan (TW), the Caribbean (CAR), Southeast Asia (SEA) and West Asia (WA). Use `--array JK`, for example, to inspect only that footprint. Use `--p-band 0.2 0.6` to repeat regional waveform selection and imaging in a different band. [Station maps and five worked earthquakes](../validation/regional-arrays/README.md)

```sh
run_rupture_imaging --method MUSIC --event Palu
run_rupture_imaging --method compare --event usp000g650 --azimuth 320

run_rupture_imaging --method BP --time 2008-05-12T06:28:01.57Z \
  --lat 31.002 --lon 103.322 --depth 19 --mag 7.9 --name Wenchuan \
  --azimuth 320 --azimuth-width 20 --preset full --cpus 2
```

`--array Alaska` selects stations within 1,500 km of central Alaska. `--array EU`, `NA` or `AU` selects a bearing toward that region. Use `--end 120` to end at 120 s after origin. By default, magnitude sets the duration and map extent. `--work` sets the waveform cache and results directory. `--out` names a particular result. [Downloading seismograms from FDSN centers](data-acquisition.md) · [Which Asian arrays have usable data?](asian-arrays.md)

![Broadband stations with verified waveforms last week](figures/available_stations.png)

**Current station availability.** Each station returned a vertical broadband seismogram during the three-day survey at 00 and 12 UTC. The display uses 50 km spacing. Earthquake imaging uses 10 km. Matching crosses mark the centers for Alaska, North America, Europe, East Asia, Australia and South America. [Full map, station list and search details](station-availability.md)

## Choose corrections and weights

Full is the default. The three P methods use the same accepted vertical traces. After signed first-P correlation and SNR screening, we retain the better correlated station when two are within **10 km**. The default trace treatment divides by the early P peak and assigns each station weight **1/(1 + N)**, where N counts other retained stations within **250 km**. A slowness correction is used when a calibration passes the independent location test for that earthquake, array and band. The event settings give the correction actually used. Explicit comparisons with published methods retain the authors’ stated choices.

| Choice | What changes | Compare both choices |
|---|---|---|
| `--corrections none` / `auto` | Use ordinary iasp91 P times or apply an independently tested correction when available. First P is aligned in either case. | [Gorkha maps](../validation/station-treatments/README.md#aftershock-slowness-correction) |
| `--corrections slowness` | Require a slowness table for the specified array. The correction varies across the source grid. | [BP movie](../validation/station-treatments/Gorkha_EU_az315_BP_slowness.mp4) · [MUSIC movie](../validation/station-treatments/Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| `--calibrators prior`, `after` or `both` | Use earlier earthquakes, aftershocks or both to estimate the correction. Use earlier earthquakes for a real-time study. | [Independent location tests](../validation/sebp/README.md) |
| `--trace-policy bp` / `music` | BP divides each trace by its early P peak. The MUSIC authors divide by the standard deviation of the first 30 s. These policies also select density-weighted and equally weighted stations, respectively. Our standard BP and MUSIC comparisons use the BP policy. | [BP maps](../validation/station-treatments/README.md#bp-trace-policy) · [MUSIC maps](../validation/station-treatments/README.md#music-trace-policy) |
| `--station-weights equal` / `density` | Change only the station weights. The MUSIC authors weight stations equally. In the density-weighted BP calculation, each accepted station has weight 1/(1 + N), where N counts the other accepted stations within 250 km. | [BP weights](../validation/station-treatments/README.md#bp-station-weights) · [MUSIC weights](../validation/station-treatments/README.md#station-weights) |
| `--band-policy method` / `common` | In four-method comparisons, use the band appropriate to each P method or hold the band and roster fixed. | [Wharton](../paper/comparisons/Wharton/README.md#four-methods) · [Illapel](../paper/comparisons/Illapel/README.md#four-methods) |

This pair compares the Gorkha European array with and without its published slowness correction. Both commands restrict selection to stations covered by the same table. The first run fetches the data. The second uses the same local records. Each writes to its own directory. The published comparison uses identical P shifts, weights and normalization for all 361 accepted stations.

```sh
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --corrections slowness
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --offline \
  --corrections none --slowness-table validation/sebp/Gorkha_Europe_transfer_SEBP.tsv
```

Add `--matrix` to test both trace normalizations, both weightings and a stricter first-P correlation cutoff on the same records. [Compare maps and movies for each processing choice](../validation/station-treatments/README.md)

The Gorkha table transfers published aftershock picks to the European geometry. In leave-one-out tests the median error fell from 21.7 to 11.8 km, and one of four aftershocks moved farther from its catalog location. An offline run checks the saved earlier earthquakes and aftershocks independently. The event page gives the actual search coverage and the correction used on each array. [Calibration data and limitations](../validation/sebp/README.md) · [Custom station lists, weights and calibration tables](comparing-methods.md)

## Fast and full settings

Both P-wave presets use one-second source maps and fixed MUSIC windows every second. Regional BP evaluates the stack every 0.26 s at a 1 Hz upper corner. Fast uses a 4 km grid and ordinary P times. Full uses a 2 km grid, with a slowness correction where it passes independent location tests. The six-event full comparisons use the same 2 km source grid for BP, MUSIC and CS. Reproductions of a published CS calculation retain the authors’ grid. [BP time-sampling test](../validation/beam-interval/README.md) · [CS presets](compressive-sensing.md)

**Measured elapsed time on two CPU cores.** The first three rows include BP and MUSIC with station and source figures, the point-source response and three movies. The Tohoku row also includes CS. The clock starts with the aligned waveforms on disk. The rows time the same event, array, passband and duration at each grid spacing.

| Event and array | Stations | Time after origin | Fast | Full |
|---|---:|---|---:|---:|
| Gorkha, Alaska | 36 | −10 to 70 s | 11 s | 16 s |
| Wharton Basin, Australia | 64 | −10 to 180 s | 18 s | 29 s |
| Wenchuan, Europe | 634 | −10 to 120 s | 18 s | 42 s |
| 2011-03-11 Tohoku, North America (BP, MUSIC and CS) | 148 | −10 to 174 s | 35 s | 75 s |

Before December 9, 2026 the median mainshock download took **4.7 min** among 230 wide station searches. That is the 280 s time limit itself: most searches were cut off rather than finished, so the time is a limit, not a measured speed. The current rules give each earthquake 280 s of network time per pass and repeat passes until the stations are all requested. [How earthquakes are downloaded](data-acquisition.md) A search for eight Gorkha calibration earthquakes took another 3.2 min with part of the data already on disk. These times vary with the array, data center and host load. [Measured runs](../validation/timing/preset_wall_time.tsv) · [Complete event timings](../validation/timing/README.md)

## Station selection and P alignment

The usable aperture depends on the earthquake and the frequency band. Compare the aligned first arrivals, accepted station coverage and array response before interpreting rupture migration. [Station maps and seismograms](station-selection.md) · [Print guide](../pdfs/guides/README.pdf)
