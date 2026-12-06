# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 22:00:00 UTC
AI dollars, estimated  $855.64 cumulative | cap $1000
AI time, estimated     max/standard 25.42 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.2028 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 21:59:47 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog figures and waveform timeout validation complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,562 figures | 2,198 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All requested measurements, figures and publication checks for
    this
                       revision are complete.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Full catalog and publication checks complete.
The four historical waveform minutes returned 5,480 distinct stations. The same six test
                       minutes returned 5,117 stations at standard timeouts, 5,178 at
    double
                       and 4,945 at triple.
Next milestone         Daily historical waveform controls and ten-minute operating
    reports
                       continue automatically.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.42              741.42                 6,956
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 22:00:00 UTC
AI dollars, estimated  $855.64 cumulative | cap $1000
AI time, estimated     max/standard 25.42 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.2028 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 21:59:47 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog figures and waveform timeout validation complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,562 figures | 2,198 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All requested measurements, figures and publication checks for
    this
                       revision are complete.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Full catalog and publication checks complete.
The four historical waveform minutes returned 5,480 distinct stations. The same six test
                       minutes returned 5,117 stations at standard timeouts, 5,178 at
    double
                       and 4,945 at triple.
Next milestone         Daily historical waveform controls and ten-minute operating
    reports
                       continue automatically.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.42              741.42                 6,956
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Full catalog and publication checks complete.

Daily historical waveform controls and ten-minute operating reports continue
automatically.

The four historical waveform minutes returned 5,480 distinct stations. The same six
test minutes returned 5,117 stations at standard timeouts, 5,178 at double and 4,945
at triple.

All 401 BP event pages list W-phase coverage and the catalog Mww when available.
ComCat reports Mww for 383 events. The paper's opening figure uses twelve full-preset
catalog arrays.

Matched BP, MUSIC and CS images cover 395 earthquakes on 1,840 arrays. All 401
earthquakes have a recorded outcome.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 22:00:00 UTC
AI dollars, estimated  $855.64 cumulative | cap $1000
AI time, estimated     max/standard 25.42 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.2028 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 21:59:47 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog figures and waveform timeout validation complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,562 figures | 2,198 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All requested measurements, figures and publication checks for
    this
                       revision are complete.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Full catalog and publication checks complete.
The four historical waveform minutes returned 5,480 distinct stations. The same six test
                       minutes returned 5,117 stations at standard timeouts, 5,178 at
    double
                       and 4,945 at triple.
Next milestone         Daily historical waveform controls and ten-minute operating
    reports
                       continue automatically.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.42              741.42                 6,956
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Full catalog and publication checks complete.

Daily historical waveform controls and ten-minute operating reports continue
automatically.

The four historical waveform minutes returned 5,480 distinct stations. The same six
test minutes returned 5,117 stations at standard timeouts, 5,178 at double and 4,945
at triple.

All 401 BP event pages list W-phase coverage and the catalog Mww when available.
ComCat reports Mww for 383 events. The paper's opening figure uses twelve full-preset
catalog arrays.

Matched BP, MUSIC and CS images cover 395 earthquakes on 1,840 arrays. All 401
earthquakes have a recorded outcome.

Two minutes were drawn 14 days earlier and two 21 days earlier. The control used
100/200/400 s connect/read/request limits. All three test settings requested the same
station list at 00 and 12 UTC on three dates. Verified 22 EarthScope waveform
preflights.

Checked 2,314 printed station figures, the W-phase entries for all 401 earthquakes,
both magnitude-sorted indexes and the twelve full-preset sources for the lead paper
figure.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 22:00:00 UTC
AI dollars, estimated  $855.64 cumulative | cap $1000
AI time, estimated     max/standard 25.42 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.2028 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.21 GB | cap 500 GB
AI estimate through    2026-12-06 21:59:47 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog figures and waveform timeout validation complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,562 figures | 2,198 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All requested measurements, figures and publication checks for
    this
                       revision are complete.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Full catalog and publication checks complete.
The four historical waveform minutes returned 5,480 distinct stations. The same six test
                       minutes returned 5,117 stations at standard timeouts, 5,178 at
    double
                       and 4,945 at triple.
Next milestone         Daily historical waveform controls and ten-minute operating
    reports
                       continue automatically.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.42              741.42                 6,956
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Full catalog and publication checks complete.

Daily historical waveform controls and ten-minute operating reports continue
automatically.

The four historical waveform minutes returned 5,480 distinct stations. The same six
test minutes returned 5,117 stations at standard timeouts, 5,178 at double and 4,945
at triple.

All 401 BP event pages list W-phase coverage and the catalog Mww when available.
ComCat reports Mww for 383 events. The paper's opening figure uses twelve full-preset
catalog arrays.

Matched BP, MUSIC and CS images cover 395 earthquakes on 1,840 arrays. All 401
earthquakes have a recorded outcome.

Two minutes were drawn 14 days earlier and two 21 days earlier. The control used
100/200/400 s connect/read/request limits. All three test settings requested the same
station list at 00 and 12 UTC on three dates. Verified 22 EarthScope waveform
preflights.

Checked 2,314 printed station figures, the W-phase entries for all 401 earthquakes,
both magnitude-sorted indexes and the twelve full-preset sources for the lead paper
figure.

Two minutes were drawn 14 days earlier and two 21 days earlier. The control used
100/200/400 s connect/read/request limits. All three test settings requested the same
station list at 00 and 12 UTC on three dates. Verified 22 EarthScope waveform
preflights.

Checked 2,314 printed station figures, the W-phase entries for all 401 earthquakes,
both magnitude-sorted indexes and the twelve full-preset sources for the lead paper
figure.

Compared 6,733 local scientific files with their GitHub object hashes. The historical
control is repeated once per UTC day and the matched comparison once per survey week.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
