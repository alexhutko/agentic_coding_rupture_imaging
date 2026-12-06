# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 04:10:01 UTC
AI dollars, estimated  $731.19 cumulative | cap $1000
AI time, estimated     max/standard 22.37 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              387.9422 core-h | now 31.1 busy | peak 50.9 | cap 50
CPU allocation         36 reserved (36 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.79 GB | cap 500 GB
AI estimate through    2026-12-06 04:10:02 UTC | unpriced or missing 0
Active worker groups   36 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Applying approved figure conventions; testing EarthScope-first
                       downloads and constructing station-level W-phase fit examples.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The new figure, station-coverage and calibration tests are
    authorized
                       and in progress.
Questions for operator  The weak-array decision remains under review. Additional
                       station-split comparisons are being calculated. |
                       Current_sticking_points.md
Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and the
                       revised catalog figures.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Measure three dates at 00 and 12 UTC, publish W-phase fits for
    all
                       events, and validate redrawn figures and movies.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.37              616.96                 5,682
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 04:10:01 UTC
AI dollars, estimated  $731.19 cumulative | cap $1000
AI time, estimated     max/standard 22.37 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              387.9422 core-h | now 31.1 busy | peak 50.9 | cap 50
CPU allocation         36 reserved (36 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.79 GB | cap 500 GB
AI estimate through    2026-12-06 04:10:02 UTC | unpriced or missing 0
Active worker groups   36 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Applying approved figure conventions; testing EarthScope-first
                       downloads and constructing station-level W-phase fit examples.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The new figure, station-coverage and calibration tests are
    authorized
                       and in progress.
Questions for operator  The weak-array decision remains under review. Additional
                       station-split comparisons are being calculated. |
                       Current_sticking_points.md
Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and the
                       revised catalog figures.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Measure three dates at 00 and 12 UTC, publish W-phase fits for
    all
                       events, and validate redrawn figures and movies.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.37              616.96                 5,682
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and
the revised catalog figures.

Measure three dates at 00 and 12 UTC, publish W-phase fits for all events, and
validate redrawn figures and movies.

The investigator approved late source time in red, the 50% track zoom and equal versus
quality-weighted array comparisons. All calculations use the shared host limits.

The W-phase fit pages will show observed and predicted displacement at accepted
stations. Calibration examples cover Gorkha, Wenchuan, Tohoku and the 2004 Sumatra
earthquake.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 04:10:01 UTC
AI dollars, estimated  $731.19 cumulative | cap $1000
AI time, estimated     max/standard 22.37 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              387.9422 core-h | now 31.1 busy | peak 50.9 | cap 50
CPU allocation         36 reserved (36 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.79 GB | cap 500 GB
AI estimate through    2026-12-06 04:10:02 UTC | unpriced or missing 0
Active worker groups   36 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Applying approved figure conventions; testing EarthScope-first
                       downloads and constructing station-level W-phase fit examples.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The new figure, station-coverage and calibration tests are
    authorized
                       and in progress.
Questions for operator  The weak-array decision remains under review. Additional
                       station-split comparisons are being calculated. |
                       Current_sticking_points.md
Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and the
                       revised catalog figures.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Measure three dates at 00 and 12 UTC, publish W-phase fits for
    all
                       events, and validate redrawn figures and movies.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.37              616.96                 5,682
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and
the revised catalog figures.

Measure three dates at 00 and 12 UTC, publish W-phase fits for all events, and
validate redrawn figures and movies.

The investigator approved late source time in red, the 50% track zoom and equal versus
quality-weighted array comparisons. All calculations use the shared host limits.

The W-phase fit pages will show observed and predicted displacement at accepted
stations. Calibration examples cover Gorkha, Wenchuan, Tohoku and the 2004 Sumatra
earthquake.

The new real-data trial will distinguish deadline losses from archives with no
waveform return. Previously published estimates and source tracks supply independent
checks.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 04:10:01 UTC
AI dollars, estimated  $731.19 cumulative | cap $1000
AI time, estimated     max/standard 22.37 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              387.9422 core-h | now 31.1 busy | peak 50.9 | cap 50
CPU allocation         36 reserved (36 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.79 GB | cap 500 GB
AI estimate through    2026-12-06 04:10:02 UTC | unpriced or missing 0
Active worker groups   36 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Applying approved figure conventions; testing EarthScope-first
                       downloads and constructing station-level W-phase fit examples.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The new figure, station-coverage and calibration tests are
    authorized
                       and in progress.
Questions for operator  The weak-array decision remains under review. Additional
                       station-split comparisons are being calculated. |
                       Current_sticking_points.md
Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and the
                       revised catalog figures.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Measure three dates at 00 and 12 UTC, publish W-phase fits for
    all
                       events, and validate redrawn figures and movies.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.37              616.96                 5,682
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing geographic-coverage and timeout checks, W-phase waveform diagnostics and
the revised catalog figures.

Measure three dates at 00 and 12 UTC, publish W-phase fits for all events, and
validate redrawn figures and movies.

The investigator approved late source time in red, the 50% track zoom and equal versus
quality-weighted array comparisons. All calculations use the shared host limits.

The W-phase fit pages will show observed and predicted displacement at accepted
stations. Calibration examples cover Gorkha, Wenchuan, Tohoku and the 2004 Sumatra
earthquake.

The new real-data trial will distinguish deadline losses from archives with no
waveform return. Previously published estimates and source tracks supply independent
checks.

All 1,203 W-phase outcomes list stations, data windows, fit measures and USGS Mw. Low-
variance Lebu and Lata estimates are labeled on the residual plot.

At all 247,121 time slices on 1,838 arrays, N=2 located the peak on the same grid
point as the published full BP catalog. All three runs used the archived stations, P
shifts and station weights.

The maps use Equal Earth or azimuthal equidistant projections. Dated station counts,
trace–stack correlations and distances are shown with the data.

Two halves of the Denali Pacific array failed to reproduce its CS peak inside one
point-source radius in all 17 jointly isolated slices. For Kablalan West Asia, eight
of 22 agreed within 49 km. Weighting reduced extreme offsets for Denali BP and CS,
while MUSIC offsets grew.

Details of the Hubbard Glacier, Gorkha and low-frequency global station searches, and
original versus revised figures, are in the dated Working Decisions page.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
