# Wenchuan, China · Sampling the backprojection beam

**The catalog uses a stack sampling interval of 0.26 of the shortest period in each array passband.** For regional Wenchuan arrays, this gives 0.26 s. Every tested interval coarser than the 0.08 s control displaced at least one signed second-root peak by more than 3 km on the catalog grid. **For rupture migration, 0.26 s was the coarsest tested interval** that kept all 54 pulse times within 1 s, retained all pulses above the 5% threshold, and kept the increase in pre-origin peak power below 10% for all seven station sets. Both initial sample times passed those timing and background checks. The estimated saving is **3 min 52 s per Wenchuan event (17.8%)**. This is a result for the regional 0.25–1 Hz band of one earthquake.

At 0.26 s, 49 of the 54 peak locations were within 3 km of their 0.08 s positions. In the 399-station European array the second-strongest pulse moved from 24 to 23 s and 5.6 km. In the 100-station Alaska array the weaker 101 s pulse retained its time and moved 5.9 km. A finer stack sampling can move a peak too. At 0.04 s, 53 of 54 catalog-grid positions agreed within 3 km. [Signed second-root peaks by station count](Wenchuan_root_peak_shifts.md) · [Linear peaks by station count](Wenchuan_lin_peak_shifts.md) · [Print report](../../pdfs/validation/beam-interval/README.pdf)

![Wenchuan regional power histories, peak displacements and migration along the common rupture track](Wenchuan_beam_interval.png)

**Figure 1.** M7.9 Wenchuan, China. Top panels show the maximum 0.25–1 Hz second-root beam power on the full source grid at each second, divided by the strongest 0.08 s value for the same station set. Numbers at the open circles mark the control pulse times. Middle panels give the largest matched peak displacement at each station count. Dashed horizontal lines mark 3 km. Bottom panels show peak locations projected along N45°E at the 14 seconds shared by all seven station sets at both stack sampling intervals. Open symbols show 0.08 s and filled symbols 0.26 s. Lines give the 0.26 s fits through the origin. [Vector figure](Wenchuan_beam_interval.pdf)

A second experiment holds the 0.26 s stack sampling interval fixed and changes the support of the two Hann averages for 100 and 25 stations in Europe and Alaska. [Hann taper results and movies](../hann-trimming/README.md)

## Experiment

The test varies the time between evaluations of the 0.25–1 Hz beam for the 12 May 2008 M7.9 Wenchuan earthquake. Seismograms retain their 50 Hz sampling. Every run uses the catalog's 317 × 317 source grid at 2 km spacing and reports an image at each integer second from −30 through +150 s. Each station keeps its measured MCCC correction. We form both the linear and signed second-root stacks and their weighted point-source responses.

The reference stack sampling interval is 0.08 s. At each grid point the code squares the regional beam and takes a 5 s Hann average to estimate its power over several P-wave cycles. It then takes a 10 s Hann average of the power history **at that same grid point**. This second average suppresses short-lived fluctuations and can merge neighboring pulses. Each one-second map reports the resulting power across the grid. The 1D peak beam power curve in Figure 1 takes its value at each second from the grid point with the largest power on that map.

Both tapers have unit sum. At 0.08 s sampling the two averages use 65 and 127 samples and together span 15.2 s. A reported second falling between time slices interpolates the two adjacent smoothed power values at each grid point. Successive maps share most contributing samples. [Time averaging](../../codes/bp_stack.py#L580-L618) · [Grid maximum](../../codes/bp_metrics.py#L36-L64) · [EarthScope taper](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L1161-L1180)

The comparisons use the same full-length, instrument-corrected seismograms at every stack sampling interval for a given station set. We impose minimum interstation spacing after the catalog amplitude SNR, MCCC and first-P quality checks, then recompute the 250 km neighbor weights. We retain the catalog trace-normalization interval for each array. The Alaska azimuthal window contained 134 stations with data and 109 passed quality control. Its largest test uses 100 stations. Europe had 724 stations with data and 677 passed.

| Station target | Europe, stations / minimum separation | Alaska, stations / minimum separation |
|---:|---:|---:|
| 400 | 399 / 48 km | 109 passed quality control |
| 100 | 100 / 188 km | 100 / 11 km |
| 50 | 50 / 335 km | 50 / 108 km |
| 25 | 25 / 615 km | 25 / 317 km |

![Wenchuan stations in the densest and sparsest European and Alaskan selections](Wenchuan_beam_interval_stations.png)

**Figure 2.** Broadband vertical stations used for the M7.9 Wenchuan backprojections. Gray triangles show the densest selection tested in each azimuthal window. Red triangles show the 25-station sets. Each spacing is applied directly to the quality-passed array, so the sets can select different stations within the same cluster. The Alaskan azimuthal window includes stations in Arctic Canada and Greenland. [Vector map](Wenchuan_beam_interval_stations.pdf) · [Europe station selections](Wenchuan_EU_stations.tsv) · [Alaska station selections](Wenchuan_AK_stations.tsv)

## How stability is measured

For each region, station count and stack, the 0.08 s curve defines up to eight post-origin local maxima above 5% of its strongest power, separated by at least 5 s. We keep the strongest eight by amplitude when more qualify. A trial local maximum must fall within 5 s of its counterpart. The assignment uses time alone, one-to-one, so a jump to a different part of the rupture remains visible in the location errors. A peak that disappears stays in the comparison. Location shifts are great-circle distances between the grid maxima at their respective peak times.

We use the earlier project tolerances of 1 s and 3 km for individual peaks. We also report changes in the apparent migration speed and the pre-origin power. For this experiment, a speed change above 5% or an increase above 10% in the median pre-origin peak power would also count against a coarser interval. These percentages are comparison criteria. The earthquake supplies one realization of the seismic background.

## Peak positions and seismic background

These results use the regular stack sampling and the 2 km catalog grid. “Within tolerance” requires a retained peak with both a time shift ≤1 s and a displacement ≤3 km. The background column gives the largest increase among seven station sets in the median of the spatial maximum from −30 to −15 s. Each reported image is still 1 s apart. [All intervals, station counts, clock offsets and both stacks](Wenchuan_summary.tsv)

| Stack sampling interval (s) | Samples in first Hann window | Peaks within tolerance, of 54 | Largest matched shift (s / km) | Maximum background increase | Whole-event saving |
|---:|---:|---:|---:|---:|---:|
| 0.08 | 65 | 54 | 0 / 0.0 | Reference | Reference |
| 0.10 | 51 | 53 | 1 / 8.4 | 0.5% | 5.2% |
| 0.20 | 27 | 51 | 1 / 5.6 | 5.2% | 16.1% |
| 0.22 | 25 | 49 | 1 / 5.6 | 6.0% | 16.9% |
| 0.26 | 21 | 49 | 1 / 5.9 | 8.0% | 17.8% |
| 0.28 | 19 | 48 | 1 / 8.1 | 11.4% | 18.7% |
| 0.40 | 15 | 32 | 1 / 7.1 | 26.9% | 20.7% |
| 0.50 | 11 | 28 | 1 / 11.2 | 39.0% | 21.8% |
| 1.20 | 5 | 12 | 2 / 15.9 | 123.6% | 23.3% |

An offset stack sampling tests whether favorable sampling of one cycle accounts for the result. With 0.26 s between beams and a 0.12 s clock offset, 51 of 54 catalog-grid positions met tolerance. The largest shift was 7.2 km and the largest background increase was 9.8%. Even at 0.08 s, shifting the clock by 0.04 s moved two peaks outside the 3 km tolerance. We also rescanned the winning lobes at 0.5 km spatial spacing. At 0.26 s the largest refined displacement was 4.6 km on the regular clock and 3.9 km on the offset clock. Each local scan reproduced the full-grid power at its original winning cell. [All peak matches, coordinates and fixed-second displacements](Wenchuan_peaks.tsv) · [399-station European refinement](Wenchuan_EU400_refined.tsv) · [100-station Alaskan refinement](Wenchuan_AK100_refined.tsv)

At 0.26 s the pre-origin peak-power median remained below 0.037% of the control event maximum in all seven station sets on both clocks. Relative increases matter most for weak pulses. As a separate noise check, we measured the beam at the hypocenter from −30 to −20 s, where the differential travel times vanish. Its median power was at most 0.00023% of the control event maximum. At 0.26 s the root-mean-square change in the whole peak-power curve over 0–110 s was below 0.55% of the control maximum for all seven sets on both clocks. The neighboring one-second values share samples, so these are changes in the observed background of this earthquake. [Pre-P measurements](Wenchuan_pre_P_noise.tsv) · [One-second peak and spatial-median power histories](Wenchuan_histories.tsv)

The linear stacks retained 55 of 56 peak locations within tolerance at 0.26 s on the regular clock. A jump between competing lobes illustrates why matching by time alone cannot establish a rupture trajectory. In the 25-station European linear stack at 0.30 s, the 88 s control pulse was matched at 87 s, but the spatial maximum switched by 625 km. Neither image had an isolated half-power lobe. Both were excluded from the velocity estimate. [Linear peak comparisons](Wenchuan_lin_peak_shifts.md)

The 1 Hz high corner applies to the individual seismograms. Squaring even a 1 Hz sinusoid produces a 2 Hz term, and taking signed roots of the station amplitudes introduces additional harmonics. Sampling the beam too slowly can fold these fluctuations into the frequencies retained by the power average. This is why we tested clock offsets and measured the background as well as tracking the strongest pulses. [Observed linear and signed-root calculation](../../codes/bp_stack.py#L541-L572)

## Apparent rupture velocity

We projected the location of maximum power onto N45°E and fitted projected distance versus time through the hypocenter at origin time, weighting each retained second equally. A second contributes only when all compared images have a single compact half-power lobe and all their maxima are within 25 km of one another. The distal limit is the smallest 95th-percentile along-strike distance of the contributing 0.08 s station sets. We use positive distances through 110 s. A fit requires at least five common seconds, a time span at least as long as the point-source response at quarter power, and a distance span of at least 1.5 times the along-strike half-power width in every contributing run.

The table uses exactly the same 14 seconds between 21 and 84 s in both regions, every station set and both stack sampling intervals. The endpoint specific to a single array cannot enter these fits. [Speeds, distance ranges and individual seconds common to both regions](Wenchuan_joint_velocity.tsv) · [Fits on the longer track shared within each region](Wenchuan_velocity.tsv)

| Array | N stations | 0.08 s control (km/s) | 0.26 s trial (km/s) |
|---|---:|---:|---:|
| Europe | 399 | 2.359 | 2.365 |
| Europe | 100 | 2.363 | 2.368 |
| Europe | 50 | 2.351 | 2.341 |
| Europe | 25 | 2.304 | 2.309 |
| Alaska | 100 | 2.478 | 2.477 |
| Alaska | 50 | 2.481 | 2.477 |
| Alaska | 25 | 2.492 | 2.489 |

The largest paired speed change at 0.26 s was 0.41% on the regular clock and 0.69% on the offset clock. The extra decimals show numerical sensitivity. The apparent migration of short-period radiation over this common part of the rupture is about 2.3–2.4 km/s in Europe and 2.5 km/s in Alaska. The linear beam had too few spatially consistent, isolated maxima over a resolved distance range to quote a common speed. The published three-array Wenchuan backprojection found about 2.8 km/s over approximately 300 km and 110 s, a longer part of the rupture. [Xu, Koper, Sufri, Zhu and Hutko (2009)](https://doi.org/10.1029/2008GC002335)

## Global low-frequency array

The same fraction of the shortest period gives a 1.04 s interval for the 0.05–0.25 Hz global band (52 waveform samples at 50 Hz). The full Wenchuan event driver reproduced the same 49 station records, MCCC shifts, station weights and source grid as the 0.08 s control. Both runs reported 181 one-second maps, with a 22.4 s power window and 10 s frame averaging.

All four signed second-root pulses above 5% of maximum were recovered. The strongest remained at 30 s at the same grid point. A weaker pulse (17% of maximum) moved from 62 to 61 s and by 4.0 km. The other two moved one grid cell or less. All four linear-beam pulses agreed within 1 s and 2.1 km. This comparison uses one earthquake. [Peak times, coordinates and displacements for both stacks](Wenchuan_GSN_peak_comparison.tsv)

## Wall time and reproduction

The complete, cached, one-CPU catalog run took 1,301.8 s (21 min 42 s). For timing we used its actual six regional station sets, including 634 stations in the main European array and 102 in Alaska. Each trial re-formed both observed beams and both point-source beams over the full −30 to +150 s imaging interval on 3,072 distributed grid points per regional array. Each paired timing was repeated in reverse order. We scaled the measured full-grid durations of the observed and synthetic scans separately. Preprocessing, MCCC, travel times, the global low-frequency array, writing results, figures and movies retain their measured durations. At 0.26 s this projects to 1,069.8 s (17 min 50 s). The two timing repeats gave whole-event savings of 17.0% and 18.6%. These are projections from measured stages. Waveform downloads preceded the timed catalog run. [Complete-event estimates](Wenchuan_event_time.tsv) · [Timing program](../../codes/time_beam_interval.py)

The 23 regular intervals from 0.04 to 4 s and ten offset clocks give 231 full-grid trials across seven station sets. Before changing the interval, the 10 km catalog selections reproduced all four original power fields exactly at 65 grid locations and all 181 source times for each region. Full-length traces and alignment shifts matched the saved catalog traces on their entire common interval. [European reproduction](Wenchuan_EU_reproduction.tsv) · [Alaskan reproduction](Wenchuan_AK_reproduction.tsv)

Run the Wenchuan event with `-prepared -minspacing 0 -save-spacing-input -narrays 2 -nolf -beamfraction 0.08` to retain the full-length, quality-passed seismograms from the federated event cache. Supply this input directory and the 10 km Wenchuan event directory computed at the 0.08 s control interval to `check_beam_interval.py prepare` for EU and AK. The full catalog output supplies the science grid even if a smaller grid was used while saving the seismograms. The `scan` command replays the beams. Use `--shift-clock` with intervals 0.08, 0.10, 0.12, 0.14, 0.20, 0.22, 0.24, 0.26, 0.28 and 0.40 s for the phase checks. The offset is half a beam step, rounded down to a 50 Hz waveform sample. [Full-grid experiment](../../codes/check_beam_interval.py) · [Peak and velocity measurements](../../codes/compare_beam_intervals.py) · [Local refinement](../../codes/refine_wenchuan_peaks.py)

The beam-interval and speed measurements are project calculations on Wenchuan P records. Xu et al. give the independent multiregion rupture history. [USGS event](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Xu et al. (2009)](https://doi.org/10.1029/2008GC002335) · [Network datasets for the published station tables](../network_citations.tsv)
