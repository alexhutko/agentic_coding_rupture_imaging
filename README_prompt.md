# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

```text
Earthquake rupture imaging handoff
RUPTURE IMAGING   2026-12-02 16:00:00 UTC
AI dollars, estimated  $168.71 cumulative | cap $1000
AI time, estimated     max/standard 3.89 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              67.0618 core-h | now 1.0 busy | peak 47.3 | cap 50
CPU allocation         10 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           88.23 GB | cap 500 GB
AI estimate through    2026-12-02 15:59:38 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            88 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     The shared queue starts the 50 Hz series after the last original
                       reference calculation. Each subsequent event starts when its
                       federated acquisition and host resources are ready.
Questions for operator  None pending | Current_sticking_points.md
The 50 Hz nearest-sample catalog solver is ready. Reference and catalog imaging share
    the
                       local CPU and RAM allowance.
Palu took 317 s with the original solver and 172 s with 50 Hz sampling and the shared
                       point-source pulse on four CPUs, including the figures and
    movies.
Next milestone         Preserve the original reference runs, process the references and
    the
                       remaining events at 50 Hz, and compare reviewed reference
    products
                       with EarthScope.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Read AGENTS.md, metaprompt.md and Project_iteration.md. Verify max for validation and
    iteration and xhigh or higher for other work. Use the pinned EarthScope checkout and
    its
    published event products. Record your inputs, comparisons and unresolved
    discrepancies.
    The retired results are historical.

401 frozen earthquakes. References and catalog execution are authorized. No investigator
    decision is pending.
The active validation turn was recorded at max. Wenchuan and Mandalay were selected on
    observed half-power contours, estimated point-source resolution and station
    aperture.
    Their European arrays retained 574 and 1,336 stations in the frozen 25 Hz
    comparison.
    The 44-station Palu Australian group is a multi-lobed sensitivity case.
The new 50 Hz series and the earlier sampling controls have separate accounting. The
    supervisor preserves existing reference products locally before replacing them.
    Active
    work is allowed to finish. No additional FDSN requests are made by the performance
    experiments.
The investigator approved the observed two-percent whole-Palu difference as sufficient
    to
    use 50 Hz. Additional changes are evaluated over complete event elapsed time.
The 2008 Wenchuan EarthScope release and its complete ZIP bundle contain no station
    roster.
    The count and overlap are reported as unknown. The modern example listed 51
    individual
    network and station codes, all with epoch coordinates.
EarthScope-format peak tables include every output time. DataPeak, DataMedian and
    ARFPeak
    retain computed power. Captioned previews and movies are checked against their saved
    grid fields.
The supplied example selected 53 of 57 candidate stations. A leave-one-out median of the
    corrected P motions provides a check on the original delays. The first detectable
    array
    onset was 4.8 s after predicted P. C1.LL01 needed a −2.35 s correction; AI.JUBA was
    rejected because its two estimated residuals differed by 0.37 s.
Every figure and animation must name the event on the artwork and in its filename.
    Kaikōura
    was inspected at the beginning and during the movie. The 183 frames contain 181
    one-second maps and a time-integrated map at each end. All 13 synthetic tests of the
    basis program passed after correcting an end-sample interpolation error. Reference
    and
    production comparisons remain in progress.
The 25% test captured 43.7% of the signed low-frequency stack peak. Residuals at the
    90th
    percentile were 1.52 s on 167 common station pairs. The 50% target was missed by the
    +25
    s limit on the first-arrival window. The independent two-window broadband check
    remains
    in the complete calculation.
Germany and neighboring areas contribute to the Wenchuan European array, which retained
    215
    stations. Its strongest source maximum lies 86 km from the EarthScope European
    maximum,
    on different pulses. The two Australian subsets agree with EarthScope on the
    strongest
    pulse to within about 3 s. Archived raster station counts are lower bounds.
```
