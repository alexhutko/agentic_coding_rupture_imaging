# 2016-11-13 M7.8 Kaikōura — P arrival alignment

**In short:** Seen from Antarctica and southern South America, the first P of Kaikōura is weak and a later pulse is strong. The first alignment lined up the later pulse at some stations. Checking the first P in two separate windows kept 48 of 53 stations, and corrected one of them by 2.35 s.

The original Antarctic-array calculation combined stations in Antarctica and southern South America. The same 57 candidate stations were used to test whether the first P motion remained coherent after applying the published example’s static shifts. Of the original 53 accepted stations, 48 passed the broadband first-arrival test. The two windows began 0.8 s before the onset in the array envelope, 4.8 s after predicted P. They ended 3.7 and 7.0 s after that onset. The median correction to the original lag among retained stations was 0.12 s in absolute value. The largest was 2.35 s. Five stations gave inconsistent or ambiguous lags. C1.LL01 required a −2.35 s correction. AI.JUBA gave residuals of 1.39 and 1.76 s in the two windows. The latter station was excluded. These are relative static corrections. Coherent later energy can still have a different waveform along the two groups of paths. [Station-by-station measurements](onset-check.tsv)

![Kaikōura broadband first-arrival check](Kaikoura_first_arrivals.png)

**Figure 1.** Kaikōura vertical seismograms filtered at 0.02–2 Hz. Each trace is plotted at its epicentral distance and normalized by its peak amplitude. The left panel uses the original MCCC shifts. The middle panel shows stations retained after the first-arrival check, with their revised shifts. The right panel shows the excluded stations at their original shifts. The dashed line marks the early onset detected on the array envelope.

![Kaikōura station coverage and P waveforms](Kaikoura_fig1_data_ANT_az160.png)

**Figure 2.** Station coverage and P-wave alignment for the fixed-input calculation. N stations = 48. Red marks the retained stations. The four seismogram panels span −5 to +30 s relative to P. The regional stack uses 0.25–1 Hz. [Vector figure](Kaikoura_fig1_data_ANT_az160.pdf)

![Kaikōura time-integrated beam power](Kaikoura_fig2_summary_ANT_az160.png)

**Figure 3.** Relative beam power from the fixed station set. Circles indicate isolated half-power lobes above 5% of the event peak. The arrow points toward the array. The red contour shows the point-source response. The apparent motion must be interpreted in light of the elongated response and the concentration of stations in Antarctica. [Vector figure](Kaikoura_fig2_summary_ANT_az160.pdf)

**Second-root BP of Kaikōura and its point-source response.** Observed and point-source beam power with one image per second. The first and last frames show the time-integrated maps. The movie contains 183 frames, including both integrated maps. This check uses a fixed station set. The event-wide search uses the federated inventory. [Kaikōura movie](Kaikoura_anim_ANT_az160.mp4)

## A longer-period first pass

The test repeated the first alignment on the same 53 original stations from Antarctica and southern South America. Each seismogram was normalized by peak amplitude over predicted P to +150 s. It formed a signed linear stack and measured the largest absolute amplitude inside the MCCC window as a fraction of the largest absolute amplitude of that stack from 0 to +150 s. MCCC was repeated whenever the window was extended, and the fraction was measured again. The early window could end as late as +25 s. Beyond this time later rupture can dominate the correlation.

| First-pass band (Hz) | Maximum lag (s) | End of window (s) | Fraction of stack peak | Median residual (s) | 90th percentile (s) |
|---|---:|---:|---:|---:|---:|
| 0.05–0.25 | ±5 | 10.04 | 0.096 | 0.394 | 1.635 |
| 0.025–0.25 | ±5 | 10.04 | 0.107 | 0.389 | 1.657 |
| 0.025–0.25 | ±7.5 | 10.04 | 0.107 | 0.411 | 1.657 |
| 0.025–0.25, 25% target | ±7.5 | 17.12 | 0.437 | 0.367 | 1.523 |
| 0.025–0.25, 50% target | ±7.5 | 25.00 | 0.438 | 0.410 | 1.573 |

All windows begin at −5 s relative to predicted P. The residual is the absolute interstation lag measured in a separate 1.05–1.7 Hz band before the regional 0.25–1 Hz refinement. All rows use the same 167 station pairs with peak correlation ≥0.65 in every run and interstation distance ≤8°. Pairs share stations. A reduction of 0.027 s in the median is modest, and residuals above a second persist. The two-window broadband onset check accepted 50 of 53 stations with the original first pass and 51 of 53 with the 25% criterion. The 48-station comparison above also includes the regional-band refinement and uses a different sequence of corrections.

For this Antarctic array the adopted first pass uses 0.025–0.25 Hz, ±7.5 s and a 25% threshold. In the 50% test the first crossing on the resulting stack was +68.56 s, well into the rupture. That setting failed the onset criterion. The broadband first-arrival check remains in the full calculation. [Settings and residuals](first-pass-settings.tsv) · [Per-station lags](first-pass-stations.tsv) · [Pair measurements](first-pass-pairs.tsv)

![Kaikōura first-pass windows and broadband P arrivals](Kaikoura_first_pass_windows.png)

**Figure 4.** Kaikōura, New Zealand. Upper panels show the signed low-frequency stack and the portion sampled by MCCC. Dashed lines mark the required fraction of peak amplitude. Lower panels show broadband P at C1.LL01 in Chile and IU.QSPA at the South Pole after each set of low-frequency corrections. Traces are normalized by peak amplitude. [Vector figure](Kaikoura_first_pass_windows.pdf)

The full regional calculation with the adopted settings retained 51 of the original 57 candidates. The largest 0.25–1 Hz beam occurred at 66 s. [Revised figures, station decisions and movie](lower-frequency/README.md) · [Whole-event CPU timings](../timing/README.md)

## Peak amplitudes by source time

The files contain time from origin, peak latitude and longitude, observed maximum and median power, and maximum point-source power at every second. [Signed second-root stack](Kaikoura_ANT_az160_PeakAmps.txt) · [Figure 4 snapshot times](Kaikoura_fig4_snapshot_times_ANT_az160.tsv)

## Early and late radiation across the full station search

![Time histories for seven Kaikōura arrays](Kaikoura_early_late_pulses.png)

Relative peak power is scaled separately for each array. The 64-station Antarctic group gives its largest peak at 67 s. The 21-station Antarctic group gives its largest peak at 18 s. Each records both pulses. [Vector figure](Kaikoura_early_late_pulses.pdf) · [Array measurements](Kaikoura_array_pulses.tsv) · [All seven arrays](../../reference_results/2016_11_13_M7.8_Amberley_New_Zealand_us1000778i/README.md)

The original control and station corrections were supplied in the investigator’s Backprojection example. The shifts and acceptance decisions reported here are project remeasurements. [USGS Kaikōura](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i) · [VanDecar and Crosson (1990), multichannel relative arrival times](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [Network datasets for the published station tables](../network_citations.tsv)
