# Backprojection

**Question:** Where and when did the rupture radiate coherent short-period P waves toward an array? Start with the IRIS/EarthScope backprojection workflow. For each trial source position, shift the traces by the predicted relative travel times, align the initial arrivals and stack. A moving maximum describes coherent radiation in that passband. Express its location in km and source time in seconds. Relative beam power is a proxy for the radiated signal in the chosen band. [EarthScope implementation](https://github.com/iris-edu/backprojection) · [Koper et al., Maule](https://doi.org/10.1029/2011JB008576) · [Yin & Denolle, interpretation](https://doi.org/10.1093/gji/ggz048)

The current reference audit gives the before/after Sumatra receiver maps, the measured scan times, and time-matched comparisons with the EarthScope Palu and Tohoku products. The Tohoku absolute peak location remains unresolved. [Reference audit](backprojection-audit.md) · [Print copy](../pdf/guides/backprojection-audit.pdf)

## Inspect and select the array

1. Identify distinct physical sites. Multiple channels, locations or file segments at one site do not add aperture. Check response epoch, clipping, gaps, orientation and phase identity. Start with a physically coherent virtual array and frequency band.
2. Before spatial thinning, compute each trace's band-limited RMS P-to-prearrival-noise ratio in equal-duration windows. Avoid prior arrivals and the filter transient. Use multichannel cross-correlation (MCCC) of the first coherent feature, usually within the first 20 s. Solve pairwise lags for station corrections with a common time reference. Inspect median pair correlation, timing residuals, outliers and connectivity. Reject or flag unusable traces with reasons. Test thresholds on reference events and record the settings. [VanDecar & Crosson](https://doi.org/10.1785/BSSA0800010150)
3. Preserve azimuth, distance and aperture when selecting nested subsets. Add stations from poorly sampled directions before adding close neighbors from a dense patch. Optionally weight by inverse local site density, bound the weights, then normalize within each array. Check weighted and unweighted solutions. A fixed interstation distance is an optional experiment.
4. Start with the linear stack and a sign-preserving square-root stack (N=2), applying the matching inverse power after stacking. Compare arrays separately, then combine when their timing and polarity are compatible. Publish raw and aligned record sections, station map, time and distance of strong bursts, and the same-geometry point-source array response function (ARF).

## Station search for the next reference run

The published local Palu and Tohoku examples used fixed station lists supplied with the source data. The first Tohoku worldwide BHZ/HHZ inventory and observed GSN trial are recorded in the reference audit. Independent regional waveform comparisons and polarity review remain open.

Search all azimuths within 30°–90° of the epicenter for both BHZ and HHZ. Tie every channel to its station epoch. Where both channels are available, compare coverage, noise and onset coherence, then count the physical station once. Form groups by azimuth from source to receiver. Stations on opposite sides of north can be neighbors. An isolated country boundary or a coastline has no bearing on whether a station's P waveform aligns with its neighbors. Evaluate the available swaths separately, including Alaska and western North America where the distance and coherence permit.

Attempt the event-epoch GSN as an additional array across azimuths. Use the archived GSN passband for comparison. Long-period P waveforms can have opposite first motions across the focal sphere. Check channel orientation and the signed P onset against several coherent stations before applying a relative polarity correction. Preserve original traces, record the sign and evidence for each change, and compare the corrected and original-sign stacks and array responses. A larger beam by itself does not establish that a reversal was warranted.

### What EarthScope recorded at Palu and Tohoku

EarthScope's peak tables use **0.05–0.25 Hz for GSN** and **0.25–1.0 Hz for the regional arrays** in both cases. At Palu the GSN summary shows one dominant peak near the epicenter at **18 s**. The Australian array peaks at **9 s** and shows a later peak farther south. The existing local Australian-array result peaks at **2 s** using 0.5–1.5 Hz. The passbands, station rosters and temporal smoothing must be matched before interpreting the discrepancy. At Tohoku, the archived GSN peaks at **86 s** and North America at **106 s**. The peak table records each published maximum's time and location, including the different positions returned by different arrays. [EarthScope Palu products](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/) · [EarthScope Tohoku products](https://data.earthscope.org/archive/seismology/products/back_projections/events/2011/es-dp-bp_eseid-3279407/) · [Eight archived peak measurements and source files](../validation/earthscope-bp-peaks.csv)

## How many stations?

Treat 50 and 100 as convenient comparison points. Keep a good smaller array; use hundreds or the entire eligible network when they improve results. Prioritize M7.5+ events spanning dense and sparse geometries. At fixed band, grid, alignment and window, try nested sets such as 25, 50, 75, 100, 150, 200, 300, then larger sets and all eligible stations. Include full-array runs even when adjacent small sets look similar. Log station geometry, effective count for weighted stacks, runtime, ARF width along both axes, strongest sidelobe relative to the main peak, burst location/time repeatability and independent-array agreement. Compare costs for QC, imaging and rendering separately; all-pairs MCCC can dominate at large counts.

Choose the smallest set that reproduces features resolved by the full array within measured uncertainty. As a starting decision rule, look for peak shifts smaller than half a measured ARF width and one time window, with no reproducible extra burst or improvement in sidelobes beyond station-resampling variability across at least two increases. Test whole-sector omissions as well as resampled stations. Report a range for each array, event class and band. If extra stations resolve a real feature, narrow the footprint, reduce a rival lobe, or stabilize a long M7.5+ event, keep them. If the comparison never stabilizes, publish the full usable array and the uncertainty.

An inventory of the authors' public Palu and Tohoku examples gives 70 and 118 SAC files, respectively. Counting distinct network–station IDs gives 68 and 105 **before** SNR/MCCC checks. An inventory count alone cannot measure a plateau. Include denser datasets in the benchmark before adopting any numeric default. [Pinned example data tree](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code)

### Would F-net change the Japanese backprojection?

The June 2025 access check found 28 advertised Japanese network–station IDs and retrieved waveforms for 25. Some sites are colocated. For each earthquake, discover stations at the event epoch, count distinct physical sites and apply P-wave SNR and MCCC cuts before determining the comparison size. [Japan access check](comparisons.md#japan-waveform-count-for-a-minute-in-2025)

Use the dense North American array that recorded the 2011 Tohoku earthquake as a controlled test. Image the event with the full usable array, then repeat with several subsets matched to the Japanese array's usable site count, aperture, azimuth and distance spread as closely as possible. Report the geometry differences that remain. Compare major burst locations and times, rupture direction, resolution along and across the track, and competing sidelobes on identical plots. Vary which stations are retained. If the reduced arrays preserve the main direction but lose a secondary burst, report which interpretations require the denser array. [Published Tohoku example and array data](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5/code)

Check transfer to Japan on the 2021 Mw8.2 Chignik, Alaska, earthquake as a held-out catalog event. Run the available JMA, IU and other Japanese sites at the event epoch. Compare with and without distinct F-net sites if their waveforms are available for that event, holding common-site corrections, band, grid, plot limits and imaging windows fixed. Otherwise compare point-source array responses with and without epoch-valid F-net station geometry, and label that gain as a prediction. Compare the main trend against the independent finite-fault solution, allowing for differences between short-period radiation and slip. Report whether the smaller array is sufficient for each feature and band, whether extra stations offer a measured or predicted improvement, or whether the evidence is inconclusive. Include station counts, resolution, sensitivity across subsets and elapsed time in the result. [USGS Chignik event and finite-fault solution](https://earthquake.usgs.gov/earthquakes/eventpage/us6000f02w/finite-fault)

![Illustrative backprojection maps and point-source responses](figures/backprojection.png)

**Reading the figure.** In the clean illustration, a narrow point-source response supports following three separated radiation bursts. In the low-trust example a competing lobe approaches the main peak. A track along that lobe can mimic rupture propagation. Reprocess a simulated pulse through the identical filter, grid, time window, alignment, weights and stack. Repeat with another array before interpreting migration or quoting a speed. The projections and synthetic example conventions are shared across the four guides. [Comparison conventions](comparisons.md)

## First observed-event measurements

![Palu short-period radiation peaks and point-source response](figures/backprojection-palu.png)

The 2018 Palu example used 61 independent Australian sites after noise, timing and duplicate-site checks. The strong beam-power peaks move predominantly south. The point-source half-power footprint at origin time spans about 25 km east–west and 35 km north–south on a 5 km grid. On four CPUs, reading the archived SACs and QC took 3.0 s, computing two stacks and their point-source responses took 1.9 s, and rendering figures and both movies took 6.4 s. The run took 11.4 s including output. The Python worker peaked at 301 MiB RSS; the products occupied about 1.7 MiB. The public SAC archive was already local. These measurements describe this short reference case.

For the Tohoku North American array, coverage-first subsets of 25, 50 and 100 sites displaced bright-frame locations by 594, 36 and 0 km respectively at the 90th percentile relative to all 105 QC-passed sites. The grid spacing was 36 km. All retained the strongest burst time. A single nested subset can exaggerate a competing lobe. The Japan-specific test below examines how this uncertainty affects an operational decision. Full-array timing in these initial sweeps includes per-process travel-table startup. [Tohoku four-core sweep](../validation/2011_03_11_M9.1_Tohoku_official20110311054624120_30-4cpu.csv) · [Palu four-core sweep](../validation/2018_09_28_M7.5_Palu_us1000h3p4-4cpu.csv)

## Japanese coverage for Chignik

For the 2021 Mw8.2 Chignik earthquake, 17 independent Japanese sites passed QC. Three candidate records duplicated another site, five had low signal-to-noise ratio and one failed the trace-quality check. For an ideal source at the epicenter, these 17 sites gave a 55 × 55 km half-power footprint. Adding the published coordinates of 73 distinct F-net sites operating at the event epoch gave a 55 × 66 km footprint on the same 11 km grid. The strongest response beyond 75 km was 0.092 and 0.137 of peak power, respectively. This simulation uses the catalogued coordinates and assumes usable waveforms. [Geometry measurements](../validation/chignik-fnet-geometry.csv) · [NIED station list and operational periods](https://www.fnet.bosai.go.jp/st_info/?LANG=en)

For a test with real earthquake signals, we selected eight 17-site subsets from the North American recordings of Tohoku. Each approximates the Japanese array’s relative travel-time gradients. The strongest burst fell within 0–4 s of the full 105-site result. Across subsets, the 90th-percentile displacement of bright-frame locations ranged from 692 to 1,184 km. The subsets overlap, and Tohoku was a different rupture. These are discrepancies relative to the full array, not absolute errors in Chignik. [Subset measurements](../validation/tohoku-japan-matched.csv)

**Recommendation.** Start with the public Japanese stations for timing the main burst. For secondary-source locations or rupture speed, seek independent array agreement and use actual F-net recordings for a paired comparison if available. This test gives no evidence that adding F-net coordinates alone improves epicentral resolution. More sensors might still reduce noise, fill gaps or stabilize individual bursts.

## Stations and waveforms for Palu

The station map and record section show the 61 Australian-array P records. Look for a coherent onset after MCCC alignment and compare the early pulse with later arrivals before interpreting a moving maximum. Open the same files, `figures/stations.png` and `figures/waveforms.png`, in any method result. [Palu station roster](figures/backprojection-palu-stations.csv)

![Palu station locations and epicenter for backprojection](figures/backprojection-palu-stations.png)

The upper panels show all 61 records. The lower panels show the same seven stations, sampled across epicentral distance, from −5 to +30 s relative to predicted P. Read across each row to see the timing change from MCCC. Each station uses the same amplitude scale in both panels.

![Palu P waveforms before and after alignment, with side-by-side onset detail from −5 to +30 seconds](figures/backprojection-palu-waveforms.png)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 9–27 / 4–12 / 3–9 | 1–4 GiB | 0.5–2 GiB | 25–100 MiB |

These are unmeasured estimates for cached inputs and one main array/configuration. Runtime grows with stations × grid cells × time windows; ARFs, extra arrays, bands and density sweeps add passes. Long events can expand both the grid and time range. [Resource assumptions](comparisons.md)
