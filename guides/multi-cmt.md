# Estimate moment release with multiple centroids

Choose multi-CMT when you want the moment, mechanism, location and time of one or more subevents. It fits absolute three-component displacement at periods of 100–500 s. Use second-root BP, MUSIC and compressive sensing to follow shorter bursts of coherent P radiation. All four can be plotted on the same maps and origin clock. [Six four-method comparisons](../paper/comparisons/README.md) · [Eight multi-CMT earthquakes](../validation/multi-cmt/README.md)

## Run a first earthquake

Install the project, FFmpeg and a Fortran compiler (`gfortran`). These commands use the 2012 M8.6 Wharton Basin mainshock. The first run downloads public long-period seismograms, instrument responses and QSSP. Subsequent runs reuse the records and PREM Green functions in `work/`. [Installation](README.md#install-and-make-a-first-image) · [QSSP](https://github.com/pyrocko/fomosto-qssp2017/tree/0b663dcf78ebd451e2c2fb754aaf3879d4901ade)

```sh
run_rupture_imaging --method multi-cmt --example --preset fast
run_rupture_imaging --method multi-cmt --event Wharton --preset full
```

**Fast** tests one and two centroids at one assumed depth. **Full** tries more starting locations, varies source duration, checks other depths and damping, and repeats the location search with separate stations. To reproduce the published sample exactly, give either command `--cmt-records validation/multi-cmt/events/Wharton/Wharton_displacement.npz`. Supply `--cmt-greens /path/to/PREM` to share Green functions across runs. Use `--offline` once the required files are local. Choose another catalog event with `--event`, or give `--time`, `--lat`, `--lon`, `--depth`, `--mag` and `--name`. [Wharton files and figures](../validation/multi-cmt/events/Wharton/README.md)

| Earthquake | Fast | Full |
|---|---:|---:|
| Gorkha | 4.5 s | 8.5 s |
| Wenchuan | 5.4 s | 8.0 s |
| Wharton Basin | 5.2 s | 13.1 s |
| Sumatra–Andaman, nine-hour records | — | 127 s |

These are one-CPU wall times from prepared displacement and Green functions through the figures and movie. A separate download took 2.5–3.9 min and 13–30 MB per earthquake. Allow about 1–3 min to build each new depth and about 17 MB per depth for ordinary windows or 36 MB for nine-hour windows. The reference inversions ran within a 3 GB RAM reservation. [Times for all eight events](../validation/multi-cmt/runtime.tsv)

## Compare with P-wave radiation

```sh
run_rupture_imaging --method compare --all-methods --event Wharton --preset fast
run_rupture_imaging --method compare --all-methods --event Wenchuan --preset full
```

These commands recalculate the three P-wave images on both reference arrays and fit the global long-period records. The output has individual method figures and movies, a common eight-panel figure and its movie. For a quick redraw of a downloaded result, use `run_rupture_imaging --method compare --all-methods --event Wenchuan --from-results .` from a checkout containing the validation tables. The six choices are Tohoku, Illapel, Gorkha, Wharton, Wenchuan and Maule. [Wenchuan results](../paper/comparisons/Wenchuan/README.md)

## Read the output

Open the station map and seismograms first. Check amplitudes and phase on all three components, especially at the poorest-fitting independent station. On the centroid map, beachball area scales with scalar moment. The area under each triangular moment-rate pulse equals that source’s moment in N m. Each movie frame advances the fitted source function by one second. Its resolving power comes from much longer-period waves. A dagger marks a centroid whose position moves substantially when the station set changes. The station test measures sensitivity. It provides no formal confidence interval. [Wharton, two supported episodes](../validation/multi-cmt/events/Wharton/README.md) · [Tohoku, poorly located second centroid](../validation/multi-cmt/events/Tohoku/README.md)

Each trial specifies a horizontal position, centroid time, half duration and depth. Five independent components of the deviatoric moment tensor are solved jointly for all trial sources. Positive axes are up, south and east. QSSP supplies the three-component Green functions in isotropic, self-gravitating PREM. Observed and synthetic displacement receive the same bandpass. Most runs fit from P to P + 15 seconds per degree of epicentral distance. The Kaikōura benchmark includes the first surface waves. Sumatra includes mantle-wave orbits to nine hours. Long-period stations retain their amplitudes and absolute times. [W-phase inversion](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · [Forward calculation](../codes/cmt_greens.py) · [Inversion](../codes/cmt_inversion.py)

The inversion keeps records with signal at least twice pre-P noise. A noisier station can receive down to one-third of the weight of a quiet station. The same factor multiplies all three components. Stations distributed in azimuth are assigned to fitting (60%), model selection (20%) and testing (20%). An extra centroid must reduce selection-set residual energy by at least 5% and pass checks on very small or mutually cancelling moments. Use `--max-sources 3` to test up to three. Inspect `models.tsv` for alternatives, `centroids.tsv` for locations and tensors, and `station_sensitivity.tsv` for location changes. Separate newly downloaded stations provide a further test on each reference event. [Independent predictions](../validation/multi-cmt/README.md#eight-earthquakes) · [Print guide](../pdfs/guides/multi-cmt.pdf)
