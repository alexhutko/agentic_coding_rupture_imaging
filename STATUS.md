# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 17:40:00 UTC
AI dollars, estimated  $172.88 cumulative | cap $1000
AI time, estimated     max/standard 4.02 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              73.5058 core-h | now 2.0 busy | peak 47.3 | cap 50
CPU allocation         13 reserved | 50.0 available to project incl. reservations
Local memory peak      85.98 GB | cap 500 GB
Project disk           126.50 GB | cap 500 GB
AI estimate through    2026-12-02 17:39:57 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   10/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            103 federated inventories | 14 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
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
