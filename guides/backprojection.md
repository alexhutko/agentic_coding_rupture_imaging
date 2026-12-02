# Teleseismic P-wave backprojection

Backprojection locates coherent P-wave radiation as a function of time. The same rupture can radiate differently toward Europe and North America. A maximum seen by one array can move as the wave train changes even for a stationary source. Compare the observations with the array response and with independent arrays before interpreting migration. [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576)

## Stations and P arrival times

Search all azimuths at epicentral distances of 30°–90° through the EarthScope federation. Request vertical broadband channels from all listed networks. Prefer HHZ when both HHZ and BHZ are available at one station. Remove the instrument response and filter the seismograms. Regional arrays use 0.25–1 Hz. A global array uses 0.05–0.25 Hz and requires particular care where the polarity of P changes across the focal sphere.

The initial travel times follow iasp91. Cross-correlating the beginnings of the P waves gives a static correction at each station. Inspect the broadband seismograms along with the filtered traces. At Kaikōura a coherent later pulse can mask disagreement over the first arrival.

## Time sampling

At an epicentral distance of 90°, iasp91 gives 4.639 s/degree for direct P at 10 km depth, or 0.04172 s/km. A 0.040 s sample interval corresponds to 0.96 km of displacement directly toward the station. The nearest-sample error is at most half that interval. The difference in slowness *between stations*, the frequency band and the array aperture determine the horizontal resolving power.

For Kaikōura, 13 vertical seismograms in the supplied archive had native sampling rates of at least 50 Hz and sufficient P coverage. Nine pairs within 15° of each other had peak correlation ≥0.65 in the 0.25–1 Hz band. Each pair was measured at 25, 40 and 50 Hz after antialias filtering, using a three-point parabolic fit to the correlation maximum. The median and largest absolute lag changes from 50 to 25 Hz were 0.000125 and 0.000198 s. At 40 Hz they were 0.000013 and 0.000024 s. The sample-rate comparison uses the same observations and passband at all three rates. Timing errors from picking different arrivals can be orders of magnitude larger. [Per-pair measurements](../validation/sampling/station-pair-lags.tsv)

## Image sampling and beam power

The horizontal grid has a target interval of 2 km at the epicenter. The search area grows with magnitude. The linear beam is the weighted sum of the shifted, peak-normalized seismograms. The signed Nth-root beam gives progressively less weight to signals that differ in polarity across the array. Squaring and averaging each beam in time gives beam power. A point-source calculation with the same stations, passband and time averaging gives the array response. The spatial grid and the one-second output interval describe the sampling of the image. The array response supplies an empirical measure of its resolution.
