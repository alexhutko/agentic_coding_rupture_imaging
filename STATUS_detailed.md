# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 22:40:00 UTC
AI dollars, estimated  $877.76 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.06 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              571.5650 core-h | now 24.0 busy | peak 51.9 | cap 50
CPU allocation         32 reserved (32 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.36 GB | cap 500 GB
AI estimate through    2026-12-06 22:39:56 UTC | unpriced or missing 0
Active worker groups   11 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Scaling the whole download search to 280, 560 and 840 s and
    measuring
                       three corrections on withheld earthquake locations.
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
Validating download time limits, earthquake location corrections and figure changes.
The 10× waveform control returned 5,480 stations. All 17 catalog arrays using calibrated
    P
                       times now show the independent earthquake errors alongside the
                       mainshock image.
Next milestone         Finish all six waveform minutes at 280, 560 and 840 s, compare
    the
                       station counts, and publish them on Working Decisions. Complete
    the
                       two-array tests of station-time and map corrections.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.06              763.53                 7,178
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 22:40:00 UTC
AI dollars, estimated  $877.76 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.06 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              571.5650 core-h | now 24.0 busy | peak 51.9 | cap 50
CPU allocation         32 reserved (32 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.36 GB | cap 500 GB
AI estimate through    2026-12-06 22:39:56 UTC | unpriced or missing 0
Active worker groups   11 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Scaling the whole download search to 280, 560 and 840 s and
    measuring
                       three corrections on withheld earthquake locations.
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
Validating download time limits, earthquake location corrections and figure changes.
The 10× waveform control returned 5,480 stations. All 17 catalog arrays using calibrated
    P
                       times now show the independent earthquake errors alongside the
                       mainshock image.
Next milestone         Finish all six waveform minutes at 280, 560 and 840 s, compare
    the
                       station counts, and publish them on Working Decisions. Complete
    the
                       two-array tests of station-time and map corrections.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.06              763.53                 7,178
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits, earthquake location corrections and figure changes.

Finish all six waveform minutes at 280, 560 and 840 s, compare the station counts, and
publish them on Working Decisions. Complete the two-array tests of station-time and
map corrections.

Six mainshocks use two arrays apiece. Each array attempts twelve independent nearby
earthquakes and up to 100 mainshock stations for each calibration event.

The BP and MUSIC options, W-phase magnitude precision, regional-array examples and
figure titles are under review.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 22:40:00 UTC
AI dollars, estimated  $877.76 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.06 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              571.5650 core-h | now 24.0 busy | peak 51.9 | cap 50
CPU allocation         32 reserved (32 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.36 GB | cap 500 GB
AI estimate through    2026-12-06 22:39:56 UTC | unpriced or missing 0
Active worker groups   11 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Scaling the whole download search to 280, 560 and 840 s and
    measuring
                       three corrections on withheld earthquake locations.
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
Validating download time limits, earthquake location corrections and figure changes.
The 10× waveform control returned 5,480 stations. All 17 catalog arrays using calibrated
    P
                       times now show the independent earthquake errors alongside the
                       mainshock image.
Next milestone         Finish all six waveform minutes at 280, 560 and 840 s, compare
    the
                       station counts, and publish them on Working Decisions. Complete
    the
                       two-array tests of station-time and map corrections.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.06              763.53                 7,178
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits, earthquake location corrections and figure changes.

Finish all six waveform minutes at 280, 560 and 840 s, compare the station counts, and
publish them on Working Decisions. Complete the two-array tests of station-time and
map corrections.

Six mainshocks use two arrays apiece. Each array attempts twelve independent nearby
earthquakes and up to 100 mainshock stations for each calibration event.

The BP and MUSIC options, W-phase magnitude precision, regional-array examples and
figure titles are under review.

Two minutes were drawn 14 days earlier and two 21 days earlier. The control used
100/200/400 s connect/read/request limits. All three test settings requested the same
station list at 00 and 12 UTC on three dates. Verified 22 EarthScope waveform
preflights.

Checked 2,314 printed station figures, the W-phase entries for all 401 earthquakes,
both magnitude-sorted indexes and the twelve full-preset sources for the lead paper
figure.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 22:40:00 UTC
AI dollars, estimated  $877.76 cumulative | cap $1000 | Astra 6.2
AI time, estimated     max/standard 26.06 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              571.5650 core-h | now 24.0 busy | peak 51.9 | cap 50
CPU allocation         32 reserved (32 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           380.36 GB | cap 500 GB
AI estimate through    2026-12-06 22:39:56 UTC | unpriced or missing 0
Active worker groups   11 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Scaling the whole download search to 280, 560 and 840 s and
    measuring
                       three corrections on withheld earthquake locations.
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
Validating download time limits, earthquake location corrections and figure changes.
The 10× waveform control returned 5,480 stations. All 17 catalog arrays using calibrated
    P
                       times now show the independent earthquake errors alongside the
                       mainshock image.
Next milestone         Finish all six waveform minutes at 280, 560 and 840 s, compare
    the
                       station counts, and publish them on Working Decisions. Complete
    the
                       two-array tests of station-time and map corrections.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    26.06              763.53                 7,178
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Validating download time limits, earthquake location corrections and figure changes.

Finish all six waveform minutes at 280, 560 and 840 s, compare the station counts, and
publish them on Working Decisions. Complete the two-array tests of station-time and
map corrections.

Six mainshocks use two arrays apiece. Each array attempts twelve independent nearby
earthquakes and up to 100 mainshock stations for each calibration event.

The BP and MUSIC options, W-phase magnitude precision, regional-array examples and
figure titles are under review.

Two minutes were drawn 14 days earlier and two 21 days earlier. The control used
100/200/400 s connect/read/request limits. All three test settings requested the same
station list at 00 and 12 UTC on three dates. Verified 22 EarthScope waveform
preflights.

Checked 2,314 printed station figures, the W-phase entries for all 401 earthquakes,
both magnitude-sorted indexes and the twelve full-preset sources for the lead paper
figure.

The earlier 5,117, 5,178 and 4,945 station totals each had 280 s for the whole search.
The repeat scales both the request and whole-search limits.

Twelve nearby earthquakes per mainshock were requested on two arrays for Gorkha,
Wenchuan, Haiti, Tohoku, Denali and Mandalay. The map correction is evaluated at
independently withheld epicenters.

The W-phase event pages now report calculated Mw to two decimals. Taiwan retains 27,
15 and 13 stations from the low to high passbands.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
