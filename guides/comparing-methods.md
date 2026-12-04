# Station controls and reproducible method comparisons

Start with the [first-run guide](README.md) for a new earthquake. The commands below show how to compare additional station treatments and reproduce the published arrays.

A Vanuatu three-method run with 46 stations took 31 s fast and 39 s full on two CPU cores, plus about 15 min of recordings after origin. The real-time recording window and a historical download measure different parts of a run. [Timings for all methods](README.md#choose-a-rupture-imaging-method) · [Published method and software credits](../REFERENCES.md)

## Compare the same stations

Start with any catalog earthquake or supply its hypocenter. These commands image Gorkha on a European array centered at azimuth 315°. The first uses equal station weights. The second changes the weighting and amplitude normalization for the three P methods. The third repeats the five station treatments on the same local observations. Each writes its own results.

```sh
run_rupture_imaging --method compare --event Gorkha --azimuth 315
run_rupture_imaging --method compare --event Gorkha --azimuth 315 --offline --trace-policy bp
run_rupture_imaging --method compare --event Gorkha --azimuth 315 --offline --matrix
```

The master command accepts the trace policy, station weights, matrix and slowness options. For additional controls over an existing aligned array, the lower-level `codes/compare_imaging.py` accepts the following options. The station tables record every channel, polarity, weight, delay and trace divisor.

| Option | What it changes |
|---|---|
| `--trace-policy music` | Divide by the standard deviation from 0–30 s and weight stations equally. Default for paired runs and standalone MUSIC. |
| `--trace-policy bp` | Divide by the largest absolute sample in the early P window and use inverse station density. Default for standalone BP. |
| `--normalization peak` or `std` | Change the trace divisor alone. The station table gives the measured divisor and time window. |
| `--station-weights equal` or `density` | Change weights alone. For density, count other accepted stations within `--weight-radius-km` (250 km by default) and use 1/(1 + count). [Spacing tests](../validation/station-spacing/README.md) |
| `--weight-file weights.tsv` | Supply tab-separated columns `station` and `weight`. Give each retained full channel ID one positive weight. Row order is immaterial. |
| `--station-list roster.tsv`, `--min-ccc 0.85` | In the paired driver, restrict all methods to named stations or apply the same additional signed first-P CCC cutoff. Use the `station` column from a published station table, including empty location codes. |
| `--matrix` | Compare the four normalization and weighting combinations, then repeat with CCC ≥ 0.85. A supplied slowness table adds a corrected comparison. |
| `--step`, `--ref-step`, `--window` | Set the reported source-time interval, spacing of fixed spectral windows and window duration in seconds. Paired defaults are 5, 1 and 10 s. |
| `--end`, `--bounds W E S N` | Set the last second and the signed grid limits in km relative to the epicenter. Use identical bounds for both arrays. |
| `--no-media` | Write the numerical comparison only. |

For example, `--trace-policy music --station-weights density` changes only station weighting. To supply your own table, copy the `station` and `weight` columns of the **common** trial from the published station table. Adapt the positive weights as needed. A full ID such as `AU.KORDA..BHZ` includes the empty location field. The same normalizations and weighting flags work in all three drivers. [Station influence and Nth-root stacking](../paper/supporting-information.md#station-influence)

To change the dots on the published maps, use the peak tables already in the checkout. This example redraws both Wenchuan arrays, showing peaks above 10% and ringing those above 25%.

```sh
python codes/plot_peak_thresholds.py paper/comparisons --event Wenchuan \
  --threshold 0.10 --ring-threshold 0.25 --out work/dot-maps
```

## Reading the movies

Every frame between the opening and closing integrated maps advances one second of earthquake source time. Neighboring frames share samples from the same P-wave window. MP4 playback speed determines how fast the movie plays on screen. The published catalog, reference examples and treatment comparisons have been checked against their numerical times and encoded frame counts. The 4 December check covered all 10,166 movies at the published revision, including the new long-period results. Multi-CMT frames evaluate a long-period source model at one-second intervals. [Movie counts and checked revision](../validation/timing/movie_sampling.tsv)

## Run MUSIC for a catalog earthquake

This retrieves public waveforms for Palu and aligns the first P before imaging. Both presets make a movie. Add `--preset full` for the 2 km grid. The separately archived comparison with Meng, Bao and Feng’s original MATLAB code documents the solver validation. [Authors’ software and data](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Solver comparison](../validation/music-solver/README.md)

```sh
run_rupture_imaging --method MUSIC --event Palu
```

## Apply aftershock slowness corrections

Locate the first P arrivals from earlier nearby earthquakes, aftershocks, or both, using the mainshock stations and passband. Supply those positions alongside independent catalog locations. Three noncollinear events determine an offset and two horizontal gradients at each station. Additional earthquakes allow a withheld-event test. The distributed Maduo example uses its own P table and reference station. [Input tables, units and worked example](../validation/sebp/README.md) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

```sh
python codes/fit_sebp.py --stations validation/sebp/Maduo_stations.tsv \
  --locations validation/sebp/Maduo_calibrators.tsv --depth-km 7.607 \
  --event-id Maduo --array AU --reference-station AU.KORDA..BHZ \
  --travel-table /path/to/Ptimesdepth.mat --out work/Maduo_SEBP.tsv
```

On your own event pass the resulting table to either method with `--sebp-table FILE`. Each row names the event, array and full channel ID. In `compare_imaging.py`, adding `--matrix` also retains the uncorrected control. For standalone BP use `-only-array` if the calibration applies to one array. A catalog event ID here is the complete event directory name.

[Full BP options](../codes/run_BP.py) · [MUSIC guide](music.md) · [Supporting tests](../validation/README.md) · [Print this guide](../pdfs/guides/comparing-methods.pdf)

In the three-method catalog, each source map uses one common P band and station set. A blank CS time slice means that the sparse inversion found no source at that penalty. Table entries for location and method separation are missing at such times. The six-event reference comparison also shows method-specific passbands and focal mechanisms. [Catalog](../catalog_comparisons/README.md) · [Six-event comparison and common-band controls](../paper/comparisons/README.md)
