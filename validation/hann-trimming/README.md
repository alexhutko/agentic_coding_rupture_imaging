# Wenchuan, China · Truncating the Hann tapers

**Keep the full tapers.** On Wenchuan's 100- and 25-station arrays in Europe and Alaska, cutting both tapers at 10% of their peak weight preserved all 31 signed second-root local maxima at the same second and 2 km grid point. The estimated whole-event saving was 0.3 s in a measured 749 s run. Cutting at 20% saved an estimated 3.4 s and moved a European peak 4.45 km on the catalog grid. Apparent rupture velocity was stable even at 50%, but additional local maxima appeared as the averaging windows shortened. [Print report](../../pdfs/validation/hann-trimming/README.pdf)

| Cutoff | Samples kept, 5 s / 10 s | Root peaks >4 km, of 31 | Max. shift (km) | Max. shift (s) | New peaks above 5% | Est. event saving, s (%) |
|---|---:|---:|---:|---:|---:|---:|
| Full | 21 / 39 | 0 | 0 | 0 | 0 | Reference |
| 10% | 17 / 31 | 0 | 0 | 0 | 0 | 0.3 (0.04%) |
| 20% | 15 / 29 | 1 | 4.45 | 0 | 1 | 3.4 (0.46%) |
| 30% | 13 / 25 | 5 | 8.82 | 1 | 3 | 2.4 (0.32%) |
| 50% | 11 / 19 | 7 | 8.82 | 1 | 6 | 2.3 (0.31%) |

All 31 reference pulses were recovered. The largest time shift was 1 s, so no matched pulse exceeded both 4 km and 2 s. The table flags the spatial limit independently. Additional peaks are distinct trial maxima above 5% of the event maximum with no matched control maximum above 5%. A match uses time alone. [Every peak, power, location and lobe assessment](Wenchuan_peak_shifts.tsv) · [Per-array results for both stacks](Wenchuan_summary.tsv)

A 10% cutoff keeps about 98.2% of the original weight of either Hann window. Each cropped taper is renormalized to unit sum. At 50% the 5 s and 10 s windows retain 81.9% and 79.3% of their original weight. The remaining support still exceeds the one-second map interval. Adjacent maps share their beam samples, so the station sums throughout the rupture are needed at every cutoff. Even at 50%, shortening the padding at the beginning and end removes only 30 of 753 time slices. The two temporal FFT convolutions also run on slightly shorter arrays. [Weights and retained support](Wenchuan_taper_weights.tsv)

![Wenchuan beam power at 27 s in Alaska and a magnified European source at 99 s](Wenchuan_Hann_taper_comparison.png)

**Figure 1.** M7.9 Wenchuan, China, 12 May 2008. Columns show the full tapers and 20% and 50% cutoffs applied to both averages. Top panels show the 100-station Alaskan array at 27 s on the movie scale. Brown contours enclose power above 12% of each run’s event maximum. The star marks the epicenter. Lower panels enlarge the 99 s source in the 100-station European array on one scale common to all three panels at that second. Circles mark the 2 km grid maxima, crosses mark the full-taper 2 km grid maximum in the lower panels, and arrows point toward each array. The lower row spans approximately 38 km east to west. [Vector figure](Wenchuan_Hann_taper_comparison.pdf)

## Peak timing and rupture migration

The primary result uses the signed second-root beam. The 99 s pulse in Europe had 9.5% of maximum power and an isolated lobe. At 20%, its maximum moved 4.45 km on the 2 km grid. Rescanning its lobe on a 0.5 km mesh located the same maximum in both runs. The converse occurred for Alaska with 25 stations. Its 102 s pulse stayed on the same catalog grid point but moved 5.27 km on the finer mesh. That pulse had 11% of maximum power and a poorly isolated lobe. Across all 31 pulses, 0, 1, 4 and 5 exceeded 4 km on the finer mesh at 10%, 20%, 30% and 50%. These displacements quantify sensitivity of the maximum within a lobe. The point-source response determines resolving power. [Native and refined positions](Wenchuan_refined_peaks.tsv)

The linear beam supplies a separate check. At 10% on both tapers, one of 32 linear peaks moved 8.22 km. It shifted from 31 to 32 s in the 25-station Alaskan array. Neither time had an isolated maximum. At 20%, 30% and 50%, one, two and five linear peaks exceeded 4 km. All 32 were recovered at each cutoff. [Linear and signed second-root comparisons](Wenchuan_peak_shifts.tsv)

We fitted distance along N45°E against time through the hypocenter, including only common, compact source locations. The 11 seconds shared by all four station sets and all 13 taper configurations span 21–59 s. On these same seconds the full-taper speeds were 2.28 and 2.21 km/s in Europe (100 and 25 stations), and 2.45 and 2.46 km/s in Alaska. The largest change in any of those four fits was 0.014 km/s. Within each region, more of the rupture was common to every taper choice. The European fits used 41 seconds through 89 s, and the Alaskan fits used 33 seconds through 99 s. Across the four joint cutoffs these longer fits changed by at most 0.008 km/s. The linear maxima provided insufficient common, isolated migration for the same test. [Speeds, distance spans and exact seconds](Wenchuan_speeds.tsv)

## Faint power in the animations

For each second from origin time through 110 s we measured the area newly reaching 12% of the event maximum, a light brown on the catalog movie scale. We excluded the connected 12% contour of the full-taper point-source response, translated to the untrimmed observed maximum for that second. The comparison uses the same area in all runs. The values include sidelobes and possible secondary radiation. The pre-origin measurement gives a separate estimate of seismic background.

| Cutoff on both tapers | Largest newly light-brown area (% of valid map) | Largest increase in median pre-origin peak power |
|---|---:|---:|
| 10% | 0.004% | 1.6% |
| 20% | 0.006% | 3.0% |
| 30% | 0.012% | 4.2% |
| 50% | 0.042% | 13.6% |

At 50% the largest newly visible area occurred at 27 s in both Alaskan station sets. In each it covered 42 of 100,489 map cells on the movie scale. Holding the normalization fixed at the untrimmed event maximum gave a largest newly visible area of 0.123% across all four station sets. The largest increase in total visible area disconnected from the main maximum was 0.143 percentage points. The median pre-origin peak power remained below 0.041% of the untrimmed event maximum in every case. The table of frames includes 8%, 12% and 20% color levels, and the largest separate patch. [Frame-by-frame background measurements](Wenchuan_frame_background.tsv)

**Movies 1 and 2.** Each movie shows 0.25–1 Hz second-root beam power in Wenchuan at one-second intervals from −30 to +150 s. The upper row uses 100 stations and the lower row 25. Columns show full tapers and both-taper cutoffs of 10%, 20%, 30% and 50%. Colors use each run’s event maximum. An open circle marks an isolated maximum above 5% and a small dot marks other maxima. Stars mark the epicenter, arrows point toward the array, and dashed blue lines show mapped plate boundaries. The opening and closing frames show time-integrated power. [Europe movie](Wenchuan_EU_Hann_tapers.mp4) · [Alaska movie](Wenchuan_AK_Hann_tapers.mp4)

## How much time the cutoff saves

The one-CPU catalog receipt for the current Wenchuan settings recorded 749.0 s from cached data through figures and movies. Its six regional arrays spent 97.5 s forming and averaging the observed beams and 39.2 s on their point-source responses. We timed those two stages at all 13 taper configurations, using 4,096 distributed grid points, the complete time interval and the actual 100- and 25-station observations and weights. Six paired repeats reversed control/trial order. Each repeat supplied a median fractional change across the four station sets for each stage, applied to the corresponding measured regional time. The absolute savings in the first table are medians of those six whole-event projections. The other event stages and the global array retain their measured times.

At 10%, the six projections ranged from 2.0 s slower to 5.4 s faster. At 20%, they ranged from 1.2 to 7.3 s faster. All 72 projections of a regional taper change gave less than 1% whole-event saving. The 10% whole-event target is 75 s. These are estimates for one earthquake on a shared CPU host. The complete Wenchuan event was timed with full tapers. [Paired wall times](Wenchuan_paired_scan_times.tsv) · [Whole-event projections](Wenchuan_whole_event_time.tsv)

## Separate tests and reproduction

We tested the 5 s window alone, the 10 s window alone, and both together at each cutoff. Trimming just one window at 20% left all 31 signed second-root peaks on their original grid points and seconds. At 30%, trimming the 5 s window displaced one peak beyond 4 km. Trimming the 10 s window displaced three. At 50%, the corresponding counts were two and nine. These tests all used the 0.26 s regional stack sampling interval, full-length 50 Hz seismograms, identical P-arrival corrections, both observed stacks, and both identically weighted point-source responses. Within each station set all taper trials reused the same unsmoothed station sums. The 52 full-grid calculations include four controls. Each control reproduced the archived 0.26 s linear and second-root peak coordinates, powers, spatial medians and lobe classifications at every reported second.

Prepare the 100- and 25-station European and Alaskan inputs as in the Wenchuan beam-interval experiment. WORK holds intermediate grids and REPORT holds the published tables and figures. EVENT is the completed, single-CPU, frequency-scaled catalog event directory with its receipt in the adjacent progress directory. Use the host resource guard for each command. [Original inputs, station lists and grid](../beam-interval/README.md#experiment)

```text
python codes/check_hann_tapers.py INPUTS WORK --workers 4
python codes/time_hann_tapers.py INPUTS WORK --workers 4
python codes/compare_hann_tapers.py INPUTS WORK REPORT EVENT --workers 4
python codes/plot_hann_tapers.py INPUTS WORK REPORT --workers 2
```

The timing and displacement measurements use Wenchuan P records and the signed Nth-root beam. The percentages and velocity comparisons are measured in this experiment. [Wenchuan origin](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [Muirhead and Datt (1976), Nth-root array processing](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x) · [Network datasets for the published station tables](../network_citations.tsv)
