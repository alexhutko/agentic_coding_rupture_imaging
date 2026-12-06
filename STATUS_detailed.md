# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 03:30:00 UTC
AI dollars, estimated  $721.76 cumulative | cap $1000
AI time, estimated     max/standard 22.13 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              384.0970 core-h | now 0.0 busy | peak 50.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.56 GB | cap 500 GB
AI estimate through    2026-12-06 03:20:43 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog validation complete. All 395 imaged events have station
    maps
                       and radial migration. W-phase deadlines and all 1,838 BP
                       stacking-root comparisons are published.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The measurements are complete. The proposed color scale, movie
                       layouts and weak-array treatment are ready for investigator
    review.
Questions for operator  Choose the late-time color and movie layouts, and whether to
    flag
                       weak arrays or adopt the tested cross-array weights.
                       Working_Decisions.md links the alternatives. |
                       Current_sticking_points.md
Catalog measurements, figures, movies and quality checks published. Scientific choices
    are
                       open for investigator review.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Review the late-time color, movie layout, split-array quality
    flag
                       and Denali weighting on Working_Decisions.md.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.13              607.54                 5,616
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 03:30:00 UTC
AI dollars, estimated  $721.76 cumulative | cap $1000
AI time, estimated     max/standard 22.13 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              384.0970 core-h | now 0.0 busy | peak 50.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.56 GB | cap 500 GB
AI estimate through    2026-12-06 03:20:43 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog validation complete. All 395 imaged events have station
    maps
                       and radial migration. W-phase deadlines and all 1,838 BP
                       stacking-root comparisons are published.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The measurements are complete. The proposed color scale, movie
                       layouts and weak-array treatment are ready for investigator
    review.
Questions for operator  Choose the late-time color and movie layouts, and whether to
    flag
                       weak arrays or adopt the tested cross-array weights.
                       Working_Decisions.md links the alternatives. |
                       Current_sticking_points.md
Catalog measurements, figures, movies and quality checks published. Scientific choices
    are
                       open for investigator review.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Review the late-time color, movie layout, split-array quality
    flag
                       and Denali weighting on Working_Decisions.md.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.13              607.54                 5,616
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog measurements, figures, movies and quality checks published. Scientific choices
are open for investigator review.

Review the late-time color, movie layout, split-array quality flag and Denali
weighting on Working_Decisions.md.

401 full-preset earthquakes have outcomes. Each of the 395 imaged full event pages
shows the station arrays and their radial migration. All 1,838 arrays have a separate
signed N=1, 2 and 3 BP comparison.

At +20, +30 and +45 minutes, W-phase qualified for 176, 350 and 370 earthquakes. The
median absolute change from +30 to +45 minutes was 0.01 Mw.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 03:30:00 UTC
AI dollars, estimated  $721.76 cumulative | cap $1000
AI time, estimated     max/standard 22.13 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              384.0970 core-h | now 0.0 busy | peak 50.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.56 GB | cap 500 GB
AI estimate through    2026-12-06 03:20:43 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog validation complete. All 395 imaged events have station
    maps
                       and radial migration. W-phase deadlines and all 1,838 BP
                       stacking-root comparisons are published.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The measurements are complete. The proposed color scale, movie
                       layouts and weak-array treatment are ready for investigator
    review.
Questions for operator  Choose the late-time color and movie layouts, and whether to
    flag
                       weak arrays or adopt the tested cross-array weights.
                       Working_Decisions.md links the alternatives. |
                       Current_sticking_points.md
Catalog measurements, figures, movies and quality checks published. Scientific choices
    are
                       open for investigator review.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Review the late-time color, movie layout, split-array quality
    flag
                       and Denali weighting on Working_Decisions.md.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.13              607.54                 5,616
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog measurements, figures, movies and quality checks published. Scientific choices
are open for investigator review.

Review the late-time color, movie layout, split-array quality flag and Denali
weighting on Working_Decisions.md.

401 full-preset earthquakes have outcomes. Each of the 395 imaged full event pages
shows the station arrays and their radial migration. All 1,838 arrays have a separate
signed N=1, 2 and 3 BP comparison.

At +20, +30 and +45 minutes, W-phase qualified for 176, 350 and 370 earthquakes. The
median absolute change from +30 to +45 minutes was 0.01 Mw.

At all 247,121 time slices on 1,838 arrays, N=2 located the peak on the same grid
point as the published full BP catalog. All three runs used the archived stations, P
shifts and station weights.

The four comparison movie layouts were decoded on six arrays. Two-way station splits
flag Denali Pacific. The map of 5 December verified 4,578 waveform stations after a
second pass. The user guide and Working Decisions record the limits.

Hubbard retained 64 stations with each correlation-window start. A targeted request
added one central U.S. station. Thirteen Australian P records passed for Gorkha.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 03:30:00 UTC
AI dollars, estimated  $721.76 cumulative | cap $1000
AI time, estimated     max/standard 22.13 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              384.0970 core-h | now 0.0 busy | peak 50.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           357.56 GB | cap 500 GB
AI estimate through    2026-12-06 03:20:43 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog validation complete. All 395 imaged events have station
    maps
                       and radial migration. W-phase deadlines and all 1,838 BP
                       stacking-root comparisons are published.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The measurements are complete. The proposed color scale, movie
                       layouts and weak-array treatment are ready for investigator
    review.
Questions for operator  Choose the late-time color and movie layouts, and whether to
    flag
                       weak arrays or adopt the tested cross-array weights.
                       Working_Decisions.md links the alternatives. |
                       Current_sticking_points.md
Catalog measurements, figures, movies and quality checks published. Scientific choices
    are
                       open for investigator review.
401 catalog outcomes; 395 imaged events, six with insufficient P records. At 247,121
    source
                       times, the independent N=2 control reproduced the catalog peak
                       location.
Next milestone         Review the late-time color, movie layout, split-array quality
    flag
                       and Denali weighting on Working_Decisions.md.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.13              607.54                 5,616
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog measurements, figures, movies and quality checks published. Scientific choices
are open for investigator review.

Review the late-time color, movie layout, split-array quality flag and Denali
weighting on Working_Decisions.md.

401 full-preset earthquakes have outcomes. Each of the 395 imaged full event pages
shows the station arrays and their radial migration. All 1,838 arrays have a separate
signed N=1, 2 and 3 BP comparison.

At +20, +30 and +45 minutes, W-phase qualified for 176, 350 and 370 earthquakes. The
median absolute change from +30 to +45 minutes was 0.01 Mw.

At all 247,121 time slices on 1,838 arrays, N=2 located the peak on the same grid
point as the published full BP catalog. All three runs used the archived stations, P
shifts and station weights.

The four comparison movie layouts were decoded on six arrays. Two-way station splits
flag Denali Pacific. The map of 5 December verified 4,578 waveform stations after a
second pass. The user guide and Working Decisions record the limits.

Hubbard retained 64 stations with each correlation-window start. A targeted request
added one central U.S. station. Thirteen Australian P records passed for Gorkha.

All 1,203 W-phase outcomes list stations, data windows, fit measures and USGS Mw. Low-
variance Lebu and Lata estimates are labeled on the residual plot.

At all 247,121 time slices on 1,838 arrays, N=2 located the peak on the same grid
point as the published full BP catalog. All three runs used the archived stations, P
shifts and station weights.

The maps use Equal Earth or azimuthal equidistant projections. Dated station counts,
trace–stack correlations and distances are shown with the data.

Two halves of the Denali Pacific array failed to reproduce its CS peak inside one
point-source radius in all 17 jointly isolated slices. For Kablalan West Asia, eight
of 22 agreed within 49 km. Weighting reduced extreme offsets for Denali BP and CS,
while MUSIC offsets grew.

Details of the Hubbard Glacier, Gorkha and low-frequency global station searches, and
original versus revised figures, are in the dated Working Decisions page.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
