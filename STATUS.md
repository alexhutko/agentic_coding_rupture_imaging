# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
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
```
