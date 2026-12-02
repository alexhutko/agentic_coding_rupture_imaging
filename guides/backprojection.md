# Backprojection of the 2018 Palu earthquake

Palu is the fixed-input test against the historical program. For the independent solver, nine development earthquakes, multi-array source tracking and measured timings, see the source-tracking guide. [Source tracking](source-tracking.md) · [Reference results](../reference_results/README.md)


For the Mw 7.5 Palu, Indonesia earthquake, 36 Australian-sector receivers resolve a strong early P-wave burst and a weaker burst to its south. The 2018 EarthScope archive and our square-root stack both peak at 9 s, one grid interval apart. The later maximum differs by 4 s and 35 km. At intermediate times the inferred direction depends on the alignment window. This array supports the two-burst interpretation. A precise rupture trajectory or supershear speed requires additional evidence. [EarthScope event archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/) · [Bao et al., 2019](https://authors.library.caltech.edu/records/r78c1-5vm16)

[Print guide](../pdfs/guides/backprojection.pdf) · [Seven captioned figure plates](../pdfs/guides/palu-figures.pdf) · [Square-root movie](https://raw.githubusercontent.com/alexhutko/agentic_coding_rupture_imaging/main/guides/figures/palu-au-root2.mp4) · [Linear-power movie](https://raw.githubusercontent.com/alexhutko/agentic_coding_rupture_imaging/main/guides/figures/palu-au-linear.mp4)

## Data and alignment

We use the archive origin, 28 September 2018 at 10:02:43 UTC, 0.1781° S, 119.8401° E, depth 10 km. The Australian virtual network is a sector in azimuth from the source. Its accepted receivers span 30.49°–81.40° epicentral distance. We searched BHZ and HHZ, using federated station and waveform services and epoch-matched instrument responses. The frozen input manifest records all 23 acquisition outcomes, including empty replies. The 2018 archive provides a peak table and media. Its original Australian roster could not be established from those products. [Frozen inputs and package versions](../validation/palu-au/frozen-inputs.txt) · [Accepted channels, weights and delays](../validation/palu-au/accepted-stations.csv)

![Epicenter and 36 contributing vertical broadband receivers](figures/palu-au-stations.png)

**Figure 1. Receiver geometry for the Mw 7.5 Palu earthquake.** On this epicenter-centered azimuthal equidistant projection, the star marks the source and dashed arcs mark 30°, 60° and 90° epicentral distance. Blue triangles are the 27 BHZ receivers and orange circles the nine HHZ receivers used for the 0.25–1.0 Hz Australian-sector stack. The distribution includes New Zealand and Antarctica. AU.CTA and IU.CTAO overlap at this scale. [Scalable figure](figures/palu-au-stations.svg)

![Observed P-wave wiggles on the predicted and empirical clocks](figures/palu-au-waveforms.png)

**Figure 2. Observed P-wave alignment for Palu.** The same 36 vertical-component records, filtered at 0.25–1.0 Hz, are shown from −5 to +30 s. Rows increase in epicentral distance from bottom to top and give network, station, location and channel. The red line marks (a) the predicted P arrival or (b) the origin on the empirically aligned clock. Multichannel cross-correlation (MCCC) selected a 30 s window. Delays ranged from −1.60 to +2.35 s. Each station uses the same display divisor in both panels, the largest absolute sample across its two windows. Amplitudes are dimensionless. [Scalable figure](figures/palu-au-waveforms.svg)

## What the algorithm measures

1. EarthScope removes the instrument response, filters and normalizes each trace, screens waveform quality and estimates relative P arrival delays. For the reference we retain its station selection, including its early thinning of dense geometry. Additional thinning, MCCC and neighbor-based weights follow. The native weights here are 1 at 24 receivers, ½ at ten, and ⅓ at two. The requested catalog experiment with waveform QC before thinning remains a separate development task.
2. Let *T₀* be model P time from the hypocenter to one receiver and *d* its empirical delay. A feature at origin + *T₀* + *d* is at 0 s on its aligned trace. For a trial source with model P time *T*, the contribution at source time *t* is the aligned sample at *t + T − T₀*. For example, a 2 s longer travel time and 10 s source time use the sample at 12 s. The native code shifts the sample window, pads missing edges with zeros and combines the traces on each trial point.
3. In the native square-root stack, the program takes the signed square root of each weighted sample, sums across the array, squares that sum, applies centered 5 s and 10 s Hann averages, then squares the smoothed result. In the linear-power calculation it sums the weighted samples directly, squares that coherent sum and averages the power with the same windows. Relative beam power measures waveform coherence towards this array. Its scale depends on the estimator and normalization. [Pinned EarthScope stacking code](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py) · [Averaging and power calculation](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/src/back_projection_r2.py)

## Comparison with the 2018 archive

A separate observed-data invocation of the pinned EarthScope program, with the scientific functions untouched, reproduced all five common printed columns at all **181 times** of the instrumented square-root run. The final station files matched byte for byte. This checks our implementation on fixed inputs. Comparison with the earthquake product archived in 2018 tests how closely we recover an independently processed observation. Its exact station mix and preprocessing remain uncertain. [Native witness verification](../validation/palu-au/native-verification.txt) · [2018 Australian peak table](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/2018.09.28.10.02.BP.N.2.0.25to1.0Hz.AU.PeakAmps.txt?type=file)

| Feature | 2018 archive | Fresh square-root stack | Separation |
|---|---|---|---|
| Strongest in 0–18 s | 9 s, 0.2781° S, 119.9401° E | 9 s, 0.278° S, 119.840° E | 11.1 km |
| Strongest in 20–40 s | 30 s, 0.6781° S, 119.8401° E, power 0.301 | 34 s, 0.778° S, 120.140° E, power 0.203 | 35.2 km |

The windows were chosen from the archive before examining the full-resolution rerun. At the archive's later peak time of 30 s, the fresh power is only 0.090. The peak-power histories correlate at 0.964 over the 151 common post-origin seconds. In nine frames where both exceed 50% of their peaks, the median position difference is 11.1 km. At 15%, 28 frames qualify, with a median of 22.1 km and a 90th percentile of 77.7 km. Adjacent frames share the temporal averages. [Archive comparison](../validation/palu-au/comparison.txt) · [Matched positions at each second](../validation/palu-au/matched-frames.csv)

![Archived and rerun peak locations with their time histories](figures/palu-au-comparison.png)

**Figure 3. Historical and present square-root images of Palu.** Maps show the location of maximum 0.25–1.0 Hz Australian-sector beam power in (a) the EarthScope archive and (b) the 36-station replay. Each symbol is one post-origin second at or above 15% of that product's peak. Color gives source time, larger circles indicate greater relative power and the star marks the archived epicenter. (c) Peak beam power over the full search grid, normalized by each product's own largest post-origin value. The dotted line gives the map threshold. [Scalable figure](figures/palu-au-comparison.svg)

![Displacements along and across strike against source time for two products](figures/palu-au-migration.png)

**Figure 4. Migration of coherent P-wave peaks for Palu.** Gray circles are the archived Australian-sector product, orange crosses the 36-station replay, both at 0.25–1.0 Hz. Each location exceeding the 15% criterion is projected from the epicenter onto (a) the 174° strike or (b) its 264° perpendicular. Bearings are clockwise from north. The 2, 3 and 4 km/s lines give distance–time scales. The northward excursion around 18–21 s in the replay illustrates uncertainty in tracing a continuous front. [Scalable figure](figures/palu-au-migration.svg)

Bao et al. used Australian data at 0.5–2 Hz, empirical slowness corrections and independent observations to infer about 4.1 km/s. The broader burst pattern here is consistent with southward propagation. The changes with alignment, map discrepancies and resolution below preclude using this run to measure that speed. [Bao et al., *Nature Geoscience*](https://authors.library.caltech.edu/records/r78c1-5vm16)

## Resolution and tests of the two stacks

We injected a filtered triangular pulse at the archived epicenter and source time 0 s. The native synthetic arm reuses the last receiver's prepared pulse for every station. A second run sends **each station's own weighted pulse** through the observed-data arm. Both square-root responses peak at 0 s in the epicentral cell. At 0 s their peak-normalized maps differ by at most 0.0101. The linear-power stack passes the same independent injection test. The acceptance tolerance was one native cell diagonal (15.7 km) and one time sample (1 s). The computed cell center is 0.016 km from the archive coordinates because the native grid keys are rounded to three decimals. This controlled location accuracy applies to a model-consistent input. [Square-root point-source measurements](../validation/palu-au/point-source.txt) · [Linear point-source measurements](../validation/palu-au/linear-point-source.txt)

![Native and station-specific responses to the same stationary calibration pulse](figures/palu-au-point-source.png)

**Figure 5. Square-root array response at the injection time.** For the 36 Palu receivers and the 0.25–1.0 Hz band, (a) uses the upstream synthetic arm and (b) uses the individually weighted receiver pulses. The outlined plus is the injected source, cyan lines are coastlines and the white contour is half peak power. Each 0.1° cell is displayed as calculated. Color gives 10 log₁₀ of power divided by that map's peak at 0 s, clipped at −20 dB. The two images have similar footprints. [Scalable figure](figures/palu-au-point-source.svg)

| Station-weighted injection, at 0 s | Square-root | Linear power |
|---|---:|---:|
| Full half-power width, east–west × north–south | 40.9 × 44.8 km | 58.3 × 61.4 km |
| Full half-power width, along 174° × across strike | 45.1 × 39.3 km | 61.4 × 56.4 km |
| Strongest secondary spatial peak | 0.47% at 118 km | 3.84% at 211 km |

Half-power widths are interpolated through the peak. The secondary peak is the brightest positive eight-neighbor local maximum outside the connected half-power main lobe on the full grid at 0 s. It excludes sloping shoulders. The 77.7 km upper-tail observed separation exceeds even the widest square-root half-power cut (49.9 km). Widths describe image spread for a known point, held geometry and travel-time model. A location confidence interval would also need path and data errors.

![Square-root observed image at 9 s and a stationary calibration pulse at 0 s](figures/palu-au-root2.png)

**Figure 6. Peak square-root images of Palu and of a stationary source.** In the 36-station, 0.25–1.0 Hz Australian-sector run, (a) shows observed P-wave power at 9 s and (b) shows the weighted synthetic response at 0 s. The outlined plus marks the archived epicenter and cyan lines mark coastlines. Power in each cell is scaled to its own panel's maximum over all 181 source times, with a fixed display floor of −20 dB (1%). The map bounds and color scale also apply to Figure 7. [Scalable figure](figures/palu-au-root2.svg)

![Linear-power observed image at 8 s and stationary calibration pulse at 0 s](figures/palu-au-linear.png)

**Figure 7. Peak linear-power images of Palu and of a stationary source.** For the same 36 receivers, 0.25–1.0 Hz records, delays, weights and grid as Figure 6, (a) shows observed power at 8 s and (b) the weighted synthetic response at 0 s. The outlined plus marks the epicenter and cyan lines mark coastlines. Decibels are relative to each panel's maximum over all times. The broader footprint in (b) shows how much of the spread in (a) can arise from the array and estimator. [Scalable figure](figures/palu-au-linear.svg)

**Movie 1. Square-root stack.** For the 2018 Palu 0.25–1.0 Hz Australian-sector run, the left map shows recorded P waves and the right map a stationary weighted pulse injected at the plus. Both show the entire search grid from −30 to +150 s after origin, one source second per frame, played at six frames/s. The lower curves show each map's global peak through time, and the cursor marks the displayed second. Colors retain the movie-wide scale in Figure 6. At +19 s even the stationary source has an apparent maximum southeast of the epicenter, at 7.2% of its peak. [Download square-root MP4](https://raw.githubusercontent.com/alexhutko/agentic_coding_rupture_imaging/main/guides/figures/palu-au-root2.mp4)

**Movie 2. Linear-power stack.** The same 36 Palu receivers, 0.25–1.0 Hz filter, full grid, clock, decibel floor and playback speed as Movie 1. Left is the earthquake, right is the stationary synthetic and the lower curves track the global peak in each panel. At +19 s the synthetic's strongest cell is about 260 km southeast at 20% of its own peak. A moving image can arise from the time–location trade-off of a single array. At +103 s the observed stack still reaches 16.5% far southwest of Palu. We exclude that feature from the rupture interpretation. [Download linear-power MP4](https://raw.githubusercontent.com/alexhutko/agentic_coding_rupture_imaging/main/guides/figures/palu-au-linear.mp4) · [Frame positions and relative powers](../validation/palu-au/frame-peaks.csv)

## Which conclusions survive the controls?

- **Changing the estimator.** The strongest linear-power burst peaks at 8 s, 11.1 km west of the square-root peak at 9 s. At 24 s the two estimators pick the same southern cell, with relative powers of 0.499 and 0.180 respectively. They again pick the same cell at 34 s, with powers of 0.377 and 0.203. A northern linear peak at 19 s reaches 0.495. Agreement on individual cells supports the southern burst, while its relative strength and the intervening trajectory depend on the estimator. [Detected peaks and recovery tests](../validation/palu-au/paired-images.txt)
- **Changing the alignment.** Limiting candidate MCCC windows to 5, 15 and 20 s produced a 20 s choice with the same 36 receivers. The early maximum stayed at 9 s and moved one grid step south. A northern local maximum at 19 s (0.275) exceeded a southern one at 32 s (0.155). Its tail is the strongest sample at the start of the 20–40 s window. Local-maximum detection and a maximum chosen at a window boundary answer different questions. [Alignment-window experiment](../validation/palu-au/onset-control.txt)
- **Changing the receivers.** AU.CTA and IU.CTAO are about 0.5 km apart. Withholding IU.CTAO before MCCC and recalculating weights and delays left 35 receivers. AU.CTA and S1.AUAYR changed from half to full weight. Remaining delays changed by at most 0.05 s. The 9 s and 34 s peaks stayed in their original cells. Across 27 mutually bright frames the median displacement was zero and the largest was 11.1 km. This bounds the effect of this particular close pair. It leaves sensitivity to removing a distant part of the array open. [Receiver test and CPU repeat](../validation/palu-au/native-verification.txt)
- **A failed linear estimator.** Changing only the upstream root to one averaged a signed, oscillating sum over 5 s and 10 s before squaring. Its observed maximum landed at the last frame, +150 s. Its known point source landed at the first frame, −30 s, 390 km from the injection. The native graphics routine also tests peak indices against an amplitude threshold and can write a generic insufficient-data movie. We retained the numerical failures. Squaring the coherent linear sum *before* temporal averaging produced the calibrated results above. [Failed control measurements](../validation/palu-au/signed-linear.txt) · [Upstream peak test](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/src/back_projection_r2.py#L2007-L2024)

## Reproduction and measured resources

Install FFmpeg and this package with its scientific dependencies. On the project host activate `.status/science-env/bin/activate`. This invocation runs both observed estimators, both station-weighted controls, the historical comparison and the paired movies. The default output is `../results/restart/2018_09_28_M7.5_Palu_us1000h3p4/bp/AU/`. Supply a fresh `--output` when repeating. On another host use the inner command within the scheduler allocation. [Pinned upstream revision](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2)

```sh
python3 operations/resources.py --cpus 3 --ram-gb 9 -- \
  python -m rupture_imaging palu --output ../results/palu-repeat
```

Use `--replay RUN/manifest.json` with the original input cache to fix waveform and station-service replies. The historical event attachment and pinned source must also be staged. For a numerical receiver test, invoke `python -m rupture_imaging.earthscope` with `--root 2 --numeric-only --exclude-receiver IU.CTAO.10.BHZ` and the same replay, upstream, cache, event metadata and array. The native witness uses `--native-witness` on the observed square-root data. [CLI](../rupture_imaging/__main__.py) · [Reference driver](../rupture_imaging/earthscope.py)

| Measured Palu stage | Allocated CPUs | Wall time | Peak RAM |
|---|---:|---:|---:|
| Square-root observed + native synthetic and both native movies | 3 | 31.74 min | 2.98 GB |
| Independent square-root, station-weighted point source | unrecorded | 9.54 min | unrecorded |
| Linear-power observed | 1 | 8.86 min | 0.78 GB |
| Linear-power point source | 1 | 8.84 min | 0.78 GB |
| Both final paired movies and stills | 2 | 0.79 min | unrecorded |
| Identical 35-station numeric control, 1 vs 4 CPUs | 1 / 4 | 522.5 / 522.1 s | 0.78 / 0.78 GB |

The first five measurements sum to about **60 minutes of serial work** for this 3,782-cell, 181-frame case. The comparison plot, external staging, queue time, AI development and auxiliary sensitivity runs are separate. The 1- and 4-CPU repeats consumed about 0.146 core-hours each and produced identical full power grids. The native scan loops serially over trial locations and receivers. More CPU allocation produced no measurable speedup here. The frozen input replies occupy 7.31 MB. The native movie run retained 13.41 MB at its initial completion and its sampled working directory reached 44.51 MB, excluding the shared raw cache. Publication art, alternate runs and validation evidence add disk. These CPU replays issue no AI API calls. Scaling with magnitude and other arrays still requires measurement. [Measured resources](../validation/palu-au/resources.txt) · [Current project usage](../STATUS.txt)
