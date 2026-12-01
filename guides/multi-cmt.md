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

At Palu, 23 sites supported a single centroid 61 km south at 16 s and 20 km depth. Its scalar moment was 2.4 × 10²⁰ N m (Mw 7.52). Variance reduction was 70% for the stations used to fit the tensor, 65% for the model-selection group and 28% for the independent final check. The injected point source recovered its location, time and moment on the modeled grid. The observed data provide weaker support for the precise centroid coordinates. This test used one Earth model and depth.

![Observed and predicted Palu displacement waveforms, with independent checks in orange](figures/multi-cmt-palu-records.png)

Processing the staged inputs on four CPUs took 9.95 s, including the resolution trial and both movies. Python peaked at 257 MiB RSS. The compact results occupy 0.61 MiB, excluding shared waveforms and Green’s functions. The planning ranges below include larger searches and events. [Model basis and units](https://instaseis.net/_modules/instaseis/database_interfaces/base_instaseis_db.html)

## 2012 Indian Ocean validation in progress

Duputel and colleagues inferred two long-period centroids near 36 and 106 s, about 209 km apart, at 30 km depth. The initial 18-site surface-wave fit at 20 km depth selected a 32 s centroid with independent variance reduction of 56%. A second candidate improved model-selection variance reduction by three percentage points and was rejected under the five-point rule. Its position was north of the epicenter, whereas the published second source is southwest of the first. The early centroid time agrees within four seconds. The late source remains unresolved in this run. The next comparison changes depth, window and search resolution and evaluates the published two-source geometry as a fixed prediction. [Duputel et al., 2012](https://zduputel.github.io/papers/DKTRMAS_2012.pdf)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 46–206 / 20–90 / 16–71 | 4–24 GiB | 2–8 GiB | 25–160 MiB |

These are unmeasured estimates for a bounded search with a shared Green's-function cache. Count the model database once across the project. Cost grows with proposed centroid configurations, depths, stations, components and time-series length. Wide priors, many subevents or posterior sampling can exceed the table. Record the best simple fit before committing resources to a larger search. [Resource assumptions](comparisons.md)
