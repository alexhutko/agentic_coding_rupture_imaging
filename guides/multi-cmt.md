# Multiple centroid moment tensors

**Question:** What sequence of long-period moment releases explains the observed displacement waveforms? Model the event as several point sources, each with a centroid location, centroid time, source duration and moment tensor. Sum their Green's-function predictions at each station and component. At fixed locations and times the tensor components enter linearly. Searching location, timing, duration and source count introduces tradeoffs. Report scalar moments in N m, centroid times in seconds, and depth in km. [Tsai et al., 2004 Sumatra](https://doi.org/10.1029/2005GL023813) · [Duputel et al., 2012 Indian Ocean sequence](https://doi.org/10.1016/j.epsl.2012.07.017)

## From input to interpretation

Remove the instrument response to a common physical unit. Check component orientation, timing and noise. Choose long-period waveform windows with suitable azimuth and distance coverage; document differences from the short-period arrays. Select a compatible Earth model, depth range, source time function and Green's-function normalization. Fit the one-centroid model before testing additional subevents.

Compare improvements at stations left out of the fit. Inspect individual components, phase timing and residual structure as well as total misfit. Vary depth, filter, stations, Green's functions and number of subevents. Seek mechanisms and centroid intervals that survive these changes. Report sensitivity bounds or a posterior where available. Moment rate requires a specified source time function; a centroid-to-centroid slope alone does not establish the speed of the rupture front. The published high-frequency branching interpretation for 2012 Sumatra gives complementary information. [Meng et al., Sumatra rupture branching](https://doi.org/10.1126/science.1224030)

![Illustrative centroid locations and held-out displacement traces](figures/multi-cmt.png)

**Reading the figure.** The clean model predicts the timing and polarity of the main held-out pulses. In the low-trust example the fit misses their phase and the centroid footprints overlap. Another source may absorb a depth or Earth-model error. Try a simpler model and a different held-out azimuth, and report which components of the solution remain resolvable. The displacements shown here are normalized synthetic traces. [Common axes and synthetic example](comparisons.md)

## Per-event planning estimates

| CPUs | Wall time, min | Peak RAM | Scratch | Retained |
|---:|---:|---:|---:|---:|
| 1 / 4 / 8 | 46–206 / 20–90 / 16–71 | 4–24 GiB | 2–8 GiB | 25–160 MiB |

These are unmeasured estimates for a bounded search with a shared Green's-function cache. Count the model database once across the project. Cost grows with proposed centroid configurations, depths, stations, components and time-series length. Wide priors, many subevents or posterior sampling can exceed the table. Record the best simple fit before committing resources to a larger search. [Resource assumptions](comparisons.md)
