# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 19:20:00 UTC
AI dollars, estimated  $196.06 cumulative | cap $1000
AI time, estimated     max/standard 5.14 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              83.3761 core-h | now 1.0 busy | peak 47.3 | cap 50
CPU allocation         7 reserved | 50.0 available to project incl. reservations
Local memory peak      100.88 GB | cap 500 GB
Project disk           173.39 GB | cap 500 GB
AI estimate through    2026-12-02 19:17:00 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   10/11 reference events | 3/390 catalog-only
10 km station spacing  10/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            115 federated inventories | 14 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection catalog execution continues. The Wenchuan European and Alaskan
    beam-interval
                       experiment is complete.
At 0.26 s, all 54 signed second-root pulses stayed within 1 s and 49 stayed within 3 km
    on
                       the catalog grid. The projected whole-event saving is 17.8%. The
                       catalog retains 0.08 s for peak locations.
Next milestone         Continue the federated catalog at the reviewed settings. See
                       validation/beam-interval for Wenchuan common-track speeds,
    individual
                       pulse shifts, background power and complete-event timing.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
