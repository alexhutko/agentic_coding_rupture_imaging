# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 20:10:00 UTC
AI dollars, estimated  $206.64 cumulative | cap $1000
AI time, estimated     max/standard 5.68 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              87.1537 core-h | now 3.0 busy | peak 47.3 | cap 50
CPU allocation         9 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           223.91 GB | cap 500 GB
AI estimate through    2026-12-02 20:07:37 UTC | unpriced or missing 0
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
0.26 of shortest period 7/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            119 federated inventories | 14 event requests finished
Other event outcomes   3 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection catalog execution continues. The Wenchuan test of the 5 s and 10 s Hann
                       tapers is complete.
Full Hann tapers retained. Cutting at 10% preserved 31 second-root peaks but saved an
                       estimated 0.3 s of 749 s. The 20% cutoff moved one catalog-grid
    peak
                       4.45 km and saved 3.4 s.
Next milestone         Continue the frequency-scaled catalog under the shared limits.
    See
                       validation/hann-trimming for peak positions, rupture speeds,
    movies
                       and whole-event timing.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
