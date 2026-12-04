# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 19:30:00 UTC
AI dollars, estimated  $515.01 cumulative | cap $1000
AI time, estimated     max/standard 15.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              250.1166 core-h | now 4.5 busy | peak 50.9 | cap 50
CPU allocation         9 reserved (9 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           313.96 GB | cap 500 GB
AI estimate through    2026-12-04 19:29:54 UTC | unpriced or missing 0
Active worker groups   9 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Production paused. Revising station selection, source imaging
                       comparisons and figures.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Fast 401/401 | full 7/401 event outcomes
Paired BP and MUSIC     Fast 401/401 event outcomes | full 401/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Investigator requested code changes and comparison validation
    before
                       the catalog restarts.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All old catalog workers have been stopped. The comparison defaults and plotting routines
    are
                       being revised.
Eight long-period moment inversions and six four-method comparisons have measured
    station
                       tests, source mechanisms and one-second movies.
Next milestone         Compare the six reference earthquakes and method controls using
    the
                       retained records, inspect the maps and movies, then run the
    401-event
                       catalog at full resolution.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    15.63              400.79                 3,473
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-04 19:30:00 UTC
AI dollars, estimated  $515.01 cumulative | cap $1000
AI time, estimated     max/standard 15.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              250.1166 core-h | now 4.5 busy | peak 50.9 | cap 50
CPU allocation         9 reserved (9 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           313.96 GB | cap 500 GB
AI estimate through    2026-12-04 19:29:54 UTC | unpriced or missing 0
Active worker groups   9 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Production paused. Revising station selection, source imaging
                       comparisons and figures.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Fast 401/401 | full 7/401 event outcomes
Paired BP and MUSIC     Fast 401/401 event outcomes | full 401/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Investigator requested code changes and comparison validation
    before
                       the catalog restarts.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All old catalog workers have been stopped. The comparison defaults and plotting routines
    are
                       being revised.
Eight long-period moment inversions and six four-method comparisons have measured
    station
                       tests, source mechanisms and one-second movies.
Next milestone         Compare the six reference earthquakes and method controls using
    the
                       retained records, inspect the maps and movies, then run the
    401-event
                       catalog at full resolution.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    15.63              400.79                 3,473
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All old catalog workers have been stopped. The comparison defaults and plotting
routines are being revised.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Both BP/MUSIC catalog passes finished. The new BP, MUSIC and CS pass uses the same
first-P seismograms within an array. The reference study also compares method-specific
bands on the same geographic grid.

The four-method results cover six earthquakes and twelve P arrays. Eight earthquakes
have independent long-period predictions. Source maps and movies now show the fitted
focal mechanisms.

Each method guide opens with the original papers, code provenance, measured fast/full
compute time and the length of record required. Wide historical P searches took about
five minutes to download.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 19:30:00 UTC
AI dollars, estimated  $515.01 cumulative | cap $1000
AI time, estimated     max/standard 15.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              250.1166 core-h | now 4.5 busy | peak 50.9 | cap 50
CPU allocation         9 reserved (9 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           313.96 GB | cap 500 GB
AI estimate through    2026-12-04 19:29:54 UTC | unpriced or missing 0
Active worker groups   9 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Production paused. Revising station selection, source imaging
                       comparisons and figures.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Fast 401/401 | full 7/401 event outcomes
Paired BP and MUSIC     Fast 401/401 event outcomes | full 401/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Investigator requested code changes and comparison validation
    before
                       the catalog restarts.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All old catalog workers have been stopped. The comparison defaults and plotting routines
    are
                       being revised.
Eight long-period moment inversions and six four-method comparisons have measured
    station
                       tests, source mechanisms and one-second movies.
Next milestone         Compare the six reference earthquakes and method controls using
    the
                       retained records, inspect the maps and movies, then run the
    401-event
                       catalog at full resolution.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    15.63              400.79                 3,473
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All old catalog workers have been stopped. The comparison defaults and plotting
routines are being revised.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Both BP/MUSIC catalog passes finished. The new BP, MUSIC and CS pass uses the same
first-P seismograms within an array. The reference study also compares method-specific
bands on the same geographic grid.

The four-method results cover six earthquakes and twelve P arrays. Eight earthquakes
have independent long-period predictions. Source maps and movies now show the fitted
focal mechanisms.

Each method guide opens with the original papers, code provenance, measured fast/full
compute time and the length of record required. Wide historical P searches took about
five minutes to download.

Wharton Basin gave two centroids, as in Duputel et al. Their separation was 63 s and
303 km in this inversion, versus 70 s and 209 km in the paper. The Kaikōura optimum
has one source where the 3-D fault-constrained model has four.

The nine-hour Sumatra fit has three sources totaling 4.08 × 10²² N m. At the first
hour the W-phase fit has four totaling 7.12 × 10²² N m. The paper places five sources
and 1.17 × 10²³ N m. On seven new stations the early and long models best predict the
W phase and later mantle waves respectively.

Japan–Korea, Taiwan, Caribbean, Southeast Asia and West Asia are independent named
apertures across networks at 30°–90°. Five native BP and three-method runs have
accepted P records, station rosters, resolution figures and movies. West Asia resolved
the Mandalay rupture. The other four single-event regional tests did not resolve
migration.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-04 19:30:00 UTC
AI dollars, estimated  $515.01 cumulative | cap $1000
AI time, estimated     max/standard 15.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              250.1166 core-h | now 4.5 busy | peak 50.9 | cap 50
CPU allocation         9 reserved (9 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           313.96 GB | cap 500 GB
AI estimate through    2026-12-04 19:29:54 UTC | unpriced or missing 0
Active worker groups   9 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Production paused. Revising station selection, source imaging
                       comparisons and figures.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Fast 401/401 | full 7/401 event outcomes
Paired BP and MUSIC     Fast 401/401 event outcomes | full 401/401 | aftershock
    calibration
                       only in full
One-second revisions   656 earlier event/preset runs checked | 656 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Investigator requested code changes and comparison validation
    before
                       the catalog restarts.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
All old catalog workers have been stopped. The comparison defaults and plotting routines
    are
                       being revised.
Eight long-period moment inversions and six four-method comparisons have measured
    station
                       tests, source mechanisms and one-second movies.
Next milestone         Compare the six reference earthquakes and method controls using
    the
                       retained records, inspect the maps and movies, then run the
    401-event
                       catalog at full resolution.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    15.63              400.79                 3,473
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All old catalog workers have been stopped. The comparison defaults and plotting
routines are being revised.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Both BP/MUSIC catalog passes finished. The new BP, MUSIC and CS pass uses the same
first-P seismograms within an array. The reference study also compares method-specific
bands on the same geographic grid.

The four-method results cover six earthquakes and twelve P arrays. Eight earthquakes
have independent long-period predictions. Source maps and movies now show the fitted
focal mechanisms.

Each method guide opens with the original papers, code provenance, measured fast/full
compute time and the length of record required. Wide historical P searches took about
five minutes to download.

Wharton Basin gave two centroids, as in Duputel et al. Their separation was 63 s and
303 km in this inversion, versus 70 s and 209 km in the paper. The Kaikōura optimum
has one source where the 3-D fault-constrained model has four.

The nine-hour Sumatra fit has three sources totaling 4.08 × 10²² N m. At the first
hour the W-phase fit has four totaling 7.12 × 10²² N m. The paper places five sources
and 1.17 × 10²³ N m. On seven new stations the early and long models best predict the
W phase and later mantle waves respectively.

Japan–Korea, Taiwan, Caribbean, Southeast Asia and West Asia are independent named
apertures across networks at 30°–90°. Five native BP and three-method runs have
accepted P records, station rosters, resolution figures and movies. West Asia resolved
the Mandalay rupture. The other four single-event regional tests did not resolve
migration.

The source-count test reopened five CMT inversions whose full search was previously
limited to two. Testing through five retained one source at Gorkha and Illapel, two at
Wenchuan and Maule, and three at Tohoku. The two later Tohoku centroids move 251/579
km on disjoint stations and have nearly coincident times. A Wenchuan extension through
seven still selects two. Seven fits the 11 new stations better but the summed scalar
moment is 12.29 times the net tensor moment.

The first-hour Sumatra test cut raw seismograms at +3,600 s before instrument
correction, and predicted the same seven new stations with both frozen models. The
last first-hour centroid moved 1,131 km. Fitting moments at the five published
positions and times recovered 1.18 × 10²³ N m. This uses prior knowledge of the
rupture.

The Wharton European MUSIC comparison uses 0.5–1 Hz and 10 s windows. Tohoku North
American CS uses 0.5–1 Hz. Illapel CS uses 0.08–0.5 Hz. Separate same-band plots keep
the station set fixed. Every panel states its band and station count. Other reference
bands follow observed P coherence.

In five native BP tests the new geographic apertures had 21 Japan–Korea, 27 Taiwan, 41
Caribbean, 80 Southeast Asia and 212 West Asian stations. The independent July 2025
BATS check returned seven BHZ stations via EarthScope. The available channel depends
on the station and epoch.

Catalog workers run at positive nice with the whole-host CPU/RAM guard and share
retained event waveforms. Newly downloaded calibration events pass the EarthScope
known-minute test and use the global FDSN queue. Each event publishes individual and
joint movies with one-second time slices.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
