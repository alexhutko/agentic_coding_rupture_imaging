# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 16:10:00 UTC
AI dollars, estimated  $841.34 cumulative | cap $1000
AI time, estimated     max/standard 25.12 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              561.9928 core-h | now 0.1 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.13 GB | cap 500 GB
AI estimate through    2026-12-06 16:09:25 UTC | unpriced or missing 0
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
Current constraint     The remaining elapsed time is the live archive search.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
Published the twelve-array full-preset paper figure and 401 W-phase event pages. Checked
                       2,314 printed station figures.
Next milestone         Finish the four older waveform minutes and six matched test
    minutes,
                       then publish the station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.12              727.11                 6,777
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 16:10:00 UTC
AI dollars, estimated  $841.34 cumulative | cap $1000
AI time, estimated     max/standard 25.12 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              561.9928 core-h | now 0.1 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.13 GB | cap 500 GB
AI estimate through    2026-12-06 16:09:25 UTC | unpriced or missing 0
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
Current constraint     The remaining elapsed time is the live archive search.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
Published the twelve-array full-preset paper figure and 401 W-phase event pages. Checked
                       2,314 printed station figures.
Next milestone         Finish the four older waveform minutes and six matched test
    minutes,
                       then publish the station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.12              727.11                 6,777
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Finish the four older waveform minutes and six matched test minutes, then publish the
station counts.

The opening paper figure uses twelve published full-preset arrays.

All catalog W-phase pages include the published Mww where one is available and
identify the filter band of the three accepted example records.

The daily expected list comes from four waveform minutes, two from 14 days ago and two
from 21 days ago.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 16:10:00 UTC
AI dollars, estimated  $841.34 cumulative | cap $1000
AI time, estimated     max/standard 25.12 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              561.9928 core-h | now 0.1 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.13 GB | cap 500 GB
AI estimate through    2026-12-06 16:09:25 UTC | unpriced or missing 0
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
Current constraint     The remaining elapsed time is the live archive search.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
Published the twelve-array full-preset paper figure and 401 W-phase event pages. Checked
                       2,314 printed station figures.
Next milestone         Finish the four older waveform minutes and six matched test
    minutes,
                       then publish the station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.12              727.11                 6,777
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Finish the four older waveform minutes and six matched test minutes, then publish the
station counts.

The opening paper figure uses twelve published full-preset arrays.

All catalog W-phase pages include the published Mww where one is available and
identify the filter band of the three accepted example records.

The daily expected list comes from four waveform minutes, two from 14 days ago and two
from 21 days ago.

Compared 34,987 local files with their object hashes at the remote Git revision,
including Figure 1 PDFs, settings and movies. The nine reference origins supplied 53
same-station array checks against the independent N=3 calculation.

The six literature comparison earthquakes have new BP, MUSIC, CS and multi-CMT
summaries. The Venezuela doublet is treated as two origins 32 s apart. The explicitly
labeled root-sensitivity runs keep the same N=2 resolving footprint for all three
stacks.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 16:10:00 UTC
AI dollars, estimated  $841.34 cumulative | cap $1000
AI time, estimated     max/standard 25.12 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              561.9928 core-h | now 0.1 busy | peak 51.9 | cap 50
CPU allocation         2 reserved (2 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           376.13 GB | cap 500 GB
AI estimate through    2026-12-06 16:09:25 UTC | unpriced or missing 0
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
Current constraint     The remaining elapsed time is the live archive search.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Measuring waveform returns at standard, double and triple timeouts.
Published the twelve-array full-preset paper figure and 401 W-phase event pages. Checked
                       2,314 printed station figures.
Next milestone         Finish the four older waveform minutes and six matched test
    minutes,
                       then publish the station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.12              727.11                 6,777
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Measuring waveform returns at standard, double and triple timeouts.

Finish the four older waveform minutes and six matched test minutes, then publish the
station counts.

The opening paper figure uses twelve published full-preset arrays.

All catalog W-phase pages include the published Mww where one is available and
identify the filter band of the three accepted example records.

The daily expected list comes from four waveform minutes, two from 14 days ago and two
from 21 days ago.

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
