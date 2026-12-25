# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-25 01:40:01 UTC | 2026-12-24 17:40:01 PST
Codex dollars, est.    $924.28 cumulative for 1379.3 M tokens | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50
                       h
Claude, at API prices  $495.16 cumulative for 1293.8 M tokens | since 2026-12-08 |
                       Opus 5.5 and Opus 5.6 | 43 replies without a known price are
                       left out
Claude time, est.      xhigh (Opus 5.5) 5.82 h | high (Opus 5.5) 4.05 h | max (Opus
                       5.6) 1.76 h | xhigh (Opus 5.6) 0.93 h | medium (Haiku 5.5) 0.09
                       h
Claude current limits: 5-hour 97% | weekly 45% | read 2026-12-25 01:39 UTC (17:39 PST)
Opus 5.5 and Opus 5.6, time above 80% of 5-hour limit: high 1.41 h | max 0.41 h |
                       xhigh 1.79 h | recorded since 2026-12-10
Opus 5.5 and Opus 5.6, time above 50% of weekly limit: xhigh 1.99 h | recorded since
                       2026-12-10
Local CPU              1329.4806 core-h | now 39.9 busy | peak 63.2 | cap 50
CPU allocation         40 reserved (40 nice + 0 non-nice) | 50.0 available incl.
                       reserved
Local memory peak      173.13 GB | cap 500 GB
Project disk           262.89 GB | cap 600 GB
Codex use through      2026-12-17 16:40:41 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
                       iteration max

Phase                  Every page and program is being read again for clarity and
                       honesty, and disk use is being reduced (December 24).
Catalog                401 events = 9 original references + 2 additional comparisons +
                       390 catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
                       GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
                       rebuilt edition
W-phase windows        401/401 earthquakes checked | 393 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
                       event-wide searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Rule changes wait for the investigator's decisions
                       (Current_sticking_points.md). Each is prepared on its own
                       branch and worktree.
Questions for operator  1) New dot rule and agreement test for CS, agreement test only
                       for BP and MUSIC? 2) Ignore far CS dots of the best array too?
                       3) The new event-page layout and the rupture-speed rule? 4)
                       Strict or looser rule for supershear segments? 5) Image two
                       overlapping earthquakes together? | Current_sticking_points.md
Catalog images of December 11 published for all 401 earthquakes, with the new
                       stations, the core matching rule and the grades.
Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
                       stations with standard, double and triple limits. The limits in
                       use are long enough.
Next milestone         Read .status/HANDOFF.md. Then: score and publish the
                       whole-catalog test of the agreement test and the new dot rule
                       (.status/cattest), prepare the pending rule changes on their
                       branches, and make the catalog images again after the
                       investigator's decisions.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
                       15/20 s for BP, 13/17 s for MUSIC and 31/39 s for all three P
                       methods (fast/full). On one CPU Sumatra multi-CMT took 10/33 s
                       with one hour of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/2,826 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              810.05                 7,692
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-25 01:40 UTC
Active time            12.64 h, of which 3.83 h thinking (running commands not
            included)
Cost at API prices     $495.22 for 1294.0 million tokens (input 0.01 M, output 4.33 M,
            cache read 1269.46 M, cache write 20.21 M), at published prices
Commands run           4,063
5-hour limit           97% used now | highest 100% | 3.6 h above 80% since 2026-12-10
Weekly limit           45% used now | highest 89% | 2.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / xhigh              5.82            1.81             $250.01    1,972
opus-5-5 / high               4.05            1.13             $142.03    1,071
opus-5-6 / max                1.76            0.61              $58.17      349
opus-5-6 / xhigh              0.93            0.24              $45.02      262
haiku-5-5 / medium            0.09            0.04            no price       43

What Claude did (newest first)
2026-12-17  The status now gives UTC and local time, also for the reading of the
            Claude limits.
2026-12-17  Renamed the deconvolution "BP smearing removed", and added it to the
            figures of the latest earthquakes.
2026-12-17  Opened the project page with the six methods, and compared BP smearing
            removed with BP, MUSIC and CS on 2,379 arrays.
2026-12-14  Changed the BP dot rule one step at a time on 321 arrays: only the
            agreement test helps.
2026-12-14  Called the earthquakes by their established names, and drew faint
            coastlines and the epicenter on top on every map.
2026-12-14  Drew review pages for the dot rules on 321 arrays of 51 earthquakes, and
            compared CS and the deconvolution on 29 more arrays.
2026-12-11  Measured the clutter rule and the distance limits on the whole catalog,
            and prepared branches for the rule changes that wait for decisions.
2026-12-11  Tested the agreement test and a new dot rule for BP, MUSIC and CS on 2,379
            arrays: CS gets almost twice as many confirmed dots.
2026-12-11  Compared CS and the deconvolution on identical input, tested aftershocks
            instead of the ARF on 326 pairs, and three frequency bands on 40
            earthquakes.
2026-12-11  Finished the catalog images of December 11 for all 401 earthquakes, with
            rejected stations on the station maps and the deconvolution as a result in
            development.
2026-12-11  Repaired the upload of the new catalog images, which had stopped at 07:30,
            and the memory limit that restarted some earthquakes.
2026-12-11  Developed a deconvolution that takes the smearing of the array out of BP
            images, tested it on 156 known ruptures and 122 real arrays, and added it
            to the program.
2026-12-11  Started the recalculation of all catalog images with the new stations,
            matching rule and grades.
2026-12-11  Tested seven ways to match the P waves on 40 earthquakes, and put the
            investigator's proposal into the program.
2026-12-11  Changed the CPU rule so that jobs are started by measured use.
2026-12-11  Finished the images of all 401 earthquakes with the new stations for the
            paper statistics: 3,150 arrays instead of 1,640.
2026-12-11  Compared the W-phase magnitude with a fixed and a free source for all 401
            earthquakes, against the USGS W phase and the Global CMT.
2026-12-11  Drew the red oval (ARF at 25% of its peak) on the maps of all 395
            earthquakes, and changed the program, guides and review pages to match.
2026-12-11  Replaced the multi-CMT method in the program, calculated the 144
            earthquakes of M7.5 and larger, and published 130 solutions with grades.
2026-12-11  Drew 630 arrays again with two ARF contours, 50% and 25%, for review.
2026-12-11  Changed the combined results to arrays of grade A only, and explained the
            red oval (ARF) in the same way on every page.
2026-12-11  Wrote three new paper drafts for review, and found and corrected three
            errors in the published tests of the grades while checking every number.
2026-12-11  Added a rule that leaves out arrays whose image of one point is larger
            than the map, and corrected the multi-CMT results.
2026-12-11  Imaged the 25 earthquakes without a good array again with the new
            stations. 23 of them now have one.
2026-12-11  Rewrote 21 older test pages in plain language: one question, one answer,
            one figure and one table each.
2026-12-11  Put the grades for BP, MUSIC and CS into the program, with brighter time
            colors, and wrote pages on grades, combined arrays and timing.
2026-12-11  Compared one and two W-phase sources with multi-CMT for 386 earthquakes.
2026-12-11  Measured how soon each result is ready after an earthquake: first images
            after about 30 minutes for M7.
2026-12-10  Started a fresh download of all 401 earthquakes to test the time limits.
2026-12-10  Graded MUSIC and CS, rebuilt the multi-CMT method, and solved the
            station-spacing question on 16 earthquakes. All for review.
2026-12-10  Reduced the project on this computer from 481 to 223 GB.
2026-12-10  Put the two-pass W-phase method into the program and calculated all 401
            earthquakes again. Magnitudes off by more than 0.15 fell from 56 to 26.
2026-12-10  Tested 50, 100, 150 and 200 stations, longer periods and several sources
            for the W phase.
2026-12-10  Added a limit for cluttered BP maps, and drew 66 arrays to judge it.
2026-12-10  Tested 100 selected stations for the W phase. Magnitudes off by more than
            0.15 fell from 56 to 23 earthquakes.
2026-12-10  Wrote guides for Claude and Codex, and a starter guide with slides for a
            talk.
2026-12-10  Drafted a new layout for the event pages, with 13 earthquakes to review.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.


2. Project progress

RUPTURE IMAGING   2026-12-25 01:40:01 UTC | 2026-12-24 17:40:01 PST
Codex dollars, est.    $924.28 cumulative for 1379.3 M tokens | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50
                       h
Claude, at API prices  $495.16 cumulative for 1293.8 M tokens | since 2026-12-08 |
                       Opus 5.5 and Opus 5.6 | 43 replies without a known price are
                       left out
Claude time, est.      xhigh (Opus 5.5) 5.82 h | high (Opus 5.5) 4.05 h | max (Opus
                       5.6) 1.76 h | xhigh (Opus 5.6) 0.93 h | medium (Haiku 5.5) 0.09
                       h
Claude current limits: 5-hour 97% | weekly 45% | read 2026-12-25 01:39 UTC (17:39 PST)
Opus 5.5 and Opus 5.6, time above 80% of 5-hour limit: high 1.41 h | max 0.41 h |
                       xhigh 1.79 h | recorded since 2026-12-10
Opus 5.5 and Opus 5.6, time above 50% of weekly limit: xhigh 1.99 h | recorded since
                       2026-12-10
Local CPU              1329.4806 core-h | now 39.9 busy | peak 63.2 | cap 50
CPU allocation         40 reserved (40 nice + 0 non-nice) | 50.0 available incl.
                       reserved
Local memory peak      173.13 GB | cap 500 GB
Project disk           262.89 GB | cap 600 GB
Codex use through      2026-12-17 16:40:41 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
                       iteration max

Phase                  Every page and program is being read again for clarity and
                       honesty, and disk use is being reduced (December 24).
Catalog                401 events = 9 original references + 2 additional comparisons +
                       390 catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
                       GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
                       rebuilt edition
W-phase windows        401/401 earthquakes checked | 393 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
                       event-wide searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Rule changes wait for the investigator's decisions
                       (Current_sticking_points.md). Each is prepared on its own
                       branch and worktree.
Questions for operator  1) New dot rule and agreement test for CS, agreement test only
                       for BP and MUSIC? 2) Ignore far CS dots of the best array too?
                       3) The new event-page layout and the rupture-speed rule? 4)
                       Strict or looser rule for supershear segments? 5) Image two
                       overlapping earthquakes together? | Current_sticking_points.md
Catalog images of December 11 published for all 401 earthquakes, with the new
                       stations, the core matching rule and the grades.
Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
                       stations with standard, double and triple limits. The limits in
                       use are long enough.
Next milestone         Read .status/HANDOFF.md. Then: score and publish the
                       whole-catalog test of the agreement test and the new dot rule
                       (.status/cattest), prepare the pending rule changes on their
                       branches, and make the catalog images again after the
                       investigator's decisions.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
                       15/20 s for BP, 13/17 s for MUSIC and 31/39 s for all three P
                       methods (fast/full). On one CPU Sumatra multi-CMT took 10/33 s
                       with one hour of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/2,826 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              810.05                 7,692
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-25 01:40 UTC
Active time            12.64 h, of which 3.83 h thinking (running commands not
            included)
Cost at API prices     $495.22 for 1294.0 million tokens (input 0.01 M, output 4.33 M,
            cache read 1269.46 M, cache write 20.21 M), at published prices
Commands run           4,063
5-hour limit           97% used now | highest 100% | 3.6 h above 80% since 2026-12-10
Weekly limit           45% used now | highest 89% | 2.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / xhigh              5.82            1.81             $250.01    1,972
opus-5-5 / high               4.05            1.13             $142.03    1,071
opus-5-6 / max                1.76            0.61              $58.17      349
opus-5-6 / xhigh              0.93            0.24              $45.02      262
haiku-5-5 / medium            0.09            0.04            no price       43

What Claude did (newest first)
2026-12-17  The status now gives UTC and local time, also for the reading of the
            Claude limits.
2026-12-17  Renamed the deconvolution "BP smearing removed", and added it to the
            figures of the latest earthquakes.
2026-12-17  Opened the project page with the six methods, and compared BP smearing
            removed with BP, MUSIC and CS on 2,379 arrays.
2026-12-14  Changed the BP dot rule one step at a time on 321 arrays: only the
            agreement test helps.
2026-12-14  Called the earthquakes by their established names, and drew faint
            coastlines and the epicenter on top on every map.
2026-12-14  Drew review pages for the dot rules on 321 arrays of 51 earthquakes, and
            compared CS and the deconvolution on 29 more arrays.
2026-12-11  Measured the clutter rule and the distance limits on the whole catalog,
            and prepared branches for the rule changes that wait for decisions.
2026-12-11  Tested the agreement test and a new dot rule for BP, MUSIC and CS on 2,379
            arrays: CS gets almost twice as many confirmed dots.
2026-12-11  Compared CS and the deconvolution on identical input, tested aftershocks
            instead of the ARF on 326 pairs, and three frequency bands on 40
            earthquakes.
2026-12-11  Finished the catalog images of December 11 for all 401 earthquakes, with
            rejected stations on the station maps and the deconvolution as a result in
            development.
2026-12-11  Repaired the upload of the new catalog images, which had stopped at 07:30,
            and the memory limit that restarted some earthquakes.
2026-12-11  Developed a deconvolution that takes the smearing of the array out of BP
            images, tested it on 156 known ruptures and 122 real arrays, and added it
            to the program.
2026-12-11  Started the recalculation of all catalog images with the new stations,
            matching rule and grades.
2026-12-11  Tested seven ways to match the P waves on 40 earthquakes, and put the
            investigator's proposal into the program.
2026-12-11  Changed the CPU rule so that jobs are started by measured use.
2026-12-11  Finished the images of all 401 earthquakes with the new stations for the
            paper statistics: 3,150 arrays instead of 1,640.
2026-12-11  Compared the W-phase magnitude with a fixed and a free source for all 401
            earthquakes, against the USGS W phase and the Global CMT.
2026-12-11  Drew the red oval (ARF at 25% of its peak) on the maps of all 395
            earthquakes, and changed the program, guides and review pages to match.
2026-12-11  Replaced the multi-CMT method in the program, calculated the 144
            earthquakes of M7.5 and larger, and published 130 solutions with grades.
2026-12-11  Drew 630 arrays again with two ARF contours, 50% and 25%, for review.
2026-12-11  Changed the combined results to arrays of grade A only, and explained the
            red oval (ARF) in the same way on every page.
2026-12-11  Wrote three new paper drafts for review, and found and corrected three
            errors in the published tests of the grades while checking every number.
2026-12-11  Added a rule that leaves out arrays whose image of one point is larger
            than the map, and corrected the multi-CMT results.
2026-12-11  Imaged the 25 earthquakes without a good array again with the new
            stations. 23 of them now have one.
2026-12-11  Rewrote 21 older test pages in plain language: one question, one answer,
            one figure and one table each.
2026-12-11  Put the grades for BP, MUSIC and CS into the program, with brighter time
            colors, and wrote pages on grades, combined arrays and timing.
2026-12-11  Compared one and two W-phase sources with multi-CMT for 386 earthquakes.
2026-12-11  Measured how soon each result is ready after an earthquake: first images
            after about 30 minutes for M7.
2026-12-10  Started a fresh download of all 401 earthquakes to test the time limits.
2026-12-10  Graded MUSIC and CS, rebuilt the multi-CMT method, and solved the
            station-spacing question on 16 earthquakes. All for review.
2026-12-10  Reduced the project on this computer from 481 to 223 GB.
2026-12-10  Put the two-pass W-phase method into the program and calculated all 401
            earthquakes again. Magnitudes off by more than 0.15 fell from 56 to 26.
2026-12-10  Tested 50, 100, 150 and 200 stations, longer periods and several sources
            for the W phase.
2026-12-10  Added a limit for cluttered BP maps, and drew 66 arrays to judge it.
2026-12-10  Tested 100 selected stations for the W phase. Magnitudes off by more than
            0.15 fell from 56 to 23 earthquakes.
2026-12-10  Wrote guides for Claude and Codex, and a starter guide with slides for a
            talk.
2026-12-10  Drafted a new layout for the event pages, with 13 earthquakes to review.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.

Catalog images of December 11 published for all 401 earthquakes, with the new
stations, the core matching rule and the grades.

Read .status/HANDOFF.md. Then: score and publish the whole-catalog test of the
agreement test and the new dot rule (.status/cattest), prepare the pending rule
changes on their branches, and make the catalog images again after the investigator's
decisions.

Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
stations with standard, double and triple limits. The limits in use are long enough.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-25 01:40:01 UTC | 2026-12-24 17:40:01 PST
Codex dollars, est.    $924.28 cumulative for 1379.3 M tokens | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50
                       h
Claude, at API prices  $495.16 cumulative for 1293.8 M tokens | since 2026-12-08 |
                       Opus 5.5 and Opus 5.6 | 43 replies without a known price are
                       left out
Claude time, est.      xhigh (Opus 5.5) 5.82 h | high (Opus 5.5) 4.05 h | max (Opus
                       5.6) 1.76 h | xhigh (Opus 5.6) 0.93 h | medium (Haiku 5.5) 0.09
                       h
Claude current limits: 5-hour 97% | weekly 45% | read 2026-12-25 01:39 UTC (17:39 PST)
Opus 5.5 and Opus 5.6, time above 80% of 5-hour limit: high 1.41 h | max 0.41 h |
                       xhigh 1.79 h | recorded since 2026-12-10
Opus 5.5 and Opus 5.6, time above 50% of weekly limit: xhigh 1.99 h | recorded since
                       2026-12-10
Local CPU              1329.4806 core-h | now 39.9 busy | peak 63.2 | cap 50
CPU allocation         40 reserved (40 nice + 0 non-nice) | 50.0 available incl.
                       reserved
Local memory peak      173.13 GB | cap 500 GB
Project disk           262.89 GB | cap 600 GB
Codex use through      2026-12-17 16:40:41 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
                       iteration max

Phase                  Every page and program is being read again for clarity and
                       honesty, and disk use is being reduced (December 24).
Catalog                401 events = 9 original references + 2 additional comparisons +
                       390 catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
                       GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
                       rebuilt edition
W-phase windows        401/401 earthquakes checked | 393 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
                       event-wide searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Rule changes wait for the investigator's decisions
                       (Current_sticking_points.md). Each is prepared on its own
                       branch and worktree.
Questions for operator  1) New dot rule and agreement test for CS, agreement test only
                       for BP and MUSIC? 2) Ignore far CS dots of the best array too?
                       3) The new event-page layout and the rupture-speed rule? 4)
                       Strict or looser rule for supershear segments? 5) Image two
                       overlapping earthquakes together? | Current_sticking_points.md
Catalog images of December 11 published for all 401 earthquakes, with the new
                       stations, the core matching rule and the grades.
Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
                       stations with standard, double and triple limits. The limits in
                       use are long enough.
Next milestone         Read .status/HANDOFF.md. Then: score and publish the
                       whole-catalog test of the agreement test and the new dot rule
                       (.status/cattest), prepare the pending rule changes on their
                       branches, and make the catalog images again after the
                       investigator's decisions.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
                       15/20 s for BP, 13/17 s for MUSIC and 31/39 s for all three P
                       methods (fast/full). On one CPU Sumatra multi-CMT took 10/33 s
                       with one hour of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/2,826 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              810.05                 7,692
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-25 01:40 UTC
Active time            12.64 h, of which 3.83 h thinking (running commands not
            included)
Cost at API prices     $495.22 for 1294.0 million tokens (input 0.01 M, output 4.33 M,
            cache read 1269.46 M, cache write 20.21 M), at published prices
Commands run           4,063
5-hour limit           97% used now | highest 100% | 3.6 h above 80% since 2026-12-10
Weekly limit           45% used now | highest 89% | 2.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / xhigh              5.82            1.81             $250.01    1,972
opus-5-5 / high               4.05            1.13             $142.03    1,071
opus-5-6 / max                1.76            0.61              $58.17      349
opus-5-6 / xhigh              0.93            0.24              $45.02      262
haiku-5-5 / medium            0.09            0.04            no price       43

What Claude did (newest first)
2026-12-17  The status now gives UTC and local time, also for the reading of the
            Claude limits.
2026-12-17  Renamed the deconvolution "BP smearing removed", and added it to the
            figures of the latest earthquakes.
2026-12-17  Opened the project page with the six methods, and compared BP smearing
            removed with BP, MUSIC and CS on 2,379 arrays.
2026-12-14  Changed the BP dot rule one step at a time on 321 arrays: only the
            agreement test helps.
2026-12-14  Called the earthquakes by their established names, and drew faint
            coastlines and the epicenter on top on every map.
2026-12-14  Drew review pages for the dot rules on 321 arrays of 51 earthquakes, and
            compared CS and the deconvolution on 29 more arrays.
2026-12-11  Measured the clutter rule and the distance limits on the whole catalog,
            and prepared branches for the rule changes that wait for decisions.
2026-12-11  Tested the agreement test and a new dot rule for BP, MUSIC and CS on 2,379
            arrays: CS gets almost twice as many confirmed dots.
2026-12-11  Compared CS and the deconvolution on identical input, tested aftershocks
            instead of the ARF on 326 pairs, and three frequency bands on 40
            earthquakes.
2026-12-11  Finished the catalog images of December 11 for all 401 earthquakes, with
            rejected stations on the station maps and the deconvolution as a result in
            development.
2026-12-11  Repaired the upload of the new catalog images, which had stopped at 07:30,
            and the memory limit that restarted some earthquakes.
2026-12-11  Developed a deconvolution that takes the smearing of the array out of BP
            images, tested it on 156 known ruptures and 122 real arrays, and added it
            to the program.
2026-12-11  Started the recalculation of all catalog images with the new stations,
            matching rule and grades.
2026-12-11  Tested seven ways to match the P waves on 40 earthquakes, and put the
            investigator's proposal into the program.
2026-12-11  Changed the CPU rule so that jobs are started by measured use.
2026-12-11  Finished the images of all 401 earthquakes with the new stations for the
            paper statistics: 3,150 arrays instead of 1,640.
2026-12-11  Compared the W-phase magnitude with a fixed and a free source for all 401
            earthquakes, against the USGS W phase and the Global CMT.
2026-12-11  Drew the red oval (ARF at 25% of its peak) on the maps of all 395
            earthquakes, and changed the program, guides and review pages to match.
2026-12-11  Replaced the multi-CMT method in the program, calculated the 144
            earthquakes of M7.5 and larger, and published 130 solutions with grades.
2026-12-11  Drew 630 arrays again with two ARF contours, 50% and 25%, for review.
2026-12-11  Changed the combined results to arrays of grade A only, and explained the
            red oval (ARF) in the same way on every page.
2026-12-11  Wrote three new paper drafts for review, and found and corrected three
            errors in the published tests of the grades while checking every number.
2026-12-11  Added a rule that leaves out arrays whose image of one point is larger
            than the map, and corrected the multi-CMT results.
2026-12-11  Imaged the 25 earthquakes without a good array again with the new
            stations. 23 of them now have one.
2026-12-11  Rewrote 21 older test pages in plain language: one question, one answer,
            one figure and one table each.
2026-12-11  Put the grades for BP, MUSIC and CS into the program, with brighter time
            colors, and wrote pages on grades, combined arrays and timing.
2026-12-11  Compared one and two W-phase sources with multi-CMT for 386 earthquakes.
2026-12-11  Measured how soon each result is ready after an earthquake: first images
            after about 30 minutes for M7.
2026-12-10  Started a fresh download of all 401 earthquakes to test the time limits.
2026-12-10  Graded MUSIC and CS, rebuilt the multi-CMT method, and solved the
            station-spacing question on 16 earthquakes. All for review.
2026-12-10  Reduced the project on this computer from 481 to 223 GB.
2026-12-10  Put the two-pass W-phase method into the program and calculated all 401
            earthquakes again. Magnitudes off by more than 0.15 fell from 56 to 26.
2026-12-10  Tested 50, 100, 150 and 200 stations, longer periods and several sources
            for the W phase.
2026-12-10  Added a limit for cluttered BP maps, and drew 66 arrays to judge it.
2026-12-10  Tested 100 selected stations for the W phase. Magnitudes off by more than
            0.15 fell from 56 to 23 earthquakes.
2026-12-10  Wrote guides for Claude and Codex, and a starter guide with slides for a
            talk.
2026-12-10  Drafted a new layout for the event pages, with 13 earthquakes to review.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.

Catalog images of December 11 published for all 401 earthquakes, with the new
stations, the core matching rule and the grades.

Read .status/HANDOFF.md. Then: score and publish the whole-catalog test of the
agreement test and the new dot rule (.status/cattest), prepare the pending rule
changes on their branches, and make the catalog images again after the investigator's
decisions.

Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
stations with standard, double and triple limits. The limits in use are long enough.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

Every matched search verified the EarthScope control first. The per-transfer limits,
global stall and 280 s whole-search budget were all scaled together. Correcting the
Spanish archive added 59 stations to the frozen four-minute control.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-25 01:40:01 UTC | 2026-12-24 17:40:01 PST
Codex dollars, est.    $924.28 cumulative for 1379.3 M tokens | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50
                       h
Claude, at API prices  $495.16 cumulative for 1293.8 M tokens | since 2026-12-08 |
                       Opus 5.5 and Opus 5.6 | 43 replies without a known price are
                       left out
Claude time, est.      xhigh (Opus 5.5) 5.82 h | high (Opus 5.5) 4.05 h | max (Opus
                       5.6) 1.76 h | xhigh (Opus 5.6) 0.93 h | medium (Haiku 5.5) 0.09
                       h
Claude current limits: 5-hour 97% | weekly 45% | read 2026-12-25 01:39 UTC (17:39 PST)
Opus 5.5 and Opus 5.6, time above 80% of 5-hour limit: high 1.41 h | max 0.41 h |
                       xhigh 1.79 h | recorded since 2026-12-10
Opus 5.5 and Opus 5.6, time above 50% of weekly limit: xhigh 1.99 h | recorded since
                       2026-12-10
Local CPU              1329.4806 core-h | now 39.9 busy | peak 63.2 | cap 50
CPU allocation         40 reserved (40 nice + 0 non-nice) | 50.0 available incl.
                       reserved
Local memory peak      173.13 GB | cap 500 GB
Project disk           262.89 GB | cap 600 GB
Codex use through      2026-12-17 16:40:41 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
                       iteration max

Phase                  Every page and program is being read again for clarity and
                       honesty, and disk use is being reduced (December 24).
Catalog                401 events = 9 original references + 2 additional comparisons +
                       390 catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
                       GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
                       rebuilt edition
W-phase windows        401/401 earthquakes checked | 393 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
                       event-wide searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Rule changes wait for the investigator's decisions
                       (Current_sticking_points.md). Each is prepared on its own
                       branch and worktree.
Questions for operator  1) New dot rule and agreement test for CS, agreement test only
                       for BP and MUSIC? 2) Ignore far CS dots of the best array too?
                       3) The new event-page layout and the rupture-speed rule? 4)
                       Strict or looser rule for supershear segments? 5) Image two
                       overlapping earthquakes together? | Current_sticking_points.md
Catalog images of December 11 published for all 401 earthquakes, with the new
                       stations, the core matching rule and the grades.
Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
                       stations with standard, double and triple limits. The limits in
                       use are long enough.
Next milestone         Read .status/HANDOFF.md. Then: score and publish the
                       whole-catalog test of the agreement test and the new dot rule
                       (.status/cattest), prepare the pending rule changes on their
                       branches, and make the catalog images again after the
                       investigator's decisions.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
                       15/20 s for BP, 13/17 s for MUSIC and 31/39 s for all three P
                       methods (fast/full). On one CPU Sumatra multi-CMT took 10/33 s
                       with one hour of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/2,826 arrays compared at N=1, 2 and 3.

WORK BY CODEX (Astra 6.2, OpenAI)

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    27.24              810.05                 7,692
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

WORK BY CLAUDE (Claude Code, Anthropic)

Period                 2026-12-08 18:11 UTC to 2026-12-25 01:40 UTC
Active time            12.64 h, of which 3.83 h thinking (running commands not
            included)
Cost at API prices     $495.22 for 1294.0 million tokens (input 0.01 M, output 4.33 M,
            cache read 1269.46 M, cache write 20.21 M), at published prices
Commands run           4,063
5-hour limit           97% used now | highest 100% | 3.6 h above 80% since 2026-12-10
Weekly limit           45% used now | highest 89% | 2.0 h above 50% since 2026-12-10

Model and effort      Active hours  Thinking hours  Cost at API prices  Replies
opus-5-5 / xhigh              5.82            1.81             $250.01    1,972
opus-5-5 / high               4.05            1.13             $142.03    1,071
opus-5-6 / max                1.76            0.61              $58.17      349
opus-5-6 / xhigh              0.93            0.24              $45.02      262
haiku-5-5 / medium            0.09            0.04            no price       43

What Claude did (newest first)
2026-12-17  The status now gives UTC and local time, also for the reading of the
            Claude limits.
2026-12-17  Renamed the deconvolution "BP smearing removed", and added it to the
            figures of the latest earthquakes.
2026-12-17  Opened the project page with the six methods, and compared BP smearing
            removed with BP, MUSIC and CS on 2,379 arrays.
2026-12-14  Changed the BP dot rule one step at a time on 321 arrays: only the
            agreement test helps.
2026-12-14  Called the earthquakes by their established names, and drew faint
            coastlines and the epicenter on top on every map.
2026-12-14  Drew review pages for the dot rules on 321 arrays of 51 earthquakes, and
            compared CS and the deconvolution on 29 more arrays.
2026-12-11  Measured the clutter rule and the distance limits on the whole catalog,
            and prepared branches for the rule changes that wait for decisions.
2026-12-11  Tested the agreement test and a new dot rule for BP, MUSIC and CS on 2,379
            arrays: CS gets almost twice as many confirmed dots.
2026-12-11  Compared CS and the deconvolution on identical input, tested aftershocks
            instead of the ARF on 326 pairs, and three frequency bands on 40
            earthquakes.
2026-12-11  Finished the catalog images of December 11 for all 401 earthquakes, with
            rejected stations on the station maps and the deconvolution as a result in
            development.
2026-12-11  Repaired the upload of the new catalog images, which had stopped at 07:30,
            and the memory limit that restarted some earthquakes.
2026-12-11  Developed a deconvolution that takes the smearing of the array out of BP
            images, tested it on 156 known ruptures and 122 real arrays, and added it
            to the program.
2026-12-11  Started the recalculation of all catalog images with the new stations,
            matching rule and grades.
2026-12-11  Tested seven ways to match the P waves on 40 earthquakes, and put the
            investigator's proposal into the program.
2026-12-11  Changed the CPU rule so that jobs are started by measured use.
2026-12-11  Finished the images of all 401 earthquakes with the new stations for the
            paper statistics: 3,150 arrays instead of 1,640.
2026-12-11  Compared the W-phase magnitude with a fixed and a free source for all 401
            earthquakes, against the USGS W phase and the Global CMT.
2026-12-11  Drew the red oval (ARF at 25% of its peak) on the maps of all 395
            earthquakes, and changed the program, guides and review pages to match.
2026-12-11  Replaced the multi-CMT method in the program, calculated the 144
            earthquakes of M7.5 and larger, and published 130 solutions with grades.
2026-12-11  Drew 630 arrays again with two ARF contours, 50% and 25%, for review.
2026-12-11  Changed the combined results to arrays of grade A only, and explained the
            red oval (ARF) in the same way on every page.
2026-12-11  Wrote three new paper drafts for review, and found and corrected three
            errors in the published tests of the grades while checking every number.
2026-12-11  Added a rule that leaves out arrays whose image of one point is larger
            than the map, and corrected the multi-CMT results.
2026-12-11  Imaged the 25 earthquakes without a good array again with the new
            stations. 23 of them now have one.
2026-12-11  Rewrote 21 older test pages in plain language: one question, one answer,
            one figure and one table each.
2026-12-11  Put the grades for BP, MUSIC and CS into the program, with brighter time
            colors, and wrote pages on grades, combined arrays and timing.
2026-12-11  Compared one and two W-phase sources with multi-CMT for 386 earthquakes.
2026-12-11  Measured how soon each result is ready after an earthquake: first images
            after about 30 minutes for M7.
2026-12-10  Started a fresh download of all 401 earthquakes to test the time limits.
2026-12-10  Graded MUSIC and CS, rebuilt the multi-CMT method, and solved the
            station-spacing question on 16 earthquakes. All for review.
2026-12-10  Reduced the project on this computer from 481 to 223 GB.
2026-12-10  Put the two-pass W-phase method into the program and calculated all 401
            earthquakes again. Magnitudes off by more than 0.15 fell from 56 to 26.
2026-12-10  Tested 50, 100, 150 and 200 stations, longer periods and several sources
            for the W phase.
2026-12-10  Added a limit for cluttered BP maps, and drew 66 arrays to judge it.
2026-12-10  Tested 100 selected stations for the W phase. Magnitudes off by more than
            0.15 fell from 56 to 23 earthquakes.
2026-12-10  Wrote guides for Claude and Codex, and a starter guide with slides for a
            talk.
2026-12-10  Drafted a new layout for the event pages, with 13 earthquakes to review.
2026-12-10  Removed the first person from every page and bare links to tables from the
            guides.
2026-12-10  Tested second arrays made from rejected stations on six earthquakes.
2026-12-10  Rewrote the guides in plain language and added EarthScope sign-in to the
            download program.
2026-12-10  Published new images of the 2021 Chignik earthquake, with 13 arrays
            instead of 4.
2026-12-10  Downloaded 373 earthquakes again. All 401 now have a finished search.
            Usable station records rose from 489,259 to 581,570.
2026-12-10  Fixed the slow instrument responses at the California data centers and the
            empty replies from AusPass.
2026-12-09  Added a table of download statistics to all 401 earthquake pages.
2026-12-09  Repeated the weekly test of time limits and added a count of missing
            stations for every imaged array.
2026-12-09  Downloaded 202 earthquakes again that had run out of time.
2026-12-09  Rewrote the download rules and tested them on eight earthquakes: 13,064
            stations received instead of 2,730.
2026-12-08  Found why 4,046 of 5,726 stations were never requested for the 2021
            Chignik earthquake.

Catalog images of December 11 published for all 401 earthquakes, with the new
stations, the core matching rule and the grades.

Read .status/HANDOFF.md. Then: score and publish the whole-catalog test of the
agreement test and the new dot rule (.status/cattest), prepare the pending rule
changes on their branches, and make the catalog images again after the investigator's
decisions.

Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
stations with standard, double and triple limits. The limits in use are long enough.

Six reference earthquakes have figures for ordinary P, station-dependent travel times,
a constant spatial translation and a map of local shifts, with independent location
errors.

Every matched search verified the EarthScope control first. The per-transfer limits,
global stall and 280 s whole-search budget were all scaled together. Correcting the
Spanish archive added 59 stations to the frozen four-minute control.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

Latest weekly test of download limits (December 4-6): 5,545, 5,548 and 5,548 of 5,664
stations with standard, double and triple limits. The limits in use are long enough.

Three calibration earthquakes were within 100 km for 20 of 28 in Europe, 12 of 21 in
North America when each Tohoku BP location was withheld.

Every event on the station-treatment page now has the six BP/MUSIC comparisons. BP
uses N=3. W-phase Mw is listed to two decimals on the event pages.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
