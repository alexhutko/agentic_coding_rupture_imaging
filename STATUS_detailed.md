# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-05 02:50:00 UTC
AI dollars, estimated  $661.64 cumulative | cap $1000
AI time, estimated     max/standard 20.29 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              353.7127 core-h | now 4.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           340.75 GB | cap 500 GB
AI estimate through    2026-12-05 02:49:58 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Matched catalog imaging complete. Verifying the BP archive,
    first-P
                       sections and GitHub release.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No investigator decision is pending. The completed local images
    are
                       being checked and transferred to GitHub.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All 401 catalog earthquakes have finished both full-preset calculations. Verifying
    archived
                       station corrections, movie panels and publication on GitHub.
Standalone BP and matched BP, MUSIC and CS imaged 395 events. Six have too few usable
                       archived P seismograms. The six reference comparisons and eight
                       long-period inversions have been released.
Next milestone         Finish the nearby-earthquake location checks, verify both
    uploaded
                       catalogs against the local movies, figures and station lists, and
                       publish the two first-P review volumes.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    20.29              547.42                 4,996
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-05 02:50:00 UTC
AI dollars, estimated  $661.64 cumulative | cap $1000
AI time, estimated     max/standard 20.29 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              353.7127 core-h | now 4.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           340.75 GB | cap 500 GB
AI estimate through    2026-12-05 02:49:58 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Matched catalog imaging complete. Verifying the BP archive,
    first-P
                       sections and GitHub release.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No investigator decision is pending. The completed local images
    are
                       being checked and transferred to GitHub.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All 401 catalog earthquakes have finished both full-preset calculations. Verifying
    archived
                       station corrections, movie panels and publication on GitHub.
Standalone BP and matched BP, MUSIC and CS imaged 395 events. Six have too few usable
                       archived P seismograms. The six reference comparisons and eight
                       long-period inversions have been released.
Next milestone         Finish the nearby-earthquake location checks, verify both
    uploaded
                       catalogs against the local movies, figures and station lists, and
                       publish the two first-P review volumes.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    20.29              547.42                 4,996
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 401 catalog earthquakes have finished both full-preset calculations. Verifying
archived station corrections, movie panels and publication on GitHub.

Finish the nearby-earthquake location checks, verify both uploaded catalogs against
the local movies, figures and station lists, and publish the two first-P review
volumes.

Standalone BP and matched BP, MUSIC and CS each produced images for 395 of 401 catalog
earthquakes. Six earthquakes had too few usable P records in the archive.

The station identities in all 1,838 standalone BP arrays agree with those in the
alignment review. The two first-P volumes distinguish the accepted records from
experiments that change the correlation window.

Six earthquakes have comparisons with an independent W-phase or long-period multi-CMT
inversion. The four methods use the same event coordinates, and the P methods use the
same accepted stations in common-band comparisons.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-05 02:50:00 UTC
AI dollars, estimated  $661.64 cumulative | cap $1000
AI time, estimated     max/standard 20.29 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              353.7127 core-h | now 4.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           340.75 GB | cap 500 GB
AI estimate through    2026-12-05 02:49:58 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Matched catalog imaging complete. Verifying the BP archive,
    first-P
                       sections and GitHub release.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No investigator decision is pending. The completed local images
    are
                       being checked and transferred to GitHub.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All 401 catalog earthquakes have finished both full-preset calculations. Verifying
    archived
                       station corrections, movie panels and publication on GitHub.
Standalone BP and matched BP, MUSIC and CS imaged 395 events. Six have too few usable
                       archived P seismograms. The six reference comparisons and eight
                       long-period inversions have been released.
Next milestone         Finish the nearby-earthquake location checks, verify both
    uploaded
                       catalogs against the local movies, figures and station lists, and
                       publish the two first-P review volumes.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    20.29              547.42                 4,996
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 401 catalog earthquakes have finished both full-preset calculations. Verifying
archived station corrections, movie panels and publication on GitHub.

Finish the nearby-earthquake location checks, verify both uploaded catalogs against
the local movies, figures and station lists, and publish the two first-P review
volumes.

Standalone BP and matched BP, MUSIC and CS each produced images for 395 of 401 catalog
earthquakes. Six earthquakes had too few usable P records in the archive.

The station identities in all 1,838 standalone BP arrays agree with those in the
alignment review. The two first-P volumes distinguish the accepted records from
experiments that change the correlation window.

Six earthquakes have comparisons with an independent W-phase or long-period multi-CMT
inversion. The four methods use the same event coordinates, and the P methods use the
same accepted stations in common-band comparisons.

The former Wenchuan Alaska panels used different distance origins, frequencies and
station sets. In the revised lower-band experiment BP, MUSIC and CS yielded 2.89,
2.65, and 2.69 km/s over the same 51 times.

The displaced Gorkha mainshock lobe is present in the recorded results. Ordinary times
give a position within 1 km of the epicenter at origin; the transferred correction
puts it 27 km away. The four independent calibration events have median errors of 21.8
and 11.8 km.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-05 02:50:00 UTC
AI dollars, estimated  $661.64 cumulative | cap $1000
AI time, estimated     max/standard 20.29 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              353.7127 core-h | now 4.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           340.75 GB | cap 500 GB
AI estimate through    2026-12-05 02:49:58 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Matched catalog imaging complete. Verifying the BP archive,
    first-P
                       sections and GitHub release.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,117 figures | 1,838 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No investigator decision is pending. The completed local images
    are
                       being checked and transferred to GitHub.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All 401 catalog earthquakes have finished both full-preset calculations. Verifying
    archived
                       station corrections, movie panels and publication on GitHub.
Standalone BP and matched BP, MUSIC and CS imaged 395 events. Six have too few usable
                       archived P seismograms. The six reference comparisons and eight
                       long-period inversions have been released.
Next milestone         Finish the nearby-earthquake location checks, verify both
    uploaded
                       catalogs against the local movies, figures and station lists, and
                       publish the two first-P review volumes.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    20.29              547.42                 4,996
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 401 catalog earthquakes have finished both full-preset calculations. Verifying
archived station corrections, movie panels and publication on GitHub.

Finish the nearby-earthquake location checks, verify both uploaded catalogs against
the local movies, figures and station lists, and publish the two first-P review
volumes.

Standalone BP and matched BP, MUSIC and CS each produced images for 395 of 401 catalog
earthquakes. Six earthquakes had too few usable P records in the archive.

The station identities in all 1,838 standalone BP arrays agree with those in the
alignment review. The two first-P volumes distinguish the accepted records from
experiments that change the correlation window.

Six earthquakes have comparisons with an independent W-phase or long-period multi-CMT
inversion. The four methods use the same event coordinates, and the P methods use the
same accepted stations in common-band comparisons.

The former Wenchuan Alaska panels used different distance origins, frequencies and
station sets. In the revised lower-band experiment BP, MUSIC and CS yielded 2.89,
2.65, and 2.69 km/s over the same 51 times.

The displaced Gorkha mainshock lobe is present in the recorded results. Ordinary times
give a position within 1 km of the epicenter at origin; the transferred correction
puts it 27 km away. The four independent calibration events have median errors of 21.8
and 11.8 km.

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
