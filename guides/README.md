# Choose a rupture imaging method

These programs make images of where and when a large earthquake radiated P waves, and estimate how much seismic moment it released. You need a computer with Python. You do not need to write any code.

| Method | What it shows | Guide |
|---|---|---|
| **Backprojection (BP)** | Where P waves that are coherent across an array came from, second by second | [BP guide](backprojection.md) |
| **BP smearing removed** (new) | The BP sources, with the smearing of the array taken out by a deconvolution | [Guide](deconvolution.md) · [Compared with the others](../validation/bp-smearing-removed/README.md) |
| **MUSIC** | The same, from the phase differences between stations. Often sharper, but its peak height says nothing about slip or moment. | [MUSIC guide](music.md) |
| **Compressive sensing (CS)** | A few compact sources that together explain the P-wave spectra | [CS guide](compressive-sensing.md) |
| **Multiple centroid moment tensors (multi-CMT)** | When and where seismic moment was released, and with what mechanism, from long-period waves | [Multi-CMT guide](multi-cmt.md) |
| **W-phase magnitude** | One moment tensor and Mw from the first 20, 30 or 45 minutes of long-period data | [W-phase guide](wphase.md) |

**If you are new to this, start with BP.** Then compare it with MUSIC and CS on the same seismograms. An image that all three agree on, from more than one array, is the most trustworthy.

| Then | Guide |
|---|---|
| Can the image be trusted? | [Grades A to D](grades.md) |
| Which earthquakes are treated differently, and what can mislead? | [What was set by hand](special-cases.md) |
| How are several arrays combined? | [Combined arrays](combined-arrays.md) |
| W phase or multi-CMT? | [One source, two, or several](multi-cmt.md#one-source-two-or-several) |
| How soon after an earthquake? | [Timing of results](../validation/timing/after-origin.md) |

## Words used in these guides

| Word | Meaning here |
|---|---|
| Array | A group of stations in one direction from the earthquake, imaged together. Usually stations of many networks on one continent. |
| Correlation (CCC) | Normalized cross-correlation coefficient, from −1 to 1. Here usually between one station's first P and the stack of the other stations. |
| MCCC | Multichannel cross-correlation, the method of VanDecar and Crosson (1990) for relative arrival times |
| Third-root stack (N = 3) | A stack of the cube roots of the traces, with signs kept, then cubed. It favors arrivals seen at most stations. |
| Array response function (ARF), or point-source response | The BP image of a synthetic point source, made with the same stations and weights. It shows how much of an image's width comes from the array itself. On BP maps, the red oval is its contour at 25% of its peak. |
| Slowness correction (SEBP) | A correction to P travel times that varies across the source region, measured from nearby earthquakes of known location |
| Fast and full | Two ready-made groups of settings. Fast uses a 4 km source grid. Full uses 2 km and, where it passes a test, a slowness correction. |
| Data center | An organization that delivers seismograms, such as EarthScope |

## How long does it take?

For a new earthquake, the first images can be ready after about 30 minutes, and the W-phase magnitude after 35. [Each step, by magnitude](../validation/timing/after-origin.md) The table below gives computing times for small examples.

| Run with figures and movies | Fast | Full | Data needed after origin |
|---|---:|---:|---|
| BP, Vanuatu, 46 stations | 15 s | 20 s | about +15 min |
| MUSIC, same stations | 13 s | 17 s | about +15 min |
| Compare BP, MUSIC and CS, same stations | 31 s | 39 s | about +15 min |
| Tohoku CS tutorial, 148 stations and three methods | 35 s | 75 s | released records, about +17 min for comparable live P data |
| W-phase magnitude, catalog medians on one CPU | 5.1 s | 5.4 s | +20 or +45 min |
| Multi-CMT, M7.7 Mandalay | 16 s | 44 s | +1 h 30 min |
| Multi-CMT, M8.6 Wharton Basin | 10 s | 2 min | +1 h 30 min |

The last column is how long you must wait after an earthquake for the waves you need to arrive. The other columns are computing time.

- The P-wave examples used two processor cores, multi-CMT three, and the W phase one.
- The times start with the seismograms already on your disk. Downloading adds about 5 minutes for P waves, or 2½–4 minutes for long-period records.
- Full can also look for nearby earthquakes to measure a slowness correction, which takes longer.

[How the times were measured](../validation/timing/README.md)

## Install and make a first image

You need Python 3.11 or later, Git, and FFmpeg for the movies. Multi-CMT also needs gfortran. Copy these lines into a terminal. They download the programs, maps and examples, but not the large archive of figures.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/alexhutko/agentic_coding_rupture_imaging.git
cd agentic_coding_rupture_imaging
git sparse-checkout set codes map_data catalog examples guides resource_monitoring validation/sebp validation/compressive-sensing validation/multi-cmt
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
run_rupture_imaging --method BP --example
```

This makes an image of the 2009 M7.7 Vanuatu earthquake from stations in northeast China. The program asks for 48 stations. In a test, 46 had usable data. When it finishes it prints the name of the folder with the results. Look at the figures in this order:

1. **Figure 1:** the stations and their aligned P waves. Do the first arrivals line up?
2. **Figure 2:** the path of the rupture.
3. **Figure 4:** the array response function (ARF). How wide would a single point look?

If the `venv` line fails, `virtualenv .venv` does the same thing. Add `--no-movie` to skip the movies. [Vanuatu earthquake](https://earthquake.usgs.gov/earthquakes/eventpage/usp000h2g9) · [NECESSArray data](https://doi.org/10.7914/SN/YP_2009)

These commands image the same seismograms with BP, with MUSIC, or with all three P-wave methods, at full resolution:

```sh
run_rupture_imaging --method BP      --example --preset full
run_rupture_imaging --method MUSIC   --example --preset full
run_rupture_imaging --method compare --example --preset full
```

`compare` makes a source map and a movie for each method, and a movie with all three side by side. Add `--offline` to use only seismograms already on your disk. [Three-method regional examples](../validation/regional-arrays/README.md) · [Three-method catalog](../catalog_comparisons/README.md) · [Running on the UW Tillicum computer](../TILLICUM.md)

To include the long-period moment release, use:

```sh
run_rupture_imaging --method compare --all-methods --example --preset full
```

This example compares two P-wave arrays with a global long-period inversion for the Wharton Basin earthquake. `--band-policy common` uses one frequency band and one station list for all three P-wave methods. `--band-policy method` uses the band that suits each method best. [Six four-method comparisons](../paper/comparisons/README.md) · [Wharton results](../paper/comparisons/Wharton/README.md)

## Choose your earthquake and array

**An earthquake in the catalog:** give its name or USGS ID. The program knows the origin time, magnitude and depth.

**Any other earthquake:** give the origin time (UTC), latitude, longitude, depth in km and magnitude.

**The array:** give the azimuth from the earthquake to the stations, in degrees clockwise from north. `--azimuth 320 --azimuth-width 20` takes stations from 300° to 340°. If you give no azimuth, the program tries every direction that has enough stations at 30°–90°, and also a global array at lower frequency.

```sh
run_rupture_imaging --method MUSIC --event Palu
run_rupture_imaging --method compare --event usp000g650 --azimuth 320

run_rupture_imaging --method BP --time 2008-05-12T06:28:01.57Z \
  --lat 31.002 --lon 103.322 --depth 19 --mag 7.9 --name Wenchuan \
  --azimuth 320 --azimuth-width 20 --preset full --cpus 2
```

| To do this | Add |
|---|---|
| Use stations within 1,500 km of central Alaska | `--array Alaska` |
| Use stations toward Europe, North America or Australia | `--array EU`, `NA` or `AU` |
| Use one region only | `--array JK` (Japan and Korea), `TW` (Taiwan), `CAR` (Caribbean), `SEA` (Southeast Asia) or `WA` (West Asia) |
| Stop 120 s after the origin time | `--end 120` (otherwise the magnitude sets the length and the map size) |
| Change the frequency band, here to 0.2–0.6 Hz | `--p-band 0.2 0.6` |
| Choose the folder for seismograms and results | `--work FOLDER` |
| Choose the folder for this result | `--out FOLDER` |

[How seismograms are downloaded](data-acquisition.md) · [Which Asian arrays have usable data?](asian-arrays.md) · [Station maps and five worked earthquakes](../validation/regional-arrays/README.md)

![Broadband stations with verified waveforms last week](figures/available_stations.png)

**Stations that returned data last week.** Each triangle is a broadband station that returned a vertical seismogram in a three-day check at 00 and 12 UTC. The map shows one station per 50 km so that it stays readable. Earthquake images use stations as close as 10 km. The crosses mark the centers of Alaska, North America, Europe, East Asia, Australia and South America. [Full map and station list](station-availability.md)

## Choose corrections and weights

Full is the default. All three P-wave methods then treat the data in the same way:

1. The first P of each station must stand above the noise and correlate with the stack of evenly spread stations, at least 100 km apart.
2. Where two stations are within **10 km**, the one with the better correlation is kept.
3. Each trace is divided by its early P peak.
4. Stations in dense clusters count for less. The weight is **1/(1 + N)**, where N is the number of other stations within **250 km**.
5. A slowness correction is used only if it passed a location test for that earthquake, array and frequency band. The results say which correction was used.

A comparison with a published study uses its authors' choices instead. You can change these choices:

| Choice | What changes | Compare both choices |
|---|---|---|
| `--corrections none` / `auto` | Use ordinary iasp91 P times or apply an independently tested correction when available. First P is aligned in either case. | [Gorkha maps](../validation/station-treatments/README.md#aftershock-slowness-correction) |
| `--corrections slowness` | Require a slowness table for the specified array. The correction varies across the source grid. | [BP movie](../validation/station-treatments/Gorkha_EU_az315_BP_slowness.mp4) · [MUSIC movie](../validation/station-treatments/Tohoku/Tohoku_NA_az040_MUSIC_slowness.mp4) |
| `--calibrators prior`, `after` or `both` | Use earlier earthquakes, aftershocks or both to estimate the correction. Use earlier earthquakes for a real-time study. | [Independent location tests](../validation/sebp/README.md) |
| `--trace-policy bp` / `music` | BP divides each trace by its early P peak. The MUSIC authors divide by the standard deviation of the first 30 s. The first also gives stations in dense clusters less weight; the second weights all stations equally. The standard BP and MUSIC comparisons use the BP policy. | [BP maps](../validation/station-treatments/README.md) · [MUSIC maps](../validation/station-treatments/README.md) |
| `--station-weights equal` / `density` | Change only the station weights. The MUSIC authors weight stations equally. In the density-weighted BP calculation, each accepted station has weight 1/(1 + N), where N counts the other accepted stations within 250 km. | [BP weights](../validation/station-treatments/README.md) · [MUSIC weights](../validation/station-treatments/README.md#station-weights) |
| `--band-policy method` / `common` | In four-method comparisons, use the band appropriate to each P method or use one band and one station list for all. | [Wharton](../paper/comparisons/Wharton/README.md#four-methods) · [Illapel](../paper/comparisons/Illapel/README.md#four-methods) |

**Example: what does the slowness correction change?** These two commands image the 2015 Gorkha earthquake from Europe, with and without its correction. Both use the same stations, and each writes to its own folder. The second uses the seismograms that the first one downloaded. The comparison published here uses the same P shifts, weights and scaling at all 361 stations.

```sh
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --corrections slowness
run_rupture_imaging --method compare --preset full --event Gorkha --azimuth 315 --offline \
  --corrections none --slowness-table validation/sebp/Gorkha_Europe_transfer_SEBP.tsv
```

Add `--matrix` to repeat an image with both ways of scaling the traces, both ways of weighting stations, and a stricter correlation limit. [Maps and movies for each choice](../validation/station-treatments/README.md)

The Gorkha correction comes from published aftershock picks. It was tested by leaving out one aftershock at a time and locating it with the others. The median location error fell from 21.7 to 11.8 km, but one of the four aftershocks moved farther from its catalog location. [Calibration data and limitations](../validation/sebp/README.md) · [Your own station lists, weights and corrections](comparing-methods.md)

## Fast and full settings

| | Fast | Full |
|---|---|---|
| Source grid spacing | 4 km | 2 km |
| P travel times | iasp91 | iasp91, with a slowness correction where it passes the location tests |
| Maps | One per second | One per second |

With an upper frequency of 1 Hz, regional BP forms a stack every 0.26 s. [Why 0.26 s is enough](../validation/beam-interval/README.md) · [CS settings](compressive-sensing.md)

**Measured time on two processor cores**, starting with aligned seismograms on disk. The first three rows are BP and MUSIC with all figures and three movies. The Tohoku row also includes CS.

| Event and array | Stations | Time after origin | Fast | Full |
|---|---:|---|---:|---:|
| Gorkha, Alaska | 36 | −10 to 70 s | 11 s | 16 s |
| Wharton Basin, Australia | 64 | −10 to 180 s | 18 s | 29 s |
| Wenchuan, Europe | 634 | −10 to 120 s | 18 s | 42 s |
| 2011-03-11 Tohoku, North America (BP, MUSIC and CS) | 148 | −10 to 174 s | 35 s | 75 s |

**Downloading:** each earthquake gets up to 280 s of downloading at a time, and continues in further rounds until its stations have all been asked for. [How earthquakes are downloaded](data-acquisition.md). A search for eight earthquakes to calibrate Gorkha took another 3.2 minutes, with part of the data already on disk. These times depend on the array, the data centers and how busy the computer is. [Time spent at each stage](../validation/timing/README.md)

## Station selection and P alignment

Before you interpret a rupture path, look at three things: whether the first P waves line up, where the accepted stations are, and how wide the array response function (ARF) is. [Station maps and seismograms](station-selection.md) · [Print this guide](../pdfs/guides/README.pdf)

## Credits for the methods

- **BP:** the Python program here follows the investigator's Backprojection program and the IRIS DMC algorithm. [IRIS DMC software](https://doi.org/10.17611/dp/bp.code.1) · [Koper et al.](https://doi.org/10.1029/2011JB008576)
- **MUSIC:** follows the MATLAB program MUSICBP of Meng, Bao and Feng. [Authors' code](https://github.com/lsmeng/MUSICBP) · [Meng et al., reference windows](https://doi.org/10.5047/eps.2012.05.010)
- **CS:** follows Jiuxun Yin's MATLAB program CSBP and the method of Yao and colleagues. [Released source and observations](https://github.com/yinjiuxun/CSBP) · [Yao et al.](https://doi.org/10.1029/2011GL049223) · [Yin, Denolle & Yao](https://doi.org/10.1002/2017JB014265)
- **Multi-CMT:** a Python inversion written for this project, following published multiple-centroid and W-phase methods, with Green functions from the original Fortran program QSSP. [Tsai et al.](https://doi.org/10.1029/2005GL023813) · [Duputel et al.](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera](https://doi.org/10.1016/j.pepi.2017.02.004) · [QSSP](https://doi.org/10.1093/gji/ggx259)
