# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 07:40:00 UTC
AI dollars, estimated  $459.55 cumulative | cap $1000
AI time, estimated     max/standard 13.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              195.0027 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           284.68 GB | cap 500 GB
AI estimate through    2026-12-04 07:39:10 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Developing and validating multiple centroid moment tensors. Full
                       paired catalog processing continues.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 298/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Testing tensor Green
    functions
                       and independent long-period waveform fits.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The six-event BP, MUSIC and CS revision is published. The multi-CMT literature
    benchmarks
                       are the 2004 Sumatra–Andaman and 2012 Wharton Basin earthquakes.
All 9,789 movies in the checked public revision have one-second source times. The
    multi-CMT
                       entry estimate was $456.37 against the requested $525 threshold.
Next milestone         Calibrate synthetic displacement and tensor signs, then fit
    complete
                       stations withheld from source selection on the literature cases
    and
                       all six comparison events.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

2. Project progress

RUPTURE IMAGING   2026-12-04 07:40:00 UTC
AI dollars, estimated  $459.55 cumulative | cap $1000
AI time, estimated     max/standard 13.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              195.0027 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           284.68 GB | cap 500 GB
AI estimate through    2026-12-04 07:39:10 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Developing and validating multiple centroid moment tensors. Full
                       paired catalog processing continues.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 298/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Testing tensor Green
    functions
                       and independent long-period waveform fits.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The six-event BP, MUSIC and CS revision is published. The multi-CMT literature
    benchmarks
                       are the 2004 Sumatra–Andaman and 2012 Wharton Basin earthquakes.
All 9,789 movies in the checked public revision have one-second source times. The
    multi-CMT
                       entry estimate was $456.37 against the requested $525 threshold.
Next milestone         Calibrate synthetic displacement and tensor signs, then fit
    complete
                       stations withheld from source selection on the literature cases
    and
                       all six comparison events.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Backprojection has an outcome for all 401 catalog events. The paired fast catalog is
complete. The full paired catalog continues at low scheduling priority and tests
slowness corrections where nearby earthquakes have adequate records. The current
catalog counts and host resource totals appear above.

The common comparison covers Tohoku, Gorkha, Illapel, Wenchuan, Wharton Basin and
Maule. Each has two independent arrays. Every calculation within an array uses the
same accepted and MCCC-shifted stations at the stated frequency. All six have station-
policy figures and movies.

Public source times, movie lengths and station cutoffs were verified in 2,747 paired
array runs. The checked revision also contains 1,548 native, validation and paper
movies with one-second numerical time slices.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 07:40:00 UTC
AI dollars, estimated  $459.55 cumulative | cap $1000
AI time, estimated     max/standard 13.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              195.0027 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           284.68 GB | cap 500 GB
AI estimate through    2026-12-04 07:39:10 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Developing and validating multiple centroid moment tensors. Full
                       paired catalog processing continues.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 298/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Testing tensor Green
    functions
                       and independent long-period waveform fits.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The six-event BP, MUSIC and CS revision is published. The multi-CMT literature
    benchmarks
                       are the 2004 Sumatra–Andaman and 2012 Wharton Basin earthquakes.
All 9,789 movies in the checked public revision have one-second source times. The
    multi-CMT
                       entry estimate was $456.37 against the requested $525 threshold.
Next milestone         Calibrate synthetic displacement and tensor signs, then fit
    complete
                       stations withheld from source selection on the literature cases
    and
                       all six comparison events.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Backprojection has an outcome for all 401 catalog events. The paired fast catalog is
complete. The full paired catalog continues at low scheduling priority and tests
slowness corrections where nearby earthquakes have adequate records. The current
catalog counts and host resource totals appear above.

The common comparison covers Tohoku, Gorkha, Illapel, Wenchuan, Wharton Basin and
Maule. Each has two independent arrays. Every calculation within an array uses the
same accepted and MCCC-shifted stations at the stated frequency. All six have station-
policy figures and movies.

Public source times, movie lengths and station cutoffs were verified in 2,747 paired
array runs. The checked revision also contains 1,548 native, validation and paper
movies with one-second numerical time slices.

The three-method suite includes 24 runs across 12 event–array pairs. The 0.3–1 Hz
Tohoku MUSIC maximum occurs at 5 s, the CS maximum at 71 s and the second-root BP
maximum at 98 s. A known pulse shifted by 12 s moved both MUSIC and BP by 12 s.
Increasing all amplitudes sevenfold multiplied BP power by 49 and left MUSIC
unchanged.

Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz after checking first P
across passbands. On intervals shared by all three methods, Wenchuan gives 2.81–3.06
km/s in Alaska and 2.81–2.97 km/s in Europe. At Wharton individual bursts can be
located but the intervening path is poorly constrained.

P travel-time corrections are measured on up to eight nearby M5.0–6.2 earthquakes
spread over the source area. The user may choose earlier earthquakes, aftershocks or
both. Four locations are needed for an independent test. At Wharton, Europe located
two earlier earthquakes. The uncorrected errors were 14 and 48 km. At Wenchuan the
European array located three aftershocks with uncorrected errors of 3.7–10.0 km. The
earlier earthquake returned 62 seismograms but supplied no accepted first-P picks.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-04 07:40:00 UTC
AI dollars, estimated  $459.55 cumulative | cap $1000
AI time, estimated     max/standard 13.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              195.0027 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           284.68 GB | cap 500 GB
AI estimate through    2026-12-04 07:39:10 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Developing and validating multiple centroid moment tensors. Full
                       paired catalog processing continues.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 298/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Testing tensor Green
    functions
                       and independent long-period waveform fits.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The six-event BP, MUSIC and CS revision is published. The multi-CMT literature
    benchmarks
                       are the 2004 Sumatra–Andaman and 2012 Wharton Basin earthquakes.
All 9,789 movies in the checked public revision have one-second source times. The
    multi-CMT
                       entry estimate was $456.37 against the requested $525 threshold.
Next milestone         Calibrate synthetic displacement and tensor signs, then fit
    complete
                       stations withheld from source selection on the literature cases
    and
                       all six comparison events.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Backprojection has an outcome for all 401 catalog events. The paired fast catalog is
complete. The full paired catalog continues at low scheduling priority and tests
slowness corrections where nearby earthquakes have adequate records. The current
catalog counts and host resource totals appear above.

The common comparison covers Tohoku, Gorkha, Illapel, Wenchuan, Wharton Basin and
Maule. Each has two independent arrays. Every calculation within an array uses the
same accepted and MCCC-shifted stations at the stated frequency. All six have station-
policy figures and movies.

Public source times, movie lengths and station cutoffs were verified in 2,747 paired
array runs. The checked revision also contains 1,548 native, validation and paper
movies with one-second numerical time slices.

The three-method suite includes 24 runs across 12 event–array pairs. The 0.3–1 Hz
Tohoku MUSIC maximum occurs at 5 s, the CS maximum at 71 s and the second-root BP
maximum at 98 s. A known pulse shifted by 12 s moved both MUSIC and BP by 12 s.
Increasing all amplitudes sevenfold multiplied BP power by 49 and left MUSIC
unchanged.

Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz after checking first P
across passbands. On intervals shared by all three methods, Wenchuan gives 2.81–3.06
km/s in Alaska and 2.81–2.97 km/s in Europe. At Wharton individual bursts can be
located but the intervening path is poorly constrained.

P travel-time corrections are measured on up to eight nearby M5.0–6.2 earthquakes
spread over the source area. The user may choose earlier earthquakes, aftershocks or
both. Four locations are needed for an independent test. At Wharton, Europe located
two earlier earthquakes. The uncorrected errors were 14 and 48 km. At Wenchuan the
European array located three aftershocks with uncorrected errors of 3.7–10.0 km. The
earlier earthquake returned 62 seismograms but supplied no accepted first-P picks.

On 4 December at 07:33:59 UTC, cumulative estimated model cost was $456.37, with zero
unpriced responses. Work on multiple centroid moment tensors started after the
verified movie publication, within the investigator’s $525 entry condition.

The active turn was verified at gpt-6.2-astra max. The raw station list, signed leave-
one-out first-P correlations, timing and frequency band are published with each three-
method result. A first-P peak-to-noise ratio of at least 2 and signed first-P CCC of
at least 0.55 are required. The record sections show accepted stations with their
actual imaging delays.

The Tohoku North American first-arrival test compares the same 148 stations at the
strongest MUSIC and BP times. Median station RMS SNR was 8.8 at 5 s and 236 at 98 s.
The single-source model accounts for 0.89 and 0.43 of the spectral energy,
respectively. The stationary-pulse clock tests include sources at the epicenter and
away from it.

Every published native BP movie was checked against its archived peak-time table. The
earlier paired catalog movies are being regenerated from the seismograms with one map
per second. Each has separate integrated opening and closing frames. A separate check
reads the numerical time series and the encoded movie lengths directly from a fixed
Git revision.

Fast and full paired elapsed times on two CPUs, starting with aligned records and
including figure and movie output, were 11 and 16 s for Gorkha in Alaska, 18 and 29 s
for Wharton in Australia, and 18 and 42 s for Wenchuan in Europe. The median separate
mainshock download on 230 returns was 4.7 min.
```
