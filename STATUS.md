# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 17:00:00 UTC
AI dollars, estimated  $300.95 cumulative | cap $1000
AI time, estimated     max/standard 8.27 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              118.6713 core-h | now 1.0 busy | peak 48.9 | cap 50
CPU allocation         5 reserved (5 nice + 0 non-nice) | 39.8 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.19 GB | cap 500 GB
AI estimate through    2026-12-03 16:59:56 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection alignment review and Mandalay reprocessing. MUSIC
                       validation on Gorkha and Tohoku.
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
All 401 frozen events have an acquisition outcome. The requested Mandalay
    station-selection
                       rerun is in progress.
Released 79.93 GB of production BP plotting files after preserving the figure redraws
    and
                       station correlation measurements. All 1,767 original event
    archives
                       have been removed.
Next milestone         Verify the new Mandalay European selection, publish the compact
                       first-P gallery and compare independent MUSIC arrays for Gorkha
    and
                       Tohoku.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
