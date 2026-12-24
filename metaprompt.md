# Global earthquake rupture imaging: the starting plan

**This is the plan given to the AI programs at the start, December 1 to 3, 2026.** It is kept as a record. Some of it was changed later: for example, BP now uses the third root, not the second. What holds now: [the guides](guides/README.md) and [the decisions, newest first](Working_Decisions.md).

The December 1 restart supersedes earlier implementation choices. Use xhigh or higher for every project AI task and max for validation and iteration. Start with the upstream EarthScope backprojection program and qualify it against archived event products. Use rupture_imaging/ for the new package and pdfs/ for print copies.

The December 3 comparison uses signed second-root BP (N = 2) and MUSIC. Image both methods on common station sets and compare the path, extent and apparent velocity of coherent radiation. The first-run guide uses `run_rupture_imaging` for both methods and their aftershock slowness corrections. [Method guide](guides/README.md)

## Goal and deliverables

Build four readable Python methods for rapid rupture imaging. Validate each against published earthquakes, then attempt every method on each global M7.0+ event since 2000. Freeze a dated USGS catalog with event IDs, magnitude type and origin revisions. Separate development references from the remaining catalog. Preserve failures and insufficient-data cases. Make methods usable for individual events around M6.5+ and label results outside their useful range.

Develop in order: conventional backprojection, MUSIC, compressive sensing, multiple centroid moment tensors (multi-CMT). Use plain functions, explicit units, clear loops and comments for a seismologist trained in Fortran 77. Prefer changes that save meaningful event wall time. Offer a simple invocation such as `./run_BP.py -lat 45 -lon 43 -depth 10`, with optional -mag 8.0, origin time or unique event ID, CPU count, device and local data directory. If location/depth/time do not identify a unique event, show the candidates. Support rapid results using nearby available data and later updates with distant arrivals.

## Authorization and resources

Local CPU scientific implementation, validation and catalog execution were authorized on 2026-12-01. Use local CPUs first. Verify write/read access and a small public waveform downloads before development. Run 1 vs 4 CPUs on a few representative cases, then choose efficient concurrency for the rest. Prepare a simple CPU/GPU switch and Slurm instructions for UW Tillicum. GPU runs require separate authorization and a validated GPU backend. Assess one versus ten GPUs for catalog throughput including queue, transfer and charges. Develop with common cached inputs and independent jobs where resources allow.

Read USAGE_CAP.txt each minute and before admitting work. Project spending, hours, active CPUs, RAM and disk add across methods, workers and hosts. Keep total host CPU and RAM usage within 80% including other users. Account for overlapping reservations. Slow or defer work when headroom falls. Stop and give cost/time alternatives if the AI budget is or will be exceeded. Estimate Astra 6.2 development dollars and active hours at medium, high, xhigh, max and ultra reasoning and standard, fast and ultrafast speed. Separate AI time, local CPU-hours, event elapsed time and full catalog elapsed time.

## Acquisition and selection

For direct-P backprojection search the full 30°–90° epicentral annulus at the event epoch. Request both BHZ and HHZ through both federators and retain one usable vertical per physical site. Partition candidates by source-to-station azimuth, treating 359° and 1° as neighbors. Continental names describe the resulting groups. Keep coherent stations across geographic boundaries, include closer western North American stations where eligible, and evaluate every populated azimuthal swath. Record which sites were found, returned waveforms, passed QC and contributed to each image.

Attempt a separate lower-frequency Global Seismographic Network (GSN) backprojection using the event-epoch membership and the EarthScope product's GSN band. Inspect onset polarity and orientation. Reverse a trace when the onset and other stations support the relative sign. Retain the original trace, sign, reason and a comparison with the original polarities. Compare each array's waveform alignment, beam peaks and point-source resolution with the archived EarthScope event result in its documented band.

Use public data and federated discovery with ObsPy. Search EarthScope FedCatalog first, supplement with EIDA routes, and obtain waveforms and epoch-correct StationXML from the advertised centers. Preserve provider, channel, epoch, missing stations and request receipts. Keep successful public data for reuse. Allow operator-supplied local observations with public provenance and historical nearby events for calibration.

Before any event makes a live request, verify one minute of EarthScope IU.MAJO.00.BHZ from 2025-06-01 00:00 UTC. Space starts by 0.1 s globally and allow three simultaneous requests per center. Bulk POST at most 200 channel windows. Allow 20 s to connect and a 40 s pause per 80 stations, and do not cut off a request while its data arrive; resend a large request that times out as a whole in half-size requests. Ask for instrument responses separately, only for complete P records: 20 stations at a time at SCEDC and NCEDC, halved elsewhere after a timeout. Send UTC times without a trailing Z. Retry failed channels once in smaller batches, and never re-request a channel answered with no data. Retire a center for the pass after three errors, or for the catalog run after HTTP 429. A new empty reply prompts a known-minute waveform check at the same provider when possible. An empty known minute triggers the 330 s pause. Let at most two earthquakes download at once. Give each pass 280 s of downloading time, counted only while the earthquake has a request in flight, and a no-data limit of 60 s per 80 stations. Resume an earthquake in further passes until a pass neither adds nor newly requests 1% of its candidates, at most six. Keep a local text file showing current download requests across all workers. [Acquisition limits, timeouts and diagnostics](guides/data-acquisition.md)

Start with clock, gap, clipping, response, polarity and signal-to-noise (SNR) checks. For backprojection measure SNR and multichannel cross-correlation (MCCC) on the available traces before spatial downsampling. Align the first coherent P feature, allowing magnitude, depth and distance to inform the window. It will usually be at most about 20 seconds. Check lower-frequency alignment and timing residuals. Keep rejected IDs and reasons. Preserve aperture, azimuth, distance coverage and nonredundant sites in each virtual array. Use optional neighborhood-density weights or user-defined spacing as diagnostics. Choose station count from measured resolution and repeatability. Fifty and 100 are comparison points. Include smaller sets when data are scarce and progressively larger sets through all eligible stations when coverage or the result improves. Give M7.5+ cases priority. Record what additional stations changed and the wall time they cost.

Assess whether F-net improves on the openly available Japanese array. Compare a dense North American or European receiving array with Japanese-sized, geometry-matched subsets for an M7.5+ reference event. Validate on the Japanese stations for a teleseismic North American earthquake. Report usable sites, differences in rupture features and the array response. Compare actual Japanese waveforms with/without F-net when available; label geometry-only predictions and return the recommendation to the operator. See guides/backprojection.md.

## Methods and reference events

* Backprojection: start from the IRIS/EarthScope Python code. Output a linear stack and a sign-preserving Nth-root stack (default N=2). Compare continental virtual arrays separately and in combination. Test global lower-frequency stacks where justified, accounting for radiation-pattern nodes and polarity. Inject a point impulse or magnitude-scaled triangle, filter and image it like the data for the array response function (ARF). Include separate phases only where travel times and isolation support them.
* MUSIC: compare steering vectors to a noise subspace. Test frequency, rank, window and independent arrays on Tohoku and Palu against the authors' example data and code.
* Compressive sensing: use a sparse forward model, document regularization, check resolution and held-out waveforms. Compare Tohoku and Illapel with the cited studies.
* Multi-CMT: fit long-period multicomponent waveforms with compatible Green's functions. Test subevent count, depth, time, mechanism, model stability and held-out fits. Compare with published Sumatra inversions. A high-frequency radiation image and a moment tensor measure different source properties.
* Development set: 2004 Sumatra, 2012 Mw8.6 Indian Ocean/Sumatra, 2008 Wenchuan, 2011 Tohoku, 2010 Maule, 2025 Myanmar, the 2023 Türkiye supershear case, 2018 Palu and 2015 Illapel. Pin each origin and the specific published segment or rupture interpretation before comparison. Do not tune on the remaining catalog.

## Figures, quality and archives

For each event store a common projection, map bounds, hypocenter, origin time, distance convention, x/y limits, tick marks, time colors and units. Reuse them across methods, station subsets, ARFs and animations. Mark different data, bands, resolution and units. If any method reaches a display boundary, expand the shared bounds for all. Pair the rupture extent/time history with its resolution test. Include raw and aligned record sections, a distance-labelled station map, a time-history panel (moment rate only when supported), and distance versus source time with 2, 3 and 4 km/s guides. Print a short message for each figure. Produce rupture and resolution animations last.

Save a text summary for every attempt with station counts and reasons, quality, settings, wall time, CPU count/time, RAM, scratch and retained disk, rupture duration/extent, magnitude when supported, unilateral/bilateral behavior and speed with uncertainties. Keep clean and low-trust examples in the individual method guides. Replace planning estimates with per-event measurements by workload, magnitude and CPU count. Maintain a comparable catalog-wide result index and stable paths.
Name event directories using the catalog UTC date, one-decimal magnitude, locality and full USGS ID. Every method’s figures directory must include the actual stations used, the observed waveforms and a station roster. Show held-out and model-selection roles where applicable.

Keep code, figures, method references and guides in Git with PDF copies of the README pages and text files. State AI authorship and public data provenance on the main page. Update STATUS.txt, STATUS_detailed.txt, README_prompt and the GitHub status every ten minutes without a model call. Document prompts, model, reasoning, speed, tokens, approximate dollars, AI time and method runtimes. Deliver a tarball with results, movies and index, and a ZIP of the reproducible repository, documentation and relative result paths. Respect source redistribution terms.

## Starting references

- [IRIS/EarthScope code and products](https://github.com/iris-edu/backprojection)
- [EarthScope backprojection products](https://data.earthscope.org/app/products/portal/back_projections)
- [EarthScope backprojection viewer](https://data.earthscope.org/app/products/portal/viewer.html?key=back_projections)
- [Koper, Hutko, Lay & Sufri (2012), Maule P, PP and PKIKP](https://doi.org/10.1029/2011JB008576)
- [VanDecar & Crosson (1990), multichannel relative timing](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)
- [Yin & Denolle (2019), backprojection and source kinematics](https://doi.org/10.1093/gji/ggz048)
- [Meng, Inbal & Ampuero (2011), Tohoku MUSIC](https://doi.org/10.1029/2011GL048118)
- [Bao et al. (2019), Palu supershear](https://doi.org/10.1038/s41561-018-0297-z)
- [MUSIC software and example data](https://zenodo.org/records/12706948)
- [Yao et al. (2011), Tohoku sparse imaging](https://doi.org/10.1029/2011GL049223)
- [Yin, Denolle & Yao (2018), Illapel](https://doi.org/10.1002/2017JB014265)
- [Tsai et al. (2005), 2004 Sumatra multiple CMTs](https://doi.org/10.1029/2005GL023813)
- [Duputel et al. (2012), Indian Ocean earthquake sequence](https://doi.org/10.1016/j.epsl.2012.07.017)
- [Meng et al. (2012), Sumatra rupture branching](https://doi.org/10.1126/science.1224030)

## Investigator's December 2 revision

Use the supplied Backprojection code and its straightforward layout. Evaluate Kaikōura P-wave cycle skipping with broadband as well as filtered seismograms. Keep a common spatial grid interval across magnitudes and vary the search extent. Prefer HHZ when both verticals are available. Use geographically named arrays, common station-map symbols and an arrow toward the regional array. Name the earthquake in every figure and movie title, caption and filename. Show time marks for isolated source maxima above a configurable 5% power threshold when the observed half-power footprint fits the point-source response. Begin and end each movie with the time-integrated view. After reference validation, process the full catalog and continue to the next method. The whole project may use at most 50 CPU cores within the shared host limits.
