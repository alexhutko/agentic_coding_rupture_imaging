# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 16:50:02 UTC
AI dollars, estimated  $295.74 cumulative | cap $1000
AI time, estimated     max/standard 8.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              118.3671 core-h | now 16.9 busy | peak 48.9 | cap 50
CPU allocation         23 reserved | 39.8 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.04 GB | cap 500 GB
AI estimate through    2026-12-03 16:49:52 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection data-selection review. MUSIC development on
    Tohoku.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   10/11 reference events | 353/390 catalog-only
10 km station spacing  10/11 reference events | 353/390 catalog-only
0.26 of shortest period 10/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Checking which published station corrections are sensitive to the
                       first-window length and the 0.30 or 0.50 stack-amplitude
    criterion.
Questions for operator  None required to begin. Ambiguous event and array alignments
    will
                       appear first on the visual review page. |
    Current_sticking_points.md
Reviewing first-P alignment across the catalog, testing Mandalay Europe and developing
    MUSIC
                       on Tohoku.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Compare Mandalay Europe before and after station selection,
    inspect
                       the catalog alignment gallery and test Tohoku against two
    published
                       arrays.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
