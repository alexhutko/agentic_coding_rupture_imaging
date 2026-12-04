# Choose a rupture imaging method

**Backprojection (BP, N = 2)** follows bursts of coherent teleseismic P radiation through time. It aligns the seismograms, takes their signed square roots, stacks them and restores the amplitude before measuring beam power. Choose BP for one-second maps of the rupture path and a point-source test of what the array can resolve. Nearby stations can share weight so that a dense cluster has less influence. [BP guide](backprojection.md) · [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576)

**MUSIC** locates the source whose predicted P-wave phases best match the phase differences across the stations. It can separate tightly spaced candidate locations when the records are coherent. The analysis window stays fixed during each spatial scan to suppress apparent source motion, sometimes called *swimming*. MUSIC height measures coherence and has no calibration in slip or seismic moment. [MUSIC guide](music.md) · [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010)

**Compare** runs BP and MUSIC side by side on identical stations, P shifts, polarities, weights, travel times and grid. Use it to see which portions of a rupture path survive a change of method. Both methods can also use **slowness corrections** from independently located nearby earthquakes. These correct the way each station’s predicted P time changes as the source moves. Ordinary runs already align the first P arrivals by multichannel cross-correlation (MCCC). [Aftershock calibration](../validation/sebp/README.md) · [Six published comparisons](../paper/comparisons/README.md)

**Compressive sensing (CS)** estimates a sparse distribution of P-wave sources from the station spectra. Choose it to follow compact radiation and compare its timing and migration with second-root BP and MUSIC. The Tohoku tutorial starts with the authors’ released seismograms. [Run CS](compressive-sensing.md) · [Six earthquakes, twelve arrays](../validation/compressive-sensing/README.md)

**Multiple centroid moment tensors (multi-CMT)** fit absolute long-period displacement at stations around the source. Choose this method to estimate the moment and mechanism of distinct episodes. A second set of stations tests whether an added centroid improves prediction. Use `--method compare --all-methods` to see the P-wave paths and moment centroids together. [Multi-CMT guide](multi-cmt.md) · [Compare all four methods](../paper/comparisons/README.md#four-methods-on-six-earthquakes)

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

Run any of the three choices on the same observations. Each line includes the settings for a complete run.

```sh
run_rupture_imaging --method BP      --example --preset fast
run_rupture_imaging --method MUSIC   --example --preset fast
run_rupture_imaging --method compare --example --preset fast

run_rupture_imaging --method BP      --example --preset full
run_rupture_imaging --method MUSIC   --example --preset full
run_rupture_imaging --method compare --example --preset full
```

For every accepted array, Compare writes the P records, source maps, separate BP and MUSIC summary and resolution figures, and three movies covering BP, MUSIC and both side by side. At event level, the station map and Figure 5 compare the arrays. The catalog uses `--trace-policy bp` for both methods and both presets. Use `--offline` to reuse local observations. On sermeq, prefix a two-core run with `nice -n 10 python3 resource_monitoring/resources.py --cpus 2 --ram-gb 6 --` and give the imaging command `--cpus 2`. [Paired catalog](../paired_results/README.md) · [Tillicum and Slurm](../TILLICUM.md)

For all four methods on both reference arrays plus the global displacement, run `run_rupture_imaging --method compare --all-methods --example --preset fast`. The example is the 2012 Wharton Basin mainshock. Change `fast` to `full` for the finer P grid and additional centroid tests. [Wharton results](../paper/comparisons/Wharton/README.md)

## Choose your earthquake and array

Use a catalog name or USGS ID. The program supplies the origin, magnitude and focal depth. For an earthquake outside the catalog, enter its origin time in UTC, latitude, longitude, depth in km and magnitude. Azimuth is measured clockwise from north at the epicenter. `--azimuth 320 --azimuth-width 20` selects bearings from 300° through 340°. With no bearing specified, the program tries every populated azimuth range at 30°–90° across routed networks and a separate low-frequency global array. The bundled Vanuatu tutorial has one regional roster.

```sh
run_rupture_imaging --method MUSIC --event Palu
run_rupture_imaging --method compare --event usp000g650 --azimuth 320

run_rupture_imaging --method BP --time 2008-05-12T06:28:01.57Z \
  --lat 31.002 --lon 103.322 --depth 19 --mag 7.9 --name Wenchuan \
  --azimuth 320 --azimuth-width 20 --preset full --cpus 2
```

`--array Alaska` selects stations within 1,500 km of central Alaska. `--array EU`, `NA` or `AU` selects a bearing toward that region. Use `--end 120` to end at 120 s after origin. By default, magnitude sets the duration and map extent. `--work` sets the waveform cache and results directory. `--out` names a particular result. [Downloading seismograms from FDSN centers](data-acquisition.md) · [Which Asian arrays have usable data?](asian-arrays.md)

## Choose corrections and weights

| Option | When to use it |
|---|---|
| `--corrections none` | Use ordinary iasp91 P travel times. This is the fast preset. Use it with full resolution for an uncalibrated control. First-P MCCC is applied in both presets. |
| `--corrections auto` (full default) | Look for a tested correction on each array independently. Apply it to both methods on the same stations. The other arrays keep ordinary P times. Each array records the table and the withheld-event evidence in its settings. |
| `--corrections slowness` | Apply an event- and array-specific slowness correction to BP, MUSIC or both. The European Gorkha and Noto examples include tables derived from published aftershock locations. Other cases require a measured `--slowness-table`. |
| `--calibrators prior`, `after` or `both` | Select the time range for full-preset calibration events. Use prior for a real-time image. |
| `--trace-policy bp` | Normalize at the early P peak and downweight dense clusters. Default for standalone BP. |
| `--trace-policy music` | Normalize by the first 30 s standard deviation and weight stations equally. Default for MUSIC and Compare. |
| `--station-weights equal` or `density` | Override only the weights. With density weighting, each station receives 1/(1 + number of accepted neighbors within 250 km). |

This pair compares the Gorkha European array with and without its published slowness correction. Both commands restrict selection to stations covered by the same table. The first run fetches the data. The second uses the same local records. Each writes to its own directory. The published comparison uses identical P shifts, weights and normalization for all 361 accepted stations.

```sh
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --corrections slowness
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --offline \
  --corrections none --slowness-table validation/sebp/Gorkha_Europe_transfer_SEBP.tsv
```

Add `--matrix` to test both trace normalizations, both weightings and a stricter first-P correlation cutoff on the same records. [Compare maps and movies for each processing choice](../validation/station-treatments/README.md)

The Gorkha table transfers published aftershock picks to the European geometry. In leave-one-out tests the median error fell from 21.8 to 11.8 km, and one of four aftershocks moved farther from its catalog location. Use an event’s own calibration when available. [Calibration data and limitations](../validation/sebp/README.md) · [Custom station lists, weights and calibration tables](comparing-methods.md)

## Fast and full settings

Both paired presets use one-second source maps and fixed MUSIC windows every second. Regional BP evaluates the stack every 0.26 s at a 1 Hz upper corner. Fast uses a 4 km grid and ordinary P times. Full uses a 2 km grid, with a slowness correction where it passes independent location tests. CS uses 8 and 4 km grids. [BP time-sampling test](../validation/beam-interval/README.md) · [CS presets](compressive-sensing.md)

**Measured elapsed time on two CPU cores.** Both paired methods, station and source figures, the point-source response and three movies are included. The clock starts with the aligned waveforms on disk. The rows time the same event, array, passband and duration at each grid spacing.

| Event and array | Stations | Time after origin | Fast | Full |
|---|---:|---|---:|---:|
| Gorkha, Alaska | 36 | −10 to 70 s | 11 s | 16 s |
| Wharton Basin, Australia | 64 | −10 to 180 s | 18 s | 29 s |
| Wenchuan, Europe | 634 | −10 to 120 s | 18 s | 42 s |
| Tohoku, North America (CS, BP and MUSIC) | 148 | −10 to 174 s | 46 s | 60 s |

The median mainshock download took **4.7 min** among 230 wide station searches that returned new records. A search for eight Gorkha calibration earthquakes took another 3.2 min with part of the data already on disk. These times vary with the array, data center and host load. [Measured runs](../validation/timing/preset_wall_time.tsv) · [Complete event timings](../validation/timing/README.md)

## Inspect the first P before interpreting a track

![Same eight Mandalay station seismograms before and after revising first-P selection](../validation/mandalay-selection/Mandalay_Europe_first_P_before_after.png)

**M7.7 Mandalay, Europe.** The bottom panels compare the same eight stations from −5 to +30 s in the same 0.02–1 Hz band. The lowest accepted first-P correlation rose from −0.79 to 0.55. Scatter later in the records persisted. The top panels reproduce the original production displays. [Full-resolution figure and selection details](../validation/mandalay-selection/README.md) · [Palu alignment before and after](../validation/music-reference/palu-mccc/README.md) · [Print guide](../pdfs/guides/README.pdf)
