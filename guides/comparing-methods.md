# Comparing methods and station choices

This guide is for people who want to change one choice at a time and see what it does to the image. For a first image, start with the [main guide](README.md).

## Compare the same stations

These commands image the Gorkha earthquake from Europe, centered on azimuth 315°:

```sh
run_rupture_imaging --method compare --event Gorkha --azimuth 315
run_rupture_imaging --method compare --event Gorkha --azimuth 315 --offline --trace-policy bp
run_rupture_imaging --method compare --event Gorkha --azimuth 315 --offline --matrix
```

1. The first makes BP, MUSIC and CS images, and downloads the seismograms.
2. The second scales and weights the traces as in our BP for all three methods. `--offline` uses the seismograms already on your disk.
3. The third repeats the images with five different station treatments.

Each command writes to its own folder. The station tables list every channel with its polarity, time shift, scale and weight.

The program `codes/compare_imaging.py` has more options. It works on an array that is already aligned:

| Option | What it changes |
|---|---|
| `--trace-policy music` | Divides each trace by its standard deviation from 0 to 30 s, and weights all stations equally, as the MUSIC authors do |
| `--trace-policy bp` | Divides each trace by the largest value of its early P, and gives dense clusters less weight |
| `--normalization peak` or `std` | Changes only the scaling of the traces |
| `--station-weights equal` or `density` | Changes only the weights. With `density`, the weight is 1/(1 + N), where N is the number of other accepted stations within 250 km. `--weight-radius-km` changes the 250 km. [Spacing tests](../validation/station-spacing/README.md) |
| `--weight-file weights.tsv` | Uses your own weights. The file has two columns, `station` and `weight`, separated by tabs, in any order. Every station needs a positive weight. |
| `--station-list list.tsv` | Uses only the stations in this list |
| `--min-ccc 0.85` | Also requires this first-P correlation |
| `--matrix` | Tries both scalings with both weightings, then repeats with a correlation of at least 0.85. If you give a slowness correction, it adds a corrected image. |
| `--step`, `--ref-step`, `--window` | Time between maps, spacing of the time windows, and their length, in seconds. Normally 5, 1 and 10 s. |
| `--end`, `--bounds W E S N` | The last second, and the edges of the map in km from the epicenter (west and south are negative). Use the same edges when you compare arrays. |
| `--no-media` | Writes tables only, without figures or movies |

**Station names** are complete channel names, such as `AU.KORDA..BHZ`. The two dots together mean that the location code is empty. To make your own weights, copy the `station` and `weight` columns from a published station table and change the numbers. [How weights act in third-root stacks](../paper/supporting-information.md#station-influence)

**To change the dots on published maps**, you do not need to repeat the imaging. This draws both Wenchuan arrays again, with dots above 10% of the maximum and rings above 25%:

```sh
python codes/plot_peak_thresholds.py paper/comparisons --event Wenchuan \
  --threshold 0.10 --ring-threshold 0.25 --out work/dot-maps
```

## Reading the movies

Each movie starts and ends with a map summed over the whole rupture. In between, every frame is **one second later in the earthquake**. The playing speed on your screen is not real time.

Neighboring frames share most of their data, because each uses a window several seconds long. In multi-CMT movies, the frames show a long-period source model every second. They do not show detail at that time scale. [Number of frames checked in each movie](../validation/timing/movie_sampling.tsv)

## Run MUSIC for a catalog earthquake

```sh
run_rupture_imaging --method MUSIC --event Palu
```

This downloads the seismograms, lines up the first P and makes the images and a movie. Add `--preset full` for the 2 km grid. [How our MUSIC compares with the authors' program](../validation/music-solver/README.md) · [Authors' program and data](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

## Apply aftershock slowness corrections

P travel times to each station change slightly across the source region. Nearby earthquakes with known locations can measure this. You need:

- At least **three** earthquakes that are not in a line. This gives each station one time offset and two horizontal gradients.
- More than three, if you want to test the correction by leaving one out.
- First-P times measured with the same stations and frequency band as the mainshock.

The example below is for the Maduo earthquake, with Australian stations:

```sh
python codes/fit_sebp.py --stations validation/sebp/Maduo_stations.tsv \
  --locations validation/sebp/Maduo_calibrators.tsv --depth-km 7.607 \
  --event-id Maduo --array AU --reference-station AU.KORDA..BHZ \
  --travel-table /path/to/Ptimesdepth.mat --out work/Maduo_SEBP.tsv
```

Then give the resulting table to BP or MUSIC with `--sebp-table FILE`. In the table, the earthquake name is the full folder name. If the correction is for one array only, add `-only-array` to BP. With `--matrix`, `compare_imaging.py` also keeps the uncorrected image. [Tables, units and a worked example](../validation/sebp/README.md) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034)

## Where the bands differ

In the catalog, all three P-wave methods use one frequency band and one station list for each array. The comparison of six reference earthquakes also shows each method in its own best band, with focal mechanisms. [Catalog](../catalog_comparisons/README.md) · [Six earthquakes](../paper/comparisons/README.md)

A blank CS map at some second means that CS found no source strong enough. Tables then have no CS position for that second.

[All BP options](../codes/run_BP.py) · [MUSIC guide](music.md) · [Tests behind these choices](../validation/README.md) · [Credits](../REFERENCES.md) · [Print this guide](../pdfs/guides/comparing-methods.pdf)
