# Compressive sensing

**Question:** Can a few radiating locations explain the observed array wavefield in this band? Form a dictionary whose columns predict the phase pattern for each candidate source. Fit the observed complex data with a sparse vector of source coefficients. A typical objective combines the squared data residual with a penalty proportional to the sum of the coefficient magnitudes. Increasing the penalty suppresses weak or competing sources. Record the dictionary normalization; coefficient magnitudes depend on it. [Yao et al., Tohoku frequency-dependent rupture](https://doi.org/10.1029/2011GL049223) · [Yin, Denolle & Yao, Illapel](https://doi.org/10.1002/2017JB014265)

## From input to interpretation

Start with aligned, response-checked P waves from independently useful directions, and reserve stations or an azimuth sector for prediction. For each selected band and window, compute travel-time steering terms on the common spatial grid. Normalize dictionary columns consistently, select a penalty using noise or validation data and log solver convergence. Retain the observed, fitted and held-out waveforms or spectra alongside the sparse maps.

Inject known single and paired bursts into realistic noise and repeat across neighboring penalties and shifted grids. A fine grid can contain nearly indistinguishable columns. Alternation between neighbors can be a single unresolved burst. Estimate spatial resolution from recovery tests and report clusters at that scale. Assess predictions on an untouched set if another subset was used to select the penalty. Compare stable timing and migration with the Tohoku and Illapel studies in matching frequency bands.

![Illustrative sparse burst locations and validation errors](figures/compressive-sensing.png)

**Reading the figure.** In the clean example the low held-out error persists across a range of penalties, with small location offsets. In the low-trust example training error is small at weak penalties while held-out error stays high. Isolated spikes there have little predictive support. Report sensitivity to penalty, noise, grid offset and station subset with each claimed secondary burst. [Common axes and synthetic example](comparisons.md)

## Observed Palu example

![Palu sparse radiation estimates and point-source response](figures/compressive-sensing-palu-rupture.png)

Run `python run_CS.py palu --cpus 4`. The 61-site result used 0.5–1.5 Hz waveforms and the default penalty of 0.22 times the maximum group correlation. The weighted prediction at withheld sites explained 9% of energy over five windows, and some bright peaks reached the grid edge. The 90th-percentile relative primal–dual objective gap was 0.137. An isolated bright patch is too sensitive to fit quality to support a rupture-speed estimate here. The run, including QC cache reads, figures and movies, took 17.1 s on four CPUs with 261 MiB peak Python RSS and 0.45 MiB of products. A rerun with `--penalty` permits independent parameter checks.

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 23–80 / 10–35 / 8–28 | 4–16 GiB | 2–8 GiB | 25–140 MiB |

These are unmeasured estimates for cached inputs and one primary run. A dense complex128 matrix for 200 stations and 50,000 trial locations uses about 160 MB per frequency before solver copies. Chunking frequencies or grid blocks can control peak memory. Wider search areas, more windows, slow convergence, grid offsets and a long penalty sweep increase wall time. [Resource assumptions](comparisons.md)
