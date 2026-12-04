# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 06:20:00 UTC
AI dollars, estimated  $431.18 cumulative | cap $1000
AI time, estimated     max/standard 13.02 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              161.4628 core-h | now 42.5 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           269.37 GB | cap 500 GB
AI estimate through    2026-12-04 06:19:54 UTC | unpriced or missing 0
Active worker groups   42 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full paired BP and MUSIC catalog execution, including
    array-specific
                       aftershock calibration.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 262/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Full imaging is active. At most three new aftershock sequences
    run
                       concurrently. Events with prepared seismograms and a calibration
                       decision can image independently within the shared host caps.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Full paired BP and MUSIC catalog running at nice +10. Six-event compressive-sensing
                       comparisons are complete.
Six events on two arrays each have CS, second-root BP and MUSIC images, animations and
                       common-station migration tables. Illapel low-frequency CS agrees
    with
                       the published northwestward speed. Tohoku low-frequency
    trenchward
                       radiation was not recovered on the North American subset.
Next milestone         Follow the full paired catalog in paired_results/README.md.
    Inspect
                       the published CS suite at
    validation/compressive-sensing/README.md.
                       The Tohoku low-frequency discrepancy and incomplete Wharton track
                       bound interpretation. No investigator decision is pending.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

2. Project progress

RUPTURE IMAGING   2026-12-04 06:20:00 UTC
AI dollars, estimated  $431.18 cumulative | cap $1000
AI time, estimated     max/standard 13.02 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              161.4628 core-h | now 42.5 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           269.37 GB | cap 500 GB
AI estimate through    2026-12-04 06:19:54 UTC | unpriced or missing 0
Active worker groups   42 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full paired BP and MUSIC catalog execution, including
    array-specific
                       aftershock calibration.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 262/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Full imaging is active. At most three new aftershock sequences
    run
                       concurrently. Events with prepared seismograms and a calibration
                       decision can image independently within the shared host caps.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Full paired BP and MUSIC catalog running at nice +10. Six-event compressive-sensing
                       comparisons are complete.
Six events on two arrays each have CS, second-root BP and MUSIC images, animations and
                       common-station migration tables. Illapel low-frequency CS agrees
    with
                       the published northwestward speed. Tohoku low-frequency
    trenchward
                       radiation was not recovered on the North American subset.
Next milestone         Follow the full paired catalog in paired_results/README.md.
    Inspect
                       the published CS suite at
    validation/compressive-sensing/README.md.
                       The Tohoku low-frequency discrepancy and incomplete Wharton track
                       bound interpretation. No investigator decision is pending.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Paired BP and MUSIC catalog execution. Fast precedes full. The first compressive-
sensing test is complete.

Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one
gave a usable first-P location. Europe has a tested published four-aftershock
correction. No investigator decision is pending.

The automatic and explicit Gorkha European corrections agree at all 15 source times in
BP and MUSIC. Six treatment figures and synchronized movies compare normalization,
density weights and travel times.

Every viable array is requested for both methods. Keep the same accepted channels,
polarities, time shifts and geographic grid for paired runs.

Full runs can use European aftershock picks for Gorkha and Noto. Uncalibrated arrays
retain the ordinary iasp91 solution.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

Compressive sensing remains in development. The published CSBP code and Tohoku
seismograms are available. The common-station inversion comparison is pending.

Compressive sensing has full rupture histories for six earthquakes on twelve arrays.
The 16 frequency-band comparisons are being checked and published. The paired catalog
continues independently.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 06:20:00 UTC
AI dollars, estimated  $431.18 cumulative | cap $1000
AI time, estimated     max/standard 13.02 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              161.4628 core-h | now 42.5 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           269.37 GB | cap 500 GB
AI estimate through    2026-12-04 06:19:54 UTC | unpriced or missing 0
Active worker groups   42 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full paired BP and MUSIC catalog execution, including
    array-specific
                       aftershock calibration.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 262/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Full imaging is active. At most three new aftershock sequences
    run
                       concurrently. Events with prepared seismograms and a calibration
                       decision can image independently within the shared host caps.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Full paired BP and MUSIC catalog running at nice +10. Six-event compressive-sensing
                       comparisons are complete.
Six events on two arrays each have CS, second-root BP and MUSIC images, animations and
                       common-station migration tables. Illapel low-frequency CS agrees
    with
                       the published northwestward speed. Tohoku low-frequency
    trenchward
                       radiation was not recovered on the North American subset.
Next milestone         Follow the full paired catalog in paired_results/README.md.
    Inspect
                       the published CS suite at
    validation/compressive-sensing/README.md.
                       The Tohoku low-frequency discrepancy and incomplete Wharton track
                       bound interpretation. No investigator decision is pending.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Paired BP and MUSIC catalog execution. Fast precedes full. The first compressive-
sensing test is complete.

Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one
gave a usable first-P location. Europe has a tested published four-aftershock
correction. No investigator decision is pending.

The automatic and explicit Gorkha European corrections agree at all 15 source times in
BP and MUSIC. Six treatment figures and synchronized movies compare normalization,
density weights and travel times.

Every viable array is requested for both methods. Keep the same accepted channels,
polarities, time shifts and geographic grid for paired runs.

Full runs can use European aftershock picks for Gorkha and Noto. Uncalibrated arrays
retain the ordinary iasp91 solution.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

Compressive sensing remains in development. The published CSBP code and Tohoku
seismograms are available. The common-station inversion comparison is pending.

Compressive sensing has full rupture histories for six earthquakes on twelve arrays.
The 16 frequency-band comparisons are being checked and published. The paired catalog
continues independently.

Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one
gave a usable first-P location. Europe has a tested published four-aftershock
correction. No investigator decision is pending.

The automatic and explicit Gorkha European corrections agree at all 15 source times in
BP and MUSIC. Six treatment figures and synchronized movies compare normalization,
density weights and travel times.

The Tohoku compressive-sensing pilot held out 79 of 395 stations. Relative prediction
errors were 0.54 and 0.38 at the 30 and 60 s aligned-P windows. It remains a single-
frequency pilot.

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

The Tohoku pilot and Jiuxun Yin’s archive share 148 exact network, station, location
and channel codes. All 148 yield finite, nonzero 0.625 Hz spectra in the two archived
test windows.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-04 06:20:00 UTC
AI dollars, estimated  $431.18 cumulative | cap $1000
AI time, estimated     max/standard 13.02 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              161.4628 core-h | now 42.5 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           269.37 GB | cap 500 GB
AI estimate through    2026-12-04 06:19:54 UTC | unpriced or missing 0
Active worker groups   42 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full paired BP and MUSIC catalog execution, including
    array-specific
                       aftershock calibration.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 262/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Full imaging is active. At most three new aftershock sequences
    run
                       concurrently. Events with prepared seismograms and a calibration
                       decision can image independently within the shared host caps.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Full paired BP and MUSIC catalog running at nice +10. Six-event compressive-sensing
                       comparisons are complete.
Six events on two arrays each have CS, second-root BP and MUSIC images, animations and
                       common-station migration tables. Illapel low-frequency CS agrees
    with
                       the published northwestward speed. Tohoku low-frequency
    trenchward
                       radiation was not recovered on the North American subset.
Next milestone         Follow the full paired catalog in paired_results/README.md.
    Inspect
                       the published CS suite at
    validation/compressive-sensing/README.md.
                       The Tohoku low-frequency discrepancy and incomplete Wharton track
                       bound interpretation. No investigator decision is pending.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Paired BP and MUSIC catalog execution. Fast precedes full. The first compressive-
sensing test is complete.

Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one
gave a usable first-P location. Europe has a tested published four-aftershock
correction. No investigator decision is pending.

The automatic and explicit Gorkha European corrections agree at all 15 source times in
BP and MUSIC. Six treatment figures and synchronized movies compare normalization,
density weights and travel times.

Every viable array is requested for both methods. Keep the same accepted channels,
polarities, time shifts and geographic grid for paired runs.

Full runs can use European aftershock picks for Gorkha and Noto. Uncalibrated arrays
retain the ordinary iasp91 solution.

The eight arrays are Gorkha Europe and Alaska, Wenchuan Europe and Alaska, Tohoku
North America and Europe, and Wharton Basin Europe and Australia. Signed second-root
BP and MUSIC use identical vertical records, polarities, P shifts and source clock
within every trial.

Compressive sensing remains in development. The published CSBP code and Tohoku
seismograms are available. The common-station inversion comparison is pending.

Compressive sensing has full rupture histories for six earthquakes on twelve arrays.
The 16 frequency-band comparisons are being checked and published. The paired catalog
continues independently.

Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one
gave a usable first-P location. Europe has a tested published four-aftershock
correction. No investigator decision is pending.

The automatic and explicit Gorkha European corrections agree at all 15 source times in
BP and MUSIC. Six treatment figures and synchronized movies compare normalization,
density weights and travel times.

The Tohoku compressive-sensing pilot held out 79 of 395 stations. Relative prediction
errors were 0.54 and 0.38 at the 30 and 60 s aligned-P windows. It remains a single-
frequency pilot.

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

The Tohoku pilot and Jiuxun Yin’s archive share 148 exact network, station, location
and channel codes. All 148 yield finite, nonzero 0.625 Hz spectra in the two archived
test windows.

Six earthquakes, twelve event–array pairs, sixteen primary CS/BP/MUSIC comparisons,
and two reduced-damping repeats. The original Tohoku high-frequency steering check
agreed at both tested times. Actual North American Tohoku LF sources did not reproduce
the published trenchward radiation. Illapel LF gives 1.10, 2.33 and 1.37 km/s for CS,
BP and MUSIC.

At 02:27 UTC the Macquarie supervisor was waiting for the shared resource-admission
lock. Forty-nine guards were waiting on that lock. Three GEOFON metadata transfers
belonged to other events. Admission now reuses a recent disk count, samples CPU
outside the shared lock and preserves the CPU/RAM checks. The controller keeps events
pending until an aftershock slot is free.

The active turn record at 02:25:08 UTC verified gpt-6.2-astra at max. See
guides/compressive-sensing.md for the working installed Tohoku example, and
validation/compressive-sensing/reference-tests for native-grid and moving-source
checks.

The 22:54:33 UTC active-turn record verified gpt-6.2-astra at max before validation.
All 63 tests passed. The installed full tutorial generated three movies, and the
fallback and the automatic Gorkha Europe correction were checked against measured
records.

Fast uses ordinary P times throughout. Full checks each array independently. The
catalog measures up to eight nearby M5.0–6.2 earthquakes on up to 72 geographically
distributed stations where a tested table is unavailable. The Alaska selection counts
and European holdouts are in validation/sebp/README.md.

The paired service requires all 401 fast outcomes before full catalog imaging.
Published per-event maps, station tables and movies are under paired_results/. A
second service prints the event pages and checks each movie heading.

All six Gorkha option movies and all three Vanuatu full tutorial movies were decoded
at the first, middle and last frames. The new plots and print pages are indexed by
guides/README.md.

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
```
