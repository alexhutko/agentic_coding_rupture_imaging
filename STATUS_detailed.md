# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 15:50:00 UTC
AI dollars, estimated  $838.31 cumulative | cap $1000
AI time, estimated     max/standard 25.05 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              560.8684 core-h | now 14.1 busy | peak 51.9 | cap 50
CPU allocation         16 reserved (16 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           375.15 GB | cap 500 GB
AI estimate through    2026-12-06 15:49:11 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Live waveform controls and publication checks.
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
Current constraint     The live archive measurements and figure redraws are in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.
The full third-root catalog is published. The new comparison uses a station list
    measured
                       two and three weeks before the control run.
Next milestone         Finish the six matched waveform minutes, check the printed
    figures
                       and publish the measured station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.05              724.08                 6,748
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 15:50:00 UTC
AI dollars, estimated  $838.31 cumulative | cap $1000
AI time, estimated     max/standard 25.05 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              560.8684 core-h | now 14.1 busy | peak 51.9 | cap 50
CPU allocation         16 reserved (16 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           375.15 GB | cap 500 GB
AI estimate through    2026-12-06 15:49:11 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Live waveform controls and publication checks.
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
Current constraint     The live archive measurements and figure redraws are in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.
The full third-root catalog is published. The new comparison uses a station list
    measured
                       two and three weeks before the control run.
Next milestone         Finish the six matched waveform minutes, check the printed
    figures
                       and publish the measured station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.05              724.08                 6,748
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.

Finish the six matched waveform minutes, check the printed figures and publish the
measured station counts.

Repeat four long-timeout waveform requests daily to identify stations expected to
return data.

Check three timeout lengths on identical station lists at six times in the study week.

Update the station colors, W-phase fits, BP guide, catalog navigation and paper
figure.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 15:50:00 UTC
AI dollars, estimated  $838.31 cumulative | cap $1000
AI time, estimated     max/standard 25.05 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              560.8684 core-h | now 14.1 busy | peak 51.9 | cap 50
CPU allocation         16 reserved (16 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           375.15 GB | cap 500 GB
AI estimate through    2026-12-06 15:49:11 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Live waveform controls and publication checks.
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
Current constraint     The live archive measurements and figure redraws are in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.
The full third-root catalog is published. The new comparison uses a station list
    measured
                       two and three weeks before the control run.
Next milestone         Finish the six matched waveform minutes, check the printed
    figures
                       and publish the measured station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.05              724.08                 6,748
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.

Finish the six matched waveform minutes, check the printed figures and publish the
measured station counts.

Repeat four long-timeout waveform requests daily to identify stations expected to
return data.

Check three timeout lengths on identical station lists at six times in the study week.

Update the station colors, W-phase fits, BP guide, catalog navigation and paper
figure.

Compared 34,987 local files with their object hashes at the remote Git revision,
including Figure 1 PDFs, settings and movies. The nine reference origins supplied 53
same-station array checks against the independent N=3 calculation.

The six literature comparison earthquakes have new BP, MUSIC, CS and multi-CMT
summaries. The Venezuela doublet is treated as two origins 32 s apart. The explicitly
labeled root-sensitivity runs keep the same N=2 resolving footprint for all three
stacks.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 15:50:00 UTC
AI dollars, estimated  $838.31 cumulative | cap $1000
AI time, estimated     max/standard 25.05 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              560.8684 core-h | now 14.1 busy | peak 51.9 | cap 50
CPU allocation         16 reserved (16 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           375.15 GB | cap 500 GB
AI estimate through    2026-12-06 15:49:11 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Live waveform controls and publication checks.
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
Current constraint     The live archive measurements and figure redraws are in progress.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.
The full third-root catalog is published. The new comparison uses a station list
    measured
                       two and three weeks before the control run.
Next milestone         Finish the six matched waveform minutes, check the printed
    figures
                       and publish the measured station counts.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    25.05              724.08                 6,748
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Checking archive timeouts, W-phase catalog magnitudes and full-preset paper tracks.

Finish the six matched waveform minutes, check the printed figures and publish the
measured station counts.

Repeat four long-timeout waveform requests daily to identify stations expected to
return data.

Check three timeout lengths on identical station lists at six times in the study week.

Update the station colors, W-phase fits, BP guide, catalog navigation and paper
figure.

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
