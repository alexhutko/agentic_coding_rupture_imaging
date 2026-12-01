# Multiple centroid moment tensors

**Question:** What sequence of long-period moment releases explains the observed displacement waveforms? Model the event as several point sources, each with a centroid location, centroid time, source duration and moment tensor. Sum their Green's-function predictions at each station and component. At fixed locations and times the tensor components enter linearly. Searching location, timing, duration and source count introduces tradeoffs. Report scalar moments in N m, centroid times in seconds, and depth in km. [Tsai et al., 2004 Sumatra](https://doi.org/10.1029/2005GL023813) · [Duputel et al., 2012 Indian Ocean sequence](https://doi.org/10.1016/j.epsl.2012.07.017)

## From input to interpretation

Remove the instrument response to a common physical unit. Check component orientation, timing and noise. Choose long-period waveform windows with suitable azimuth and distance coverage; document differences from the short-period arrays. Select a compatible Earth model, depth range, source time function and Green's-function normalization. Fit the one-centroid model before testing additional subevents.

Compare improvements at stations left out of the fit. Inspect individual components, phase timing and residual structure as well as total misfit. Vary depth, filter, stations, Green's functions and number of subevents. Seek mechanisms and centroid intervals that survive these changes. Report sensitivity bounds or a posterior where available. Moment rate requires a specified source time function; a centroid-to-centroid slope alone does not establish the speed of the rupture front. The published high-frequency branching interpretation for 2012 Sumatra gives complementary information. [Meng et al., Sumatra rupture branching](https://doi.org/10.1126/science.1224030)

![Illustrative centroid locations and held-out displacement traces](figures/multi-cmt.png)

**Reading the figure.** The clean model predicts the timing and polarity of the main held-out pulses. In the low-trust example the fit misses their phase and the centroid footprints overlap. Another source may absorb a depth or Earth-model error. Try a simpler model and a different held-out azimuth, and report which components of the solution remain resolvable. The displacements shown here are normalized synthetic traces. [Common axes and synthetic example](comparisons.md)

## Reproducing the Palu fit

Run `python run_CMT.py palu --cpus 4`. The first run stages public global long-period records and Green’s functions. The fitted band spans 80–250 s. The default tensor has zero trace, and `--full-tensor` allows an isotropic component for comparison. Use `--cmt-depth` to test a different depth and `--max-subevents` for the limit on accepted centroids. A station group reserved for model selection determines whether to keep another source. A separate group measures prediction after selection.

![Observed and synthetic Palu multi-CMT maps and moment rate](figures/multi-cmt-palu-rupture.png)

At Palu, 23 sites yielded two centroids at the same 16 s time. They lie southeast of the epicenter. Their tensors partially cancel. The scalar moment of the summed tensor is only 41% of the sum of their scalar moments, which would imply Mw 7.92 for a catalog Mw 7.5 event. The training, selection and final independent variance reductions were 75%, 72% and 48%. Both centroids fit real signal, but their timing and moment tradeoff leave sequential rupture unresolved. In the matched point-source test, the known location, time and scalar moment were recovered on the modeled grid.

![Observed and predicted Palu displacement waveforms, with independent checks in orange](figures/multi-cmt-palu-records.png)

Processing the staged inputs on four CPUs took about 10 s including the resolution trial and both movies. The Python worker used about 260 MiB peak RSS and the retained results occupy 0.61 MiB. Two independent off-axis Syngine requests revealed that synthetic distances and azimuths must use geocentric latitude. At azimuths of 37° and 133°, applying this conversion matched the independently requested components to better than one part in a million relative RMS. The original run using geographic latitude favored a single centroid. This comparison illustrates the sensitivity of the model order. [Calibration measurements](../validation/syngine-azimuth.csv) · [Syngine waveform service](https://service.earthscope.org/irisws/syngine/1/)

## 2012 Indian Ocean validation in progress

Duputel and colleagues inferred two long-period centroids near 36 and 106 s, about 209 km apart, at 30 km depth. The 18-site surface-wave fit at 20 km depth selected a 32 s centroid with independent variance reduction of 54%. A second candidate improved model-selection variance reduction by 4.5 percentage points and was rejected under the five-point rule. Its position was north of the epicenter, whereas the published second source is southwest of the first. The early centroid time agrees within four seconds. The late source remains unresolved in this run. An independent check below fixes both published locations and times and refits the tensors. [Duputel et al., 2012](https://zduputel.github.io/papers/DKTRMAS_2012.pdf)

With the 2012 geometry fixed to the publication at 30 km, variance reduction at independent stations rose from 57.2% to 58.4% in the surface-wave window and fell from 67.7% to 67.3% in the W-phase window when adding the later source. Changing depth from 20 to 30 km gave similar results. The present 80–250 s records supply little independent support for the duration and geometry of that late feature. The source-count decision remains open for other bands and station coverage. [Fixed-geometry measurements](../validation/cmt-fixed-reference.csv)

For the 2004 event, we fixed five centroid times and locations to the Tsai et al. solution at 25 km. With the 16 usable public sites and the 80–250 s surface-wave window, independent variance reduction increased from 1.7% for the first source to 5.2% for five. On the W-phase window the five-source variance reduction was negative. Tsai et al. had 81 stations and 200–500 s mantle-wave observations extending to later orbits. The present early-wave, shorter-period fit cannot reproduce that study’s full rupture history. The test used Gaussian pulses matched to the reported source durations and refit each tensor. [Tsai et al., 2005](https://doi.org/10.1029/2005GL023813) · [Fixed-geometry measurements](../validation/cmt-fixed-reference.csv)

## Stations and waveforms for Palu

The station map and record section show the 23 long-period sites. The symbols distinguish the tensor fit, model selection and independent tests. Compare the timing and polarity of each predicted component against the observed trace, especially at the held-out sites. Open the same files, `figures/stations.png` and `figures/waveforms.png`, in any method result. [Palu station roster](figures/multi-cmt-palu-stations.csv)

![Palu station locations and epicenter for multi-cmt](figures/multi-cmt-palu-stations.png)

![Observed Palu waveforms for multi-cmt](figures/multi-cmt-palu-waveforms.png)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 46–206 / 20–90 / 16–71 | 4–24 GiB | 2–8 GiB | 25–160 MiB |

These are unmeasured estimates for a bounded search with a shared Green's-function cache. Count the model database once across the project. Cost grows with proposed centroid configurations, depths, stations, components and time-series length. Wide priors, many subevents or posterior sampling can exceed the table. Record the best simple fit before committing resources to a larger search. [Resource assumptions](comparisons.md)
