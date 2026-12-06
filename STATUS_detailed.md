# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 01:40:00 UTC
AI dollars, estimated  $695.81 cumulative | cap $1000
AI time, estimated     max/standard 21.34 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              356.4277 core-h | now 5.3 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           348.09 GB | cap 500 GB
AI estimate through    2026-12-06 01:39:50 UTC | unpriced or missing 0
Active worker groups   7 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Testing station coverage, rupture-track and W-phase choices for
                       investigator review. The existing full catalog is published.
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
W-phase windows        142/401 earthquakes checked | 135 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  The late time color and the weak-array flag await investigator
                       review on Working_Decisions.md. | Current_sticking_points.md
The dated investigator review is published in Working_Decisions.md.
395 of 401 earthquakes imaged on 1,838 arrays. All six insufficient cases have public
                       outcome pages. Catalog figures, movies and print copies match the
                       verified local results.
Next milestone         Publish measured alternatives and example figures on
                       Working_Decisions.md before replacing catalog-wide results.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    21.34              581.59                 5,328
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 01:40:00 UTC
AI dollars, estimated  $695.81 cumulative | cap $1000
AI time, estimated     max/standard 21.34 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              356.4277 core-h | now 5.3 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           348.09 GB | cap 500 GB
AI estimate through    2026-12-06 01:39:50 UTC | unpriced or missing 0
Active worker groups   7 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Testing station coverage, rupture-track and W-phase choices for
                       investigator review. The existing full catalog is published.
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
W-phase windows        142/401 earthquakes checked | 135 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  The late time color and the weak-array flag await investigator
                       review on Working_Decisions.md. | Current_sticking_points.md
The dated investigator review is published in Working_Decisions.md.
395 of 401 earthquakes imaged on 1,838 arrays. All six insufficient cases have public
                       outcome pages. Catalog figures, movies and print copies match the
                       verified local results.
Next milestone         Publish measured alternatives and example figures on
                       Working_Decisions.md before replacing catalog-wide results.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    21.34              581.59                 5,328
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

The dated investigator review is published in Working_Decisions.md.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The previous full P-wave catalog is online. The current review compares independent
station halves, polarity and distance cuts, array weights and W-phase estimates at 20,
30 and 45 minutes.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 01:40:00 UTC
AI dollars, estimated  $695.81 cumulative | cap $1000
AI time, estimated     max/standard 21.34 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              356.4277 core-h | now 5.3 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           348.09 GB | cap 500 GB
AI estimate through    2026-12-06 01:39:50 UTC | unpriced or missing 0
Active worker groups   7 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Testing station coverage, rupture-track and W-phase choices for
                       investigator review. The existing full catalog is published.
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
W-phase windows        142/401 earthquakes checked | 135 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  The late time color and the weak-array flag await investigator
                       review on Working_Decisions.md. | Current_sticking_points.md
The dated investigator review is published in Working_Decisions.md.
395 of 401 earthquakes imaged on 1,838 arrays. All six insufficient cases have public
                       outcome pages. Catalog figures, movies and print copies match the
                       verified local results.
Next milestone         Publish measured alternatives and example figures on
                       Working_Decisions.md before replacing catalog-wide results.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    21.34              581.59                 5,328
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

The dated investigator review is published in Working_Decisions.md.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The previous full P-wave catalog is online. The current review compares independent
station halves, polarity and distance cuts, array weights and W-phase estimates at 20,
30 and 45 minutes.

Read Working_Decisions.md for the dated comparisons, including the Denali Pacific
flag. W-phase estimates are single-centroid fits to three-component records truncated
before response removal. Count completed windows and archive failures separately.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 01:40:00 UTC
AI dollars, estimated  $695.81 cumulative | cap $1000
AI time, estimated     max/standard 21.34 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              356.4277 core-h | now 5.3 busy | peak 50.9 | cap 50
CPU allocation         7 reserved (7 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           348.09 GB | cap 500 GB
AI estimate through    2026-12-06 01:39:50 UTC | unpriced or missing 0
Active worker groups   7 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Testing station coverage, rupture-track and W-phase choices for
                       investigator review. The existing full catalog is published.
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
W-phase windows        142/401 earthquakes checked | 135 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  The late time color and the weak-array flag await investigator
                       review on Working_Decisions.md. | Current_sticking_points.md
The dated investigator review is published in Working_Decisions.md.
395 of 401 earthquakes imaged on 1,838 arrays. All six insufficient cases have public
                       outcome pages. Catalog figures, movies and print copies match the
                       verified local results.
Next milestone         Publish measured alternatives and example figures on
                       Working_Decisions.md before replacing catalog-wide results.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    21.34              581.59                 5,328
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

The dated investigator review is published in Working_Decisions.md.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The previous full P-wave catalog is online. The current review compares independent
station halves, polarity and distance cuts, array weights and W-phase estimates at 20,
30 and 45 minutes.

Read Working_Decisions.md for the dated comparisons, including the Denali Pacific
flag. W-phase estimates are single-centroid fits to three-component records truncated
before response removal. Count completed windows and archive failures separately.

The Wharton marks at the lower distance limit represented times accepted by all three
methods. The CS coordinates in the original figure span −59 to +88 km along 315°. The
timing strip is now above the plot, with its own label. The colorbars belong to the
upper maps.

The previous-day waveform map uses both federators, the global queue and a known
EarthScope minute. The 2026-12-03 probe confirmed 4,724 distinct network/station pairs
from 8,793 offered. The map draws 2,000 stations with 50 km display spacing. Only the
plotting roster is thinned at 50 km.

The public cost estimate is reconstructed from recorded response tokens, cache usage,
model and service tier. The active AI hours exclude tool waits. Each reporting tick
shows dollars and hours by reasoning level and speed.

The movie review found two superseded reduced-damping files for Wenchuan and Illapel.
The option pages now point to the full station sets and give the measured effect of
damping. All catalog comparison movies are also checked for the printed BP, MUSIC and
CS headings in the requested order.

The Gorkha ordinary-time and corrected MUSIC panels use 361 identical European
stations. Validation uses four published BP locations on 362 European stations. The
held-out median distances are 21.7478 and 11.7759 km. The correction leaves the
mainshock onset unconstrained.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
