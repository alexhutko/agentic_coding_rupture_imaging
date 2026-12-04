# Choose a rupture imaging method

**Backprojection (BP, N = 2)** follows bursts of coherent teleseismic P radiation through time. It aligns the seismograms, takes their signed square roots, stacks them and restores the amplitude before measuring beam power. Choose BP for one-second maps of the rupture path and a point-source test of what the array can resolve. Nearby stations can share weight so that a dense cluster has less influence. [BP guide](backprojection.md) · [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576)

**MUSIC** locates the source whose predicted P-wave phases best match the phase differences across the stations. It can separate tightly spaced candidate locations when the records are coherent. The analysis window stays fixed during each spatial scan to suppress apparent source motion, sometimes called *swimming*. MUSIC height measures coherence and has no calibration in slip or seismic moment. [MUSIC guide](music.md) · [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010)

**Compare** runs BP and MUSIC side by side on identical stations, P shifts, polarities, weights, travel times and grid. Use it to see which portions of a rupture path survive a change of method. Both methods can also use **slowness corrections** from independently located aftershocks. These correct the way each station’s predicted P time changes as the source moves. Ordinary runs already align the first P arrivals by multichannel cross-correlation (MCCC). [Aftershock calibration](../validation/sebp/README.md) · [Four published comparisons](../paper/comparisons/README.md)

**Compressive sensing** estimates a sparse distribution of sources that fits the observed complex P-wave spectra. The Tohoku pilot tests two prescribed sources and predicts spectra at withheld stations. Yin’s MATLAB release supplies an independent inversion and aligned Tohoku seismograms. Multiple-CMT inversion is planned. [Project pilot](../validation/compressive-sensing/README.md) · [Published code, matched stations and reference events](../validation/compressive-sensing/author-reference.md)

## Install and make a first image

Install Python 3.11 or later, Git and FFmpeg. Use `--no-movie` for figures alone. This checkout downloads the code, maps, catalog and calibrated examples. The full figure archive stays on GitHub.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/alexhutko/agentic_coding_rupture_imaging.git
cd agentic_coding_rupture_imaging
git sparse-checkout set codes map_data catalog examples guides resource_monitoring validation/sebp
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

## Choose your earthquake and array

Use a catalog name or USGS ID. The program supplies the origin, magnitude and focal depth. For an earthquake outside the catalog, enter its origin time in UTC, latitude, longitude, depth in km and magnitude. Azimuth is measured clockwise from north at the epicenter. `--azimuth 320 --azimuth-width 20` selects bearings from 300° through 340°. With no bearing specified, the program tries every populated azimuth range at 30°–90° across routed networks and a separate low-frequency global array. The bundled Vanuatu tutorial has one regional roster.

```sh
run_rupture_imaging --method MUSIC --event Palu
run_rupture_imaging --method compare --event usp000g650 --azimuth 320

run_rupture_imaging --method BP --time 2008-05-12T06:28:01.57Z \
  --lat 31.002 --lon 103.322 --depth 19 --mag 7.9 --name Wenchuan \
  --azimuth 320 --azimuth-width 20 --preset full --cpus 2
```

`--array Alaska` selects stations within 1,500 km of central Alaska. `--array EU`, `NA` or `AU` selects a bearing toward that region. Use `--end 120` to end at 120 s after origin. By default, magnitude sets the duration and map extent. `--work` sets the waveform cache and results directory. `--out` names a particular result. [Federated waveform acquisition](data-acquisition.md) · [Which Asian arrays have usable data?](asian-arrays.md)

## Choose corrections and weights

| Option | When to use it |
|---|---|
| `--corrections none` | Use ordinary iasp91 P travel times. This is the fast preset. Use it with full resolution for an uncalibrated control. First-P MCCC is applied in both presets. |
| `--corrections auto` (full default) | Look for a tested correction on each array independently. Apply it to both methods on the same stations. The other arrays keep ordinary P times. Each array records the table and the withheld-event evidence in its settings. |
| `--corrections slowness` | Apply an event- and array-specific slowness correction to BP, MUSIC or both. The European Gorkha and Noto examples include tables derived from published aftershock locations. Other cases require a measured `--slowness-table`. |
| `--trace-policy bp` | Normalize at the early P peak and downweight dense clusters. Default for standalone BP. |
| `--trace-policy music` | Normalize by the first 30 s standard deviation and weight stations equally. Default for MUSIC and Compare. |
| `--station-weights equal` or `density` | Override only the weights. With density weighting, each station receives 1/(1 + number of accepted neighbors within 250 km). |

This pair compares the Gorkha European array with and without its published slowness correction. Both commands restrict selection to stations covered by the same table. The first run fetches the data. The second uses the same local records. Each writes to its own directory. In the worked Gorkha test, both used identical shifts, weights and trace divisors for all 362 accepted channels.

```sh
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --corrections slowness
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --offline \
  --corrections none --slowness-table validation/sebp/Gorkha_Europe_transfer_SEBP.tsv
```

Add `--matrix` to test both trace normalizations, both weightings and a stricter first-P correlation cutoff on the same records. [Compare maps and movies for each processing choice](../validation/station-treatments/README.md)

The Gorkha table transfers published aftershock picks to the European geometry. In leave-one-out tests the median error fell from 21.8 to 11.8 km, and one of four aftershocks moved farther from its catalog location. Use an event’s own calibration when available. [Calibration data and limitations](../validation/sebp/README.md) · [Custom station lists, weights and calibration tables](comparing-methods.md)

## Fast and full settings

| Setting | Fast | Full |
|---|---|---|
| Grid spacing at the same search extent | 4 km | 2 km |
| Regional BP, 0.25–1 Hz | Evaluate beam every 0.26 s, report every 1 s | Same |
| MUSIC and Compare | Fixed windows every 2 s, report every 10 s | Fixed windows every 1 s, report every 5 s |
| Aftershock calibration | Ordinary iasp91 travel times for every array | Aftershock correction wherever checked on withheld locations |
| Figures and movies | Station map and P records, source maps, summaries and movies | Same products at finer spatial and temporal sampling |

With 46 stations, 150 s of source time and a 490 km search area, allow **about half a minute** for either paired preset on two cores with cached records. Including the figures and three movies, we measured 34 s fast and 31 s full on a shared host under different loads. A live search for new aftershock records adds time. For the Gorkha Alaska array, eight aftershocks took 3.2 min with some records already cached. The tutorial mainshock download took 7–12 s in two fresh requests. Across 230 wide catalog acquisitions returning new records, median download time was 4.7 min. [Catalog timing measurements](../validation/timing/README.md)

On the Vanuatu 4 km grid, evaluating the regional BP beam every 1.04 s displaced the strongest pulse by 13 km and shifted it by 1 s. The fast preset therefore keeps 0.26 s at the 1 Hz high corner. For native global-network BP at a 0.25 Hz high corner the same frequency-scaled rule gives 1.04 s. [Wenchuan beam-interval tests](../validation/beam-interval/README.md)

## Inspect the first P before interpreting a track

![Same eight Mandalay station seismograms before and after revising first-P selection](../validation/mandalay-selection/Mandalay_Europe_first_P_before_after.png)

**M7.7 Mandalay, Europe.** The bottom panels compare the same eight stations from −5 to +30 s in the same 0.02–1 Hz band. The lowest accepted first-P correlation rose from −0.79 to 0.55. Scatter later in the records persisted. The top panels reproduce the original production displays. [Full-resolution figure and selection details](../validation/mandalay-selection/README.md) · [Palu alignment before and after](../validation/music-reference/palu-mccc/README.md) · [Print guide](../pdfs/guides/README.pdf)
