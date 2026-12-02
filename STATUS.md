# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 17:00:00 UTC
AI dollars, estimated  $168.71 cumulative | cap $1000
AI time, estimated     max/standard 3.89 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              72.4201 core-h | now 3.0 busy | peak 47.3 | cap 50
CPU allocation         9 reserved | 50.0 available to project incl. reservations
Local memory peak      84.01 GB | cap 500 GB
Project disk           115.12 GB | cap 500 GB
AI estimate through    2026-12-02 15:59:38 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         8/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   8/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            96 federated inventories | 14 event requests finished
Other event outcomes   3 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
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
```
