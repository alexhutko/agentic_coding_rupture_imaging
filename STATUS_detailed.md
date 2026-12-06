# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 06:10:00 UTC
AI dollars, estimated  $758.09 cumulative | cap $1000
AI time, estimated     max/standard 23.08 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              453.7283 core-h | now 6.0 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           368.13 GB | cap 500 GB
AI estimate through    2026-12-06 06:09:51 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Changing production backprojection to N=3 and validating the
                       eight-event stacking comparison.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      392/401 completed | 386 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,074 figures | 2,076 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  9 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Second-root production stopped. The six reference earthquakes, Haiti 2010 and both
    origins
                       in the Venezuela 2026 doublet have archived N=1, 2 and 3 control
                       beams.
Next milestone         Check third-root data and point-source power on identical P
    records,
                       then replace the paired and native event products from the local
                       cache.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    23.08              643.87                 5,911
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 06:10:00 UTC
AI dollars, estimated  $758.09 cumulative | cap $1000
AI time, estimated     max/standard 23.08 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              453.7283 core-h | now 6.0 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           368.13 GB | cap 500 GB
AI estimate through    2026-12-06 06:09:51 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Changing production backprojection to N=3 and validating the
                       eight-event stacking comparison.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      392/401 completed | 386 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,074 figures | 2,076 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  9 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Second-root production stopped. The six reference earthquakes, Haiti 2010 and both
    origins
                       in the Venezuela 2026 doublet have archived N=1, 2 and 3 control
                       beams.
Next milestone         Check third-root data and point-source power on identical P
    records,
                       then replace the paired and native event products from the local
                       cache.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    23.08              643.87                 5,911
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Check third-root data and point-source power on identical P records, then replace the
paired and native event products from the local cache.

The Wharton Figure 1 black curve is already an arithmetic average. The backprojection
caption was appended to this data figure by mistake.

The W-phase station fits exist for all 401 events. Add the station counts, magnitudes
and example fits to the native event pages.

Completed the three-day waveform survey: 5,422 stations, including 391 in the central
US. Recovered 47 Australian stations on the Gorkha continental array.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 06:10:00 UTC
AI dollars, estimated  $758.09 cumulative | cap $1000
AI time, estimated     max/standard 23.08 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              453.7283 core-h | now 6.0 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           368.13 GB | cap 500 GB
AI estimate through    2026-12-06 06:09:51 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Changing production backprojection to N=3 and validating the
                       eight-event stacking comparison.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      392/401 completed | 386 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,074 figures | 2,076 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  9 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Second-root production stopped. The six reference earthquakes, Haiti 2010 and both
    origins
                       in the Venezuela 2026 doublet have archived N=1, 2 and 3 control
                       beams.
Next milestone         Check third-root data and point-source power on identical P
    records,
                       then replace the paired and native event products from the local
                       cache.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    23.08              643.87                 5,911
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Check third-root data and point-source power on identical P records, then replace the
paired and native event products from the local cache.

The Wharton Figure 1 black curve is already an arithmetic average. The backprojection
caption was appended to this data figure by mistake.

The W-phase station fits exist for all 401 events. Add the station counts, magnitudes
and example fits to the native event pages.

Completed the three-day waveform survey: 5,422 stations, including 391 in the central
US. Recovered 47 Australian stations on the Gorkha continental array.

Both June 24 2026 Venezuela origins are in the catalog, 32 seconds apart. Compare them
separately and flag the overlapping radiation.

All ordinary imaging results must be regenerated with the requested exponent.
Numerical tables from the preceding edition carry the explicit second-root method
identifier.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 06:10:00 UTC
AI dollars, estimated  $758.09 cumulative | cap $1000
AI time, estimated     max/standard 23.08 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              453.7283 core-h | now 6.0 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           368.13 GB | cap 500 GB
AI estimate through    2026-12-06 06:09:51 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Changing production backprojection to N=3 and validating the
                       eight-event stacking comparison.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      392/401 completed | 386 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,074 figures | 2,076 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  9 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The N=2 jobs were stopped at the change of production default.
                       Third-root validation is in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Changing production backprojection to N=3 and validating the eight-event stacking
                       comparison.
Second-root production stopped. The six reference earthquakes, Haiti 2010 and both
    origins
                       in the Venezuela 2026 doublet have archived N=1, 2 and 3 control
                       beams.
Next milestone         Check third-root data and point-source power on identical P
    records,
                       then replace the paired and native event products from the local
                       cache.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    23.08              643.87                 5,911
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Changing production backprojection to N=3 and validating the eight-event stacking
comparison.

Check third-root data and point-source power on identical P records, then replace the
paired and native event products from the local cache.

The Wharton Figure 1 black curve is already an arithmetic average. The backprojection
caption was appended to this data figure by mistake.

The W-phase station fits exist for all 401 events. Add the station counts, magnitudes
and example fits to the native event pages.

Completed the three-day waveform survey: 5,422 stations, including 391 in the central
US. Recovered 47 Australian stations on the Gorkha continental array.

Both June 24 2026 Venezuela origins are in the catalog, 32 seconds apart. Compare them
separately and flag the overlapping radiation.

All ordinary imaging results must be regenerated with the requested exponent.
Numerical tables from the preceding edition carry the explicit second-root method
identifier.

The new catalog uses signed cube roots before summing the weighted stations, restores
the signed third power and then measures beam power. The observed first-P display uses
arithmetic means only.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
