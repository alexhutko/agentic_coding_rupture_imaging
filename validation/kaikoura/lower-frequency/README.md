# Kaikōura, New Zealand — revised Antarctic-array backprojection

**In short:** Kaikōura seen from Antarctica and southern South America, after aligning the first P at lower frequency. 51 of 57 stations were used, and the strongest P waves came 66 s after the origin time.

The fixed input comprises 57 stations in Antarctica and southern South America. The first MCCC pass used 0.025–0.25 Hz and a ±7.5 s lag search. Its correlation window ran from −5 to +17.12 s relative to predicted P and contained 44.5% of the peak absolute low-frequency stack amplitude. After the regional-band refinement and independent broadband onset checks, 51 stations contributed to the 0.25–1 Hz beam. The signed second-root stack has its largest power at 66 s after origin. Thirty-six one-second samples passed the half-power footprint and 5% tests. Consecutive samples overlap in time because the power is smoothed. [Station decisions](stations_ANT_az160.txt) · [Onset measurements](onsets_ANT_az160.tsv) · [Source times and positions](peaks_ANT_az160.txt)

![Kaikōura Antarctic and Chilean stations and P seismograms](Kaikoura_fig1_data_ANT_az160.png)

**Figure 1.** Kaikōura, New Zealand. Station geometry and P seismograms before and after MCCC for the 0.025–0.25 Hz first pass. N stations = 51. The lower panels compare broadband and imaging-band traces over the same −5 to +30 s interval. [Vector figure](Kaikoura_fig1_data_ANT_az160.pdf)

![Kaikōura revised beam-power map](Kaikoura_fig2_summary_ANT_az160.png)

**Figure 2.** Kaikōura, New Zealand. The synthetic half-power lobe measures about 95 × 39 km, with its long axis at azimuth 135°. This limits how finely the time-integrated 0.25–1 Hz source can be located along the northwest–southeast direction. Circle fill indicates time. Only isolated half-power lobes receive a circle. Compare the migration with smearing of the point source in the right panel of the movie and in the array-response figure. [Vector figure](Kaikoura_fig2_summary_ANT_az160.pdf) · [Point-source response](Kaikoura_fig4_arf_ANT_az160.pdf)

**Movie.** Kaikōura, New Zealand. Observed and point-source power are sampled every second and displayed at six frames per second. The time-integrated maps appear at the beginning and end. [View movie](Kaikoura_anim_ANT_az160.mp4) · [Frame checks](movie-check.tsv)

[First-pass sensitivity](../README.md) · [Whole-event timings](../../timing/README.md)

## Peak amplitudes by source time

The files contain time from origin, peak latitude and longitude, observed maximum and median power, and maximum point-source power at every second. [Signed second-root stack](Kaikoura_ANT_az160_PeakAmps.txt) · [Figure 4 snapshot times](Kaikoura_fig4_snapshot_times_ANT_az160.tsv)

The fixed Antarctic station control uses the investigator-supplied Kaikōura example. The revised station shifts and peak series were calculated here. [USGS origin](https://earthquake.usgs.gov/earthquakes/eventpage/us1000778i) · [First-arrival comparison](../README.md) · [Event interpretation and independent rupture study](../../../reference_results/2016_11_13_M7.8_Amberley_New_Zealand_us1000778i/Interpretation.md)
