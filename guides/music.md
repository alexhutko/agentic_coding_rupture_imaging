# MUSIC subspace imaging

**Question:** Which trial source locations have the same interstation phases as the coherent P-wave signal? For a moving time window and frequency band, assemble station spectra. Average suitable snapshots or tapers to estimate the station covariance matrix. Split its eigenvectors into signal and noise subspaces. At each grid point compare the predicted phase pattern (steering vector) with the noise subspace. An unusually small projection gives a high MUSIC pseudospectrum. Show the chosen rank, window length, frequency band and array; a normalized pseudospectrum has no moment or energy units. [Meng, Inbal & Ampuero, Tohoku](https://doi.org/10.1029/2011GL048118) · [Authors' software and example data](https://zenodo.org/records/12706948)

## From input to interpretation

Use compatible stations from the conventional backprojection where possible. Check response, timing, polarity and noise. Preserve aperture. Phase errors and closely spaced correlated receivers can both distort the subspace. Examine the covariance eigenvalue spectrum and the number of independently averaged snapshots. A short window can isolate a burst while providing too little information to determine the signal rank.

Map the peak and competing lobes for a plausible range of ranks around the selected one. Repeat with adjacent bands, window shifts and omitted azimuth sectors. Inject a point source and then two nearby sources at relevant SNR and process both as observations. A narrow numerical peak warrants a location precision only if the tests actually recover it. Compare the independent-array track and its distance–time slope with the authors' Tohoku and Palu examples. Quote the component of distance used and uncertainty before interpreting supershear. [Bao et al., Palu](https://doi.org/10.1038/s41561-018-0297-z)

![Illustrative MUSIC peaks and covariance eigenspectra](figures/music.png)

**Reading the figure.** The clean example has a marked drop after the second eigenvalue; the colored locations also land near the synthetic sources. The low-trust spectrum has no clear break, and the inferred positions shift. Inspect rank and window perturbations before interpreting an extra branch. A convincing eigengap alone cannot validate a source location. [Common axes and synthetic example](comparisons.md)

## Observed Palu example

![Palu MUSIC estimates and point-source response](figures/music-palu-rupture.png)

Run `python run_MUSIC.py palu --cpus 4`. In the authors’ Palu example, two bright frames overlapped the published reference track and had a median separation of about 5 km. Two frames leave the rest of the rupture poorly checked. Vary the signal subspace with `--rank 2`, inspect competing peaks and compare positions with the conventional beam before interpreting a secondary burst. [Palu reference comparison](../validation/palu-reference.csv)

In a rank sweep on the same waveforms, ranks 1, 2 and 3 all put Palu's strongest frame at 0 s. All three shared only three bright frames, and their maxima differed by up to one 5 km grid step on those frames. At Tohoku the strongest frame moved between 0 and 8 s. Across the 20 common bright frames, 90% of locations were within 40 km of rank 1. These differences measure rank sensitivity. Independent reference agreement is a separate test. Bright frames reached at least 15% of each run’s peak in the origin-time analysis window. [Rank and penalty measurements](../validation/spectral-sensitivity.csv)

## Stations and waveforms for Palu

The station map and record section show the 61 P records used in the covariance calculation. The shared array lets you compare differences in the MUSIC and backprojection images on the same waveforms. Open the same files, `figures/stations.png` and `figures/waveforms.png`, in any method result. [Palu station roster](figures/music-palu-stations.csv)

![Palu station locations and epicenter for music](figures/music-palu-stations.png)

![Observed Palu waveforms for music](figures/music-palu-waveforms.png)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 14–41 / 6–18 / 5–14 | 2–8 GiB | 1–4 GiB | 25–100 MiB |

These are unmeasured estimates for one primary run with cached inputs. An N-station complex covariance matrix has N² elements; dense eigendecomposition grows about as N³ per frequency/window. A longer earthquake needs more windows. Frequency bins, stored spectra, ranks and simultaneous processes control memory. Count the holdout and parameter sweeps separately. [Resource assumptions](comparisons.md)
