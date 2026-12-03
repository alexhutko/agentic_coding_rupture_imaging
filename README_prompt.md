# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

```text
Earthquake rupture imaging handoff
RUPTURE IMAGING   2026-12-03 01:07:12 UTC
AI dollars, estimated  $244.87 cumulative | cap $1000
AI time, estimated     max/standard 7.24 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              99.9280 core-h | now 0.4 busy | peak 48.9 | cap 50
CPU allocation         7 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           258.63 GB | cap 500 GB
AI estimate through    2026-12-03 01:07:10 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution and MUSIC reference development
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 151/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 151/390 catalog-only
10 km station spacing  11/11 reference events | 151/390 catalog-only
0.26 of shortest period 11/11 reference events | 151/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            168 federated inventories | 178 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 16 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     EarthScope preflights failed. New acquisitions wait for one
    shared
                       known-minute service check. Prepared earthquakes can still be
    imaged.
Questions for operator  None pending | Current_sticking_points.md
Backprojection is running the catalog. MUSIC is in reference development with public
    Palu
                       and Tohoku results.
Six concurrent acquisitions all verified the EarthScope minute, completed 310 HTTP
    starts
                       and retained 341–618 stations each. The late Palu MUSIC result
                       remains sensitive to station selection and P alignment.
Next milestone         Continue guarded catalog BPs and acquisitions. For MUSIC,
    separate
                       the effects of bandwidth and station corrections and compare
                       independent arrays before inferring rupture speeds.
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
At 01:02 UTC, seven commissioning earthquakes had one recorded HTTP 503 control and no
    earthquake-data request. Their acquisition receipts preserve the upstream failure.
    The
    shared preflight now observes a 20 s minimum on transient errors, honors longer
    Retry-After, and serializes new event checks. Completed and concurrently running BPs
    proceed under the host guard. An empty known minute and a 429 have separate stop
    rules.
The active investigation was verified at gpt-6.2-astra max before validation. The former
    collector serialized entire transfers. A commissioning batch exposed disk-lock
    contention; a short request queue transaction now reserves each center slot. A
    subsequent audit found that CPU scheduling could bring requests together after
    reservation. HTTP callbacks now enforce separate 0.1 s clocks at dispatch and before
    transmitting headers. EarthScope, French and Turkish provider aliases share their
    respective slots. Every overlapping event uses the same host queue.
One initial failure consumed the 60 s stall interval in local iasp91 calculations before
    waveform acquisition. Travel-time preparation now precedes the network clock and the
    first live cache miss starts the budget. Nine initial lock-affected acquisitions and
    seven stall-affected acquisitions were requeued with their cache intact, with some
    earthquakes in both groups. Original commissioning receipts remain in private
    operating
    state.
Palu and Tohoku use 2 km grids, one taper, ten-second windows and four Fourier bins in
    the
    regional band. Palu’s late maximum reached the original southern map edge. Extending
    the
    grid 320 km south placed the peak in the interior but left an elongated lobe far
    from
    the published position. The 50-station comparison changes aperture, alignment, band,
    depth and grid together. A single cause and a catalog rupture speed cannot be
    inferred.
    Tohoku’s 0–10 s MUSIC and conventional maxima coincide; their 60–70 s maxima are 51
    km
    apart. See validation/music-reference.
The effective effort for the 23:35 UTC validation turn was max. Both response branches
    used
    identical cached verticals. Source locations were first measured with fixed
    stations,
    signs and P shifts, then with independent station selection. Both used the 2 km
    production map with a 0.5 km refinement. The 129 s Maule GSN velocity pulse had no
    distinct counts peak in its 126–130 s window.
Four published North American figures took 43.20 s with the old Maule file and 4.61 s
    with
    the compact maps. Three PNGs matched exactly. The fourth differed by one RGB level
    in
    five channels. Caching the movie background gave no material gain in a 20-frame
    test.
    The earlier estimate of 336 s for the seven full-grid writes came from Maule’s file
    times. Whole-event savings on new output are projections until measured on a
    comparable
    earthquake.
The 19:49 UTC turn was verified at max. Fixed 100- and 25-station subsets supplied the
    complete Wenchuan regional grid. Six paired CPU timing repeats per subset and trial
    put
    all whole-event projections below 1% saving. In the 50% cutoff movies the maximum
    map
    area newly reaching light brown outside the translated 12% point-source contour was
    42
    cells of 100,489. Refining the lobes to 0.5 km recovered the same 99 s European
    position
    at 20%, whereas a weak, poorly isolated 102 s Alaskan pulse moved 5.27 km on the
    fine
    grid. Both observations are in validation/hann-trimming.
At 50 Hz the regional 1 Hz high corner gives 13 waveform samples between beams. The 0.25
    Hz
    global high corner gives 52. The earthquake and its array response use the same
    interval
    and weights. A first Hann average estimates power over 2.5 center-frequency periods.
    A
    second Hann average smooths the power history (10 s at Wenchuan), with no further
    station summation. The two windows can blend closely separated pulses. The catalog
    guard
    admits earlier events for recomputation alongside newly acquired ones.
At 0.26 s, velocities on the 14 seconds shared by all seven station sets from 21 to 84 s
    changed by at most 0.41% on the standard clock. The paired one-CPU timing replays
    project 1,070 s for the entire event compared with the measured 1,302 s control. No
    coarser tested interval preserved every peak within 3 km. See
    validation/beam-interval/README.md.
Wenchuan has 677 European and 109 Alaskan stations after waveform quality checks. Each
    time-step comparison uses full-length 50 Hz seismograms with identical MCCC
    corrections
    at fixed station count. An Alaska array with 400 eligible stations is unavailable.
For 20 to 10 km station spacing, the weaker Mandalay source shifted 5.27 km and all six
    peak
    times stayed unchanged. The same source shifted 4.07 km from 10 to 5 km. Every
    successive change from 5 km through the unthinned control met the 3 km threshold.
    The
    catalog uses the existing 10 km comparison to the full array.
The selected 10 km spacing passed at every finer tested spacing on the Elbistan, Illapel
    and
    Mandalay arrays. On a 0.25 km refinement it retained 116 of 176, 524 of 635 and 663
    of
    834 stations, respectively. The 100 km setting also passed, but 20–50 km failed for
    Mandalay.
Full event-driver replays recovered the expected station identities and peak times for
    Elbistan at 10 and 100 km and Illapel at 100 km. Twenty-one regression tests and
    thirteen synthetic tests passed.
The 17:31 UTC turn was verified at max. Preprocessing resamples each P record once. The
    earlier sample-rate comparison used a fixed 0.08 s regional beam interval at both 50
    and
    100 Hz.
Elbistan used 176 European stations at 30–50 degrees. Illapel used 635 North American
    stations at 70–90 degrees. Mandalay used 834 European stations at 70–90 degrees
    after
    continental alignment. The distant-only Mandalay alignment found no unambiguous
    first P.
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
