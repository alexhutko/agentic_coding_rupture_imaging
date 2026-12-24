# M8.2 Fiji · 2018-08-19

Origin 2018-08-19T00:19:40.670000Z at -18.113°, -178.153°, depth 600.0 km. [USGS event](https://earthquake.usgs.gov/earthquakes/eventpage/us1000gcii) · [Catalog index](../../README.md) · [Print page](../../../pdfs/catalog_results/2018/2018_08_19_M8.2_Fiji_us1000gcii/README.pdf)

![Stations retained by each array](Fiji_station_arrays.png)

Station coverage for the M8.2 Fiji earthquake. Colors identify the regional arrays. Open black circles identify GSN stations included in the low-frequency stack. [Full-resolution station map](Fiji_station_arrays.pdf)

<!-- download statistics -->
## Download statistics

| Measure | Value |
|---|---|
| Search finished | December 10, 2026 |
| Candidate stations | 2,422 |
| Stations with a usable record | 1,772 (73.2%) |
| – downloaded in this search | 63 |
| – already on disk | 1,709 |
| No FDSNWS waveforms available | 650 (26.8%) |
| The data center failed | 0 (0.0%) |
| Never requested, or cut off | 0 (0.0%) |
| Stations used in the images | 337 |
| From EarthScope | 1,368 (77.2%) |
| From other data centers | 404 (22.8%), 5 centers |
| Download time | 13 s while data centers were working on requests; 50 s including time spent waiting for other earthquakes |
| Data center that took longest | AusPass, 12 s |
| Single request that took longest | AusPass, 11 s for seismograms from 107 stations |
| Data received | 5 MB |

| Data center | Stations | Share | Requests | Time | Received |
|---|---:|---:|---:|---:|---:|
| EarthScope | 1,368 | 77.2% | 0 | — | — |
| SCEDC | 232 | 13.1% | 0 | — | — |
| NCEDC | 70 | 4.0% | 0 | — | — |
| AusPass | 63 | 3.6% | 2 | 12 s | 5 MB |
| GEOFON | 34 | 1.9% | 0 | — | — |
| EPOS-France | 5 | 0.3% | 0 | — | — |

Stations are counted by the data center that delivered the usable record. Time is how long each center was working on at least one request. Several centers work at the same time, so their times add up to more than the total. Requests, times and data received are for this download only. They leave out seismograms that were already on disk. [How earthquakes are downloaded](../../../guides/data-acquisition.md)

**The images on this page were made on December 6, 2026, before this download finished.** They use the stations that were available then.
<!-- end download statistics -->

## W-phase magnitude

| Data through | Stations | Azimuthal gap | Calculated Mw | USGS catalog Mww | Variance reduction | Fit quality |
|---|---:|---:|---:|---:|---:|---|
| +20 min | 8 | 100.0° | 8.20 | 8.2 | 91.5% | good |
| +30 min | 17 | 71.9° | 8.21 | 8.2 | 91.2% | good |
| +45 min | 33 | 68.3° | 8.21 | 8.2 | 93.0% | good |

[Catalog W-phase magnitude](https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=us1000gcii&format=xml&includeallmagnitudes=true).

![W-phase stations and displacement records](../../../guides/wphase/events/2018_08_19_M8.2_Fiji_us1000gcii/2018_08_19_M8.2_Fiji_us1000gcii_W_phase_station_fits.png)

All three stations shown were accepted. Their seismograms show the poorest, median and best three-component fits. Observed and calculated displacements are filtered to periods of 200–1000 s. Map colors give the station variance reduction. [Station fits and full-size figure](../../../guides/wphase/events/2018_08_19_M8.2_Fiji_us1000gcii/README.md) · [W-phase method](../../../guides/wphase.md)

[BP, MUSIC and CS on the same stations](../../../catalog_comparisons/2018/2018_08_19_M8.2_Fiji_us1000gcii/full/README.md)

Fiji. Figure 5. All arrays for the event of 2018-08-19T00:19:40 (M 8.2). Each map shows the time- summed beam power of the Nth-root stack for one array, normalized to its maximum; circles are the location of the largest beam power at each second, colored by time after origin, area proportional to power (same extent, color scales and symbols as Figure 2; arrows point to the arrays). COMBINED is the sum of the normalized images of the regional arrays with quality grade A or B; each array was aligned separately, so this is an incoherent sum, not a joint stack. GLOBAL_LF uses stations at all azimuths in the low band, with polarities flipped where needed. Bottom: largest beam power against time for every array, and a table of the rupture numbers ("n/a" where the source is not resolved or a value could not be measured). Beam power is relative beam power. [All-array comparison](Fiji_fig5_arrays.pdf)

Each row links the original figure or movie. The station lists and network datasets identify the recording networks that contributed to these images. [Stations and channels](stations.tsv) · [Network datasets](networks.tsv) · [Methods and map sources](../../../REFERENCES.md) · [File checksums](media.tsv)

## Alaska (azimuth 30°) (N=273)

N stations = 273. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 2 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Fiji_fig1_data_AK_az030.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 10 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 273 peak-normalized traces (black). All four panels span −5 to +30 s. Alaska (azimuth 30°). N stations = 273.

**[Beam power and source locations](Fiji_fig2_summary_AK_az030.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Alaska (azimuth 30°). N stations = 273. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_AK_az030.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array AK_az030. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Alaska (azimuth 30°). N stations = 273. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_AK_az030.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Alaska (azimuth 30°). N stations = 273. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_AK_az030.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Alaska (azimuth 30°). N stations = 273. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Australia (azimuth 240°) (N=17)

N stations = 17. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 1 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Fiji_fig1_data_AU_az240.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 7 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 17 peak-normalized traces (black). All four panels span −5 to +30 s. Australia (azimuth 240°). N stations = 17.

**[Beam power and source locations](Fiji_fig2_summary_AU_az240.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Australia (azimuth 240°). N stations = 17. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_AU_az240.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array AU_az240. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Australia (azimuth 240°). N stations = 17. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_AU_az240.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Australia (azimuth 240°). N stations = 17. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_AU_az240.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Australia (azimuth 240°). N stations = 17. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Northeast China (azimuth 310°) (N=22)

N stations = 22. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 3 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Fiji_fig1_data_NEC_az310.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 12 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 22 peak-normalized traces (black). All four panels span −5 to +30 s. Northeast China (azimuth 310°). N stations = 22.

**[Beam power and source locations](Fiji_fig2_summary_NEC_az310.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Northeast China (azimuth 310°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_NEC_az310.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array NEC_az310. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Northeast China (azimuth 310°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_NEC_az310.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Northeast China (azimuth 310°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_NEC_az310.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Northeast China (azimuth 310°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Antarctica (azimuth 160°) (N=11)

N stations = 11. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. Usable relative P times for 0 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Fiji_fig1_data_ANT_az160.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 5 stations sampled by distance at the imaging band. Panels d and e show 11 traces sampled across the accepted CCC range and the arithmetic mean of all 11 peak-normalized traces (black). All four panels span −5 to +30 s. Antarctica (azimuth 160°). N stations = 11.

**[Beam power and source locations](Fiji_fig2_summary_ANT_az160.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Antarctica (azimuth 160°). N stations = 11. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_ANT_az160.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array ANT_az160. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Antarctica (azimuth 160°). N stations = 11. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_ANT_az160.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Antarctica (azimuth 160°). N stations = 11. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_ANT_az160.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Antarctica (azimuth 160°). N stations = 11. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## South America (azimuth 137°) (N=18)

N stations = 18. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. No tested correction for this event, array and band.

**[Stations and P seismograms](Fiji_fig1_data_SA_az137.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 11 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 18 peak-normalized traces (black). All four panels span −5 to +30 s. South America (azimuth 137°). N stations = 18.

**[Beam power and source locations](Fiji_fig2_summary_SA_az137.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. South America (azimuth 137°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_SA_az137.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array SA_az137. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. South America (azimuth 137°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_SA_az137.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. South America (azimuth 137°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_SA_az137.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. South America (azimuth 137°). N stations = 18. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## East Asia (azimuth 313°) (N=22)

N stations = 22. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. No tested correction for this event, array and band.

**[Stations and P seismograms](Fiji_fig1_data_EA_az313.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 12 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 22 peak-normalized traces (black). All four panels span −5 to +30 s. East Asia (azimuth 313°). N stations = 22.

**[Beam power and source locations](Fiji_fig2_summary_EA_az313.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. East Asia (azimuth 313°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_EA_az313.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array EA_az313. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. East Asia (azimuth 313°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_EA_az313.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. East Asia (azimuth 313°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_EA_az313.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. East Asia (azimuth 313°). N stations = 22. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Australia (azimuth 254°) (N=16)

N stations = 16. P-wave passband 0.25–1 Hz. Ordinary iasp91 P times. No tested correction for this event, array and band.

**[Stations and P seismograms](Fiji_fig1_data_AU_az254.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 8 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 16 peak-normalized traces (black). All four panels span −5 to +30 s. Australia (azimuth 254°). N stations = 16.

**[Beam power and source locations](Fiji_fig2_summary_AU_az254.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Australia (azimuth 254°). N stations = 16. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_AU_az254.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array AU_az254. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Australia (azimuth 254°). N stations = 16. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_AU_az254.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Australia (azimuth 254°). N stations = 16. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_AU_az254.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Australia (azimuth 254°). N stations = 16. Passband 0.25–1 Hz. Signed Nth-root stack, N = 3.

## Global (GSN) (N=17)

N stations = 17. P-wave passband 0.05–0.25 Hz. Ordinary iasp91 P times. Usable relative P times for 0 of 8 nearby earthquakes. At least four locations are needed to test a correction.

**[Stations and P seismograms](Fiji_fig1_data_GLOBAL_LF.pdf)**

Figure 1. Vertical P seismograms for Fiji. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 10 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the arithmetic mean of all 17 peak-normalized traces (black). All four panels span −5 to +30 s. Global (GSN). N stations = 17.

**[Beam power and source locations](Fiji_fig2_summary_GLOBAL_LF.pdf)**

Figure 2. Fiji. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red oval is the contour at 50% of the peak power of the array response function (ARF), the image of a synthetic point source, at its strongest time. It is shifted on the map for visibility. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Global (GSN). N stations = 17. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 3.

**[Rupture migration](Fiji_fig3_velocity_GLOBAL_LF.pdf)**

Fiji. Figure 3. Rupture speed estimate for the event of 2018-08-19T00:19:40, array GLOBAL_LF. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Global (GSN). N stations = 17. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 3.

**[Source snapshots and array response](Fiji_fig4_arf_GLOBAL_LF.pdf)**

Fiji. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 4.76597 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 7.5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Global (GSN). N stations = 17. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 3.

**[Animation](Fiji_anim_GLOBAL_LF.mp4)**

Movie. Fiji. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Global (GSN). N stations = 17. Passband 0.05–0.25 Hz. Signed Nth- root stack, N = 3.
