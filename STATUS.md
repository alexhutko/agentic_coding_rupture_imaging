# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-04 07:02:54 UTC
AI dollars, estimated  $449.96 cumulative | cap $1000
AI time, estimated     max/standard 13.69 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              186.1206 core-h | now 33.9 busy | peak 50.9 | cap 50
CPU allocation         44 reserved (44 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           278.56 GB | cap 500 GB
AI estimate through    2026-12-04 07:02:54 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Six-event validation, one-second movie replacement and active
    catalog
                       processing.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 283/401 | aftershock
    calibration
                       only in full
One-second revisions   472 earlier event/preset runs checked | 352 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Rebuilding older paired movies from the seismograms. Multi-CMT
                       depends on completion of this revision and the $525 check. No
                       investigator decision is pending.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Validating the six-event BP, MUSIC and compressive-sensing comparison and replacing
    older
                       movies with one-second source maps.
All six three-method comparisons are published. Tohoku’s early 0.3–1 Hz MUSIC peak has
    lower
                       SNR and greater phase coherence than the later BP maximum on the
    same
                       148 North American stations.
Next milestone         Finish replacing older paired catalog movies with one source map
    per
                       second and check their GitHub versions. Complete the Wenchuan
                       travel-time test. Then check the $525 estimate for multi-CMT.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
