# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 18:20:00 UTC
AI dollars, estimated  $183.98 cumulative | cap $1000
AI time, estimated     max/standard 4.63 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              75.9369 core-h | now 10.0 busy | peak 47.3 | cap 50
CPU allocation         17 reserved | 50.0 available to project incl. reservations
Local memory peak      88.30 GB | cap 500 GB
Project disk           132.24 GB | cap 500 GB
AI estimate through    2026-12-02 18:19:28 UTC | unpriced or missing 0
Active worker groups   12 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         0/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 3/390 catalog-only
10 km station spacing  0/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            108 federated inventories | 14 event requests finished
Other event outcomes   11 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Station-spacing validation is complete. The catalog uses 50 Hz nearest-sample waveforms
    and
                       a 10 km minimum interstation spacing after SNR and MCCC checks.
Across six observed sources, all peak times were unchanged and the largest shift was
    2.70 km
                       at 10 km station spacing. The projected reduction in complete
                       Wenchuan and Mandalay runtimes is 0.7% and 1.4%.
Next milestone         Preserve the earlier 50 Hz inputs and results, bring completed
                       catalog events to the reviewed settings and continue processing
    new
                       federated data.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
