# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-10 17:01:20 UTC
Codex dollars, est.    $922.92 cumulative | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Claude, at API prices  $69.08 cumulative | since 2026-12-08 | Opus 5.5
Claude time, est.      high 1.89 h | medium (Haiku 5.5) 0.04 h
Claude current limits used: 5-hour 31% | weekly 25% | read 2026-12-10 17:01 UTC
Opus 5.5, time above 80% of 5-hour limit: 0.00 h | recorded since 2026-12-10
Opus 5.5, time above 50% of weekly limit: 0.00 h | recorded since 2026-12-10
Local CPU              597.8841 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           469.44 GB | cap 500 GB
Codex use through      2026-12-08 18:13:14 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog published. The six-minute download test and
    six-event
                       calibration review are complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All six reference earthquakes have calibration outcomes on two
                       arrays. The catalog and validation pages are available for
    review.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Full catalog and validation published.
Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
    5,449
                       stations at 280, 560 and 840 s. Doubling improved 5 of six
    minutes by
                       more than 1%.
Next milestone         The daily waveform control and ten-minute status updates
    continue.
                       Working_Decisions.md links the latest experiments and the
    remaining
                       investigator choices.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,849 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              808.69                 7,690
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-10 17:01 UTC
Active time            1.93 h, of which 0.70 h thinking (running commands not
            included)
Cost at API prices     $69.08 for the tokens used, at published prices
Commands run           699
5-hour limit           31% used now | highest 31% | 0.0 h above 80% since 2026-12-10
Weekly limit           25% used now | highest 25% | 0.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / high               1.89            0.69              $69.08      681
haiku-5-5 / medium            0.04            0.01            no price       15

What Claude did
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.


2. Project progress

RUPTURE IMAGING   2026-12-10 17:01:20 UTC
Codex dollars, est.    $922.92 cumulative | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Claude, at API prices  $69.08 cumulative | since 2026-12-08 | Opus 5.5
Claude time, est.      high 1.89 h | medium (Haiku 5.5) 0.04 h
Claude current limits used: 5-hour 31% | weekly 25% | read 2026-12-10 17:01 UTC
Opus 5.5, time above 80% of 5-hour limit: 0.00 h | recorded since 2026-12-10
Opus 5.5, time above 50% of weekly limit: 0.00 h | recorded since 2026-12-10
Local CPU              597.8841 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           469.44 GB | cap 500 GB
Codex use through      2026-12-08 18:13:14 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog published. The six-minute download test and
    six-event
                       calibration review are complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All six reference earthquakes have calibration outcomes on two
                       arrays. The catalog and validation pages are available for
    review.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Full catalog and validation published.
Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
    5,449
                       stations at 280, 560 and 840 s. Doubling improved 5 of six
    minutes by
                       more than 1%.
Next milestone         The daily waveform control and ten-minute status updates
    continue.
                       Working_Decisions.md links the latest experiments and the
    remaining
                       investigator choices.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,849 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              808.69                 7,690
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-10 17:01 UTC
Active time            1.93 h, of which 0.70 h thinking (running commands not
            included)
Cost at API prices     $69.08 for the tokens used, at published prices
Commands run           699
5-hour limit           31% used now | highest 31% | 0.0 h above 80% since 2026-12-10
Weekly limit           25% used now | highest 25% | 0.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / high               1.89            0.69              $69.08      681
haiku-5-5 / medium            0.04            0.01            no price       15

What Claude did
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.

Full catalog and validation published.

The daily waveform control and ten-minute status updates continue.
Working_Decisions.md links the latest experiments and the remaining investigator
choices.

Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
5,449 stations at 280, 560 and 840 s. Doubling improved 5 of six minutes by more than
1%.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-10 17:01:20 UTC
Codex dollars, est.    $922.92 cumulative | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Claude, at API prices  $69.08 cumulative | since 2026-12-08 | Opus 5.5
Claude time, est.      high 1.89 h | medium (Haiku 5.5) 0.04 h
Claude current limits used: 5-hour 31% | weekly 25% | read 2026-12-10 17:01 UTC
Opus 5.5, time above 80% of 5-hour limit: 0.00 h | recorded since 2026-12-10
Opus 5.5, time above 50% of weekly limit: 0.00 h | recorded since 2026-12-10
Local CPU              597.8841 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           469.44 GB | cap 500 GB
Codex use through      2026-12-08 18:13:14 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog published. The six-minute download test and
    six-event
                       calibration review are complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All six reference earthquakes have calibration outcomes on two
                       arrays. The catalog and validation pages are available for
    review.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Full catalog and validation published.
Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
    5,449
                       stations at 280, 560 and 840 s. Doubling improved 5 of six
    minutes by
                       more than 1%.
Next milestone         The daily waveform control and ten-minute status updates
    continue.
                       Working_Decisions.md links the latest experiments and the
    remaining
                       investigator choices.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,849 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              808.69                 7,690
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-10 17:01 UTC
Active time            1.93 h, of which 0.70 h thinking (running commands not
            included)
Cost at API prices     $69.08 for the tokens used, at published prices
Commands run           699
5-hour limit           31% used now | highest 31% | 0.0 h above 80% since 2026-12-10
Weekly limit           25% used now | highest 25% | 0.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / high               1.89            0.69              $69.08      681
haiku-5-5 / medium            0.04            0.01            no price       15

What Claude did
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.

Full catalog and validation published.

The daily waveform control and ten-minute status updates continue.
Working_Decisions.md links the latest experiments and the remaining investigator
choices.

Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
5,449 stations at 280, 560 and 840 s. Doubling improved 5 of six minutes by more than
1%.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

Every matched search verified the EarthScope control first. The per-transfer limits,
global stall and 280 s whole-search budget were all scaled together. Correcting the
Spanish archive added 59 stations to the frozen four-minute control.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-10 17:01:20 UTC
Codex dollars, est.    $922.92 cumulative | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Claude, at API prices  $69.08 cumulative | since 2026-12-08 | Opus 5.5
Claude time, est.      high 1.89 h | medium (Haiku 5.5) 0.04 h
Claude current limits used: 5-hour 31% | weekly 25% | read 2026-12-10 17:01 UTC
Opus 5.5, time above 80% of 5-hour limit: 0.00 h | recorded since 2026-12-10
Opus 5.5, time above 50% of weekly limit: 0.00 h | recorded since 2026-12-10
Local CPU              597.8841 core-h | now 0.0 busy | peak 51.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           469.44 GB | cap 500 GB
Codex use through      2026-12-08 18:13:14 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog published. The six-minute download test and
    six-event
                       calibration review are complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     All six reference earthquakes have calibration outcomes on two
                       arrays. The catalog and validation pages are available for
    review.
Questions for operator  No investigator decision is needed for the current tests. |
                       Current_sticking_points.md
Full catalog and validation published.
Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
    5,449
                       stations at 280, 560 and 840 s. Doubling improved 5 of six
    minutes by
                       more than 1%.
Next milestone         The daily waveform control and ten-minute status updates
    continue.
                       Working_Decisions.md links the latest experiments and the
    remaining
                       investigator choices.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,849 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              808.69                 7,690
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-10 17:01 UTC
Active time            1.93 h, of which 0.70 h thinking (running commands not
            included)
Cost at API prices     $69.08 for the tokens used, at published prices
Commands run           699
5-hour limit           31% used now | highest 31% | 0.0 h above 80% since 2026-12-10
Weekly limit           25% used now | highest 25% | 0.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / high               1.89            0.69              $69.08      681
haiku-5-5 / medium            0.04            0.01            no price       15

What Claude did
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.

Full catalog and validation published.

The daily waveform control and ten-minute status updates continue.
Working_Decisions.md links the latest experiments and the remaining investigator
choices.

Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
5,449 stations at 280, 560 and 840 s. Doubling improved 5 of six minutes by more than
1%.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

Every matched search verified the EarthScope control first. The per-transfer limits,
global stall and 280 s whole-search budget were all scaled together. Correcting the
Spanish archive added 59 stations to the frozen four-minute control.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

Across six minutes the corrected 5,539-station comparison returned 5,334, 5,449 and
5,449 stations at 280, 560 and 840 s. Doubling improved 5 of six minutes by more than
1%.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

Every event on the station-treatment page now has the six BP/MUSIC comparisons. BP
uses N=3. W-phase Mw is listed to two decimals on the event pages.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
