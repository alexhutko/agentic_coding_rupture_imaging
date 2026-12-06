# Teleseismic P-wave backprojection

Third-root BP tracks coherent P radiation and tests whether the array can resolve the inferred path. Allow about 15–20 s for the cached 46-station Vanuatu example.

**Method and code.** The Python processing follows the investigator-supplied Backprojection code and the IRIS DMC Data Products Team’s EarthScope algorithm. Numba compiles the delay-and-stack loops. Credit Ishii and colleagues for teleseismic rupture tracking and Koper and colleagues for the multi-array application. [Ishii et al. (2005)](https://doi.org/10.1038/nature03675) · [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576) · [IRIS DMC software](https://doi.org/10.17611/dp/bp.code.1) · [Pinned EarthScope code](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2)

| Measurement | Fast | Full | Data after origin |
|---|---:|---:|---|
| BP, Vanuatu | 15 s | 20 s | through about +15 min |

The two-CPU Vanuatu times include reading cached waveforms, alignment, imaging, figures and movie with ordinary P travel times. A historical download adds about 5 min in a broad federated search. Full may also search for calibration events. [Measured times and recording windows](../validation/timing/method_wall_time.tsv) · [Choose a method](README.md)

To judge how trace normalization, station weights and aftershock calibration affect the rupture path, compare the Gorkha maps and synchronized movies on identical stations. [Trace policy](../validation/station-treatments/README.md#bp-trace-policy) · [Station weights](../validation/station-treatments/README.md#station-weights) · [Aftershock correction](../validation/station-treatments/README.md#aftershock-slowness-correction)

The production stack uses N=3. Figure 1 shows the observed seismograms and their arithmetic mean after first-P alignment. Figures 2–5 and the movie use the third-root beam. In a comparison, the same root is applied to the synthetic point-source pulse. [Peak amplitude and rupture extent for three stacking roots](../validation/bp-roots/README.md) · [First run and presets](README.md)


Backprojection locates coherent P-wave radiation as a function of time. The same rupture can radiate differently toward Europe and North America. A maximum seen by one array can move as the wave train changes even for a stationary source. Compare the observations with the array response and with independent arrays before interpreting migration. [Ishii et al. (2005), Sumatra–Andaman](https://doi.org/10.1038/nature03675) · [Koper et al. (2012), Maule](https://doi.org/10.1029/2011JB008576)

**Comparison settings.** Full is the default. The three P methods use the same accepted vertical traces. After signed first-P correlation and SNR screening, we retain the better correlated station when two are within **10 km**. The default trace treatment divides by the early P peak and assigns each station weight **1/(1 + N)**, where N counts other retained stations within **250 km**. A slowness correction is used when a calibration passes the independent location test for that earthquake, array and band. The event settings give the correction actually used. Explicit comparisons with published methods retain the authors’ stated choices. [Station selection](station-selection.md)

## Stations and P arrival times

Search all azimuths at epicentral distances of 30°–90° through the EarthScope federation. Request vertical broadband channels from all listed networks. Prefer HHZ when both HHZ and BHZ are available at one station. Remove the instrument response and filter the seismograms. Regional arrays use 0.25–1 Hz. A global array uses 0.05–0.25 Hz and requires particular care where the polarity of P changes across the focal sphere.

Peak-normalized counts and corrected velocity placed the two European Wenchuan sources within 1.6 km after repeating station selection. At Maule, small first-P differences changed the sparse GSN station set and shifted the strongest lobe by over 200 km at the same second. The catalog uses response-corrected velocity. [Wenchuan and Maule response-removal tests](../validation/instrument-response/README.md)

The initial travel times follow iasp91. Cross-correlating the beginnings of the P waves gives a static correction at each station. Inspect the broadband seismograms along with the filtered traces. At Kaikōura a coherent later pulse can mask disagreement over the first arrival. The Antarctic array uses a 0.025–0.25 Hz first pass with a ±7.5 s lag search. Its correlation window must contain at least 25% of the peak absolute low-frequency stack amplitude. A 50% criterion first reached the later rupture at +68.56 s. [Kennett and Engdahl (1991), iasp91](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [Crotwell et al. (1999), TauP](https://doi.org/10.1785/gssrl.70.2.154) · [VanDecar and Crosson (1990), relative arrival times](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) · [Kaikōura window comparison](../validation/kaikoura/README.md)

After the SNR and onset checks, correlate each aligned first P with the stack of the other stations in the imaging band. Retain correlations of at least 0.55 on regional arrays and 0.45 on the low-frequency global array. In each group of close neighbors, keep the highest correlation first, using SNR to break ties. The catalog default is 10 km minimum station separation. Set `-minspacing KM` to choose it explicitly or `-minspacing 0` for the unthinned quality-passed array. When the automatic default alone would reduce an otherwise usable array below ten stations, the catalog retains the quality-passed set. The array summary records the spacing actually used. At 10 km all six test peaks remained within 3 km and one second of their unthinned positions. Comparing each station set with the next denser set, Mandalay’s weaker source moved 4.07 km from 10 to 5 km. All six sources satisfied the 3 km criterion at every successive step from 5 km through the unthinned control. [Station selections, source maps and timing estimates](../validation/station-spacing/README.md)

Figure 1 shows only accepted stations. Its color scale extends from the lowest mapped 0.02–1 Hz first-P correlation to 1. Each trace is correlated with the stack of the other accepted stations. An accepted station with a negative or undefined broadband coefficient is omitted from the map and identified in the figure count. The station tables retain the signed values. The waveform panels and beam retain the complete accepted set. [Catalog first-P sections and window comparisons](../validation/mccc-review/README.md) · [Mandalay station selection](../validation/mandalay-selection/README.md)

Automatic selection also tests Japan–Korea, Taiwan, the Caribbean, Southeast Asia and West Asia in separate azimuth windows. Mandalay’s West Asian array resolved migration. The other four regional examples retained coherent P waves but yielded weaker constraints on extent. [Actual station maps, seismograms and measured widths](../validation/regional-arrays/README.md)

The Tohoku Alaska comparison selects stations by their geographic distance from central Alaska. A single source-azimuth window from Japan can also contain much of the western United States. Use `-arrays Alaska -nolf` for the independent 1,500 km aperture and repeat the band of interest on the same prepared event. At Tohoku the 0.4–1.5 Hz point-source response is narrower than at 0.25–1 Hz, while some observed maxima have several lobes at the higher frequency. [Stations, seismograms, source times and three movies](../validation/tohoku-alaska/README.md)

### Station weights

The published MUSIC implementation gives each station equal weight. EarthScope BP downweights clusters using both distance and azimuth. This implementation uses distance alone and gives a station weight of 1/(1 + N), where N is the number of other accepted stations within 250 km. [EarthScope station weights](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L357-L412) · [MUSICBP software](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

The default trace policy divides each trace by its early-P peak and applies the neighbor weights below. Linear and signed Nth-root BP apply the same station weights. An isolated trace carrying fraction p of the array weight contributes p times its amplitude to the linear stack and p raised to N times its amplitude to the restored Nth-root stack. A pulse identical at every station recovers its full amplitude in both stacks. MUSIC can use the same weights, and BP can use MUSIC's equal weights and standard-deviation normalization. [Worked comparison](README.md#choose-corrections-and-weights) · [Equations](../paper/supporting-information.md#station-influence)

After station selection, count the other retained stations in the same array within 250 km great-circle distance of each station. With K neighbors, the station receives a weight of 1/(1 + K). Every neighbor inside the radius counts once. Divide the weights by their sum over the array before forming either the linear or the signed Nth-root beam. The synthetic point-source beam uses the same normalized weights. The station table records the weights before normalization. [Weight calculation](../codes/bp_stack.py#L248-L259) · [Weighting radius](../codes/bp_params.py#L46)

For the Mandalay European array at 70°–90°, 663 stations passed selection with 10 km minimum spacing. The median station had 67 neighbors within 250 km. Station WM.AVE had none and carried 4.36% of the array weight. FR.OGCN had 156 neighbors and carried 0.028%. Each spacing trial repeated the neighbor count on the retained set with the radius fixed at 250 km. [Mandalay station list](../validation/station-spacing/Mandalay-stations.tsv)

## Stacking roots N=1, 2 and 3

With **N=1**, BP shifts the seismograms for each grid point and takes their weighted arithmetic mean. With **N=2** or **N=3**, take the square or cube root of each sample's absolute amplitude, preserve its sign, and average the shifted traces with the same station weights. Raise the absolute value of the mean back to the same power and restore its sign. Arrivals that line up in time and polarity survive. As N increases, arrivals recorded coherently at only part of the array tend to weaken. [Muirhead and Datt (1976)](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x)

**N=3 is the default** for both the observed seismograms and the point-source test. The first-P record section always shows a linear mean. For Wharton Basin, the European array (747 stations) places a secondary pulse at 101 s with all three roots. Its amplitude relative to the largest pulse falls from 0.82 (N=1) to 0.63 (N=2) and 0.52 (N=3). Changing N can therefore change how much of the rupture passes the plotting threshold. [Peak-amplitude histories, maps and movies](../validation/bp-roots/README.md)

This command compares all three roots on the same stations.

```sh
python codes/run_rupture_imaging.py --method compare --example --preset full --bp-root-comparison
```

## Time sampling

After removing the instrument response, preprocessing resamples each seismogram once to 50 samples/s with Lanczos interpolation. Time zero on each station’s record is its predicted P arrival. A low-pass filter precedes downsampling. At each grid point the beam reads the nearest waveform sample after applying the MCCC correction and the differential P travel time. Half-sample ties use the later sample. The stack sampling interval is 0.26 of the shortest period in the array passband. With a high-frequency corner of 1 Hz the regional arrays use 0.26 s. With a high corner of 0.25 Hz the global low-frequency array uses 1.04 s. These intervals correspond to 13 and 52 waveform samples at 50 Hz. For other bands the code rounds down to a whole number of waveform samples. An optional 2 Hz regional band gives 0.12 s at 50 Hz and 0.13 s at 100 Hz. Set `-beamfraction` to change the fraction for both arrays. To reproduce the earlier interpolated regional control, use `-samplerate 25 -delay interpolated -beamfraction 0.08 -nolf`.

**Both Hann averages act along time at each grid point.** The first estimates beam power by squaring the signed beam and averaging over 2.5 periods at the geometric center of the passband. This gives a 5 s window for the regional 0.25–1 Hz band and 22.4 s for the global 0.05–0.25 Hz band. The second average smooths the power history **at that same grid point**. Its duration increases with earthquake magnitude and is 10 s for Wenchuan. It suppresses short-lived fluctuations and can merge closely spaced pulses. Both averages use the station stack already calculated. Set `-tavg 0` to omit the second average.

**Each point on the 1D peak beam power curve is the largest value on that second’s map.** The map reports power at each grid point after both averages, interpolated to integer seconds. For each map the code finds its largest power and records the location. Plotting those maxima against time gives the curve. The location that supplies the maximum can change from one second to the next. Adjacent maps share most of the data in their averaging windows.

In the 0.25–1 Hz Wenchuan test with 25–399 stations, the 0.26 s interval kept all 54 signed second-root pulse times within 1 s of the 0.08 s control. Five pulse positions moved more than 3 km on the regular clock. Fitted speeds on the common rupture track changed by less than 0.7% on either clock. Changing the regional interval alone projected a 17.8% saving for the whole event. [Regional and global beam-interval tests](../validation/beam-interval/README.md)

Both Hann windows retain their full weights. In Wenchuan, cutting both at 10% of peak taper weight left all 31 second-root peaks on the same grid points and seconds, with an estimated saving of 0.3 s for the 749 s event. Higher cutoffs shifted some local maxima and produced additional peaks. [Hann taper experiment and comparison movies](../validation/hann-trimming/README.md)

At an epicentral distance of 75° and a source depth of 10 km, iasp91 gives 5.778 s/degree, or 0.05196 s/km. At 25 Hz the largest rounding error of 0.020 s corresponds to 0.385 km along the source-to-station azimuth at fixed origin time. At 50 Hz the corresponding values are 0.010 s and 0.192 km. At 100 Hz they are 0.005 s and 0.096 km. The 50 and 100 Hz comparison used nearest-sample station delays and the same 0.08 s regional stack sampling interval. A beam maximum depends on differential delays across the aperture and on the curvature of the power lobe. [Paired earthquake snapshots](../validation/sampling/README.md)

At an epicentral distance of 90°, iasp91 gives 4.639 s/degree for direct P at 10 km depth, or 0.04172 s/km. A 0.040 s sample interval corresponds to 0.96 km of displacement directly toward the station. The nearest-sample error is at most half that interval. The difference in slowness *between stations*, the frequency band and the array aperture determine the horizontal resolving power.

For Kaikōura, 13 vertical seismograms in the supplied archive had native sampling rates of at least 50 Hz and sufficient P coverage. Nine pairs within 15° of each other had peak correlation ≥0.65 in the 0.25–1 Hz band. Each pair was measured at 25, 40 and 50 Hz after antialias filtering, using a three-point parabolic fit to the correlation maximum. The median and largest absolute lag changes from 50 to 25 Hz were 0.000125 and 0.000198 s. At 40 Hz they were 0.000013 and 0.000024 s. The sample-rate comparison uses the same observations and passband at all three rates. Timing errors from picking different arrivals can be orders of magnitude larger. [Per-pair measurements](../validation/sampling/station-pair-lags.tsv)

## Source grid

All arrays for an earthquake use the same horizontal source grid at the catalog depth. Grid points are 2 km apart north–south (0.01799° latitude). The longitude interval is 0.01799° divided by the cosine of the epicentral latitude, giving 2 km east–west at that latitude. The spacing in degrees stays constant across the grid, so the east–west spacing in km varies with latitude. The point-source array response gives the spatial resolution. For example, its half-power footprint for the Mandalay European array at 70°–90° was about 109 × 77 km. [Grid coordinates](../codes/bp_stack.py#L135-L165) · [Mandalay point-source result](../validation/station-spacing/README.md)

The default search extends equally north, south, east and west of the epicenter. Magnitude sets the half-width by linear interpolation between the values below. Magnitudes below 6.5 and above 9.2 use the respective end values. Each boundary rounds outward to the next 2 km grid point when necessary. The width in the last column is the distance from one edge to the other, measured through the epicenter. [Magnitude scaling](../codes/bp_params.py#L162-L192)

| Magnitude | Nominal half-width (km) | Full width on the grid (km) |
|---:|---:|---:|
| 6.5 | 75 | 152 |
| 7.0 | 105 | 212 |
| 7.5 | 175 | 352 |
| 7.9 | 315 | 632 |
| 8.3 | 375 | 752 |
| 8.8 | 525 | 1,052 |
| 9.2 | 675 | 1,352 |

The stored M7.5 Palu grid spans 352 × 352 km (177 × 177 points). The M9.1 Tohoku grid spans 1,276 × 1,276 km (639 × 639 points). The M9.1 Sumatra–Andaman grid accommodates the long northward rupture. It extends 480 km west, 280 km east, 240 km south and 1,320 km north of the epicenter, for a total of 760 × 1,560 km (381 × 781 points). [Sumatra–Andaman bounds](../codes/bp_params.py#L249-L265)

The map at each second shows beam **power**, the mean squared stack. The amplitude curve in the three-root comparison takes the square root of that map’s maximum power, then scales to the largest value for that earthquake, array and stacking root. This gives the relative RMS amplitude of the strongest beam. A peak at 25% of maximum power appears at 50% of maximum RMS amplitude. Both peaks occur at the same grid point and second. The archived peak table gives the power directly.

## Image sampling and beam power

The linear beam is the weighted sum of the shifted, peak-normalized seismograms. The signed Nth-root beam gives progressively less weight to signals that differ in polarity across the array. Squaring and averaging each beam in time gives beam power. For the array response, each station receives the same bandpassed triangular P pulse at its predicted hypocentral P arrival. Its weight is exactly the weight used in the observed beam. At a trial source, stations with the same rounded delay contribute the same shifted pulse. Their weights can therefore be summed. The earthquake and the point-source calculation use the same time windows. Each output image is one second apart. The Tohoku record extends to 240 s after origin to include the late radiation. [Muirhead and Datt (1976), Nth-root processing](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x)

## Runtime and inspection

On four CPUs the complete six-array Palu run took 317 s with the original interpolating loop, 179 s after vectorizing that loop, 176 s with 50 Hz nearest-sample delays, and 172 s with the shared point-source pulse. Those times include figures and movies using cached waveforms. On this short event the original loop was the only change to save over 10% of total elapsed time. Longer events can spend most of their wall time in a single regional array. The local catalog queue admits ready earthquakes individually according to available CPU and RAM. The shared-pulse calculation projects to a further 19% of Wenchuan event time and 11% of Mandalay event time. [Event stage times and complete-event estimates](../validation/timing/README.md)

The [Kaikōura first-arrival comparison](../validation/kaikoura/README.md) illustrates a poorly aligned group of stations and the effect of checking their first P motions. The fixed-input run took 86 s with six CPUs reserved, including 10 s for the figures and 19 s for the movie. Its stored products occupied 188 MiB when measured before final bookkeeping. On a shorter calculation, four CPUs saved 1.01 s per call. The catalog default is one CPU per earthquake. Distribute independent events among the available CPUs. Additional CPUs for one earthquake require a meaningful saving across its repeated stacks or arrays. For the full revised 51-station Kaikōura run, the matched one- and four-CPU times were 157 and 88 s, including both scans, the figures and movie. All four power fields matched bit for bit. Larger maps, longer ruptures and more stations increase the work. The network transfer time depends on the responding data centers. [Detailed timing](../validation/timing/README.md)

Beam-power colors follow the time-integrated maps in Figure 3 of Lay et al. (2016). The marker fill indicates time and the marker outline separates it from the power field. Only single half-power lobes whose footprint agrees with the measured array response receive time symbols above the configured power threshold (default 5%). [Lay et al. (2016), Figure 3](https://doi.org/10.1002/2016GL069931)

## Run an earthquake

From the checkout, the following command processes the catalog origin for Wenchuan. The resource wrapper accounts for the entire process tree and leaves headroom for other users. Provide Python with ObsPy, NumPy, SciPy, Numba, Matplotlib, Pillow and Requests. FFmpeg writes the MP4 movies.

```sh
python3 resource_monitoring/resources.py --cpus 1 --ram-gb 8 -- python3 codes/run_BP.py \
  -lat 31.002 -lon 103.322 -depth 19 -time 2008-05-12T06:28:01.57 \
  -mag 7.9 -id 2008_05_12_M7.9_Wenchuan_usp000g650 -ncpu 1
```

The production catalog keeps the station decisions and corrections, both peak histories at one-second intervals, figures, captions and movies. During a run, small plotting files hold the selected maps and seismograms until the figures finish. The catalog then deletes them. To make a new beam or change a rupture map later, rerun that earthquake from its local MiniSEED and StationXML with `run_BP.py -prepared` and a separate output directory. A standalone development run keeps its plotting files unless `-discard-plot-files` is given. [Output contents and redraw checks](../validation/timing/compact-output.md)

The event directory contains the station maps and seismograms, the signed third-root stack, point-source tests, time histories and per-station quality decisions. Use `-peakfraction 0.05` to set the minimum power for a time symbol. The half-power footprint test still applies. `plot_event.py EVENT_DIRECTORY` redraws completed results. Coastlines are from Natural Earth. The plate boundaries are those distributed with the EarthScope code. [Natural Earth coastline data](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-coastline/) · [EarthScope backprojection](https://github.com/iris-edu/backprojection)

## Resolution of the source extent

Each array has its own point-source test. For a rupture with a measurable track, project the spatial half-power widths of the point source onto that track's axis. We report the spatial extent as resolved when the measured length exceeds 1.5 times this width, the half-power response lies inside the grid, and isolated locations span at least the 25%-power duration of the point source. The factor of 1.5 is an empirical screening convention. The duration of the observed beam can exceed the point-source duration even when the stations do not resolve a rupture length or speed. At trial locations outside the direct-P branch for one or more stations the field is masked.

## Peak tables and plotted times

Each new array run writes an EarthScope-style peak table for the signed third-root beam (N = 3). Older catalog releases also contain a linear peak file. Each line is one source time in seconds from the catalog origin. Latitude and longitude give the position of the strongest observed grid cell. DataPeak and DataMedian give the maximum and spatial median over the grid with direct P coverage. ARFPeak gives the peak for the point-source calculation at the same time. The values retain their calculated scale from peak-normalized traces. The observations and point-source response have separate denominators in the relative-power figures. The files retain weak and pre-origin times. Consult the array’s half-power footprint table before interpreting a position as rupture migration. [EarthScope Wenchuan example](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/2008.05.12.06.27.BP.N.2.0.25to1.0Hz.EU.PeakAmps.txt)

Figure 2 uses the full time-color scale between the first and last isolated one-second locations on the radial distance plot. The map and the power history use the same colors. Thin gray lines mark 2, 3 and 4 km/s. The dashed line fits epicentral distance against time, with a free intercept and each point weighted by relative beam power. It uses times later than 10 s and requires resolved spatial extent and at least five accepted positions. Successive pulses on opposite sides of the epicenter can give a large radial slope. Use the map to see whether the fitted points follow a single rupture front.

Figure 3 projects the locations onto the rupture axis. The backward branch is eligible for a fit when it spans more than a quarter of the measured rupture length. Both backward fits use the same five or more positions from origin time to the first arrival at the measured backward end. One fit passes through the origin and the other estimates an intercept. A positive backward speed denotes increasing distance along the negative side of the axis.

Figure 4 selects up to six local maxima separately from the observed beam-power history and from the synthetic point-source history. Each column includes its own strongest pulse. Additional pulses must follow origin time, reach the plotting threshold and be separated by at least half the averaging window. Open circles below each column mark its snapshot times. A point source with one qualifying peak has one snapshot. The movie shows both maps at the same second for a simultaneous comparison. Figures 2 and 6 label local power peaks in each continuous sequence of isolated positions. [Station-roster comparison](../validation/earthscope-stations/README.md)

The [Wenchuan station-density test](../validation/station-density/README.md) compares matched subsets of 23, 50 and 100 stations with all 215 European stations. The point-source footprint constrains how much station thinning is appropriate for that particular aperture.
