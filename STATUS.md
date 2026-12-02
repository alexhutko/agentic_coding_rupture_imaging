# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 19:50:00 UTC
AI dollars, estimated  $200.41 cumulative | cap $1000
AI time, estimated     max/standard 5.39 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              85.5882 core-h | now 6.0 busy | peak 47.3 | cap 50
CPU allocation         12 reserved | 50.0 available to project incl. reservations
Local memory peak      109.72 GB | cap 500 GB
Project disk           194.50 GB | cap 500 GB
AI estimate through    2026-12-02 19:49:54 UTC | unpriced or missing 0
Active worker groups   7 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         5/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   5/11 reference events | 3/390 catalog-only
10 km station spacing  5/11 reference events | 3/390 catalog-only
0.26 of shortest period 4/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            117 federated inventories | 14 event requests finished
Other event outcomes   6 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection catalog execution. Reference checks of the frequency-scaled beam interval
    are
                       complete.
The catalog now forms regional beams every 0.26 s at 1 Hz and global beams every 1.04 s
    at
                       0.25 Hz. Maps are reported every second.
Next milestone         Use the new interval for each prepared event and reimage earlier
                       catalog events under the shared host limits. Track their counts
                       above.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
