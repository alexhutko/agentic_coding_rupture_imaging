# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-04 07:40:00 UTC
AI dollars, estimated  $459.55 cumulative | cap $1000
AI time, estimated     max/standard 13.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              195.0027 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           284.68 GB | cap 500 GB
AI estimate through    2026-12-04 07:39:10 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Developing and validating multiple centroid moment tensors. Full
                       paired catalog processing continues.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 298/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Testing tensor Green
    functions
                       and independent long-period waveform fits.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
The six-event BP, MUSIC and CS revision is published. The multi-CMT literature
    benchmarks
                       are the 2004 Sumatra–Andaman and 2012 Wharton Basin earthquakes.
All 9,789 movies in the checked public revision have one-second source times. The
    multi-CMT
                       entry estimate was $456.37 against the requested $525 threshold.
Next milestone         Calibrate synthetic displacement and tensor signs, then fit
    complete
                       stations withheld from source selection on the literature cases
    and
                       all six comparison events.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
