# 2008-05-12 M7.9 Wenchuan, China · Alaska (azimuth 20°) (N=102)

N stations = 102 from 134 candidates. Retained stations span 35.4°–89.5°. The source time of the largest signed second-root beam is 53 s after origin. 73 one-second samples passed the peak and half-power footprint tests. The point-source response measures 74 × 43 km. Its peak-power history spans 10 s above 25% of maximum.

[All arrays for this earthquake](../README.md)

The station table identifies the vertical channels used in these figures. The event credits list the recording networks and dataset identifiers. [Network credits](../Network_credits.md) · [Backprojection method and map sources](../../../guides/backprojection.md)

## Peak power at every source time

[Second-root BP (N = 2)](Wenchuan_AK_az020_PeakAmps.txt)

Each text file has one row per second, including weak arrivals and the pre-origin noise. `Time` is seconds from catalog origin. `Lat` and `Lon` give the strongest observed grid cell in degrees north and east. `DataPeak` and `DataMedian` are the maximum and median observed beam power over grid cells with direct P coverage. `ARFPeak` is the maximum point-source beam power at the same time. These three columns retain their calculated scale after trace normalization. Divide each observed column by the largest DataPeak to reproduce relative observed power. Divide ARFPeak by its own maximum for the point-source curve.

![Station geometry and recorded seismograms](Wenchuan_fig1_data_AK_az020.png)

Figure 1. Vertical P seismograms for Wenchuan, China. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. 1 accepted station with negative or undefined broadband CCC omitted from the map. Panels b and c show the same 16 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the mean of all 102 peak-normalized traces (black). All four panels span −5 to +30 s. Alaska (azimuth 20°). N stations = 102. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Wenchuan_fig1_data_AK_az020.pdf)

![Time-integrated beam and rupture migration](Wenchuan_fig2_summary_AK_az020.png)

Figure 2. Wenchuan, China. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red half-power contour is the point-source response at its strongest time, shifted on the map for visibility. The star is the epicenter. Gray lines mark constant radial speeds. The dashed line fits epicentral distance at 63 isolated maxima from 16 to 113 s, weighted by beam power. Its slope is 2.70 km/s and its free intercept is -11.5 km. Each curve in panel c is normalized to its own maximum. Alaska (azimuth 20°). N stations = 102. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Wenchuan_fig2_summary_AK_az020.pdf)

![Point-source response](Wenchuan_fig4_arf_AK_az020.png)

Wenchuan, China. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 5 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Alaska (azimuth 20°). N stations = 102. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Wenchuan_fig4_arf_AK_az020.pdf)

![Rupture migration along the fitted axis](Wenchuan_fig3_velocity_AK_az020.png)

Wenchuan, China. Figure 3. Rupture speed estimate for the event of 2008-05-12T06:28:01, array AK_az020. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. On a measurable backward branch, dotted black and dashed purple lines show the origin-constrained and free-intercept fits to the same points. A positive backward speed denotes motion away from the epicenter. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Alaska (azimuth 20°). N stations = 102. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Wenchuan_fig3_velocity_AK_az020.pdf)

Movie. Wenchuan, China. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. Stars identify the epicenter. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Alaska (azimuth 20°). N stations = 102. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Second-root BP rupture migration, Alaska (azimuth 20°) (N=102)](Wenchuan_anim_AK_az020.mp4)

[Station decisions and shifts, wrapped](stations_AK_az020.md) · [Plain text](stations_AK_az020.txt) · [Broadband onset measurements](onsets_AK_az020.tsv) · [Relative beam power and point-source locations](peaks_AK_az020.txt) · [Figure 4 snapshot times and relative powers](Wenchuan_fig4_snapshot_times_AK_az020.tsv) · [Half-power footprint and location quality](peak-shape_AK_az020_root.tsv)

## EarthScope comparison

EarthScope supplied the archived comparison series. [IRIS DMC BackProjection dataset](https://doi.org/10.17611/dp/bp.1) · [Station membership](Wenchuan_station_membership_NA_AK_az020.tsv) · [EarthScope peak-amplitude file](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/2008.05.12.06.27.BP.N.2.0.25to1.0Hz.NA.PeakAmps.txt)

![Comparison with EarthScope station coverage, beam power and maximum locations](Wenchuan_EarthScope_comparison_NA_AK_az020.png)

Wenchuan, China. EarthScope did not publish a station list for this release. Station count and overlap are unknown. The station map is drawn from epoch coordinates. When EarthScope supplies a roster, colors distinguish common stations from stations used by one analysis. Peak locations are compared at common times relative to the catalog origin. An EarthScope square is shown when the local maximum passed the half-power footprint test and both images exceeded the plotting threshold. The historical archive supplies peak values, without the half-power footprint at each time. [Vector figure](Wenchuan_EarthScope_comparison_NA_AK_az020.pdf)
