# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-03 22:00:00 UTC
AI dollars, estimated  $378.89 cumulative | cap $1000
AI time, estimated     max/standard 11.18 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              125.1396 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           233.08 GB | cap 500 GB
AI estimate through    2026-12-03 21:38:19 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  BP catalog complete. Signed second-root BP and MUSIC comparison
    and
                       first-run user guide complete. Compressive sensing and multiple
    CMT
                       are planned.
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
Current constraint     No investigator decision is pending. The guide and the eight
                       reference-array comparisons are complete.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
Released four reference earthquakes with signed second-root BP (N = 2) and MUSIC, five
                       station treatments and two independent arrays per earthquake. The
                       guide starts with one installed imaging command.
Wenchuan on ten times common to both arrays: along-strike BP/MUSIC spans 144/145 km in
                       Europe and 146/131 km in Alaska. Gorkha lacks a defensible common
                       speed.
Next milestone         Use guides/README.md for a first earthquake and
                       paper/comparisons/README.md for the eight paired array images.
    The
                       European Gorkha tutorial includes a controlled
    aftershock-slowness
                       example. A waveform-derived aftershock calibration on independent
                       stations remains a separate research question.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

2. Project progress

RUPTURE IMAGING   2026-12-03 22:00:00 UTC
AI dollars, estimated  $378.89 cumulative | cap $1000
AI time, estimated     max/standard 11.18 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              125.1396 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           233.08 GB | cap 500 GB
AI estimate through    2026-12-03 21:38:19 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  BP catalog complete. Signed second-root BP and MUSIC comparison
    and
                       first-run user guide complete. Compressive sensing and multiple
    CMT
                       are planned.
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
Current constraint     No investigator decision is pending. The guide and the eight
                       reference-array comparisons are complete.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
Released four reference earthquakes with signed second-root BP (N = 2) and MUSIC, five
                       station treatments and two independent arrays per earthquake. The
                       guide starts with one installed imaging command.
Wenchuan on ten times common to both arrays: along-strike BP/MUSIC spans 144/145 km in
                       Europe and 146/131 km in Alaska. Gorkha lacks a defensible common
                       speed.
Next milestone         Use guides/README.md for a first earthquake and
                       paper/comparisons/README.md for the eight paired array images.
    The
                       European Gorkha tutorial includes a controlled
    aftershock-slowness
                       example. A waveform-derived aftershock calibration on independent
                       stations remains a separate research question.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

CPU allocation counts reserved cores once per job. A nice reservation has only worker
threads with positive Linux niceness. A scope with any zero- or negative-nice thread
counts as non-nice. Capacity includes the reservations; the busy-CPU line is measured
separately.

All 401 conventional catalog earthquakes have outcomes. The 364 imaged events have
7,981 figures and 1,456 movies. The independent Tohoku Alaska frequency study is
published alongside its event. Mandalay Europe has a revised station selection and a
before-and-after first-P comparison.

All 1,456 catalog Figure 1 color bars were checked against 136,205 signed station
correlations. The 223 negative values, in 104 arrays, are omitted from their maps and
retained in the review tables. Public files matched local figures and manifests.

The first-P review displays 1,553 array sections. Gorkha and Tohoku supply independent
arrays for MUSIC development. The Palu tutorial provides an alignment and a
conventional beam comparison; the direct numerical comparison of the two MUSIC solvers
is now complete.

Removing all 1,767 original production grid archives released 79.93 GB. The final
audit found zero production NPZ files.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-03 22:00:00 UTC
AI dollars, estimated  $378.89 cumulative | cap $1000
AI time, estimated     max/standard 11.18 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              125.1396 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           233.08 GB | cap 500 GB
AI estimate through    2026-12-03 21:38:19 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  BP catalog complete. Signed second-root BP and MUSIC comparison
    and
                       first-run user guide complete. Compressive sensing and multiple
    CMT
                       are planned.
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
Current constraint     No investigator decision is pending. The guide and the eight
                       reference-array comparisons are complete.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
Released four reference earthquakes with signed second-root BP (N = 2) and MUSIC, five
                       station treatments and two independent arrays per earthquake. The
                       guide starts with one installed imaging command.
Wenchuan on ten times common to both arrays: along-strike BP/MUSIC spans 144/145 km in
                       Europe and 146/131 km in Alaska. Gorkha lacks a defensible common
                       speed.
Next milestone         Use guides/README.md for a first earthquake and
                       paper/comparisons/README.md for the eight paired array images.
    The
                       European Gorkha tutorial includes a controlled
    aftershock-slowness
                       example. A waveform-derived aftershock calibration on independent
                       stations remains a separate research question.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

CPU allocation counts reserved cores once per job. A nice reservation has only worker
threads with positive Linux niceness. A scope with any zero- or negative-nice thread
counts as non-nice. Capacity includes the reservations; the busy-CPU line is measured
separately.

All 401 conventional catalog earthquakes have outcomes. The 364 imaged events have
7,981 figures and 1,456 movies. The independent Tohoku Alaska frequency study is
published alongside its event. Mandalay Europe has a revised station selection and a
before-and-after first-P comparison.

All 1,456 catalog Figure 1 color bars were checked against 136,205 signed station
correlations. The 223 negative values, in 104 arrays, are omitted from their maps and
retained in the review tables. Public files matched local figures and manifests.

The first-P review displays 1,553 array sections. Gorkha and Tohoku supply independent
arrays for MUSIC development. The Palu tutorial provides an alignment and a
conventional beam comparison; the direct numerical comparison of the two MUSIC solvers
is now complete.

Removing all 1,767 original production grid archives released 79.93 GB. The final
audit found zero production NPZ files.

A fresh unmodified Maduo Octave fit agreed to 1.2e-11 s across 1,891 source points and
141 stations. The same station slowness table corrects the N = 2 and MUSIC images.
Withheld location tests use published picks for four Gorkha and seven Noto events,
then demonstrate mainshock sensitivity on the recorded European arrays. These transfer
tests do not supply independent mainshock locations.

The final December 3 audit matched all 1,456 published catalog Figure 1 PDFs against
local sources and publication manifests. All 401 frozen catalog events have outcomes,
and all 522 catalog review images are present. The public review also embeds one
supplemental Tohoku Alaska comparison.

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

RUPTURE IMAGING   2026-12-03 22:00:00 UTC
AI dollars, estimated  $378.89 cumulative | cap $1000
AI time, estimated     max/standard 11.18 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              125.1396 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           233.08 GB | cap 500 GB
AI estimate through    2026-12-03 21:38:19 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  BP catalog complete. Signed second-root BP and MUSIC comparison
    and
                       first-run user guide complete. Compressive sensing and multiple
    CMT
                       are planned.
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
Current constraint     No investigator decision is pending. The guide and the eight
                       reference-array comparisons are complete.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
Released four reference earthquakes with signed second-root BP (N = 2) and MUSIC, five
                       station treatments and two independent arrays per earthquake. The
                       guide starts with one installed imaging command.
Wenchuan on ten times common to both arrays: along-strike BP/MUSIC spans 144/145 km in
                       Europe and 146/131 km in Alaska. Gorkha lacks a defensible common
                       speed.
Next milestone         Use guides/README.md for a first earthquake and
                       paper/comparisons/README.md for the eight paired array images.
    The
                       European Gorkha tutorial includes a controlled
    aftershock-slowness
                       example. A waveform-derived aftershock calibration on independent
                       stations remains a separate research question.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

CPU allocation counts reserved cores once per job. A nice reservation has only worker
threads with positive Linux niceness. A scope with any zero- or negative-nice thread
counts as non-nice. Capacity includes the reservations; the busy-CPU line is measured
separately.

All 401 conventional catalog earthquakes have outcomes. The 364 imaged events have
7,981 figures and 1,456 movies. The independent Tohoku Alaska frequency study is
published alongside its event. Mandalay Europe has a revised station selection and a
before-and-after first-P comparison.

All 1,456 catalog Figure 1 color bars were checked against 136,205 signed station
correlations. The 223 negative values, in 104 arrays, are omitted from their maps and
retained in the review tables. Public files matched local figures and manifests.

The first-P review displays 1,553 array sections. Gorkha and Tohoku supply independent
arrays for MUSIC development. The Palu tutorial provides an alignment and a
conventional beam comparison; the direct numerical comparison of the two MUSIC solvers
is now complete.

Removing all 1,767 original production grid archives released 79.93 GB. The final
audit found zero production NPZ files.

A fresh unmodified Maduo Octave fit agreed to 1.2e-11 s across 1,891 source points and
141 stations. The same station slowness table corrects the N = 2 and MUSIC images.
Withheld location tests use published picks for four Gorkha and seven Noto events,
then demonstrate mainshock sensitivity on the recorded European arrays. These transfer
tests do not supply independent mainshock locations.

The final December 3 audit matched all 1,456 published catalog Figure 1 PDFs against
local sources and publication manifests. All 401 frozen catalog events have outcomes,
and all 522 catalog review images are present. The public review also embeds one
supplemental Tohoku Alaska comparison.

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

The guide starts with BP, MUSIC and common-station imaging, followed by the working
command run_rupture_imaging. It accepts a catalog event, manual hypocenter and
azimuth. The Gorkha European slowness-corrected and uncorrected runs used the same 362
station IDs, P shifts, polarities, weights and trace divisors.

Both imaging methods use iasp91. The matched paper tracks lobe centroids on eight
arrays and uses a signed second-root synthetic point source with each trial’s observed
station weights. All eight movies decoded in full with time-integrated bookends.

An independent tutorial installation fetched 46 usable records in northeast China. At
the full catalog event 114 NECESSArray stations passed. For Kokopo the geometric
point-source widths are 383 by 67 km for 14 JMA stations and 51 by 41 km for all 74
East Asian stations. The one-minute live federated check returned 20 JMA stations and
one IN station.

The 395-station Tohoku stationary-pulse test separates reference windowing from the
MUSIC estimator. On the array-azimuth transect, the absolute-window conventional
maximum moved from −12 to +12 km while both reference-window methods remained at 0 km.
Independent checks matched BP and MUSIC station rosters for four real arrays. The
upstream SEBP calibration routine ran with the three Maduo example aftershocks. The
project continues to use uncalibrated travel times.

The original Meng, Bao and Feng MATLAB-language solver ran in GNU Octave 9.4.0. Each
program filtered the same input, estimated its spectra and computed its own delays.
All 23 on-grid maxima agree after matching frequencies. The worst MUSIC field
discrepancy is 1.32e-11 of a reference peak. A 10 s Tohoku window at a 10 Hz sample
rate places the 0.25 Hz corner halfway between bins. MUSICBP started at 0.2 Hz and the
Python defaults started at 0.3 Hz.

Every conventional Figure 1 was checked against 136,205 accepted station memberships.
Across 104 arrays, 223 entries had negative or undefined first-P broadband CCC and
were omitted from the map. Their signed measurements and contribution to the original
stack are retained. The largest mismatch between printed and measured lower scale
limits was 0.0005, the expected rounding.

The 188-station direct-P inventory around central Alaska yielded 103 prepared vertical
channels. Of 82 accepted at 0.25–1 Hz, 37 also enter the continental North America
stack. The overlap is excluded from the regional sum. Greenland and Arctic Canada
retains its 20 original stations and byte-identical peak histories.

At the origin time the common 72-station half-power widths are 154 by 102 km, 101 by
56 km and 98 by 56 km for 0.25–1, 0.4–1.5 and 0.4–2 Hz. The corresponding independent
observations have 36, five and zero isolated source seconds. The early (22 s) maximum
shifts less than 6 km across bands. None of the Alaska arrays establishes a rupture
velocity.

The Tohoku North American stack contains 395 stations (first-P CCC 0.642 or higher).
The old azimuth-zero array comprises 20 Greenland and Arctic Canada stations. A 1,500
km circle about 63°N, 150°W contains 103 available vertical records in the direct-P
annulus. Alaska stacks at 0.25–1 and 0.4–1.5 Hz use the prepared observations.

Mandalay Europe retained 1,369 stations. With 1,327 in common, the original and
revised strongest beams were 7.2 km and one second apart. The first-P gallery covers
1,553 arrays across 401 outcomes. The compact print gallery contains the waveform and
all four window comparisons.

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
