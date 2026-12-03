# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 00:40:00 UTC
AI dollars, estimated  $235.05 cumulative | cap $1000
AI time, estimated     max/standard 6.79 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              95.5801 core-h | now 29.6 busy | peak 48.9 | cap 50
CPU allocation         45 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           250.42 GB | cap 500 GB
AI estimate through    2026-12-03 00:39:41 UTC | unpriced or missing 0
Active worker groups   40 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution and MUSIC reference development
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 94/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 94/390 catalog-only
10 km station spacing  11/11 reference events | 94/390 catalog-only
0.26 of shortest period 11/11 reference events | 94/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            145 federated inventories | 139 event requests finished
Other event outcomes   37 imaging | 3 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection workers are imaging completed station selections while the bounded shared
                       downloader acquires later events. MUSIC reference development is
                       active.
119 previously completed station selections were released with their provider gaps
    recorded.
                       EarthScope is first and its known waveform minute is checked
    before
                       each event makes live requests.
Next milestone         Check live download receipts and complete the first MUSIC
    comparisons
                       on Palu and Tohoku.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
