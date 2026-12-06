# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-06 01:00:00 UTC
AI dollars, estimated  $673.29 cumulative | cap $1000
AI time, estimated     max/standard 20.69 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              354.0413 core-h | now 1.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           344.34 GB | cap 500 GB
AI estimate through    2026-12-06 00:59:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full-preset catalog and reference comparisons published and
    verified.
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
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Developing the requested station, map, rupture-velocity and W-phase comparisons for
                       investigator review.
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
max/standard                    20.69              559.06                 5,097
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-06 01:00:00 UTC
AI dollars, estimated  $673.29 cumulative | cap $1000
AI time, estimated     max/standard 20.69 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              354.0413 core-h | now 1.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           344.34 GB | cap 500 GB
AI estimate through    2026-12-06 00:59:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full-preset catalog and reference comparisons published and
    verified.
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
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Developing the requested station, map, rupture-velocity and W-phase comparisons for
                       investigator review.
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
max/standard                    20.69              559.06                 5,097
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing the requested station, map, rupture-velocity and W-phase comparisons for
investigator review.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The two catalogs cover 401 earthquakes. Both image 395 on 1,838 arrays. Six
earthquakes have too few usable P records.

The archived source calculations support a slowness correction on 17 arrays from 11
mainshocks. BP, MUSIC and CS share the accepted P records. Four-way comparisons on six
earthquakes add locally computed long-period centroid tensors.

All 1,838 BP station lists match the first-P gallery. Its first section collects
arrays with uncertain early alignments. The six reference events include maps,
seismograms and individual method results.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-06 01:00:00 UTC
AI dollars, estimated  $673.29 cumulative | cap $1000
AI time, estimated     max/standard 20.69 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              354.0413 core-h | now 1.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           344.34 GB | cap 500 GB
AI estimate through    2026-12-06 00:59:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full-preset catalog and reference comparisons published and
    verified.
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
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Developing the requested station, map, rupture-velocity and W-phase comparisons for
                       investigator review.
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
max/standard                    20.69              559.06                 5,097
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing the requested station, map, rupture-velocity and W-phase comparisons for
investigator review.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The two catalogs cover 401 earthquakes. Both image 395 on 1,838 arrays. Six
earthquakes have too few usable P records.

The archived source calculations support a slowness correction on 17 arrays from 11
mainshocks. BP, MUSIC and CS share the accepted P records. Four-way comparisons on six
earthquakes add locally computed long-period centroid tensors.

All 1,838 BP station lists match the first-P gallery. Its first section collects
arrays with uncertain early alignments. The six reference events include maps,
seismograms and individual method results.

Reconciled 1,838 standalone BP movies and 7,352 comparison and individual method
movies. All matched movie panels were decoded and checked for BP, MUSIC, CS order.

Checked 8,117 standalone and 14,704 matched catalog figure PDFs, the event print
pages, all 401 travel-time assessments and all 156,084 first-P station identities.

Reference validation covered 445 date-labeled figure PDFs, 51 decoded movies and six
four-way event comparisons. All 789 external Markdown destinations were checked.
Original waveform providers without live replies are identified by archived data
receipts.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-06 01:00:00 UTC
AI dollars, estimated  $673.29 cumulative | cap $1000
AI time, estimated     max/standard 20.69 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              354.0413 core-h | now 1.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           344.34 GB | cap 500 GB
AI estimate through    2026-12-06 00:59:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full-preset catalog and reference comparisons published and
    verified.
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
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     The catalog remains available. The investigator will select
                       scientific changes from the dated Working Decisions page.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Developing the requested station, map, rupture-velocity and W-phase comparisons for
                       investigator review.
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
max/standard                    20.69              559.06                 5,097
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Developing the requested station, map, rupture-velocity and W-phase comparisons for
investigator review.

Publish measured alternatives and example figures on Working_Decisions.md before
replacing catalog-wide results.

The two catalogs cover 401 earthquakes. Both image 395 on 1,838 arrays. Six
earthquakes have too few usable P records.

The archived source calculations support a slowness correction on 17 arrays from 11
mainshocks. BP, MUSIC and CS share the accepted P records. Four-way comparisons on six
earthquakes add locally computed long-period centroid tensors.

All 1,838 BP station lists match the first-P gallery. Its first section collects
arrays with uncertain early alignments. The six reference events include maps,
seismograms and individual method results.

Reconciled 1,838 standalone BP movies and 7,352 comparison and individual method
movies. All matched movie panels were decoded and checked for BP, MUSIC, CS order.

Checked 8,117 standalone and 14,704 matched catalog figure PDFs, the event print
pages, all 401 travel-time assessments and all 156,084 first-P station identities.

Reference validation covered 445 date-labeled figure PDFs, 51 decoded movies and six
four-way event comparisons. All 789 external Markdown destinations were checked.
Original waveform providers without live replies are identified by archived data
receipts.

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
