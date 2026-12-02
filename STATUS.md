# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-02 23:40:00 UTC
AI dollars, estimated  $215.00 cumulative | cap $1000
AI time, estimated     max/standard 5.95 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              88.3233 core-h | now 0.0 busy | peak 47.3 | cap 50
CPU allocation         6 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           240.01 GB | cap 500 GB
AI estimate through    2026-12-02 23:39:56 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 3/390 catalog-only
10 km station spacing  11/11 reference events | 3/390 catalog-only
0.26 of shortest period 11/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            139 federated inventories | 14 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Catalog execution continues. The Wenchuan Europe and Maule GSN instrument-response
                       comparisons are in progress.
The validation turn was verified at max. The comparison starts with 70 Wenchuan stations
    and
                       all 13 previously accepted Maule GSN stations.
Next milestone         Measure peak location, time, power and preprocessing cost on the
    same
                       archived seismograms, with and without response removal.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
