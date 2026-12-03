# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-03 16:00:00 UTC
AI dollars, estimated  $284.69 cumulative | cap $1000
AI time, estimated     max/standard 7.74 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              116.5851 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           311.60 GB | cap 500 GB
AI estimate through    2026-12-03 15:26:40 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog and figure revisions complete. MUSIC in
                       reference validation.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Aperture sensitivity limits interpretation of Palu’s later 20–30
    s
                       window. Withholding three eastern stations moves its MUSIC
    maximum
                       192 km.
Questions for operator  None. The next validation uses the existing authorization. |
                       Current_sticking_points.md
Validated the Palu MUSIC first-P alignment and matched 20 archived source windows. The
                       catalog backprojection figure revisions are verified.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Check MUSIC source positions against an independent array and its
                       point-source response before interpreting rupture migration or
                       scaling MUSIC to the catalog. See
                       validation/music-reference/palu-mccc/README.md.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

2. Project progress

RUPTURE IMAGING   2026-12-03 16:00:00 UTC
AI dollars, estimated  $284.69 cumulative | cap $1000
AI time, estimated     max/standard 7.74 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              116.5851 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           311.60 GB | cap 500 GB
AI estimate through    2026-12-03 15:26:40 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog and figure revisions complete. MUSIC in
                       reference validation.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Aperture sensitivity limits interpretation of Palu’s later 20–30
    s
                       window. Withholding three eastern stations moves its MUSIC
    maximum
                       192 km.
Questions for operator  None. The next validation uses the existing authorization. |
                       Current_sticking_points.md
Validated the Palu MUSIC first-P alignment and matched 20 archived source windows. The
                       catalog backprojection figure revisions are verified.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Check MUSIC source positions against an independent array and its
                       point-source response before interpreting rupture migration or
                       scaling MUSIC to the catalog. See
                       validation/music-reference/palu-mccc/README.md.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

GitHub contains 364 production event pages and 364 print pages. The independent
verification matched every public figure and MP4 to the source by SHA-256 and checked
the video stream and frame count for every movie. The main catalog lists 27
acquisition failures and ten events with no usable array.

Each production event page carries a station map and every rendered vector figure and
MP4 with its original caption. Separate station and network tables identify the
contributing observations. The catalog index retains outcomes even if an event
produced no image.

The window comparison kept the same 26 Palu stations. The short first MCCC window
missed a shared early P crest at 14 of 15 more distant stations. A 30 s window
recovers the crest across the array.

After three consecutive failed EarthScope controls, unstarted earthquakes wait for one
shared service check. A verified minute reopens admission; the next earthquake still
performs its fresh preflight. Already prepared BPs continue.

Six event acquisitions share three requests per data center and a host-wide 0.1 s
interval. Each event needing the network must verify a known EarthScope waveform
minute. A 429 retires that center for the catalog run.

The first six concurrent events on the revised pacing code finished with 341–618
available stations apiece. Their request receipts are summarized in guides/data-
acquisition.md.

119 previously held station selections became available to imaging. Ready BP events
share the 50-CPU ceiling. With few events ready, each may take up to four CPUs. All
401 earthquake travel-time tables are on disk.

The revised Australian and New Caledonian array retains 44 of 70 public Palu SAC
inputs. Tohoku retains the same 103 North American stations and reproduces its two
reference-window locations.

At Wenchuan, repeating alignment and station selection on filtered counts shifted the
two European peaks by 1.5 and 1.6 km. At Maule, counts changed which GSN stations
passed the first-P checks and a different source lobe became strongest. See
validation/instrument-response.

The event now saves native peak tables, integrated maps, selected snapshots,
seismograms and movies. Maule’s earlier six array archives and combined grid occupied
7.76 GB. See validation/timing/compact-output.md.

Wenchuan was imaged with 100 and 25 stations in Europe and Alaska, varying each
temporal taper and both together. Four cutoffs and untrimmed controls gave 52 full-
grid comparisons. All fits on the same compact sources changed by less than 0.014
km/s.

The investigator selected 0.26 of the shortest period for both regional and global
arrays. The Wenchuan comparison used fixed seismograms, station corrections, grid and
temporal averaging. Earlier catalog images are retained as controls before each event
is rerun.

Wenchuan was tested at seven station densities, with 399 to 25 stations in Europe and
100 to 25 in Alaska. The 5 s and 10 s Hann windows, 2 km grid, 50 Hz traces and one-
second images were fixed at every beam interval.

Palu took 317 s with the original solver and 172 s with 50 Hz sampling and the shared
point-source pulse on four CPUs, including the figures and movies.

The European arrays for Wenchuan and Mandalay have compact observed peaks consistent
with the point-source response at the paired times. The Australian Palu peaks at 19
and 20 s split into two lobes.

The live report separates current busy CPUs, reserved CPUs, the historical peak and
the allowance after other users. Ready events obtain individual CPU and RAM
reservations.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

Across all 364 imaged earthquakes, Figures 2–4 were redrawn and verified on 1,456
arrays. Observed and point-source snapshots are selected independently. Radial fits
use accepted locations strictly after 10 s.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-03 16:00:00 UTC
AI dollars, estimated  $284.69 cumulative | cap $1000
AI time, estimated     max/standard 7.74 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              116.5851 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           311.60 GB | cap 500 GB
AI estimate through    2026-12-03 15:26:40 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog and figure revisions complete. MUSIC in
                       reference validation.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Aperture sensitivity limits interpretation of Palu’s later 20–30
    s
                       window. Withholding three eastern stations moves its MUSIC
    maximum
                       192 km.
Questions for operator  None. The next validation uses the existing authorization. |
                       Current_sticking_points.md
Validated the Palu MUSIC first-P alignment and matched 20 archived source windows. The
                       catalog backprojection figure revisions are verified.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Check MUSIC source positions against an independent array and its
                       point-source response before interpreting rupture migration or
                       scaling MUSIC to the catalog. See
                       validation/music-reference/palu-mccc/README.md.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

GitHub contains 364 production event pages and 364 print pages. The independent
verification matched every public figure and MP4 to the source by SHA-256 and checked
the video stream and frame count for every movie. The main catalog lists 27
acquisition failures and ten events with no usable array.

Each production event page carries a station map and every rendered vector figure and
MP4 with its original caption. Separate station and network tables identify the
contributing observations. The catalog index retains outcomes even if an event
produced no image.

The window comparison kept the same 26 Palu stations. The short first MCCC window
missed a shared early P crest at 14 of 15 more distant stations. A 30 s window
recovers the crest across the array.

After three consecutive failed EarthScope controls, unstarted earthquakes wait for one
shared service check. A verified minute reopens admission; the next earthquake still
performs its fresh preflight. Already prepared BPs continue.

Six event acquisitions share three requests per data center and a host-wide 0.1 s
interval. Each event needing the network must verify a known EarthScope waveform
minute. A 429 retires that center for the catalog run.

The first six concurrent events on the revised pacing code finished with 341–618
available stations apiece. Their request receipts are summarized in guides/data-
acquisition.md.

119 previously held station selections became available to imaging. Ready BP events
share the 50-CPU ceiling. With few events ready, each may take up to four CPUs. All
401 earthquake travel-time tables are on disk.

The revised Australian and New Caledonian array retains 44 of 70 public Palu SAC
inputs. Tohoku retains the same 103 North American stations and reproduces its two
reference-window locations.

At Wenchuan, repeating alignment and station selection on filtered counts shifted the
two European peaks by 1.5 and 1.6 km. At Maule, counts changed which GSN stations
passed the first-P checks and a different source lobe became strongest. See
validation/instrument-response.

The event now saves native peak tables, integrated maps, selected snapshots,
seismograms and movies. Maule’s earlier six array archives and combined grid occupied
7.76 GB. See validation/timing/compact-output.md.

Wenchuan was imaged with 100 and 25 stations in Europe and Alaska, varying each
temporal taper and both together. Four cutoffs and untrimmed controls gave 52 full-
grid comparisons. All fits on the same compact sources changed by less than 0.014
km/s.

The investigator selected 0.26 of the shortest period for both regional and global
arrays. The Wenchuan comparison used fixed seismograms, station corrections, grid and
temporal averaging. Earlier catalog images are retained as controls before each event
is rerun.

Wenchuan was tested at seven station densities, with 399 to 25 stations in Europe and
100 to 25 in Alaska. The 5 s and 10 s Hann windows, 2 km grid, 50 Hz traces and one-
second images were fixed at every beam interval.

Palu took 317 s with the original solver and 172 s with 50 Hz sampling and the shared
point-source pulse on four CPUs, including the figures and movies.

The European arrays for Wenchuan and Mandalay have compact observed peaks consistent
with the point-source response at the paired times. The Australian Palu peaks at 19
and 20 s split into two lobes.

The live report separates current busy CPUs, reserved CPUs, the historical peak and
the allowance after other users. Ready events obtain individual CPU and RAM
reservations.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

Across all 364 imaged earthquakes, Figures 2–4 were redrawn and verified on 1,456
arrays. Observed and point-source snapshots are selected independently. Radial fits
use accepted locations strictly after 10 s.

The definitive publication check matched 4,368 revised source PDFs against the public
copies and SHA-256 manifests, checked 5,661 observed and 1,755 synthetic snapshot
choices, and confirmed 204 eligible radial fits. The catalog contains 7,981 figures
and 1,456 movies for 364 earthquakes.

The complete catalog archive contains 7,981 original vector figures and 1,456 original
MP4s, as well as the event station maps, captions, channel rosters and event-epoch
network credits. Local and remote media were inventoried separately. The handoff and
the media check run from the host atd clock, which is independent of a terminal login.

All seven local recoveries produced backprojections. Among the 27 acquisition
failures, 12 EarthScope controls returned HTTP 503, five timed out, six reached the 60
s stall limit during preflight and four stalled in routing. The other ten events had
no qualifying array on the available waveforms.

Publication reads only completed event directories, compares station counts against
the saved array summaries, and fingerprints each original PDF and movie. The initial
inventory had 7,862 figures and 1,435 movies for 357 events. Seven interrupted
acquisitions were recovered from locally cached waveform/response pairs and released
to the existing imaging scheduler.

The 44 Palu stations comprise AU 23, S1 18, and one each from IU, II and ND. Both AU
and S1 occur on each side of the original P timing split. The 19 S1 channels used
across both station sets match event-date federated coordinates and identifiers.

EarthScope responded HTTP 503 on multiple controls after 01:00 UTC. The queue holds
new catalog starts after three consecutive inconclusive controls and permits only one
shared recovery probe at a time. If it fails, wait at least 60 s or the longer server
Retry-After before the next. A 429 still retires the center for this catalog run. No
event-data request follows an unverified preflight.

In the first six concurrent events with transfer-level receipts, dispatches were at
least 0.100935 s apart and header transmissions at least 0.101092 s apart. The largest
simultaneous count was three at any center. Network elapsed times ranged from 260.7 to
293.6 s. EarthScope supplied a complete known minute for every event.

Before every event’s first live input request, decode IU.MAJO.00.BHZ for 00:00–00:01
UTC on 1 June 2025. An inconclusive or empty waveform blocks network use for that
event. The per-event download_checks.tsv and download_requests.tsv detail the control,
request starts and coverage.

The network admission budget is 280 s. In-flight work ends by 300 s or after 60 s
without useful incoming data. A metadata or waveform request has 10 s to connect, 20 s
without a read and a 40 s deadline. At most two channel attempts per service and
center enter the search.

In commissioning, bounded searches acquired 206 previously missing stations for Tonga,
289 for Banjar and 539 for Bamboo Flat. Some advertised stations still had unresolved
provider errors or had to be deferred.

Comparing aligned time axes by matching SAC timestamps and archive samples gives
offsets of −4.314 s (26 stations) and −4.383 s (44 stations). For the authors’ 20–30 s
window the corrected MUSIC peaks lie 8.58 and 5.82 km from their conventional maximum,
respectively.

Wenchuan counts retained 66 of 70 stations. On the fixed 70-station set, the 7 and 57
s peaks moved 1.12 and 2.48 km and peak power fell about 29%. Maule retained 13
stations on corrected velocity and 11 on counts with 10 in common. Holding those 10
fixed reduced same-second location changes to 2.47 and 1.58 km.

New catalog runs accumulate eligible regional images in memory and make each movie
before releasing the full array. A short Wenchuan run and independent redraw matched
all 6 peak tables, 12 PNGs and the 38 decoded frames of each of two MP4s. The
separately reconstructed four regional-sum fields also yielded exact peak histories.

For the 0.26 s beam, the full regional Hann windows use 21 and 39 samples. The 10%
cutoff keeps 17 and 31, and all 31 second-root pulses retain their grid point and
time. The 20%, 30% and 50% cutoffs displace 1, 5 and 7 peaks beyond 4 km. No matched
pulse moved more than 1 s.

On the Wenchuan global array (49 stations), the four signed second-root pulses agreed
within 1 s. The 30 s maximum retained its location. A weaker pulse moved from 62 to 61
s and by 4.0 km. The earlier regional-only timing test projected 17.8% whole-event
savings.

The Wenchuan study measured 23 beam intervals on the full grid and repeated ten with a
shifted clock. At 0.26 s all selected pulse times agreed within 1 s, but some
locations shifted by 5–7 km. The largest increase in pre-origin peak power on either
clock was 9.8%.

Waveforms are sampled at 50 Hz and maps at 1 s. The interval between beams is 0.26 of
the shortest period, rounded down to a whole waveform sample. Each station contributes
the closest sample to its predicted P delay. Every array response uses its observed
station weights and one common filtered triangular P pulse.

Two sampled delays in the same bin contribute their summed station weights. The
maximum absolute Palu array-response error was less than one millionth of peak power
compared with summing every copy of the pulse. The observed fields were identical.

MCCC, aperture, per-event CPU reservations and figures are described in the sampling
and timing guides. The local queue has a 50-CPU ceiling and the global guard also
considers other accounts.

Thirteen Kaikōura seismograms had native sampling at 50 Hz or higher. Nine nearby
station pairs passed CC ≥0.65. At 90 degrees the iasp91 direct P slowness was 0.04172
s/km. A 0.04 s sample therefore spans about 0.96 km along the source-to-station
direction. Each accepted relative delay is refined between samples.

In the frozen station-set alignment, five original traces failed the first-arrival
checks; accepted adjustments reached 2.35 s. Validation and catalog outputs have
separate counts.

The one- and four-CPU runs using the same cached travel times have identical observed
and point-source linear and Nth-root power fields. Both retained 36 one-second
positions and peaked at +66 s.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-03 16:00:00 UTC
AI dollars, estimated  $284.69 cumulative | cap $1000
AI time, estimated     max/standard 7.74 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              116.5851 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           311.60 GB | cap 500 GB
AI estimate through    2026-12-03 15:26:40 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog and figure revisions complete. MUSIC in
                       reference validation.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Aperture sensitivity limits interpretation of Palu’s later 20–30
    s
                       window. Withholding three eastern stations moves its MUSIC
    maximum
                       192 km.
Questions for operator  None. The next validation uses the existing authorization. |
                       Current_sticking_points.md
Validated the Palu MUSIC first-P alignment and matched 20 archived source windows. The
                       catalog backprojection figure revisions are verified.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Check MUSIC source positions against an independent array and its
                       point-source response before interpreting rupture migration or
                       scaling MUSIC to the catalog. See
                       validation/music-reference/palu-mccc/README.md.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

GitHub contains 364 production event pages and 364 print pages. The independent
verification matched every public figure and MP4 to the source by SHA-256 and checked
the video stream and frame count for every movie. The main catalog lists 27
acquisition failures and ten events with no usable array.

Each production event page carries a station map and every rendered vector figure and
MP4 with its original caption. Separate station and network tables identify the
contributing observations. The catalog index retains outcomes even if an event
produced no image.

The window comparison kept the same 26 Palu stations. The short first MCCC window
missed a shared early P crest at 14 of 15 more distant stations. A 30 s window
recovers the crest across the array.

After three consecutive failed EarthScope controls, unstarted earthquakes wait for one
shared service check. A verified minute reopens admission; the next earthquake still
performs its fresh preflight. Already prepared BPs continue.

Six event acquisitions share three requests per data center and a host-wide 0.1 s
interval. Each event needing the network must verify a known EarthScope waveform
minute. A 429 retires that center for the catalog run.

The first six concurrent events on the revised pacing code finished with 341–618
available stations apiece. Their request receipts are summarized in guides/data-
acquisition.md.

119 previously held station selections became available to imaging. Ready BP events
share the 50-CPU ceiling. With few events ready, each may take up to four CPUs. All
401 earthquake travel-time tables are on disk.

The revised Australian and New Caledonian array retains 44 of 70 public Palu SAC
inputs. Tohoku retains the same 103 North American stations and reproduces its two
reference-window locations.

At Wenchuan, repeating alignment and station selection on filtered counts shifted the
two European peaks by 1.5 and 1.6 km. At Maule, counts changed which GSN stations
passed the first-P checks and a different source lobe became strongest. See
validation/instrument-response.

The event now saves native peak tables, integrated maps, selected snapshots,
seismograms and movies. Maule’s earlier six array archives and combined grid occupied
7.76 GB. See validation/timing/compact-output.md.

Wenchuan was imaged with 100 and 25 stations in Europe and Alaska, varying each
temporal taper and both together. Four cutoffs and untrimmed controls gave 52 full-
grid comparisons. All fits on the same compact sources changed by less than 0.014
km/s.

The investigator selected 0.26 of the shortest period for both regional and global
arrays. The Wenchuan comparison used fixed seismograms, station corrections, grid and
temporal averaging. Earlier catalog images are retained as controls before each event
is rerun.

Wenchuan was tested at seven station densities, with 399 to 25 stations in Europe and
100 to 25 in Alaska. The 5 s and 10 s Hann windows, 2 km grid, 50 Hz traces and one-
second images were fixed at every beam interval.

Palu took 317 s with the original solver and 172 s with 50 Hz sampling and the shared
point-source pulse on four CPUs, including the figures and movies.

The European arrays for Wenchuan and Mandalay have compact observed peaks consistent
with the point-source response at the paired times. The Australian Palu peaks at 19
and 20 s split into two lobes.

The live report separates current busy CPUs, reserved CPUs, the historical peak and
the allowance after other users. Ready events obtain individual CPU and RAM
reservations.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

Across all 364 imaged earthquakes, Figures 2–4 were redrawn and verified on 1,456
arrays. Observed and point-source snapshots are selected independently. Radial fits
use accepted locations strictly after 10 s.

The definitive publication check matched 4,368 revised source PDFs against the public
copies and SHA-256 manifests, checked 5,661 observed and 1,755 synthetic snapshot
choices, and confirmed 204 eligible radial fits. The catalog contains 7,981 figures
and 1,456 movies for 364 earthquakes.

The complete catalog archive contains 7,981 original vector figures and 1,456 original
MP4s, as well as the event station maps, captions, channel rosters and event-epoch
network credits. Local and remote media were inventoried separately. The handoff and
the media check run from the host atd clock, which is independent of a terminal login.

All seven local recoveries produced backprojections. Among the 27 acquisition
failures, 12 EarthScope controls returned HTTP 503, five timed out, six reached the 60
s stall limit during preflight and four stalled in routing. The other ten events had
no qualifying array on the available waveforms.

Publication reads only completed event directories, compares station counts against
the saved array summaries, and fingerprints each original PDF and movie. The initial
inventory had 7,862 figures and 1,435 movies for 357 events. Seven interrupted
acquisitions were recovered from locally cached waveform/response pairs and released
to the existing imaging scheduler.

The 44 Palu stations comprise AU 23, S1 18, and one each from IU, II and ND. Both AU
and S1 occur on each side of the original P timing split. The 19 S1 channels used
across both station sets match event-date federated coordinates and identifiers.

EarthScope responded HTTP 503 on multiple controls after 01:00 UTC. The queue holds
new catalog starts after three consecutive inconclusive controls and permits only one
shared recovery probe at a time. If it fails, wait at least 60 s or the longer server
Retry-After before the next. A 429 still retires the center for this catalog run. No
event-data request follows an unverified preflight.

In the first six concurrent events with transfer-level receipts, dispatches were at
least 0.100935 s apart and header transmissions at least 0.101092 s apart. The largest
simultaneous count was three at any center. Network elapsed times ranged from 260.7 to
293.6 s. EarthScope supplied a complete known minute for every event.

Before every event’s first live input request, decode IU.MAJO.00.BHZ for 00:00–00:01
UTC on 1 June 2025. An inconclusive or empty waveform blocks network use for that
event. The per-event download_checks.tsv and download_requests.tsv detail the control,
request starts and coverage.

The network admission budget is 280 s. In-flight work ends by 300 s or after 60 s
without useful incoming data. A metadata or waveform request has 10 s to connect, 20 s
without a read and a 40 s deadline. At most two channel attempts per service and
center enter the search.

In commissioning, bounded searches acquired 206 previously missing stations for Tonga,
289 for Banjar and 539 for Bamboo Flat. Some advertised stations still had unresolved
provider errors or had to be deferred.

Comparing aligned time axes by matching SAC timestamps and archive samples gives
offsets of −4.314 s (26 stations) and −4.383 s (44 stations). For the authors’ 20–30 s
window the corrected MUSIC peaks lie 8.58 and 5.82 km from their conventional maximum,
respectively.

Wenchuan counts retained 66 of 70 stations. On the fixed 70-station set, the 7 and 57
s peaks moved 1.12 and 2.48 km and peak power fell about 29%. Maule retained 13
stations on corrected velocity and 11 on counts with 10 in common. Holding those 10
fixed reduced same-second location changes to 2.47 and 1.58 km.

New catalog runs accumulate eligible regional images in memory and make each movie
before releasing the full array. A short Wenchuan run and independent redraw matched
all 6 peak tables, 12 PNGs and the 38 decoded frames of each of two MP4s. The
separately reconstructed four regional-sum fields also yielded exact peak histories.

For the 0.26 s beam, the full regional Hann windows use 21 and 39 samples. The 10%
cutoff keeps 17 and 31, and all 31 second-root pulses retain their grid point and
time. The 20%, 30% and 50% cutoffs displace 1, 5 and 7 peaks beyond 4 km. No matched
pulse moved more than 1 s.

On the Wenchuan global array (49 stations), the four signed second-root pulses agreed
within 1 s. The 30 s maximum retained its location. A weaker pulse moved from 62 to 61
s and by 4.0 km. The earlier regional-only timing test projected 17.8% whole-event
savings.

The Wenchuan study measured 23 beam intervals on the full grid and repeated ten with a
shifted clock. At 0.26 s all selected pulse times agreed within 1 s, but some
locations shifted by 5–7 km. The largest increase in pre-origin peak power on either
clock was 9.8%.

Waveforms are sampled at 50 Hz and maps at 1 s. The interval between beams is 0.26 of
the shortest period, rounded down to a whole waveform sample. Each station contributes
the closest sample to its predicted P delay. Every array response uses its observed
station weights and one common filtered triangular P pulse.

Two sampled delays in the same bin contribute their summed station weights. The
maximum absolute Palu array-response error was less than one millionth of peak power
compared with summing every copy of the pulse. The observed fields were identical.

MCCC, aperture, per-event CPU reservations and figures are described in the sampling
and timing guides. The local queue has a 50-CPU ceiling and the global guard also
considers other accounts.

Thirteen Kaikōura seismograms had native sampling at 50 Hz or higher. Nine nearby
station pairs passed CC ≥0.65. At 90 degrees the iasp91 direct P slowness was 0.04172
s/km. A 0.04 s sample therefore spans about 0.96 km along the source-to-station
direction. Each accepted relative delay is refined between samples.

In the frozen station-set alignment, five original traces failed the first-arrival
checks; accepted adjustments reached 2.35 s. Validation and catalog outputs have
separate counts.

The one- and four-CPU runs using the same cached travel times have identical observed
and point-source linear and Nth-root power fields. Both retained 36 one-second
positions and peaked at +66 s.

Mandalay EU azimuth 320° has accepted locations at 4–55 s. The radial fit uses 26
positions from 16–55 s. The data and point-source maxima are at 29 and 0 s,
respectively. Earlier Figure 4 paired both series at the observed times and omitted
the synthetic maximum.

The independent publication check read both the original and published bytes for all
9,437 media files and matched their SHA-256 values to the event manifests. All 1,456
MP4 streams had positive dimensions and multiple frames. Every event page linked to
existing media, channel tables and its print copy. These checks establish publication
integrity; the scientific reference pages give the waveform and rupture-interpretation
limits.

The 1,435-array initial inventory contained 357 event-wide station maps, 330 all-array
comparisons and five per-array figures plus one movie for every array. Only the
original vector figures and MP4s and the compact station-map previews enter the
catalog archive. Source waveform caches and machine-specific execution logs stay on
the processing host. Git pushes are split by year. The media record advances after the
remote main tip is confirmed.

This scientific validation turn was verified at gpt-6.2-astra max. Ten first-window
lengths from 8 to 40 s were tested on the same 325 station pairs. The 25–40 s trials
each retain 44 stations after screening the 70 SAC inputs. One station differs between
the 30 s choice and each of the other three. All original 26 revised relative shifts
are within 0.09 s of the published station corrections. The 30 s window applies to
this Palu array.

At 01:02 UTC, seven commissioning earthquakes had one recorded HTTP 503 control and no
earthquake-data request. Their acquisition receipts preserve the upstream failure. The
shared preflight now observes a 20 s minimum on transient errors, honors longer Retry-
After, and serializes new event checks. Completed and concurrently running BPs proceed
under the host guard. An empty known minute and a 429 have separate stop rules.

The earlier acquisition-queue investigation ran at verified max effort. The former
collector serialized entire transfers. A commissioning batch exposed disk-lock
contention; a short request queue transaction now reserves each center slot. A
subsequent audit found that CPU scheduling could bring requests together after
reservation. HTTP callbacks now enforce separate 0.1 s clocks at dispatch and before
transmitting headers. EarthScope, French and Turkish provider aliases share their
respective slots. Every overlapping event uses the same host queue.

One initial failure consumed the 60 s stall interval in local iasp91 calculations
before waveform acquisition. Travel-time preparation now precedes the network clock
and the first live cache miss starts the budget. Nine initial lock-affected
acquisitions and seven stall-affected acquisitions were requeued with their cache
intact, with some earthquakes in both groups. Original commissioning receipts remain
in private operating state.

Each matched location uses the SAC time reference and the authors’ one-based sample
index. Correlation with reconstructed archive waveforms exceeds 0.9999 on all 40
unique matches. On 44 stations the 20 overlapping MUSIC windows have median separation
10.0 km and maximum 42.3 km. Removing the three eastern records with the lowest signed
OOD correlations moves the onset 0 km, the archive-matched late maximum 4.5 km, and
the later project maximum 192 km. Tohoku’s two independent records of peak locations
are unchanged.

The effective effort for the 23:35 UTC validation turn was max. Both response branches
used identical cached verticals. Source locations were first measured with fixed
stations, signs and P shifts, then with independent station selection. Both used the 2
km production map with a 0.5 km refinement. The 129 s Maule GSN velocity pulse had no
distinct counts peak in its 126–130 s window.

Four published North American figures took 43.20 s with the old Maule file and 4.61 s
with the compact maps. Three PNGs matched exactly. The fourth differed by one RGB
level in five channels. Caching the movie background gave no material gain in a
20-frame test. The earlier estimate of 336 s for the seven full-grid writes came from
Maule’s file times. Whole-event savings on new output are projections until measured
on a comparable earthquake.

The 19:49 UTC turn was verified at max. Fixed 100- and 25-station subsets supplied the
complete Wenchuan regional grid. Six paired CPU timing repeats per subset and trial
put all whole-event projections below 1% saving. In the 50% cutoff movies the maximum
map area newly reaching light brown outside the translated 12% point-source contour
was 42 cells of 100,489. Refining the lobes to 0.5 km recovered the same 99 s European
position at 20%, whereas a weak, poorly isolated 102 s Alaskan pulse moved 5.27 km on
the fine grid. Both observations are in validation/hann-trimming.

At 50 Hz the regional 1 Hz high corner gives 13 waveform samples between beams. The
0.25 Hz global high corner gives 52. The earthquake and its array response use the
same interval and weights. A first Hann average estimates power over 2.5 center-
frequency periods. A second Hann average smooths the power history (10 s at Wenchuan),
with no further station summation. The two windows can blend closely separated pulses.
The catalog guard admits earlier events for recomputation alongside newly acquired
ones.

At 0.26 s, velocities on the 14 seconds shared by all seven station sets from 21 to 84
s changed by at most 0.41% on the standard clock. The paired one-CPU timing replays
project 1,070 s for the entire event compared with the measured 1,302 s control. No
coarser tested interval preserved every peak within 3 km. See validation/beam-
interval/README.md.

Wenchuan has 677 European and 109 Alaskan stations after waveform quality checks. Each
time-step comparison uses full-length 50 Hz seismograms with identical MCCC
corrections at fixed station count. An Alaska array with 400 eligible stations is
unavailable.

For 20 to 10 km station spacing, the weaker Mandalay source shifted 5.27 km and all
six peak times stayed unchanged. The same source shifted 4.07 km from 10 to 5 km.
Every successive change from 5 km through the unthinned control met the 3 km
threshold. The catalog uses the existing 10 km comparison to the full array.

The selected 10 km spacing passed at every finer tested spacing on the Elbistan,
Illapel and Mandalay arrays. On a 0.25 km refinement it retained 116 of 176, 524 of
635 and 663 of 834 stations, respectively. The 100 km setting also passed, but 20–50
km failed for Mandalay.

Full event-driver replays recovered the expected station identities and peak times for
Elbistan at 10 and 100 km and Illapel at 100 km. Twenty-one regression tests and
thirteen synthetic tests passed.

The 17:31 UTC turn was verified at max. Preprocessing resamples each P record once.
The earlier sample-rate comparison used a fixed 0.08 s regional beam interval at both
50 and 100 Hz.

Elbistan used 176 European stations at 30–50 degrees. Illapel used 635 North American
stations at 70–90 degrees. Mandalay used 834 European stations at 70–90 degrees after
continental alignment. The distant-only Mandalay alignment found no unambiguous first
P.

The earlier waveform-sampling validation turn was recorded at max. Wenchuan and
Mandalay were selected on observed half-power contours, estimated point-source
resolution and station aperture. Their European arrays retained 574 and 1,336 stations
in the frozen 25 Hz comparison. The 44-station Palu Australian group is a multi-lobed
sensitivity case.

The new 50 Hz series and the earlier sampling controls have separate accounting. The
supervisor preserves existing reference products locally before replacing them. Active
work is allowed to finish. No additional FDSN requests are made by the performance
experiments.

The investigator approved the observed two-percent whole-Palu difference as sufficient
to use 50 Hz. Additional changes are evaluated over complete event elapsed time.

The 2008 Wenchuan EarthScope release and its complete ZIP bundle contain no station
roster. The count and overlap are reported as unknown. The modern example listed 51
individual network and station codes, all with epoch coordinates.

EarthScope-format peak tables include every output time. DataPeak, DataMedian and
ARFPeak retain computed power. Captioned previews and movies are checked against their
saved grid fields.

The supplied example selected 53 of 57 candidate stations. A leave-one-out median of
the corrected P motions provides a check on the original delays. The first detectable
array onset was 4.8 s after predicted P. C1.LL01 needed a −2.35 s correction; AI.JUBA
was rejected because its two estimated residuals differed by 0.37 s.

Every figure and animation must name the event on the artwork and in its filename.
Kaikōura was inspected at the beginning and during the movie. The 183 frames contain
181 one-second maps and a time-integrated map at each end. All 13 synthetic tests of
the basis program passed after correcting an end-sample interpolation error. Reference
and production comparisons remain in progress.

The 25% test captured 43.7% of the signed low-frequency stack peak. Residuals at the
90th percentile were 1.52 s on 167 common station pairs. The 50% target was missed by
the +25 s limit on the first-arrival window. The independent two-window broadband
check remains in the complete calculation.

Germany and neighboring areas contribute to the Wenchuan European array, which
retained 215 stations. Its strongest source maximum lies 86 km from the EarthScope
European maximum, on different pulses. The two Australian subsets agree with
EarthScope on the strongest pulse to within about 3 s. Archived raster station counts
are lower bounds.
```
