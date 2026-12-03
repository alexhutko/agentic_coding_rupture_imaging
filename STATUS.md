# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-03 19:30:00 UTC
AI dollars, estimated  $338.70 cumulative | cap $1000
AI time, estimated     max/standard 9.68 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              123.7653 core-h | now 1.0 busy | peak 48.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 39.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           231.34 GB | cap 500 GB
AI estimate through    2026-12-03 19:30:00 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Conventional catalog complete. Testing common-station imaging on
                       Tohoku, Gorkha, Wenchuan and the 2012 Wharton Basin mainshock.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Work is active; no investigator decision is pending.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
Eight arrays have complete first-pass comparisons. The final comparison fixes the
                       origin-time reference for every estimator and station treatment.
                       Workshop calibration, source maps and paper tables are being
    checked.
At Tohoku, default frequency selection moved the 60–70 s MUSIC maximum 17.9 km. Matching
    the
                       Fourier bins removed the displacement. The largest MUSIC field
                       discrepancy was 1.32e-11 of a reference peak.
Next milestone         Compare four estimators on the same source grid, measure the
    effects
                       of station selection and plotting thresholds, and publish the
    paper
                       draft and user guide.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```
