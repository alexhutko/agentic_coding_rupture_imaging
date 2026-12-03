# Kaikōura, New Zealand · Australia (azimuth 300°)

N stations = 80 from 157 candidates. Retained stations span 34.7°–89.1°. The source time of the largest signed second-root beam is 14 s after origin. 52 one-second samples passed the peak and half-power footprint tests. The point-source response measures 55 × 50 km. Its peak-power history spans 10 s above 25% of maximum.

[All arrays for this earthquake](../README.md)

The station table identifies the vertical channels used in these figures. The event credits list the recording networks and dataset identifiers. [Network credits](../Network_credits.md) · [Backprojection method and map sources](../../../guides/backprojection.md)

## Peak power at every source time

[Signed Nth-root stack](Kaikoura_AU_az300_PeakAmps.txt) · [Linear stack](Kaikoura_AU_az300_linear_PeakAmps.txt)

Each text file has one row per second, including weak arrivals and the pre-origin noise. `Time` is seconds from catalog origin. `Lat` and `Lon` give the strongest observed grid cell in degrees north and east. `DataPeak` and `DataMedian` are the maximum and median observed beam power over grid cells with direct P coverage. `ARFPeak` is the maximum point-source beam power at the same time. These three columns retain their calculated scale after trace normalization. Divide each observed column by the largest DataPeak to reproduce relative observed power. Divide ARFPeak by its own maximum for the point-source curve.

![Station geometry and recorded seismograms](Kaikoura_fig1_data_AU_az300.png)

Figure 1. Vertical P seismograms for Kaikōura, New Zealand. Red stations enter the stack. Gray stations were excluded. Panels b and c show the same records at their epicentral distances before and after the static corrections. Traces are normalized by peak amplitude. Panels d and e show the shifted broadband and imaging-band seismograms and their mean (black). All four seismogram panels span −5 to +30 s relative to P. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Kaikoura_fig1_data_AU_az300.pdf)

![Time-integrated beam and rupture migration](Kaikoura_fig2_summary_AU_az300.png)

Figure 2. Kaikōura, New Zealand. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red half-power contour is the point- source response at its strongest time, shifted on the map for visibility. The star is the epicenter. Gray lines in panel b give 2, 3 and 4 km/s. Each curve in panel c is normalized to its own maximum. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Kaikoura_fig2_summary_AU_az300.pdf)

![Point-source response](Kaikoura_fig4_arf_AU_az300.png)

Kaikōura, New Zealand. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 5 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Both snapshot series use the observed local maxima marked on the lower left curve, including its 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Kaikoura_fig4_arf_AU_az300.pdf)

![Rupture migration along the fitted axis](Kaikoura_fig3_velocity_AU_az300.png)

Kaikōura, New Zealand. Figure 3. Rupture speed estimate for the event of 2016-11-13T11:02:56, array AU_az300. Position of the largest beam power (Nth-root stack) at each second, projected on the rupture axis through the epicenter (positive toward the side with more power), against time. Gray lines: 2, 3 and 4 km/s in both directions. Thick black line: power-weighted least-squares line through the origin (the hypocenter at the origin time) for the points on the positive side up to the time the far end is reached; this is the speed quoted. Thin dashed black line: the same points with a free intercept. Dash-dotted lines: the two ends used for the rupture length, between which 90% of the summed power of the points lies. None of these is drawn if the source is not resolved. Red dashes: the same projection for the array response, i.e. the apparent motion that a stationary point source would show. The slope measures apparent migration along this axis. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Kaikoura_fig3_velocity_AU_az300.pdf)

![Comparison of linear and signed second-root beams](Kaikoura_fig6_linear_vs_root_AU_az300.png)

Kaikōura, New Zealand. Figure 6. Linear (left) and signed Nth-root (right) beam power from the same stations and time windows. Shading gives time-integrated power, normalized separately for each map. Colored tracks join consecutive isolated one-second locations. Each circle has a boxed time in seconds after origin and marks a local power maximum or the strongest retained sample in a continuous interval. Circle area scales with beam power. The lower panel shows peak power across the grid for both stacks and the point-source response. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [Vector figure](Kaikoura_fig6_linear_vs_root_AU_az300.pdf)

**Movie.** Movie. Kaikōura, New Zealand. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. Stars identify the epicenter. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Australia (azimuth 300°). N stations = 80. Passband 0.25–1 Hz. Signed Nth-root stack, N = 2. [View movie](Kaikoura_anim_AU_az300.mp4)

[Station decisions and shifts, wrapped](stations_AU_az300.md) · [Plain text](stations_AU_az300.txt) · [Broadband onset measurements](onsets_AU_az300.tsv) · [Relative beam power and point-source locations](peaks_AU_az300.txt) · [Figure 4 snapshot times and relative powers](Kaikoura_fig4_snapshot_times_AU_az300.tsv) · [Half-power footprint and location quality](peak-shape_AU_az300_root.tsv)

## EarthScope comparison

EarthScope supplied the archived comparison series. [IRIS DMC BackProjection dataset](https://doi.org/10.17611/dp/bp.1) · [Station membership](Kaikoura_station_membership_AU_AU_az300.tsv) · [EarthScope peak-amplitude file](https://data.earthscope.org/archive/seismology/products/back_projections/events/2016/es-dp-bp_eseid-5197722/2016.11.13.11.02.BP.N.2.0.25to1.0Hz.AU.PeakAmps.txt)

![Comparison with EarthScope station coverage, beam power and maximum locations](Kaikoura_EarthScope_comparison_AU_AU_az300.png)

Kaikōura, New Zealand. EarthScope did not publish a station list for this release. Station count and overlap are unknown. The station map is drawn from epoch coordinates. When EarthScope supplies a roster, colors distinguish common stations from stations used by one analysis. Peak locations are compared at common times relative to the catalog origin. An EarthScope square is shown when the local maximum passed the half-power footprint test and both images exceeded the plotting threshold. The historical archive supplies peak values, without the half-power footprint at each time. [Vector figure](Kaikoura_EarthScope_comparison_AU_AU_az300.pdf)

## EarthScope comparison

EarthScope supplied the archived comparison series. [IRIS DMC BackProjection dataset](https://doi.org/10.17611/dp/bp.1) · [Station membership](Kaikoura_station_membership_EU_AU_az300.tsv) · [EarthScope peak-amplitude file](https://data.earthscope.org/archive/seismology/products/back_projections/events/2016/es-dp-bp_eseid-5197722/2016.11.13.11.02.BP.N.2.0.25to1.0Hz.EU.PeakAmps.txt)

![Comparison with EarthScope station coverage, beam power and maximum locations](Kaikoura_EarthScope_comparison_EU_AU_az300.png)

Kaikōura, New Zealand. EarthScope did not publish a station list for this release. Station count and overlap are unknown. The station map is drawn from epoch coordinates. When EarthScope supplies a roster, colors distinguish common stations from stations used by one analysis. Peak locations are compared at common times relative to the catalog origin. An EarthScope square is shown when the local maximum passed the half-power footprint test and both images exceeded the plotting threshold. The historical archive supplies peak values, without the half-power footprint at each time. [Vector figure](Kaikoura_EarthScope_comparison_EU_AU_az300.pdf)
