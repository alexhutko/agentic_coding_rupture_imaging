# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 23:24:48 UTC
AI dollars, estimated  $397.40 cumulative | cap $1000
AI time, estimated     max/standard 11.89 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              131.0142 core-h | now 21.2 busy | peak 48.9 | cap 50
CPU allocation         35 reserved (35 nice + 0 non-nice) | 37.3 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           237.23 GB | cap 500 GB
AI estimate through    2026-12-03 23:24:40 UTC | unpriced or missing 0
Active worker groups   35 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Paired BP and MUSIC catalog execution. Fast precedes full. The
    first
                       compressive-sensing test is complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 166/401 event outcomes | full 0/401 | aftershock
    calibration
                       only in full
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            377 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Proceed on available shared host capacity with catalog work at
    nice
                       +10. Full catalog imaging follows the last fast event outcome.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Paired catalog running at nice +10 under the shared host guard.
Eight Gorkha aftershocks returned records at 34–36 Alaska-array stations. Only one gave
    a
                       usable first-P location. Europe has a tested published
                       four-aftershock correction. No investigator decision is pending.
Next milestone         Check paired_results/README.md and
                       .status/paired-catalog/progress.json. If needed resume the paired
                       catalog and print-review services. Full automatically attempts
                       eligible aftershock calibration following all 401 fast outcomes.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
