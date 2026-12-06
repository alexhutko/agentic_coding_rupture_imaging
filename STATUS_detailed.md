# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 08:00:01 UTC
AI dollars, estimated  $807.29 cumulative | cap $1000
AI time, estimated     max/standard 24.20 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              527.3582 core-h | now 45.6 busy | peak 51.9 | cap 50
CPU allocation         50 reserved (50 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.13 GB | cap 500 GB
AI estimate through    2026-12-06 07:59:47 UTC | unpriced or missing 0
Active worker groups   50 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Recalculating the 401-event third-root BP catalog and the matched
    BP,
                       MUSIC and CS comparisons. Verifying the published reference
    figures
                       and movies.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      238/401 completed | 235 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 283/401 outcomes | 275 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,294 figures | 2,131 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 20
                       imaged from those cached records
Current constraint     The native and matched catalog jobs are running on cached
                       seismograms. Independent checks use the same stations, weights
    and P
                       shifts.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Recalculating the 401-event catalog with third-root BP and validating the reference
                       earthquakes.
Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
    arrays);
                       275 matched events verified on GitHub.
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
max/standard                    24.20              693.07                 6,446
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 08:00:01 UTC
AI dollars, estimated  $807.29 cumulative | cap $1000
AI time, estimated     max/standard 24.20 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              527.3582 core-h | now 45.6 busy | peak 51.9 | cap 50
CPU allocation         50 reserved (50 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.13 GB | cap 500 GB
AI estimate through    2026-12-06 07:59:47 UTC | unpriced or missing 0
Active worker groups   50 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Recalculating the 401-event third-root BP catalog and the matched
    BP,
                       MUSIC and CS comparisons. Verifying the published reference
    figures
                       and movies.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      238/401 completed | 235 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 283/401 outcomes | 275 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,294 figures | 2,131 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 20
                       imaged from those cached records
Current constraint     The native and matched catalog jobs are running on cached
                       seismograms. Independent checks use the same stations, weights
    and P
                       shifts.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Recalculating the 401-event catalog with third-root BP and validating the reference
                       earthquakes.
Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
    arrays);
                       275 matched events verified on GitHub.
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
max/standard                    24.20              693.07                 6,446
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Recalculating the 401-event catalog with third-root BP and validating the reference
earthquakes.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
arrays); 275 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 08:00:01 UTC
AI dollars, estimated  $807.29 cumulative | cap $1000
AI time, estimated     max/standard 24.20 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              527.3582 core-h | now 45.6 busy | peak 51.9 | cap 50
CPU allocation         50 reserved (50 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.13 GB | cap 500 GB
AI estimate through    2026-12-06 07:59:47 UTC | unpriced or missing 0
Active worker groups   50 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Recalculating the 401-event third-root BP catalog and the matched
    BP,
                       MUSIC and CS comparisons. Verifying the published reference
    figures
                       and movies.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      238/401 completed | 235 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 283/401 outcomes | 275 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,294 figures | 2,131 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 20
                       imaged from those cached records
Current constraint     The native and matched catalog jobs are running on cached
                       seismograms. Independent checks use the same stations, weights
    and P
                       shifts.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Recalculating the 401-event catalog with third-root BP and validating the reference
                       earthquakes.
Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
    arrays);
                       275 matched events verified on GitHub.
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
max/standard                    24.20              693.07                 6,446
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Recalculating the 401-event catalog with third-root BP and validating the reference
earthquakes.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
arrays); 275 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

All available mainshock calculations use cached waveforms and the saved calibration
inputs.

Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
arrays); 275 matched events verified on GitHub.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 08:00:01 UTC
AI dollars, estimated  $807.29 cumulative | cap $1000
AI time, estimated     max/standard 24.20 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              527.3582 core-h | now 45.6 busy | peak 51.9 | cap 50
CPU allocation         50 reserved (50 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.13 GB | cap 500 GB
AI estimate through    2026-12-06 07:59:47 UTC | unpriced or missing 0
Active worker groups   50 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Recalculating the 401-event third-root BP catalog and the matched
    BP,
                       MUSIC and CS comparisons. Verifying the published reference
    figures
                       and movies.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      238/401 completed | 235 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 283/401 outcomes | 275 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,294 figures | 2,131 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 20
                       imaged from those cached records
Current constraint     The native and matched catalog jobs are running on cached
                       seismograms. Independent checks use the same stations, weights
    and P
                       shifts.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Recalculating the 401-event catalog with third-root BP and validating the reference
                       earthquakes.
Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
    arrays);
                       275 matched events verified on GitHub.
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
max/standard                    24.20              693.07                 6,446
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Recalculating the 401-event catalog with third-root BP and validating the reference
earthquakes.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
arrays); 275 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

All available mainshock calculations use cached waveforms and the saved calibration
inputs.

Third-root BP: 236/401 native event outcomes; 280/401 matched event outcomes (1288
arrays); 275 matched events verified on GitHub.

The updated root comparison is published. At Wharton the 101 s pulse reaches relative
amplitude 0.82, 0.63 and 0.52 for N=1, 2 and 3.

The production BP cube and point-source image both use the third-root stack. The
explicit three-root sensitivity test holds the N=2 footprint fixed when comparing the
extent and timing of resolved radiation.

The paired event page displays the normalized time integrals for each array and method
before the rupture velocity plots. The same grid bounds and source-time colors apply
to all three maps in each row.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
