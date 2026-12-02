# Teleseismic P-wave backprojection

Backprojection locates coherent P-wave radiation as a function of time. The same rupture can radiate differently toward Europe and North America. A maximum seen by one array can move as the wave train changes even for a stationary source. Compare the observations with the array response and with independent arrays before interpreting migration. [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576)

## Stations and P arrival times

Search all azimuths at epicentral distances of 30°–90° through the EarthScope federation. Request vertical broadband channels from all listed networks. Prefer HHZ when both HHZ and BHZ are available at one station. Remove the instrument response and filter the seismograms. Regional arrays use 0.25–1 Hz. A global array uses 0.05–0.25 Hz and requires particular care where the polarity of P changes across the focal sphere.

The initial travel times follow iasp91. Cross-correlating the beginnings of the P waves gives a static correction at each station. Inspect the broadband seismograms along with the filtered traces. At Kaikōura a coherent later pulse can mask disagreement over the first arrival. The Antarctic array uses a 0.025–0.25 Hz first pass with a ±7.5 s lag search. Its correlation window must contain at least 25% of the peak absolute low-frequency stack amplitude. A 50% criterion first reached the later rupture at +68.56 s. [Window comparison](../validation/kaikoura/README.md)

## Time sampling

At an epicentral distance of 90°, iasp91 gives 4.639 s/degree for direct P at 10 km depth, or 0.04172 s/km. A 0.040 s sample interval corresponds to 0.96 km of displacement directly toward the station. The nearest-sample error is at most half that interval. The difference in slowness *between stations*, the frequency band and the array aperture determine the horizontal resolving power.

For Kaikōura, 13 vertical seismograms in the supplied archive had native sampling rates of at least 50 Hz and sufficient P coverage. Nine pairs within 15° of each other had peak correlation ≥0.65 in the 0.25–1 Hz band. Each pair was measured at 25, 40 and 50 Hz after antialias filtering, using a three-point parabolic fit to the correlation maximum. The median and largest absolute lag changes from 50 to 25 Hz were 0.000125 and 0.000198 s. At 40 Hz they were 0.000013 and 0.000024 s. The sample-rate comparison uses the same observations and passband at all three rates. Timing errors from picking different arrivals can be orders of magnitude larger. [Per-pair measurements](../validation/sampling/station-pair-lags.tsv)

## Image sampling and beam power

The horizontal grid has a target interval of 2 km at the epicenter. The search area grows with magnitude. The linear beam is the weighted sum of the shifted, peak-normalized seismograms. The signed Nth-root beam gives progressively less weight to signals that differ in polarity across the array. Squaring and averaging each beam in time gives beam power. A point-source calculation with the same stations, passband and time averaging gives the array response. Each output image is one second apart. The 2004 Sumatra–Andaman search extends 1,320 km north of its epicenter. The Tohoku record extends to 240 s after origin to include the late radiation. The array response supplies an empirical measure of its resolution.

## Runtime and inspection

The [Kaikōura first-arrival comparison](../validation/kaikoura/README.md) illustrates a poorly aligned group of stations and the effect of checking their first P motions. The fixed-input run took 86 s with six CPUs reserved, including 10 s for the figures and 19 s for the movie. Its stored products occupied 188 MiB when measured before final bookkeeping. On a shorter calculation, four CPUs saved 1.01 s per call. The default is one CPU per earthquake. Distribute independent events among the available CPUs. Additional CPUs for one earthquake require a meaningful saving across its repeated stacks or arrays. For the full revised 51-station Kaikōura run, the matched one- and four-CPU times were 157 and 88 s, including both scans, the figures and movie. All four power fields matched bit for bit. Larger maps, longer ruptures and more stations increase the work. The network transfer time depends on the responding data centers. [Detailed timing](../validation/timing/README.md)

Beam-power colors follow the time-integrated maps in Figure 3 of Lay et al. (2016). The marker fill indicates time and the marker outline separates it from the power field. Only single half-power lobes whose footprint agrees with the measured array response receive time symbols above the configured power threshold (default 5%). [Lay et al. (2016), Figure 3](https://doi.org/10.1002/2016GL069931)

## Run an earthquake

From the checkout, the following command processes the catalog origin for Wenchuan. The resource wrapper accounts for the entire process tree and leaves headroom for other users. Provide Python with ObsPy, NumPy, SciPy, Numba, Matplotlib, Pillow and Requests. FFmpeg writes the MP4 movies.

```sh
python3 operations/resources.py --cpus 1 --ram-gb 8 -- python3 run_BP.py \
  -lat 31.002 -lon 103.322 -depth 19 -time 2008-05-12T06:28:01.57 \
  -mag 7.9 -id 2008_05_12_M7.9_Wenchuan_usp000g650 -ncpu 1
```

The event directory contains the station maps and seismograms, both stacks, point-source tests, time histories and per-station quality decisions. Use `-peakfraction 0.05` to set the minimum power for a time symbol. The half-power footprint test still applies. `plot_event.py EVENT_DIRECTORY` redraws completed results. Coastlines are from Natural Earth. The plate boundaries are those distributed with the EarthScope code. [Natural Earth coastline data](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-coastline/) · [EarthScope backprojection](https://github.com/iris-edu/backprojection)

## Resolution of the source extent

Each array has its own point-source test. For a rupture with a measurable track, project the spatial half-power widths of the point source onto that track's axis. We report the spatial extent as resolved when the measured length exceeds 1.5 times this width, the half-power response lies inside the grid, and isolated locations span at least the 25%-power duration of the point source. The factor of 1.5 is an empirical screening convention. The duration of the observed beam can exceed the point-source duration even when the stations do not resolve a rupture length or speed. At trial locations outside the direct-P branch for one or more stations the field is masked.
