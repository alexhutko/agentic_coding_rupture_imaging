# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-07 02:00:00 UTC
AI dollars, estimated  $911.39 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.88 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.3350 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.61 GB | cap 500 GB
AI estimate through    2026-12-07 01:59:13 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating download time limits on the corrected 5,539-station
    list
                       and testing spatial earthquake corrections.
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
Current constraint     The complete catalog is published. The six-minute timeout
    comparison
                       runs one setting at a time. Scientific jobs use the cached
                       seismograms alongside it.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Validating download time limits on the corrected 5,539-station list and testing spatial
                       earthquake corrections.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Repeat 18 searches on the 5,539 verified stations. The six-event
                       calibration and its denser Tohoku test use separate earthquake
    data.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.88              797.17                 7,579
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-07 02:00:00 UTC
AI dollars, estimated  $911.39 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.88 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.3350 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.61 GB | cap 500 GB
AI estimate through    2026-12-07 01:59:13 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating download time limits on the corrected 5,539-station
    list
                       and testing spatial earthquake corrections.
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
Current constraint     The complete catalog is published. The six-minute timeout
    comparison
                       runs one setting at a time. Scientific jobs use the cached
                       seismograms alongside it.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Validating download time limits on the corrected 5,539-station list and testing spatial
                       earthquake corrections.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Repeat 18 searches on the 5,539 verified stations. The six-event
                       calibration and its denser Tohoku test use separate earthquake
    data.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.88              797.17                 7,579
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits on the corrected 5,539-station list and testing
spatial earthquake corrections.

Repeat 18 searches on the 5,539 verified stations. The six-event calibration and its
denser Tohoku test use separate earthquake data.

The first calibration test tried 12 earthquakes on each of two arrays for six
mainshocks. The next test checks denser sampling of calibration earthquakes, using the
same mainshock station lists.

Full BP and MUSIC comparisons now show both trace treatments, both station weights and
both travel-time models on all six reference earthquakes.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-07 02:00:00 UTC
AI dollars, estimated  $911.39 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.88 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.3350 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.61 GB | cap 500 GB
AI estimate through    2026-12-07 01:59:13 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating download time limits on the corrected 5,539-station
    list
                       and testing spatial earthquake corrections.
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
Current constraint     The complete catalog is published. The six-minute timeout
    comparison
                       runs one setting at a time. Scientific jobs use the cached
                       seismograms alongside it.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Validating download time limits on the corrected 5,539-station list and testing spatial
                       earthquake corrections.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Repeat 18 searches on the 5,539 verified stations. The six-event
                       calibration and its denser Tohoku test use separate earthquake
    data.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.88              797.17                 7,579
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits on the corrected 5,539-station list and testing
spatial earthquake corrections.

Repeat 18 searches on the 5,539 verified stations. The six-event calibration and its
denser Tohoku test use separate earthquake data.

The first calibration test tried 12 earthquakes on each of two arrays for six
mainshocks. The next test checks denser sampling of calibration earthquakes, using the
same mainshock station lists.

Full BP and MUSIC comparisons now show both trace treatments, both station weights and
both travel-time models on all six reference earthquakes.

The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
280, 560 and 840 seconds; EarthScope returned the control before all 18 searches.

The original 5,480 stations yielded 5,387, 5,391 and 5,391 distinct sites. Correcting
the Spanish archive identified 59 more control stations.

The 10× control used four earlier one-minute downloads, with 2,800 s for each search.
The six matched minutes use the same station list with 280, 560 and 840 s and
alternating request order.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-07 02:00:00 UTC
AI dollars, estimated  $911.39 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.88 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              581.3350 core-h | now 0.2 busy | peak 51.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           390.61 GB | cap 500 GB
AI estimate through    2026-12-07 01:59:13 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating download time limits on the corrected 5,539-station
    list
                       and testing spatial earthquake corrections.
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
Current constraint     The complete catalog is published. The six-minute timeout
    comparison
                       runs one setting at a time. Scientific jobs use the cached
                       seismograms alongside it.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Validating download time limits on the corrected 5,539-station list and testing spatial
                       earthquake corrections.
The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
    280,
                       560 and 840 seconds; EarthScope returned the control before all
    18
                       searches.
Next milestone         Repeat 18 searches on the 5,539 verified stations. The six-event
                       calibration and its denser Tohoku test use separate earthquake
    data.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.88              797.17                 7,579
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits on the corrected 5,539-station list and testing
spatial earthquake corrections.

Repeat 18 searches on the 5,539 verified stations. The six-event calibration and its
denser Tohoku test use separate earthquake data.

The first calibration test tried 12 earthquakes on each of two arrays for six
mainshocks. The next test checks denser sampling of calibration earthquakes, using the
same mainshock station lists.

Full BP and MUSIC comparisons now show both trace treatments, both station weights and
both travel-time models on all six reference earthquakes.

The corrected 5,539-station test returned 5,334, 5,449 and 5,449 distinct stations at
280, 560 and 840 seconds; EarthScope returned the control before all 18 searches.

The original 5,480 stations yielded 5,387, 5,391 and 5,391 distinct sites. Correcting
the Spanish archive identified 59 more control stations.

The 10× control used four earlier one-minute downloads, with 2,800 s for each search.
The six matched minutes use the same station list with 280, 560 and 840 s and
alternating request order.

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
