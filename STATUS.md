# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 01:03:57 UTC
AI dollars, estimated  $244.08 cumulative | cap $1000
AI time, estimated     max/standard 7.19 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              99.8707 core-h | now 2.4 busy | peak 48.9 | cap 50
CPU allocation         15 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           258.17 GB | cap 500 GB
AI estimate through    2026-12-03 01:03:48 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog execution and MUSIC reference development
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 148/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 148/390 catalog-only
10 km station spacing  11/11 reference events | 148/390 catalog-only
0.26 of shortest period 11/11 reference events | 148/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            163 federated inventories | 174 event requests finished
Other event outcomes   2 imaging | 0 insufficient data | 13 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Ready earthquakes are being imaged. Others need federated data.
    An
                       EarthScope 503 on the known minute holds that event’s downloads.
Questions for operator  None pending | Current_sticking_points.md
Backprojection is running the catalog. MUSIC is in reference development with public
    Palu
                       and Tohoku results.
Six concurrent acquisitions all verified the EarthScope minute, completed 310 HTTP
    starts
                       and retained 341–618 stations each. The late Palu MUSIC result
                       remains sensitive to station selection and P alignment.
Next milestone         Continue guarded catalog BPs and acquisitions. For MUSIC,
    separate
                       the effects of bandwidth and station corrections and compare
                       independent arrays before inferring rupture speeds.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
