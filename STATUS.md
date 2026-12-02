# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 19:10:00 UTC
AI dollars, estimated  $193.04 cumulative | cap $1000
AI time, estimated     max/standard 5.03 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              83.0580 core-h | now 3.0 busy | peak 47.3 | cap 50
CPU allocation         9 reserved | 50.0 available to project incl. reservations
Local memory peak      100.88 GB | cap 500 GB
Project disk           170.27 GB | cap 500 GB
AI estimate through    2026-12-02 19:09:56 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         8/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   8/11 reference events | 3/390 catalog-only
10 km station spacing  8/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            112 federated inventories | 14 event requests finished
Other event outcomes   3 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection catalog execution continues during the Wenchuan beam-time sampling
    experiment
                       on Europe and Alaska.
The regional Wenchuan images combine a 5 s Hann average of squared beam amplitude with a
    10
                       s Hann average. The experiment changes only the interval between
    beam
                       samples and keeps the 1 s output and 2 km grid.
Next milestone         Measure peak time, position, background power, migration speed on
                       common source locations and complete-event timing before
    recommending
                       a beam interval.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
