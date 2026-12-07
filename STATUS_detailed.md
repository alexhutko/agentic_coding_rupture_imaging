# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-07 02:20:00 UTC
AI dollars, estimated  $913.73 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.92 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.5429 core-h | now 2.0 busy | peak 51.9 | cap 50
CPU allocation         6 reserved (6 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.95 GB | cap 500 GB
AI estimate through    2026-12-07 02:19:36 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Download comparison published. Finishing the six-event
                       earthquake-calibration review.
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
Current constraint     Some earlier-event downloads stopped after an EarthScope timeout
    or
                       HTTP 503 response. The incomplete earthquakes are resuming
    through
                       the shared request queue.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Download comparison published. Finishing the six-event earthquake-calibration review.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Finish the remaining Gorkha, Wenchuan and Tohoku calibration
                       earthquakes, inspect the figures and publish the six-event
                       comparison.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.92              799.51                 7,604
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-07 02:20:00 UTC
AI dollars, estimated  $913.73 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.92 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.5429 core-h | now 2.0 busy | peak 51.9 | cap 50
CPU allocation         6 reserved (6 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.95 GB | cap 500 GB
AI estimate through    2026-12-07 02:19:36 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Download comparison published. Finishing the six-event
                       earthquake-calibration review.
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
Current constraint     Some earlier-event downloads stopped after an EarthScope timeout
    or
                       HTTP 503 response. The incomplete earthquakes are resuming
    through
                       the shared request queue.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Download comparison published. Finishing the six-event earthquake-calibration review.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Finish the remaining Gorkha, Wenchuan and Tohoku calibration
                       earthquakes, inspect the figures and publish the six-event
                       comparison.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.92              799.51                 7,604
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Download comparison published. Finishing the six-event earthquake-calibration review.

Finish the remaining Gorkha, Wenchuan and Tohoku calibration earthquakes, inspect the
figures and publish the six-event comparison.

Across six test minutes, 5,334, 5,449 and 5,449 distinct stations returned with 280,
560 and 840 s. All 18 EarthScope controls passed and zero HTTP 429 responses were
recorded.

Both arrays for Denali, Haiti and Mandalay have the wider calibration results.
Seismograms and images for the other three earthquakes are being completed.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-07 02:20:00 UTC
AI dollars, estimated  $913.73 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.92 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.5429 core-h | now 2.0 busy | peak 51.9 | cap 50
CPU allocation         6 reserved (6 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.95 GB | cap 500 GB
AI estimate through    2026-12-07 02:19:36 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Download comparison published. Finishing the six-event
                       earthquake-calibration review.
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
Current constraint     Some earlier-event downloads stopped after an EarthScope timeout
    or
                       HTTP 503 response. The incomplete earthquakes are resuming
    through
                       the shared request queue.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Download comparison published. Finishing the six-event earthquake-calibration review.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Finish the remaining Gorkha, Wenchuan and Tohoku calibration
                       earthquakes, inspect the figures and publish the six-event
                       comparison.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.92              799.51                 7,604
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Download comparison published. Finishing the six-event earthquake-calibration review.

Finish the remaining Gorkha, Wenchuan and Tohoku calibration earthquakes, inspect the
figures and publish the six-event comparison.

Across six test minutes, 5,334, 5,449 and 5,449 distinct stations returned with 280,
560 and 840 s. All 18 EarthScope controls passed and zero HTTP 429 responses were
recorded.

Both arrays for Denali, Haiti and Mandalay have the wider calibration results.
Seismograms and images for the other three earthquakes are being completed.

A 59-station correction to the Spanish waveform archive brought the frozen 10×
baseline to 5,539. The 560 s and 840 s settings recovered the same 5,449 stations, 115
more than the 280 s setting.

The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
280, 560 and 840 seconds; EarthScope returned the control before all 18 searches.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-07 02:20:00 UTC
AI dollars, estimated  $913.73 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.92 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.5429 core-h | now 2.0 busy | peak 51.9 | cap 50
CPU allocation         6 reserved (6 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.95 GB | cap 500 GB
AI estimate through    2026-12-07 02:19:36 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Download comparison published. Finishing the six-event
                       earthquake-calibration review.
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
Current constraint     Some earlier-event downloads stopped after an EarthScope timeout
    or
                       HTTP 503 response. The incomplete earthquakes are resuming
    through
                       the shared request queue.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Download comparison published. Finishing the six-event earthquake-calibration review.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Finish the remaining Gorkha, Wenchuan and Tohoku calibration
                       earthquakes, inspect the figures and publish the six-event
                       comparison.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.92              799.51                 7,604
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Download comparison published. Finishing the six-event earthquake-calibration review.

Finish the remaining Gorkha, Wenchuan and Tohoku calibration earthquakes, inspect the
figures and publish the six-event comparison.

Across six test minutes, 5,334, 5,449 and 5,449 distinct stations returned with 280,
560 and 840 s. All 18 EarthScope controls passed and zero HTTP 429 responses were
recorded.

Both arrays for Denali, Haiti and Mandalay have the wider calibration results.
Seismograms and images for the other three earthquakes are being completed.

A 59-station correction to the Spanish waveform archive brought the frozen 10×
baseline to 5,539. The 560 s and 840 s settings recovered the same 5,449 stations, 115
more than the 280 s setting.

The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
280, 560 and 840 seconds; EarthScope returned the control before all 18 searches.

The six test minutes returned 5,387, 5,391 and 5,391 stations at 280, 560 and 840 s.
Changes relative to 280 s were +0.07% and +0.07%.

Twelve nearby earthquakes per mainshock were requested on two arrays for Gorkha,
Wenchuan, Haiti, Tohoku, Denali and Mandalay. The map correction is evaluated at
independently withheld epicenters.

The W-phase event pages now report calculated Mw to two decimals. Taiwan retains 27,
15 and 13 stations from the low to high passbands.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
