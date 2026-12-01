# Comparing the four rupture images

Use the same earthquake origin, map and clocks for every method. A backprojection maximum locates coherent short-period radiation, a MUSIC maximum measures consistency with a signal subspace, a sparse solution gives amplitudes in its chosen dictionary, and a CMT locates the centroid of long-period moment release. Tabulate offsets with uncertainty. Peaks in different bands can come from different parts of the same rupture.

## One plotting specification per earthquake

Choose an event-centered projection and bounds that cover the hypothesized rupture and allow a visible margin for sidelobes. Save the projection, longitude wrap, geographic bounds, grid spacing, origin ID/time/depth, time window, distance convention, axis limits and ticks with the event. Expand the bounds for every panel if an estimate reaches an edge. For a dateline crossing, center the longitude convention on the event. Use identical maps for data, resolution simulations, station subsets and movie frames. Show north, scale, epicenter, depth convention and the array azimuth. A station coverage map can use a wider projection shared by all station panels.

Use seconds since the same origin and horizontal distance in km from the same epicenter on all distance–time plots. Where needed, show along-strike or 3-D distance on a separate labelled panel. Draw common 2, 3 and 4 km/s slopes. Distinguish burst times from finite window widths and CMT centroids. Encode time with one color scale; give each physical quantity its own units and legend. Identify normalized amplitudes and the normalization denominator. Compare a shared station subset where bands, phases and distances permit, alongside the method's preferred dataset. Record differences in stations, windows, coverage and filters.

The four guide figures below use one synthetic event. The maps span −40 to 120 km east and −50 to 50 km north. Gray crosses mark the same three input source positions. Colored points mark hypothetical recovered locations with the same time colors. Ellipses illustrate spatial ambiguity or a resolution footprint. They have no calibrated probability level. Each guide's lower panel illustrates a different diagnostic on an explicitly labelled scale. The observed examples in each method guide come from the Palu earthquake.

## Inspect the observations for an event

Open `results/development/<event>/<array>/<method>/figures/` for reference earthquakes or `results/catalog/<event>/<array>/<method>/figures/` for other local catalog runs. An explicit output directory or a Slurm worker puts the same `figures/` directory inside its method result.

| File | What it shows |
|---|---|
| `stations.png` | Epicenter and receivers used in the calculation. Dashed contours mark epicentral distance in degrees. The global view has the same event-centered longitude bounds across methods. The regional close-up uses the full QC-passed array as its frame, including when the method uses a subset. |
| `stations.csv` | Every plotted station identifier, latitude, longitude, epicentral distance in degrees and role, sorted by distance. |
| `waveforms.png` | For the short-period methods, all selected P records before and after MCCC alignment, followed by individual trace pairs. For multi-CMT, observed and predicted vertical, radial and transverse displacements at every site, including independent checks. |
| `records.png` and `rupture.png` | The existing combined record plot and rupture overview, also accessible at the method directory's top level. |

The station overview uses public-domain Natural Earth coastlines at 1:110 million. The receiver coordinates come from the event's observations. [Natural Earth coastlines](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-coastline/) · [Terms of use](https://www.naturalearthdata.com/about/terms-of-use/)

To rebuild the observation figures from existing local results, run `python -m rupture.backfill_figures path/to/results` with the matching prepared waveform cache. It checks short-period receiver identities or historical geometry weights and uses the saved multi-CMT waveforms. On the shared host, use the resource wrapper in AGENTS.md.

The original benchmark table predates the two standalone data figures. Its times and retained sizes describe the outputs present during those runs. New method summaries include the standalone figures in rendering time and product size. Across the 74 existing results, the two standalone PNGs and roster added 74.5 MB in total.

## Reading the resource estimates

All tables give rough wall minutes per event on 1, 4 and 8 available CPU cores, assuming cached waveforms, shared read-only models, one primary configuration and normal figures/movies. The four-core times are planning assumptions from the workbook. The one- and eight-core columns use an illustrative serial fraction of 25%: scale four-core time by (0.25 + 0.75/N) / (0.25 + 0.75/4). Disk and memory values refer to one active method job. Retained outputs include its plots and encoded animations. Temporary scratch is reclaimed after success. RAM ranges are initial reservations to verify. More parallel processes may duplicate arrays. GB is decimal in USAGE_CAP.txt; 1 GiB is 1.074 GB.

| Method | 1 CPU | 4 CPUs | 8 CPUs | Peak RAM, GiB | Scratch, GiB | Retained, MiB |
|---|---:|---:|---:|---:|---:|---:|
| Backprojection | 9–27 | 4–12 | 3–9 | 1–4 | 0.5–2 | 25–100 |
| MUSIC | 14–41 | 6–18 | 5–14 | 2–8 | 1–4 | 25–100 |
| Compressive sensing | 23–80 | 10–35 | 8–28 | 4–16 | 2–8 | 25–140 |
| Multi-CMT | 46–206 | 20–90 | 16–71 | 4–24 | 2–8 | 25–160 |

Add one shared waveform/metadata cache of roughly 40–200 MiB/event and a shared software/model cache of roughly 10–60 GiB for the project. Separate large Green's-function libraries, dense full wavefields or uncompressed movies can exceed these estimates. A long M8–9 rupture usually needs more time windows and a broader search area. Station count, frequency band, grid size and requested products also matter, so magnitude alone cannot predict the resources.

During development, time the same few reference events on 1 and 4 CPUs with identical outputs; add 8 if useful. Include a long rupture and a dense array. Record core-hours, total elapsed minutes, number of workers, aggregate peak RAM, temporary high-water disk usage, final retained bytes, CPU model, stations, grid cells and windows. List download, computation and rendering separately. Use the measured relationship to update these tables before launching the remaining catalog. [Estimate workbook](../rupture-imaging-estimate.xlsx)

## Measured wall time on staged events

Each measurement includes a fresh Python process, the inversion, diagnostic figures and both movies. The Palu and Tohoku references used 61 and 105 short-period sites and 23 and 17 three-component long-period sites, respectively. The measurements overlapped on a shared machine. CPU seconds and peak RSS for each Python worker are in the linked table. Data acquisition is separate. Maule took 505 seconds to acquire and QC its 799 accepted North American sites on its first run.

| Method | Palu 1 CPU | Palu 4 CPUs | Tohoku 1 CPU | Tohoku 4 CPUs |
|---|---:|---:|---:|---:|
| Backprojection | 12.6 s | 11.8 s | 26.3 s | 21.5 s |
| MUSIC | 8.8 s | 9.1 s | 16.9 s | 16.8 s |
| Compressive sensing | 19.5 s | 20.3 s | 43.3 s | 40.7 s |
| Multi-CMT | 12.3 s | 12.1 s | 14.7 s | 14.9 s |

Use one to four cores per event according to array size. For small cached events these measurements support parallelizing separate earthquakes before assigning additional cores to each inversion. Downloading, expanding large arrays, retrying providers and additional validation experiments can dominate elapsed time. [Per-method CPU, RAM and product sizes](../validation/cached-runtimes.csv)

## Acquisition preflight

Build a federated channel inventory for the event time, checking EarthScope FedCatalog and EIDA routing. Resolve overlaps by network, station, location, channel, epoch and actual sample coverage. Request metadata and waveforms from the routed data center over HTTPS, using one shared serial downloader. Wait 0.05 seconds before every request, including metadata, discovery, probes, redirects and retries. Group explicit channel/time selection rows by provider in bulk POSTs of at most 200 rows for both StationXML and waveforms. Check sample rate, continuity and response validity; try an alternate advertised provider for missing segments. Back off on HTTP 429 or service failures and record unavailable segments. Save the exact origin, provider URL, request window, units, response epoch and data checksum in the event manifest. [EarthScope FedCatalog](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA routing](https://www.orfeus-eu.org/data/eida/webservices/routing/)

On 2026-12-01, both federators identified GEOFON for GE.WLF.BHZ. Using the EIDA-advertised HTTPS endpoints returned 2,048 bytes of miniSEED and a StationXML channel with six instrument-response stages for 2011-03-11 05:46–05:47 UTC. Another advertised endpoint could not be reached from the test host. Route discovery alone is insufficient. For Japan, the F-net station list and March 2011 monthly moment-tensor text were retrievable. The NIED continuous waveform portal requires registration. Neither tested router supplied an anonymous BO route for the Tohoku window. Preserve F-net attribution and redistribution conditions for locally supplied records. [GEOFON data service](https://geofon.gfz.de/fdsnws/dataselect/1/) · [FDSN network BO](https://www.fdsn.org/networks/detail/BO/) · [NIED stations](https://www.fnet.bosai.go.jp/st_info/?LANG=en) · [NIED catalog](https://www.fnet.bosai.go.jp/event/mcata/index.php) · [NIED waveform access](https://www.hinet.bosai.go.jp/about_data/?LANG=en)


To reproduce the small access check, open both route requests below. Read the provider and service URLs in the response, then request the same channel and interval from those services. The last two links are the provider endpoints that answered on the verification date. They illustrate the output of discovery; discover endpoints afresh for other events. [EarthScope route](https://service.earthscope.org/irisws/fedcatalog/1/query?net=GE&sta=WLF&cha=BHZ&starttime=2011-03-11T05:46:00&endtime=2011-03-11T05:47:00&format=request) · [EIDA route](https://www.orfeus-eu.org/eidaws/routing/1/query?network=GE&station=WLF&channel=BHZ&starttime=2011-03-11T05:46:00&endtime=2011-03-11T05:47:00&service=dataselect&format=post) · [Provider waveform](https://geofon.gfz.de/fdsnws/dataselect/1/query?net=GE&sta=WLF&cha=BHZ&starttime=2011-03-11T05:46:00&endtime=2011-03-11T05:47:00) · [Provider response](https://geofon.gfz.de/fdsnws/station/1/query?net=GE&sta=WLF&cha=BHZ&level=response&starttime=2011-03-11T05:46:00&endtime=2011-03-11T05:47:00)

### When EarthScope requests appear blocked

A block can look like an ordinary empty result, including HTTP 200, 204 or a no-data 404. Before starting a timed cooldown, request exactly one known minute of waveform data from the same machine and provider. For EarthScope use IU.MAJO.00.BHZ at 2025-06-01 00:00 UTC. Any matching samples within that minute confirm access. Keep the original no-data result scoped to its selection and continue with 0.05-second spacing. Only an empty one-minute control starts the 330-second cooldown. After it expires, recheck the control before resuming. A timeout, malformed response, or lack of a verified control leaves access uncertain and schedules no automatic 330-second wait. A server-supplied Retry-After is honored for its stated interval. The local request log records the probe time, status, bytes and result.

On 2026-12-01 the legacy availability query for IU.MAJO.00.BHZ returned HTTP 404 with a retirement message. During that outage, the MUSTANG daily availability query returned 100% for 2025-06-01. A one-minute dataselect request starting at 00:00 UTC that day returned 3,072 bytes of miniSEED. Use that waveform control to check the acquisition path while the availability service is offline. A daily percentage describes the archive, while a successful download tests access from the requesting host at that moment. [EarthScope outage notice](https://ngf.earthscope.org/news/fdsnws-availability-web-service-outage-and-changes) · [Availability control](https://service.earthscope.org/fdsnws/availability/1/query?net=IU&sta=MAJO&loc=00&cha=BHZ&starttime=2025-06-01T00:00:00&endtime=2025-06-01T00:01:00&format=text) · [MUSTANG daily control](https://service.earthscope.org/mustang/measurements/1/query?metric=percent_availability&net=IU&sta=MAJO&loc=00&cha=BHZ&start=2025-06-01&end=2025-06-02&format=text) · [Waveform control](https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=MAJO&loc=00&cha=BHZ&starttime=2025-06-01T00:00:00&endtime=2025-06-01T00:01:00)

### Japan waveform count for a minute in 2025

Two anonymous EarthScope FedCatalog queries used the same UTC interval, 2025-06-01 00:00:00 up to 00:01:00. The first requested network BO worldwide with every station, location and channel. FedCatalog returned “No data matched request” and supplied no provider to request waveforms from. The second used all networks, stations and locations and three-component broadband velocity channel patterns BH? and HH?, within 20–46°N and 122–154°E. Adding FH? and CH? produced the same channel inventory. [BO query](https://service.earthscope.org/irisws/fedcatalog/1/query?net=BO&starttime=2025-06-01T00:00:00&endtime=2025-06-01T00:01:00&format=request&includeoverlaps=true) · [Japan-area query](https://service.earthscope.org/irisws/fedcatalog/1/query?net=*&sta=*&loc=*&cha=BH%3F%2CHH%3F&minlat=20&maxlat=46&minlon=122&maxlon=154&starttime=2025-06-01T00:00:00&endtime=2025-06-01T00:01:00&format=request&includeoverlaps=true)

| Selection | Advertised station IDs | Station IDs returning samples |
|---|---:|---:|
| BO, all channels and locations | 0 | 0 |
| Broadband, entire rectangle | 39 | 33 |
| Broadband, sites in Japan | 28 | 25 |

The provider-specific channel/time rows were posted serially to the advertised EarthScope, IPGP and EPOS-France data and station services. ObsPy decoded and trimmed the miniSEED responses to the requested minute. Count each network–station ID once across providers, locations and components. Use site names and coordinates from the returned station metadata to identify Japan; the rectangular search also reaches China and South Korea. All 25 Japanese IDs had a full minute on at least one channel. The 84 distinct Japanese channel IDs were all BH channels. The breakdown was 20 JMA (JP) stations, G.INU, II.ERM, IU.MAJO, PS.INU and PS.ISG. Three advertised Japanese stations supplied no waveform in this request: IM.MJAR, PS.OGS and PS.TSK. G.INU and PS.INU are both at Inuyama, so the count is of network–station IDs rather than independent array sites. [Japan Meteorological Agency network](https://www.fdsn.org/networks/detail/JP/) · [NIED F-net network](https://www.fdsn.org/networks/detail/BO/)
