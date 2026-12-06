# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 04:40:01 UTC
AI dollars, estimated  $747.23 cumulative | cap $1000
AI time, estimated     max/standard 22.81 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              403.8459 core-h | now 39.8 busy | peak 50.9 | cap 50
CPU allocation         43 reserved (43 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           360.51 GB | cap 500 GB
AI estimate through    2026-12-06 04:40:00 UTC | unpriced or missing 0
Active worker groups   43 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the revised station coverage and publishing the
    approved
                       figures and movies across the catalog.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      393/401 completed | 387 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,315 figures | 1,887 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  8 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Catalog processing and publication are active within the shared
                       resource limits.
Questions for operator  Weak arrays remain visible and are flagged for investigator
    review.
                       See validation/cs-array-quality/README.md. |
                       Current_sticking_points.md
Validating the revised station coverage and publishing the approved figures and movies
                       across the catalog.
Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
    401/401
                       event overviews checked; 25/401 complete event updates verified
    on
                       GitHub.
Next milestone         Finish the three-day archive experiment, inspect Australian P
    records
                       and publish the remaining event media.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.81              633.00                 5,832
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 04:40:01 UTC
AI dollars, estimated  $747.23 cumulative | cap $1000
AI time, estimated     max/standard 22.81 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              403.8459 core-h | now 39.8 busy | peak 50.9 | cap 50
CPU allocation         43 reserved (43 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           360.51 GB | cap 500 GB
AI estimate through    2026-12-06 04:40:00 UTC | unpriced or missing 0
Active worker groups   43 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the revised station coverage and publishing the
    approved
                       figures and movies across the catalog.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      393/401 completed | 387 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,315 figures | 1,887 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  8 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Catalog processing and publication are active within the shared
                       resource limits.
Questions for operator  Weak arrays remain visible and are flagged for investigator
    review.
                       See validation/cs-array-quality/README.md. |
                       Current_sticking_points.md
Validating the revised station coverage and publishing the approved figures and movies
                       across the catalog.
Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
    401/401
                       event overviews checked; 25/401 complete event updates verified
    on
                       GitHub.
Next milestone         Finish the three-day archive experiment, inspect Australian P
    records
                       and publish the remaining event media.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.81              633.00                 5,832
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating the revised station coverage and publishing the approved figures and movies
across the catalog.

Finish the three-day archive experiment, inspect Australian P records and publish the
remaining event media.

Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
401/401 event overviews checked; 25/401 complete event updates verified on GitHub.

W-phase station pages generated for 401/401 earthquakes. From +20 to +30 minutes, 174
more earthquakes qualified; median |ΔMw| 0.01, 90th percentile 0.07.

Completed 10/18 date/hour/timeout groups for 27–29 November. Checking waveform returns
at 00 and 12 UTC against the EarthScope preflight.

Gorkha AU: 49 original read-timeout entries. Repeat P-minute probes recovered 43, 71
and 59 AU stations with standard, doubled and tripled timeouts.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 04:40:01 UTC
AI dollars, estimated  $747.23 cumulative | cap $1000
AI time, estimated     max/standard 22.81 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              403.8459 core-h | now 39.8 busy | peak 50.9 | cap 50
CPU allocation         43 reserved (43 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           360.51 GB | cap 500 GB
AI estimate through    2026-12-06 04:40:00 UTC | unpriced or missing 0
Active worker groups   43 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the revised station coverage and publishing the
    approved
                       figures and movies across the catalog.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      393/401 completed | 387 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,315 figures | 1,887 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  8 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Catalog processing and publication are active within the shared
                       resource limits.
Questions for operator  Weak arrays remain visible and are flagged for investigator
    review.
                       See validation/cs-array-quality/README.md. |
                       Current_sticking_points.md
Validating the revised station coverage and publishing the approved figures and movies
                       across the catalog.
Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
    401/401
                       event overviews checked; 25/401 complete event updates verified
    on
                       GitHub.
Next milestone         Finish the three-day archive experiment, inspect Australian P
    records
                       and publish the remaining event media.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.81              633.00                 5,832
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating the revised station coverage and publishing the approved figures and movies
across the catalog.

Finish the three-day archive experiment, inspect Australian P records and publish the
remaining event media.

Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
401/401 event overviews checked; 25/401 complete event updates verified on GitHub.

W-phase station pages generated for 401/401 earthquakes. From +20 to +30 minutes, 174
more earthquakes qualified; median |ΔMw| 0.01, 90th percentile 0.07.

Completed 10/18 date/hour/timeout groups for 27–29 November. Checking waveform returns
at 00 and 12 UTC against the EarthScope preflight.

Gorkha AU: 49 original read-timeout entries. Repeat P-minute probes recovered 43, 71
and 59 AU stations with standard, doubled and tripled timeouts.

Independent station-split CS tests: Tohoku NA agreed within the point-source contour
in 42/42 jointly isolated seconds; Denali Pacific 0/17.

European slowness holdouts: Sumatra 31.1 to 10.2 km, Tohoku 39.9 to 8.9 km; Wenchuan
Europe and Alaska had only three usable calibration locations. 2 of four mainshock
array comparisons have completed their paired movie.

Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
401/401 event overviews checked; 25/401 complete event updates verified on GitHub.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 04:40:01 UTC
AI dollars, estimated  $747.23 cumulative | cap $1000
AI time, estimated     max/standard 22.81 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              403.8459 core-h | now 39.8 busy | peak 50.9 | cap 50
CPU allocation         43 reserved (43 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           360.51 GB | cap 500 GB
AI estimate through    2026-12-06 04:40:00 UTC | unpriced or missing 0
Active worker groups   43 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the revised station coverage and publishing the
    approved
                       figures and movies across the catalog.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      393/401 completed | 387 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,315 figures | 1,887 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  8 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Catalog processing and publication are active within the shared
                       resource limits.
Questions for operator  Weak arrays remain visible and are flagged for investigator
    review.
                       See validation/cs-array-quality/README.md. |
                       Current_sticking_points.md
Validating the revised station coverage and publishing the approved figures and movies
                       across the catalog.
Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
    401/401
                       event overviews checked; 25/401 complete event updates verified
    on
                       GitHub.
Next milestone         Finish the three-day archive experiment, inspect Australian P
    records
                       and publish the remaining event media.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.81              633.00                 5,832
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating the revised station coverage and publishing the approved figures and movies
across the catalog.

Finish the three-day archive experiment, inspect Australian P records and publish the
remaining event media.

Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
401/401 event overviews checked; 25/401 complete event updates verified on GitHub.

W-phase station pages generated for 401/401 earthquakes. From +20 to +30 minutes, 174
more earthquakes qualified; median |ΔMw| 0.01, 90th percentile 0.07.

Completed 10/18 date/hour/timeout groups for 27–29 November. Checking waveform returns
at 00 and 12 UTC against the EarthScope preflight.

Gorkha AU: 49 original read-timeout entries. Repeat P-minute probes recovered 43, 71
and 59 AU stations with standard, doubled and tripled timeouts.

Independent station-split CS tests: Tohoku NA agreed within the point-source contour
in 42/42 jointly isolated seconds; Denali Pacific 0/17.

European slowness holdouts: Sumatra 31.1 to 10.2 km, Tohoku 39.9 to 8.9 km; Wenchuan
Europe and Alaska had only three usable calibration locations. 2 of four mainshock
array comparisons have completed their paired movie.

Redrawn on fixed data: 116/1838 BP–MUSIC–CS arrays and 452/1838 BP root comparisons.
401/401 event overviews checked; 25/401 complete event updates verified on GitHub.

Three-day station survey uses actual BHZ/HHZ records, fresh live EarthScope checks,
balanced station assignments and the same shared per-center queue.

Every W-phase fit example re-solves at the reported centroid delay and duration. The
archived Mw and overall variance reduction must agree within the rounding of the
published table.

Source times now use the approved Sumatra scale ending in red. Individual-array
redrawing checks the published coordinates, times and isolation decisions before
replacing media.

The combined location requires two independent array votes at the same source time.
Shared stations reduce array weight. Events without simultaneous peaks retain their
individual results.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
