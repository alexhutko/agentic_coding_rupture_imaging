# 2018-09-28 M7.5 Palu, Indonesia · Global (GSN) (N=31)

N stations = 31 from 63 candidates. Retained stations span 30.2°–89.7°. The source time of the largest signed second-root beam is 17 s after origin. 0 one-second samples passed the peak and half-power footprint tests. The point-source response measures 60 × 43 km. Its peak-power history spans 18 s above 25% of maximum.

[All arrays for this earthquake](../README.md)

The station table identifies the vertical channels used in these figures. The event credits list the recording networks and dataset identifiers. [Network credits](../Network_credits.md) · [Backprojection method and map sources](../../../guides/backprojection.md)

## Peak power at every source time

[Second-root BP (N = 2)](Palu_GLOBAL_LF_PeakAmps.txt)

Each text file has one row per second, including weak arrivals and the pre-origin noise. `Time` is seconds from catalog origin. `Lat` and `Lon` give the strongest observed grid cell in degrees north and east. `DataPeak` and `DataMedian` are the maximum and median observed beam power over grid cells with direct P coverage. `ARFPeak` is the maximum point-source beam power at the same time. These three columns retain their calculated scale after trace normalization. Divide each observed column by the largest DataPeak to reproduce relative observed power. Divide ARFPeak by its own maximum for the point-source curve.

![Station geometry and recorded seismograms](Palu_fig1_data_GLOBAL_LF.png)

Figure 1. Vertical P seismograms for Palu, Indonesia. The map colors accepted stations by 0.02–1 Hz first-P correlation with the stack of the other stations. Shading marks the correlation window on the aligned traces. Panels b and c show the same 15 stations sampled by distance at the imaging band. Panels d and e show 12 traces sampled across the accepted CCC range and the mean of all 31 peak-normalized traces (black). All four panels span −5 to +30 s. Global (GSN). N stations = 31. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 2. [Vector figure](Palu_fig1_data_GLOBAL_LF.pdf)

![Time-integrated beam and rupture migration](Palu_fig2_summary_GLOBAL_LF.png)

Figure 2. Palu, Indonesia. Time-integrated beam power is normalized to its maximum. The colored track follows consecutive isolated one-second maxima above 5% of peak beam power. A boxed time marks each local power maximum along a continuous track, including the strongest retained sample in each interval. Circle area scales with power. The red half-power contour is the point-source response at its strongest time, shifted on the map for visibility. The star is the epicenter. Gray lines mark constant radial speeds. The array does not resolve the spatial extent of the source. Each curve in panel c is normalized to its own maximum. Global (GSN). N stations = 31. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 2. [Vector figure](Palu_fig2_summary_GLOBAL_LF.pdf)

![Point-source response](Palu_fig4_arf_GLOBAL_LF.png)

Palu, Indonesia. Figure 4. Observed beam power (left) and the response to a point source at the hypocenter (right). The synthetic P pulse is a triangle 3.54813 s wide, filtered and stacked with the observed array geometry. Top maps show time-integrated power, each scaled to its maximum. Each column shows local maxima of its own power history. Open circles below identify the maps above, including each series’ 100% maximum. Up to six pulses separated by at least 5 s are shown. Additional pulses must reach 5% after origin. Snapshot color and printed percentages are relative to the maximum over all times in that column. The final snapshot in each series carries a distance scale. Global (GSN). N stations = 31. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 2. [Vector figure](Palu_fig4_arf_GLOBAL_LF.pdf)

![Rupture migration along the fitted axis](Palu_fig3_velocity_GLOBAL_LF.png)

Figure 3. Palu, Indonesia. The curve is the signed Nth-root peak beam power normalized to its maximum. No source maximum passed the isolation and power criteria, so this array gives no estimate of rupture velocity. Global (GSN). N stations = 31. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 2. [Vector figure](Palu_fig3_velocity_GLOBAL_LF.pdf)

Movie. Palu, Indonesia. The opening and closing frames show time-integrated relative beam power. Between them, the left map shows the observations and the right map the point-source response at one-second intervals. Stars identify the epicenter. The arrow points toward the regional array. An open circle marks an isolated observed peak above the plotting threshold, or a point-source peak above the same fraction of its own maximum. A small solid dot marks the maximum in other frames. A dot in the lower left margin denotes an identically zero field with no unique location. The traces below show peak power relative to the maximum over time for each column. Global (GSN). N stations = 31. Passband 0.05–0.25 Hz. Signed Nth-root stack, N = 2. [Second-root BP rupture migration, Global (GSN) (N=31)](Palu_anim_GLOBAL_LF.mp4)

[Station decisions and shifts, wrapped](stations_GLOBAL_LF.md) · [Plain text](stations_GLOBAL_LF.txt) · [Broadband onset measurements](onsets_GLOBAL_LF.tsv) · [Relative beam power and point-source locations](peaks_GLOBAL_LF.txt) · [Figure 4 snapshot times and relative powers](Palu_fig4_snapshot_times_GLOBAL_LF.tsv) · [Half-power footprint and location quality](peak-shape_GLOBAL_LF_root.tsv)

## EarthScope comparison

EarthScope supplied the archived comparison series. [IRIS DMC BackProjection dataset](https://doi.org/10.17611/dp/bp.1) · [Station membership](Palu_station_membership_GSN_GLOBAL_LF.tsv) · [EarthScope peak-amplitude file](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/2018.09.28.10.02.BP.N.2.0.05to0.25Hz.GSN.PeakAmps.txt)

![Comparison with EarthScope station coverage, beam power and maximum locations](Palu_EarthScope_comparison_GSN_GLOBAL_LF.png)

Palu, Indonesia. EarthScope did not publish a station list for this release. Station count and overlap are unknown. The station map is drawn from epoch coordinates. When EarthScope supplies a roster, colors distinguish common stations from stations used by one analysis. Peak locations are compared at common times relative to the catalog origin. An EarthScope square is shown when the local maximum passed the half-power footprint test and both images exceeded the plotting threshold. The historical archive supplies peak values, without the half-power footprint at each time. [Vector figure](Palu_EarthScope_comparison_GSN_GLOBAL_LF.pdf)
