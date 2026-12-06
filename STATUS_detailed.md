# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 17:20:00 UTC
AI dollars, estimated  $851.07 cumulative | cap $1000
AI time, estimated     max/standard 25.31 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.1386 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.15 GB | cap 500 GB
AI estimate through    2026-12-06 17:19:26 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking how many stations return waveforms at each timeout.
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
Current constraint     The 5,480-station list and all revised catalog figures are on
    GitHub.
                       The live waveform searches use the shared archive queue.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
The four older minutes returned 5,480 distinct stations. 12 of the 18 matched searches
    have
                       finished.
Next milestone         Verify the three six-minute station counts and publish the
    measured
                       differences.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.31              736.84                 6,890
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 17:20:00 UTC
AI dollars, estimated  $851.07 cumulative | cap $1000
AI time, estimated     max/standard 25.31 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.1386 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.15 GB | cap 500 GB
AI estimate through    2026-12-06 17:19:26 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking how many stations return waveforms at each timeout.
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
Current constraint     The 5,480-station list and all revised catalog figures are on
    GitHub.
                       The live waveform searches use the shared archive queue.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
The four older minutes returned 5,480 distinct stations. 12 of the 18 matched searches
    have
                       finished.
Next milestone         Verify the three six-minute station counts and publish the
    measured
                       differences.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.31              736.84                 6,890
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Verify the three six-minute station counts and publish the measured differences.

Completed 12 of 18 searches. All three timeout settings start with the same 5,480
stations at the same six times.

Published and verified 2,314 printed station figures. The 401 W-phase event pages
identify the accepted fit examples and 100–500 s passband.

The opening paper figure uses the full catalog BP, MUSIC and CS tracks on twelve
arrays.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 17:20:00 UTC
AI dollars, estimated  $851.07 cumulative | cap $1000
AI time, estimated     max/standard 25.31 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.1386 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.15 GB | cap 500 GB
AI estimate through    2026-12-06 17:19:26 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking how many stations return waveforms at each timeout.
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
Current constraint     The 5,480-station list and all revised catalog figures are on
    GitHub.
                       The live waveform searches use the shared archive queue.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
The four older minutes returned 5,480 distinct stations. 12 of the 18 matched searches
    have
                       finished.
Next milestone         Verify the three six-minute station counts and publish the
    measured
                       differences.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.31              736.84                 6,890
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Verify the three six-minute station counts and publish the measured differences.

Completed 12 of 18 searches. All three timeout settings start with the same 5,480
stations at the same six times.

Published and verified 2,314 printed station figures. The 401 W-phase event pages
identify the accepted fit examples and 100–500 s passband.

The opening paper figure uses the full catalog BP, MUSIC and CS tracks on twelve
arrays.

Compared 34,987 local files with their object hashes at the remote Git revision,
including Figure 1 PDFs, settings and movies. The nine reference origins supplied 53
same-station array checks against the independent N=3 calculation.

The six literature comparison earthquakes have new BP, MUSIC, CS and multi-CMT
summaries. The Venezuela doublet is treated as two origins 32 s apart. The explicitly
labeled root-sensitivity runs keep the same N=2 resolving footprint for all three
stacks.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 17:20:00 UTC
AI dollars, estimated  $851.07 cumulative | cap $1000
AI time, estimated     max/standard 25.31 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              562.1386 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.15 GB | cap 500 GB
AI estimate through    2026-12-06 17:19:26 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Checking how many stations return waveforms at each timeout.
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
Current constraint     The 5,480-station list and all revised catalog figures are on
    GitHub.
                       The live waveform searches use the shared archive queue.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
The four older minutes returned 5,480 distinct stations. 12 of the 18 matched searches
    have
                       finished.
Next milestone         Verify the three six-minute station counts and publish the
    measured
                       differences.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.31              736.84                 6,890
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Verify the three six-minute station counts and publish the measured differences.

Completed 12 of 18 searches. All three timeout settings start with the same 5,480
stations at the same six times.

Published and verified 2,314 printed station figures. The 401 W-phase event pages
identify the accepted fit examples and 100–500 s passband.

The opening paper figure uses the full catalog BP, MUSIC and CS tracks on twelve
arrays.

Compared 34,987 local files with their object hashes at the remote Git revision,
including Figure 1 PDFs, settings and movies. The nine reference origins supplied 53
same-station array checks against the independent N=3 calculation.

The six literature comparison earthquakes have new BP, MUSIC, CS and multi-CMT
summaries. The Venezuela doublet is treated as two origins 32 s apart. The explicitly
labeled root-sensitivity runs keep the same N=2 resolving footprint for all three
stacks.

Verify catalog W-phase magnitudes from ComCat, keeping the contributing agency and the
magnitude type.

The paper uses the station roster, one-second tracks and passband from each full
catalog array. Independent controls retain their labeled settings.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
