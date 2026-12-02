# EarthScope backprojection reference

Backprojection asks which trial source position and emission time make an observed P-wave feature arrive coherently across a seismic array. The EarthScope program removes the instrument response, checks signal quality, aligns station onsets and samples relative P travel times across a source grid. It combines sign-preserving roots of the trace amplitudes, restores the stack amplitude, smooths it in time and computes relative beam power. The maximum for a given frame locates coherent radiation towards that array in the chosen frequency band. A point source imaged through the same geometry gives a measure of resolution and sidelobes. [EarthScope source and documentation](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2)

## Starting reference

The 2018 Palu Australian product has an archived origin of 10:02:43 UTC on September 28, at 0.1781° S, 119.8401° E, depth 10 km, Mw7.5. The archived Australian passband is 0.25–1.0 Hz. Use the same origin when comparing UTC, position and source-time tracks. This historical product supplies an independent observational comparison. The current public Python implementation was released later. Its source and input inventory are available for exact same-input tests. [Palu event product](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/) · [Archived Australian peak table](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/2018.09.28.10.02.BP.N.2.0.25to1.0Hz.AU.PeakAmps.txt?type=file)

## Running the reference

Install FFmpeg and the Python dependencies from the repository. Use a new output directory for each run. On the shared project host, this command stages the upstream source at the pinned revision, downloads the official reference, and runs both the square-root and the linear stack on the same observed records. Each run includes the native point-source calculation and both native movies. A further control passes each station’s own weighted synthetic through the observed-data calculation. The paired movies place that response beside the observed image, using common map bounds for both stack roots. One CPU does the grid scan. The other reserved CPUs are available to the video encoder.

```sh
python3 operations/resources.py --cpus 3 --ram-gb 9 -- \
  python -m rupture_imaging palu
```

The scientific Python environment must have this package and its dependencies. On the project host, activate `.status/science-env/bin/activate` first. The default Palu output is `../results/restart/2018_09_28_M7.5_Palu_us1000h3p4/bp/AU/`. Use `--output` for a fresh comparison. The resource guard in the example uses the existing project ledger and the shared host’s systemd account. On another managed host, run the inner Python command in the scheduler allocation. The lower-level entry point `python -m rupture_imaging.earthscope --help` exposes output paths, the archive metadata, array, root and grid factor. Give it `--replay RUN/manifest.json` to use the recorded input bytes and HTTP outcomes offline. Keep the referenced cache with the manifest. A grid factor of one uses the native grid. Larger factors provide coarse developer checks.

### What the solver calculates

1. The archive supplies the event origin time, epicenter and depth. The driver discovers public BHZ and HHZ channel epochs through EarthScope FedCatalog and obtains EIDA fallback routes. The upstream virtual network selects stations by source azimuth for a regional array. The direct-P search spans 30°–90°. For the reference, EarthScope thins dense patches before the waveform request, then applies waveform QC, additional thinning, MCCC and neighbor-based weights. Production station selection requires a separate QC-first experiment.
2. At station *i*, let *T₀* be the predicted P travel time from the epicenter and *dᵢ* the empirical MCCC delay. The software centers the observed trace on origin + *T₀* + *dᵢ*. A positive 0.5 s correction moves a feature originally at +0.5 s relative to predicted P to 0 s on the aligned clock. Absolute amplitudes are removed during trace preprocessing. The waveform display uses a common per-station scale for its two panels.
3. For each trial point, EarthScope predicts a new travel time *T*. At source time *t* the station contributes the aligned sample at *t + T − T₀*. For example, if a candidate has a 2 s longer travel time to a station, its 10 s emission is sampled at 12 s on that station’s aligned clock. The native code shifts and trims in sample space and resamples the window. The grid scan loops over trial locations and receivers.
4. The upstream implementation weights the trace, takes its signed square root, sums across stations and squares the sum. It then applies two centered Hann averages and squares the smoothed beam to produce the tabulated power. The linear control uses root one with the same records, delays and weights. The peaks in each observed series are scaled by that series’ largest post-origin peak for comparisons. Thus a value of 0.3 means 30% of that run’s peak beam power. It has no absolute radiated-energy interpretation. [Upstream stack, timing and synthetics](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py) · [Upstream averaging, squaring and output](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/src/back_projection_r2.py)

### Palu receiver and waveform evidence

The Australian virtual network is a source-azimuth sector. Its 36 accepted receiver identifiers include Australia, New Zealand and Antarctica. There are 27 BHZ and nine HHZ channels at 30.49°–81.40°. AU.CTA and IU.CTAO are nearly colocated, so 36 identifiers represent fewer independent spatial samples. The native weight is 1 for 24 stations, ½ for ten and ⅓ for two. A manifest records successful and empty bulk replies. The accepted station table gives each channel, location, source azimuth, theoretical P travel time, MCCC delay and weight. [Receiver table](../validation/palu-au/accepted-stations.csv)

![Palu epicenter and accepted stations for the Australian array](figures/palu-au-stations.png)

The dashed arcs mark epicentral distance. NSLC identifies network, station, location and channel. The two panels below show the actual 0.25–1.0 Hz waveforms before and after EarthScope’s MCCC timing correction. Each row uses the same scale in the two panels. The red line marks zero on the corresponding time axis. The chosen correlation window was 30 s, and corrections ranged from −1.60 to +2.35 s. Inspect individual channels and coherent later arrivals as well as the onset before interpreting a beam.

![Palu before and after MCCC, minus five through plus thirty seconds](figures/palu-au-waveforms.png)

## What the full-resolution Palu comparison supports

The archive and the independent native Python run both have two prominent bursts in this array and band. The table compares each product at its own local maximum. The peak coordinates were read from the numeric tables. The historical public archive supplies peak tables and media but no machine-readable Australian station roster. The different station mix, implementation vintage and preprocessing leave the cause of the remaining differences unresolved. [Historical Australian product](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

| Feature | EarthScope 2018 archive | Fresh native calculation | Separation |
|---|---|---|---|
| Strongest burst | 9 s, 0.2781° S, 119.9401° E | 9 s, 0.278° S, 119.840° E | 11.1 km |
| Later southern burst | 30 s, 0.6781° S, 119.8401° E, relative power 0.301 | 34 s, 0.778° S, 120.140° E, relative power 0.203 | 35.2 km |

![Same-scale archived and current peak positions, and peak beam power versus time](figures/palu-au-comparison.png)

The maps show only frames at or above 15% of each product’s strongest post-origin power. The star is the archived epicenter, color indicates source time, and larger circles indicate higher relative power. At the archive’s 30 s peak, the fresh run has relative power 0.090. The Pearson correlation of peak-power histories over the 151 common seconds from 0 to 150 s is 0.964. Where both exceed 50%, nine frames remain, with a median same-time separation of 11.1 km. At 15%, the 28 jointly selected frames have a median of 22.1 km and a 90th percentile of 77.7 km. Adjacent frames share the 5 s and 10 s Hann smoothing windows and cannot be counted as independent location estimates. [Frame-by-frame measurements](../validation/palu-au/matched-frames.csv)

![Along-strike and cross-strike migration for the same archived and fresh bright frames](figures/palu-au-migration.png)

The example uses Bao et al.’s 174° strike to project the peaks. Both products put the strongest early burst close to the epicenter and a later burst farther south. Between about 18 and 21 s, some fresh peaks jump north by tens of kilometers while the archive tracks south. That interval and the eastward offset of the later fresh maximum weaken any inference of a continuous rupture front from this array. The 2, 3 and 4 km/s lines give scale. Bao et al. inferred about 4.1 km/s from slowness-calibrated backprojection, supported by other observations. Their Australian imaging band was 0.5–2 Hz. This 0.25–1.0 Hz run does not independently determine that speed. [Bao et al., Palu rupture study](https://www.nature.com/articles/s41561-018-0297-z)

### Sensitivity to the P-alignment window

The native choice of 30 s can align part of the rupture itself. A second run used identical input records and a candidate set of 5, 15 and 20 s while retaining the native alignment routine. It selected 20 s. The same 36 receivers passed, the main burst stayed at 9 s and moved one grid step south, and a southern local maximum appeared at 32 s with relative power 0.155. A separate northern peak at 19 s reached 0.275. Its tail makes the start of the 20–40 s search window brighter than the southern peak. The distinction matters if an automated catalog selects one maximum per interval. Alignment choice preserves the first-burst timing and changes the apparent intermediate path. [Short-window results and detected local maxima](../validation/palu-au/onset-control.json)

## Scientific acceptance

Match frame times and compare trajectories, timing of distinct bursts, source locations and array resolution. Report the receiver list, channel codes, original and aligned waveform evidence and resolution before attributing peak migration to rupture. The workflow retains upstream’s station selection for the reference. Its pre-request thinning precedes waveform QC, and must be evaluated against the investigator’s requested QC-first local thinning as a separate controlled experiment. The existing catalog and other methods are on hold during reference qualification. [Investigator’s review](../Project_iteration.md) · [Palu rupture study](https://doi.org/10.1038/s41561-018-0297-z)
