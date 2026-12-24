# M7.3 Namie Japan · 2022-03-16

Origin 2022-03-16T14:36:30.997000Z at 37.713°, 141.579°, depth 41.0 km. [USGS event](https://earthquake.usgs.gov/earthquakes/eventpage/us6000h519) · [Catalog index](../../README.md) · [Print page](../../../pdfs/catalog_results/2022/2022_03_16_M7.3_Namie_Japan_us6000h519/README.pdf)

![Stations retained by each array](Namie_Japan_station_arrays.png)

Station coverage for the M7.3 Namie Japan earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. [Full-resolution station map](Namie_Japan_station_arrays.pdf)

<!-- download statistics -->
## Download statistics

| Measure | Value |
|---|---|
| Search finished | December 10, 2026 |
| Candidate stations | 5,788 |
| Stations with a usable record | 4,117 (71.1%) |
| – downloaded in this search | 21 |
| – already on disk | 4,096 |
| No FDSNWS waveforms available | 1,671 (28.9%) |
| The data center failed | 0 (0.0%) |
| Never requested, or cut off | 0 (0.0%) |
| Stations used in the images | 753 |
| From EarthScope | 1,892 (46.0%) |
| From other data centers | 2,225 (54.0%), 14 centers |
| Download time | 5 s while data centers were working on requests; 9 s including time spent waiting for other earthquakes |
| Data center that took longest | AusPass, 5 s |
| Single request that took longest | AusPass, 4 s for seismograms from 43 stations |
| Data received | 1 MB |

| Data center | Stations | Share | Requests | Time | Received |
|---|---:|---:|---:|---:|---:|
| EarthScope | 1,892 | 46.0% | 0 | — | — |
| ORFEUS | 573 | 13.9% | 0 | — | — |
| INGV | 256 | 6.2% | 0 | — | — |
| SCEDC | 247 | 6.0% | 0 | — | — |
| EPOS-France | 162 | 3.9% | 0 | — | — |
| GEOFON | 161 | 3.9% | 0 | — | — |
| BGR | 137 | 3.3% | 0 | — | — |
| NOA | 137 | 3.3% | 0 | — | — |
| AusPass | 21 | 0.5% | 2 | 5 s | 1 MB |
| 6 others | 531 | 12.9% | 0 | — | — |

Stations are counted by the data center that delivered the usable record. Time is how long each center was working on at least one request. Several centers work at the same time, so their times add up to more than the total. Requests, times and data received are for this download only. They leave out seismograms that were already on disk. [How earthquakes are downloaded](../../../guides/data-acquisition.md)

**The images on this page were made on December 6, 2026, before this download finished.** They use the stations that were available then.
<!-- end download statistics -->

## W-phase magnitude

| Data through | Stations | Azimuthal gap | Calculated Mw | USGS catalog Mww | Variance reduction | Fit quality |
|---|---:|---:|---:|---:|---:|---|
| +20 min | 10 | 121.7° | 7.35 | 7.3 | 92.0% | good |
| +30 min | 26 | 40.7° | 7.35 | 7.3 | 88.4% | good |
| +45 min | 43 | 35.1° | 7.35 | 7.3 | 87.2% | good |

[Catalog W-phase magnitude](https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=us6000h519&format=xml&includeallmagnitudes=true).

![W-phase stations and displacement records](../../../guides/wphase/events/2022_03_16_M7.3_Namie_Japan_us6000h519/2022_03_16_M7.3_Namie_Japan_us6000h519_W_phase_station_fits.png)

All three stations shown were accepted. Their seismograms show the poorest, median and best three-component fits. Observed and calculated displacements are filtered to periods of 120–500 s. Map colors give the station variance reduction. [Station fits and full-size figure](../../../guides/wphase/events/2022_03_16_M7.3_Namie_Japan_us6000h519/README.md) · [W-phase method](../../../guides/wphase.md)

[BP, MUSIC and CS on the same stations](../../../catalog_comparisons/2022/2022_03_16_M7.3_Namie_Japan_us6000h519/full/README.md)

Namie Japan. Figure 5. All arrays for the event of 2022-03-16T14:36:30 (M 7.3). Each map shows the time-summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [All-array comparison](Namie_Japan_fig5_arrays.pdf)

Each row links the original figure or movie. The station lists and network datasets identify the recording networks that contributed to these images. [Stations and channels](stations.tsv) · [Network datasets](networks.tsv) · [Methods and map sources](../../../REFERENCES.md) · [File checksums](media.tsv)

## Europe (azimuth 325°) (N=551)

N stations = 551. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Withholding one earthquake leaves a nearly collinear calibration geometry.

**[Stations and P seismograms](Namie_Japan_fig1_data_EU_az325.pdf)**

Figure 1. Vertical P seismograms for Namie Japan. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 21 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 551 peak-normalized traces (black). All four panels span −5 to +30 s. Europe (azimuth 325°). N stations = 551.

**[Beam power and source locations](Namie_Japan_fig2_summary_EU_az325.pdf)**

Figure 2. Namie Japan. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Europe (azimuth 325°). N stations = 551. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Namie_Japan_fig3_velocity_EU_az325.pdf)**

Namie Japan. Figure 3. Rupture speed estimate for the event of 2022-03-16T14:36:30, array EU_az325. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Europe (azimuth 325°). N stations = 551. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Namie_Japan_fig4_arf_EU_az325.pdf)**

Namie Japan. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 2.81838 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Europe (azimuth 325°). N stations = 551. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Namie_Japan_anim_EU_az325.mp4)**

Movie. Namie Japan. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Europe (azimuth 325°). N stations = 551. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Alaska (azimuth 50°) (N=183)

N stations = 183. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 1 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Namie_Japan_fig1_data_AK_az050.pdf)**

Figure 1. Vertical P seismograms for Namie Japan. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 15 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 183 peak-normalized traces (black). All four panels span −5 to +30 s. Alaska (azimuth 50°). N stations = 183.

**[Beam power and source locations](Namie_Japan_fig2_summary_AK_az050.pdf)**

Figure 2. Namie Japan. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Alaska (azimuth 50°). N stations = 183. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Namie_Japan_fig3_velocity_AK_az050.pdf)**

Namie Japan. Figure 3. Rupture speed estimate for the event of 2022-03-16T14:36:30, array AK_az050. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Alaska (azimuth 50°). N stations = 183. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Namie_Japan_fig4_arf_AK_az050.pdf)**

Namie Japan. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 2.81838 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Alaska (azimuth 50°). N stations = 183. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Namie_Japan_anim_AK_az050.mp4)**

Movie. Namie Japan. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Alaska (azimuth 50°). N stations = 183. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Australia (azimuth 135°) (N=18)

N stations = 18. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 0 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Namie_Japan_fig1_data_AU_az135.pdf)**

Figure 1. Vertical P seismograms for Namie Japan. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 4 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 18 peak-normalized traces (black). All four panels span −5 to +30 s. Australia (azimuth 135°). N stations = 18.

**[Beam power and source locations](Namie_Japan_fig2_summary_AU_az135.pdf)**

Figure 2. Namie Japan. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Australia (azimuth 135°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Namie_Japan_fig3_velocity_AU_az135.pdf)**

Figure 3. Namie Japan. The curve is the signed Nth-root peak beam power normalized to its maximum. No source maximum passed the isolation and power criteria, so this array gives no estimate of rupture velocity. Australia (azimuth 135°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Namie_Japan_fig4_arf_AU_az135.pdf)**

Namie Japan. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 2.81838 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Australia (azimuth 135°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Namie_Japan_anim_AU_az135.mp4)**

Movie. Namie Japan. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Australia (azimuth 135°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## West Asia (azimuth 311°) (N=32)

N stations = 32. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 1 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Namie_Japan_fig1_data_WA_az311.pdf)**

Figure 1. Vertical P seismograms for Namie Japan. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 12 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 32 peak-normalized traces (black). All four panels span −5 to +30 s. West Asia (azimuth 311°). N stations = 32.

**[Beam power and source locations](Namie_Japan_fig2_summary_WA_az311.pdf)**

Figure 2. Namie Japan. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. West Asia (azimuth 311°). N stations = 32. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Namie_Japan_fig3_velocity_WA_az311.pdf)**

Namie Japan. Figure 3. Rupture speed estimate for the event of 2022-03-16T14:36:30, array WA_az311. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. West Asia (azimuth 311°). N stations = 32. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Namie_Japan_fig4_arf_WA_az311.pdf)**

Namie Japan. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 2.81838 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. West Asia (azimuth 311°). N stations = 32. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Namie_Japan_anim_WA_az311.mp4)**

Movie. Namie Japan. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. West Asia (azimuth 311°). N stations = 32. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.
