# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 23:20:00 UTC
AI dollars, estimated  $395.25 cumulative | cap $1000
AI time, estimated     max/standard 11.81 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              129.7589 core-h | now 12.4 busy | peak 48.9 | cap 50
CPU allocation         13 reserved (13 nice + 0 non-nice) | 24.8 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           236.58 GB | cap 500 GB
AI estimate through    2026-12-03 23:19:10 UTC | unpriced or missing 0
Active worker groups   13 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Paired BP (N=2) and MUSIC catalog in progress. Fast runs precede
                       full-resolution runs with array-specific aftershock checks.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 138/401 event outcomes | full 0/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            375 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Proceed on available shared host capacity with catalog work at
    nice
                       +10. Full catalog imaging follows the last fast event outcome.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The fast paired catalog has started. The complete Vanuatu full example produced figures
    and
                       individual and side-by-side movies.
Fast imaging of Hihifo, Tonga, completed for four arrays from 30 to 139 stations,
    including
                       the low-frequency global array.
Next milestone         Finish the fast catalog first. For the full catalog, measure
    nearby
                       earthquakes where possible, check withheld epicenters, and apply
    the
                       same supported correction to BP and MUSIC.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
