# Backprojection

**Question:** Where and when did the rupture radiate coherent short-period P waves toward an array? Start with the IRIS/EarthScope backprojection workflow. For each trial source position, shift the traces by the predicted relative travel times, align the initial arrivals and stack. A moving maximum describes coherent radiation in that passband. Express its location in km and source time in seconds. Relative beam power is a proxy for the radiated signal in the chosen band. [EarthScope implementation](https://github.com/iris-edu/backprojection) · [Koper et al., Maule](https://doi.org/10.1029/2011JB008576) · [Yin & Denolle, interpretation](https://doi.org/10.1093/gji/ggz048)

## Inspect and select the array

1. Identify distinct physical sites. Multiple channels, locations or file segments at one site do not add aperture. Check response epoch, clipping, gaps, orientation and phase identity. Start with a physically coherent virtual array and frequency band.
2. Before spatial thinning, compute each trace's band-limited RMS P-to-prearrival-noise ratio in equal-duration windows. Avoid prior arrivals and the filter transient. Use multichannel cross-correlation (MCCC) of the first coherent feature, usually within the first 20 s. Solve pairwise lags for station corrections with a common time reference. Inspect median pair correlation, timing residuals, outliers and connectivity. Reject or flag unusable traces with reasons. Test thresholds on reference events and record the settings. [VanDecar & Crosson](https://doi.org/10.1785/BSSA0800010150)
3. Preserve azimuth, distance and aperture when selecting nested subsets. Add stations from poorly sampled directions before adding close neighbors from a dense patch. Optionally weight by inverse local site density, bound the weights, then normalize within each array. Check weighted and unweighted solutions. A fixed interstation distance is an optional experiment.
4. Start with the linear stack and a sign-preserving square-root stack (N=2), applying the matching inverse power after stacking. Compare arrays separately, then combine when their timing and polarity are compatible. Publish raw and aligned record sections, station map, time and distance of strong bursts, and the same-geometry point-source array response function (ARF).

## How many stations?

Treat 50 and 100 as convenient comparison points. Keep a good smaller array; use hundreds or the entire eligible network when they improve results. Prioritize M7.5+ events spanning dense and sparse geometries. At fixed band, grid, alignment and window, try nested sets such as 25, 50, 75, 100, 150, 200, 300, then larger sets and all eligible stations. Include full-array runs even when adjacent small sets look similar. Log station geometry, effective count for weighted stacks, runtime, ARF width along both axes, strongest sidelobe relative to the main peak, burst location/time repeatability and independent-array agreement. Compare costs for QC, imaging and rendering separately; all-pairs MCCC can dominate at large counts.

Choose the smallest set that reproduces features resolved by the full array within measured uncertainty. As a starting decision rule, look for peak shifts smaller than half a measured ARF width and one time window, with no reproducible extra burst or improvement in sidelobes beyond station-resampling variability across at least two increases. Test whole-sector omissions as well as resampled stations. Report a range for each array, event class and band. If extra stations resolve a real feature, narrow the footprint, reduce a rival lobe, or stabilize a long M7.5+ event, keep them. If the comparison never stabilizes, publish the full usable array and the uncertainty.

An inventory of the authors' public Palu and Tohoku examples gives 70 and 118 SAC files, respectively. Counting distinct network–station IDs gives 68 and 105 **before** SNR/MCCC checks. An inventory count alone cannot measure a plateau. Include denser datasets in the benchmark before adopting any numeric default. [Pinned example data tree](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code)

![Illustrative backprojection maps and point-source responses](figures/backprojection.png)

**Reading the figure.** In the clean illustration, a narrow point-source response supports following three separated radiation bursts. In the low-trust example a competing lobe approaches the main peak. A track along that lobe can mimic rupture propagation. Reprocess a simulated pulse through the identical filter, grid, time window, alignment, weights and stack. Repeat with another array before interpreting migration or quoting a speed. The projections and synthetic example conventions are shared across the four guides. [Comparison conventions](comparisons.md)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 9–27 / 4–12 / 3–9 | 1–4 GiB | 0.5–2 GiB | 25–100 MiB |

These are unmeasured estimates for cached inputs and one main array/configuration. Runtime grows with stations × grid cells × time windows; ARFs, extra arrays, bands and density sweeps add passes. Long events can expand both the grid and time range. [Resource assumptions](comparisons.md)
