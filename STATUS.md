# Project status

[Plain text](STATUS.txt) · [PDF](pdfs/STATUS.pdf)

```text
RUPTURE IMAGING   2026-12-06 07:10:01 UTC
AI dollars, estimated  $793.47 cumulative | cap $1000
AI time, estimated     max/standard 23.89 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              496.7907 core-h | now 40.4 busy | peak 51.9 | cap 50
CPU allocation         47 reserved (47 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           374.74 GB | cap 500 GB
AI estimate through    2026-12-06 07:09:56 UTC | unpriced or missing 0
Active worker groups   47 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking third-root backprojection on the six reference
    earthquakes,
                       Haiti and the Venezuela doublet.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      160/401 completed | 157 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 131/401 outcomes | 127 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,226 figures | 2,114 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  11 imaging | 0 failed requests awaiting selection from disk | 15
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Third-root BP: 158/401 native event outcomes; 131/401 matched event outcomes (636
    arrays);
                       127 matched events verified on GitHub.
Next milestone         Finish and verify third-root event and reference images, then
    retire
                       superseded products.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    23.89              679.24                 6,259
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015
```
