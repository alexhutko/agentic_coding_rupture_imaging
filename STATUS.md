# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 00:30:00 UTC
AI dollars, estimated  $231.58 cumulative | cap $1000
AI time, estimated     max/standard 6.63 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              90.7116 core-h | now 30.7 busy | peak 47.3 | cap 50
CPU allocation         44 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           243.18 GB | cap 500 GB
AI estimate through    2026-12-03 00:29:51 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 34/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 34/390 catalog-only
10 km station spacing  11/11 reference events | 34/390 catalog-only
0.26 of shortest period 11/11 reference events | 34/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            139 federated inventories | 134 event requests finished
Other event outcomes   44 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection catalog execution continues. New event runs keep peak histories and
    selected
                       maps. Full grid-by-time beam power stays in memory.
Wenchuan Europe and Maule GSN response tests are complete. The catalog retains
    correction to
                       velocity. Four Maule North American figures took 4.6 s using
    compact
                       inputs, previously 43.2 s.
Next milestone         Image newly acquired events under the shared host caps and record
                       elapsed time and output sizes in their ordinary receipts.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
