# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 07:00:01 UTC
AI dollars, estimated  $785.22 cumulative | cap $1000
AI time, estimated     max/standard 23.76 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              489.8676 core-h | now 41.7 busy | peak 51.9 | cap 50
CPU allocation         44 reserved (44 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 06:59:59 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking third-root backprojection on the six reference
    earthquakes,
                       Haiti and the Venezuela doublet.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      132/401 completed | 130 imaged | 2 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 113/401 outcomes | 106 verified on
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
Native BP in progress  15 imaging | 0 failed requests awaiting selection from disk | 14
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
    arrays);
                       106 matched events verified on GitHub.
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
max/standard                    23.76              671.00                 6,201
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 07:00:01 UTC
AI dollars, estimated  $785.22 cumulative | cap $1000
AI time, estimated     max/standard 23.76 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              489.8676 core-h | now 41.7 busy | peak 51.9 | cap 50
CPU allocation         44 reserved (44 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 06:59:59 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking third-root backprojection on the six reference
    earthquakes,
                       Haiti and the Venezuela doublet.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      132/401 completed | 130 imaged | 2 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 113/401 outcomes | 106 verified on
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
Native BP in progress  15 imaging | 0 failed requests awaiting selection from disk | 14
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
    arrays);
                       106 matched events verified on GitHub.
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
max/standard                    23.76              671.00                 6,201
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
arrays); 106 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 07:00:01 UTC
AI dollars, estimated  $785.22 cumulative | cap $1000
AI time, estimated     max/standard 23.76 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              489.8676 core-h | now 41.7 busy | peak 51.9 | cap 50
CPU allocation         44 reserved (44 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 06:59:59 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking third-root backprojection on the six reference
    earthquakes,
                       Haiti and the Venezuela doublet.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      132/401 completed | 130 imaged | 2 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 113/401 outcomes | 106 verified on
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
Native BP in progress  15 imaging | 0 failed requests awaiting selection from disk | 14
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
    arrays);
                       106 matched events verified on GitHub.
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
max/standard                    23.76              671.00                 6,201
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
arrays); 106 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

All available mainshock calculations use cached waveforms and the saved calibration
inputs.

Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
arrays); 106 matched events verified on GitHub.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 07:00:01 UTC
AI dollars, estimated  $785.22 cumulative | cap $1000
AI time, estimated     max/standard 23.76 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              489.8676 core-h | now 41.7 busy | peak 51.9 | cap 50
CPU allocation         44 reserved (44 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 06:59:59 UTC | unpriced or missing 0
Active worker groups   44 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking third-root backprojection on the six reference
    earthquakes,
                       Haiti and the Venezuela doublet.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      132/401 completed | 130 imaged | 2 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 113/401 outcomes | 106 verified on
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
Native BP in progress  15 imaging | 0 failed requests awaiting selection from disk | 14
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
    arrays);
                       106 matched events verified on GitHub.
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
max/standard                    23.76              671.00                 6,201
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Finish and verify third-root event and reference images, then retire superseded
products.

Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
arrays); 106 matched events verified on GitHub.

401/401 native event pages show W-phase deadlines, station counts and the station-fit
figure.

The Wharton European Figure 1 mean is arithmetic. The three-root review includes the
six reference earthquakes, the January 2010 Haiti event and both June 2026 Venezuela
origins.

All available mainshock calculations use cached waveforms and the saved calibration
inputs.

Third-root BP: 130/401 native event outcomes; 113/401 matched event outcomes (531
arrays); 106 matched events verified on GitHub.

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
