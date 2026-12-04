# Estimate moment release with multiple centroid moment tensors

Use multi-CMT to ask whether successive parts of a rupture released distinguishable amounts of seismic moment or had different focal mechanisms. It fits absolute three-component ground displacement at periods of 100–500 s. With the seismograms and Green functions on disk, the reference runs took about 5–14 s fast and 13–127 s full on one CPU. The record length depends on the phases you want to fit.

**Method and code.** Tsai, Nettles, Ekström and Dziewonski used five centroids for Sumatra–Andaman. Duputel and colleagues fitted two to the 2012 Wharton Basin W phase. Duputel and Rivera used four fault-constrained sources for Kaikōura. This repository independently implements the waveform inversion in Python. It runs Wang and colleagues’ Fortran QSSP for PREM Green functions, uses Numba when sampling those functions, and solves for the moment tensors with SciPy. The source search and station tests are this project’s choices. [Tsai et al. (2005)](https://doi.org/10.1029/2005GL023813) · [Duputel et al. (2012), §5](https://doi.org/10.1016/j.epsl.2012.07.017) · [Duputel & Rivera (2017)](https://doi.org/10.1016/j.pepi.2017.02.004) · [Kanamori & Rivera, W phase](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [Wang et al., QSSP](https://doi.org/10.1093/gji/ggx259) · [QSSP source](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade)

**W phase in these results.** We download the long-period records, remove the instrument response, calculate PREM Green functions with QSSP, and invert the observed displacement for one or more moment tensors. The comparison with Duputel et al. uses their published centroids as an external reference. This is an independent W-phase solution. The inversion uses broadband three-component stations worldwide and chooses by azimuth and usable displacement. P-wave CCC, 10 km thinning and P-array slowness corrections apply only to the BP, MUSIC and CS panels. [Inversion code](../codes/run_multi_cmt.py) · [Observed displacement and station tests](../validation/multi-cmt/README.md)

| Event and fitted arrivals | Fast | Full | Raw data through, after origin |
|---|---:|---:|---|
| 2015 Gorkha, W phase | 5 s | 20 s | +1 h 25 min |
| 2012 Wharton Basin, W phase | 5 s | 13 s | +1 h 25 min |
| 2004 Sumatra, early W phase | 10 s | 33 s | **+1 h** |
| 2004 Sumatra, mantle-wave orbits | 14 s | 127 s | **+9 h 27 min** |

Times include inversion, figures and movie, starting with displacement and Green functions. Reading archived waveforms and responses over the network took another 2½–4 min. For a new source depth, allow roughly 1–3 min to build Green functions. The data column gives the time the waves must be recorded in a live event. Requests begin 20 min before origin. W-phase fits end at each station’s P arrival plus 15 seconds per degree of epicentral distance, usually well before the file ends. The long Sumatra fit ends at +9 h. [Measured timings](../validation/timing/method_wall_time.tsv) · [Eight reference runs](../validation/multi-cmt/runtime.tsv)

## How closely do the results follow the papers?

![Centroids and moment-rate histories from the Wharton, Kaikōura and Sumatra benchmarks](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.png)

**Literature comparison.** Squares mark published locations. Beachballs give our fitted mechanisms and the labels give centroid time. The lower panels show absolute seismic moment rate. Each earthquake has its own moment scale. [Vector figure](../validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.pdf)

| Earthquake | Paper | This inversion | What survives the comparison |
|---|---:|---:|---|
| [Wharton Basin](../validation/multi-cmt/events/Wharton/README.md) | 2 | 2 of 3 tested | The later source lies to the west-southwest. Separation is 63 s and 303 km here, versus 70 s and 209 km in the paper. Our early source has 51% of the moment, versus about 68% in the paper. |
| [Kaikōura](../validation/multi-cmt/events/Kaikoura/README.md) | 4 | 1 of 4 | Long-period displacement favors a dominant source to the northeast. The authors also used mapped faults and 3-D Green functions. The four individual mechanisms are unresolved in our free search. |
| [Sumatra–Andaman](../validation/multi-cmt/events/Sumatra/README.md) | 5 | 3 of 5 on nine hours | Both progress northward. Our model ends near 272 s and recovers 4.08 × 10²² N m. The paper follows moment release to 490 s and gives 1.17 × 10²³ N m. |

Yue and Lay fitted seven Wenchuan subevents using broadband body waves and a 300 km search along the fault. On our 100–450 s records, testing all seven orders still selected two. The seven-source model fits one independent station group better but requires strongly cancelling moments. At Tohoku the five-source search selected three. The two late centroids were only 2 s apart and moved 251 and 579 km when the stations changed. Their separation into two physical ruptures is poorly constrained. [Yue & Lay (2020), Fig. 4 and Table S1](https://doi.org/10.1029/2019JB018601) · [Source-count tests](../validation/multi-cmt/source-tests/README.md#can-wenchuan-resolve-seven-sources)

## Run an earthquake

Install Python, FFmpeg and gfortran. Start with Wharton Basin to see an event where the independent stations favor two sources. The first command downloads public records and builds Green functions. The second pair shows how to choose the shorter or longer Sumatra record. Use separate output directories when changing a setting. [Installation](README.md#install-and-make-a-first-image)

```sh
run_rupture_imaging --method multi-cmt --example --preset full
run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window first-hour
run_rupture_imaging --method multi-cmt --event Sumatra --preset full --cmt-window event
```

Fast tests one and two centroids at one depth. Full varies initial locations and half durations, tests depth and damping, and repeats the preferred search on disjoint stations. Full normally tries up to five centroids, with three at Wharton and four at Kaikōura for the literature tests. Use `--max-sources N` to choose the highest order in either preset, for example `--max-sources 7` for a seven-subevent test. Use `--cmt-greens PATH` to share a Green-function bank across earthquakes. Use `--cmt-records FILE` for an exact replay of published displacement. [Inversion](../codes/cmt_inversion.py) · [Wharton records and response metadata](../validation/multi-cmt/events/Wharton/README.md#data-and-reproduction)

**One hour or nine?** The first-hour option cuts the raw seismograms before removing instrument response. In the Sumatra test, the first hour selected four free centroids, totaling 7.12 × 10²² N m. The last location moved 1,131 km on separate stations. At the same seven new stations, the early model fit the W phase better, while the nine-hour model fit the later mantle waves better. Use the early result for a preliminary moment estimate. The northern endpoint of this rupture is poorly constrained in both fits. [Waveforms, mechanisms and same-station predictions](../validation/multi-cmt/source-tests/README.md#how-much-record-does-sumatra-need)

## Read a solution

Open the station map and displacement fits first. Compare the amplitude and phase on all three components at the withheld stations. The beachball shows each fitted deviatoric tensor in lower-hemisphere projection. Its area scales with scalar moment on the static maps and with moment rate at each movie second. A dagger marks a centroid whose position changes substantially when the stations change. The integral of each triangular source pulse gives its seismic moment in N m. A rupture movie frame does not imply one-second resolving power. [Wharton seismograms](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.png) · [Wharton movie](../validation/multi-cmt/events/Wharton/Wharton_moment_release.mp4)

For each trial source we vary location, time or half duration and solve jointly for five independent deviatoric tensor components. Stations with signal at least twice pre-P noise are divided by azimuth among fitting, model selection and a final test. Adding a centroid must lower residual energy on the selection stations by at least 5%, with limits on very small and cancelling moments. The independent station predictions and the separate-station location test answer different questions. A lower waveform error can accompany a poorly determined mechanism or position. [Centroids and tensors](../validation/multi-cmt/events/Tohoku/centroids.tsv) · [Source counts and prediction errors](../validation/multi-cmt/events/Tohoku/models.tsv) · [Station sensitivity](../validation/multi-cmt/events/Tohoku/station_sensitivity.tsv)

![Long-period station distribution and observed and predicted Wharton displacement](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.png)

**2012-04-11 M8.6 Wharton Basin.** The map shows which stations determined the tensors and which stations tested them. The seismograms compare observed with predicted displacement. Agreement in phase and amplitude at the withheld stations supports the two episodes. Their moment partition and absolute positions differ from the published solution. [Full-size figure](../validation/multi-cmt/events/Wharton/Wharton_stations_and_displacement.pdf) · [New-station predictions](../validation/multi-cmt/events/Wharton/new_station_predictions.tsv)

## Compare with P-wave radiation

```sh
run_rupture_imaging --method compare --all-methods --event Wharton --preset full
run_rupture_imaging --method compare --all-methods --event Wharton --preset full --band-policy common
```

These runs compare BP, MUSIC and CS on both reference arrays with global moment release. All panels use the same origin and geographic coordinates. The default uses literature and array-specific bands. Choose the common band to hold waveform selection fixed across the three P methods. The six reference earthquakes are Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. [Four-method figures and movies](../paper/comparisons/README.md) · [All method guides](README.md) · [Print guide](../pdfs/guides/multi-cmt.pdf)
