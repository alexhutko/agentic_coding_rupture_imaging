# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-02 17:50:00 UTC
AI dollars, estimated  $175.01 cumulative | cap $1000
AI time, estimated     max/standard 4.18 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              74.0159 core-h | now 5.7 busy | peak 47.3 | cap 50
CPU allocation         20 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           127.13 GB | cap 500 GB
AI estimate through    2026-12-02 17:49:38 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            103 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Validating interstation spacing on nearby and distant regional arrays. The 50 Hz catalog
                       queue is also processing prepared events.
In four matched Palu repeats per rate, the observed grid scan took a median 2.35 s at 50
    Hz
                       and 2.98 s at 100 Hz for the same 168 stations, grid points and
    beam
                       times.
Next milestone         Compare both pulse locations and times with unthinned controls.
    Check
                       the array response, document the largest passing minimum station
                       spacing and apply it to new runs.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

2. Project progress

RUPTURE IMAGING   2026-12-02 17:50:00 UTC
AI dollars, estimated  $175.01 cumulative | cap $1000
AI time, estimated     max/standard 4.18 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              74.0159 core-h | now 5.7 busy | peak 47.3 | cap 50
CPU allocation         20 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           127.13 GB | cap 500 GB
AI estimate through    2026-12-02 17:49:38 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            103 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Validating interstation spacing on nearby and distant regional arrays. The 50 Hz catalog
                       queue is also processing prepared events.
In four matched Palu repeats per rate, the observed grid scan took a median 2.35 s at 50
    Hz
                       and 2.98 s at 100 Hz for the same 168 stations, grid points and
    beam
                       times.
Next milestone         Compare both pulse locations and times with unthinned controls.
    Check
                       the array response, document the largest passing minimum station
                       spacing and apply it to new runs.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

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

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-02 17:50:00 UTC
AI dollars, estimated  $175.01 cumulative | cap $1000
AI time, estimated     max/standard 4.18 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              74.0159 core-h | now 5.7 busy | peak 47.3 | cap 50
CPU allocation         20 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           127.13 GB | cap 500 GB
AI estimate through    2026-12-02 17:49:38 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            103 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Validating interstation spacing on nearby and distant regional arrays. The 50 Hz catalog
                       queue is also processing prepared events.
In four matched Palu repeats per rate, the observed grid scan took a median 2.35 s at 50
    Hz
                       and 2.98 s at 100 Hz for the same 168 stations, grid points and
    beam
                       times.
Next milestone         Compare both pulse locations and times with unthinned controls.
    Check
                       the array response, document the largest passing minimum station
                       spacing and apply it to new runs.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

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

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

The 50 Hz setting retains the 0.08 s beam interval for the 1 Hz passband and the 1 s
map interval. Each station contributes the closest sample to its predicted P delay.
Every array response uses its observed station weights and one common filtered
triangular P pulse.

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

RUPTURE IMAGING   2026-12-02 17:50:00 UTC
AI dollars, estimated  $175.01 cumulative | cap $1000
AI time, estimated     max/standard 4.18 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              74.0159 core-h | now 5.7 busy | peak 47.3 | cap 50
CPU allocation         20 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           127.13 GB | cap 500 GB
AI estimate through    2026-12-02 17:49:38 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            103 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Validating interstation spacing on nearby and distant regional arrays. The 50 Hz catalog
                       queue is also processing prepared events.
In four matched Palu repeats per rate, the observed grid scan took a median 2.35 s at 50
    Hz
                       and 2.98 s at 100 Hz for the same 168 stations, grid points and
    beam
                       times.
Next milestone         Compare both pulse locations and times with unthinned controls.
    Check
                       the array response, document the largest passing minimum station
                       spacing and apply it to new runs.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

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

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

The 50 Hz setting retains the 0.08 s beam interval for the 1 Hz passband and the 1 s
map interval. Each station contributes the closest sample to its predicted P delay.
Every array response uses its observed station weights and one common filtered
triangular P pulse.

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

The 17:31 UTC turn was verified at max. Preprocessing resamples each P record once.
The standard observed beam uses one nearest sample per station every 0.08 s at both 50
and 100 Hz.

The 30–50 degree Elbistan control retained 176 quality-passed European stations. The
distant-only Mandalay run found no unambiguous first P. Illapel and a Mandalay control
using the usual continental MCCC alignment are under examination.

The active validation turn was recorded at max. Wenchuan and Mandalay were selected on
observed half-power contours, estimated point-source resolution and station aperture.
Their European arrays retained 574 and 1,336 stations in the frozen 25 Hz comparison.
The 44-station Palu Australian group is a multi-lobed sensitivity case.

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
