# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-04 20:20:00 UTC
AI dollars, estimated  $540.78 cumulative | cap $1000
AI time, estimated     max/standard 16.44 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              254.4120 core-h | now 1.5 busy | peak 50.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           317.54 GB | cap 500 GB
AI estimate through    2026-12-04 20:20:00 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the complete P-wave station sets before the 401-event
                       catalog rerun.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Current full-resolution catalog: 2/401 outcomes
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Investigator requested code changes and comparison validation
    before
                       the catalog restarts.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
The six reference earthquakes have matched P-wave and independent moment-tensor results.
                       Full-station P comparisons are being checked on all 25 array and
                       frequency choices.
Sungai Penuh (five arrays) and Pazarcık (three arrays) passed the full-preset checks.
                       Independent EarthScope comparisons for Wenchuan, Kaikōura and
    Palu
                       have been rerun.
Next milestone         Install the full-station reference comparisons, verify their
    figures,
                       then release the cached native BP and matched P-wave catalog
    jobs.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    16.44              426.56                 3,721
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015
```
