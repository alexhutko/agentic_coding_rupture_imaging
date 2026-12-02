# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 18:01:51 UTC
AI dollars, estimated  $178.09 cumulative | cap $1000
AI time, estimated     max/standard 4.39 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              74.8256 core-h | now 0.0 busy | peak 47.3 | cap 50
CPU allocation         6 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           128.05 GB | cap 500 GB
AI estimate through    2026-12-02 18:01:51 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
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
Acquisition            106 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Validating station selection for backprojection. Fourteen 50 Hz event images have
    finished
                       under the previous station-selection settings.
Elbistan, Illapel and Mandalay passed the 3 km and 1 s peak-stability criteria at 10 km
                       interstation spacing. Mandalay failed at 20, 30 and 50 km on the
    0.5
                       km refinement.
Next milestone         Verify the production entry point and publish the station lists,
    peak
                       displacements, full-event runtime estimates and figures.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
