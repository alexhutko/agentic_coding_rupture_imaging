# Running the rupture imaging programs

Start with one earthquake and one array. The catalog gives the accepted stations, the P seismograms and the peak histories. For a method comparison use the same vertical channels, P shifts, polarities, passband and source grid for every estimator. [Browse the catalog](../catalog_results/README.md) · [Four worked earthquakes](../paper/comparisons/README.md)

## Set up

From the checkout, use Python 3.11 or later and install the package with `python -m pip install -e .`. Install FFmpeg for movies. On the shared processing host use the project environment and prefix each scientific command with the resource guard. For example, reserve two CPUs with `python3 resource_monitoring/resources.py --cpus 2 --ram-gb 6 -- nice -n 10`. Limit BLAS and Numba threads to the reservation. The commands below assume the current directory is the checkout. [Data acquisition](data-acquisition.md) · [Tillicum and Slurm](../TILLICUM.md)

## Run conventional BP

This example selects the Alaskan array for Gorkha and writes the result under `work/gorkha-study`. On the processing host the cached observations are already in `../data/backprojection`. Link them into the example as shown. For a new acquisition, omit the link and the `-prepared` flag. The federated queue queries EarthScope first. [Acquisition settings](data-acquisition.md)

```sh
study=work/gorkha-study
mkdir -p "$study/data"
ln -s "$(realpath ../data/backprojection)" "$study/data/backprojection"
event=2015_04_25_M7.8_Bharatpur_Nepal_us20002926
python codes/run_BP.py -id "$event" -lat 28.2305 -lon 84.7314 -depth 8.22 \
  -time 2015-04-25T06:11:25.95 -mag 7.8 -only-array AK_az035 -nolf \
  -cachedir "$study/data/backprojection" -outdir "$study/results/backprojection" -prepared
```

Open the station map and MCCC-shifted P seismograms before interpreting the rupture map. The point-source response estimates the resolving power of that array. The linear and second-root beams have separate peak histories. [BP guide and figures](backprojection.md) · [First-P review](../validation/mccc-review/README.md)

## Compare the same stations

The following command runs four estimators on the same accepted Gorkha seismograms. The catalog clock, depth, grid, frequency band and polarity are fixed. The conventional spectral beam and MUSIC also share the same Fourier coefficients. On the processing host, `--project ..` reads an existing catalog event directly. Output includes the exact station table, peak coordinates, figures and an MP4. No full time-dependent grid files are written.

```sh
python codes/compare_imaging.py Gorkha AK_az035 --project work/gorkha-study --out work/gorkha-common
python codes/compare_imaging.py Gorkha AK_az035 --project work/gorkha-study --out work/gorkha-bp \
  --trace-policy bp
python codes/compare_imaging.py Gorkha AK_az035 --project work/gorkha-study --out work/gorkha-tests \
  --matrix
```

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

## Run the authors’ MUSIC example

Download the pinned MUSICBP example code and SAC data. Supply the directory containing `PaluAUData` and `movieBP.mat`. The project driver applies its own selection to these records. A separate reference program runs the original MATLAB code in MATLAB or GNU Octave for a numerical comparison. [Authors’ software and data](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Solver comparison](../validation/music-solver/README.md)

```sh
python codes/run_MUSIC.py --event Palu --source /path/to/MUSICBP/code --out work/palu
```

## Apply aftershock slowness corrections

Measure the apparent locations of early aftershock P pulses using the same aperture and passband as the mainshock. Supply those positions alongside independent catalog locations. Three noncollinear events determine an offset and two horizontal gradients at each station. Additional earthquakes allow a withheld-event test. The distributed Maduo example uses its own P table and reference station. [Input tables, units and worked example](../validation/sebp/README.md) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

```sh
python codes/fit_sebp.py --stations validation/sebp/Maduo_stations.tsv \
  --locations validation/sebp/Maduo_calibrators.tsv --depth-km 7.607 \
  --event-id Maduo --array AU --reference-station AU.KORDA..BHZ \
  --travel-table /path/to/Ptimesdepth.mat --out work/Maduo_SEBP.tsv
```

On your own event pass the resulting table to either method with `--sebp-table FILE`. Each row names the event, array and full channel ID. In `compare_imaging.py`, adding `--matrix` also retains the uncorrected control. For standalone BP use `-only-array` if the calibration applies to one array. A catalog event ID here is the complete event directory name.

[Full BP options](../codes/run_BP.py) · [MUSIC guide](music.md) · [Supporting tests](../validation/README.md) · [Print this guide](../pdfs/guides/README.pdf)
