# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 19:40:00 UTC
AI dollars, estimated  $521.04 cumulative | cap $1000
AI time, estimated     max/standard 15.80 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              251.0146 core-h | now 3.6 busy | peak 50.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           314.06 GB | cap 500 GB
AI estimate through    2026-12-04 19:39:57 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating revised full-resolution backprojection, MUSIC, CS and
                       multi-CMT comparisons.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Current full-resolution catalog: 0/401 outcomes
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
All 25 reference P-array/band runs and eight long-period moment inversions have
    finished.
                       The separate station-weight, normalization and calibration
                       comparisons are being checked.
Reference runs use 2 km source cells, accepted first-P correlations, 10 km station
    spacing
                       and dated station counts. The separate previous-day data check
                       returned 4,724 stations on 2026-12-03.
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
max/standard                    15.80              406.82                 3,525
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-04 19:40:00 UTC
AI dollars, estimated  $521.04 cumulative | cap $1000
AI time, estimated     max/standard 15.80 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              251.0146 core-h | now 3.6 busy | peak 50.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           314.06 GB | cap 500 GB
AI estimate through    2026-12-04 19:39:57 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating revised full-resolution backprojection, MUSIC, CS and
                       multi-CMT comparisons.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Current full-resolution catalog: 0/401 outcomes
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
All 25 reference P-array/band runs and eight long-period moment inversions have
    finished.
                       The separate station-weight, normalization and calibration
                       comparisons are being checked.
Reference runs use 2 km source cells, accepted first-P correlations, 10 km station
    spacing
                       and dated station counts. The separate previous-day data check
                       returned 4,724 stations on 2026-12-03.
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
max/standard                    15.80              406.82                 3,525
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 25 reference P-array/band runs and eight long-period moment inversions have
finished. The separate station-weight, normalization and calibration comparisons are
being checked.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Finished 25 P-array/band combinations across the six reference earthquakes and eight
independent long-period inversions. The ordinary-time and station-weight controls use
the same records within each pair.

Full is the default. BP has root N=2. MUSIC uses the BP trace policy by default. Event
outputs record whether a station slowness correction passed the independent
calibration test.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 19:40:00 UTC
AI dollars, estimated  $521.04 cumulative | cap $1000
AI time, estimated     max/standard 15.80 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              251.0146 core-h | now 3.6 busy | peak 50.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           314.06 GB | cap 500 GB
AI estimate through    2026-12-04 19:39:57 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating revised full-resolution backprojection, MUSIC, CS and
                       multi-CMT comparisons.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Current full-resolution catalog: 0/401 outcomes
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
All 25 reference P-array/band runs and eight long-period moment inversions have
    finished.
                       The separate station-weight, normalization and calibration
                       comparisons are being checked.
Reference runs use 2 km source cells, accepted first-P correlations, 10 km station
    spacing
                       and dated station counts. The separate previous-day data check
                       returned 4,724 stations on 2026-12-03.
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
max/standard                    15.80              406.82                 3,525
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 25 reference P-array/band runs and eight long-period moment inversions have
finished. The separate station-weight, normalization and calibration comparisons are
being checked.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Finished 25 P-array/band combinations across the six reference earthquakes and eight
independent long-period inversions. The ordinary-time and station-weight controls use
the same records within each pair.

Full is the default. BP has root N=2. MUSIC uses the BP trace policy by default. Event
outputs record whether a station slowness correction passed the independent
calibration test.

The former Wenchuan Alaska panels used different distance origins, frequencies and
station sets. In the revised lower-band experiment BP, MUSIC and CS yielded 2.89,
2.65, and 2.69 km/s over the same 51 times.

The displaced Gorkha mainshock lobe is present in the recorded results. Ordinary times
give a position within 1 km of the epicenter at origin; the transferred correction
puts it 27 km away. The four independent calibration events have median errors of 21.8
and 11.8 km.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-04 19:40:00 UTC
AI dollars, estimated  $521.04 cumulative | cap $1000
AI time, estimated     max/standard 15.80 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              251.0146 core-h | now 3.6 busy | peak 50.9 | cap 50
CPU allocation         10 reserved (10 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           314.06 GB | cap 500 GB
AI estimate through    2026-12-04 19:39:57 UTC | unpriced or missing 0
Active worker groups   6 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating revised full-resolution backprojection, MUSIC, CS and
                       multi-CMT comparisons.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
BP, MUSIC and CS        Current full-resolution catalog: 0/401 outcomes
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
All 25 reference P-array/band runs and eight long-period moment inversions have
    finished.
                       The separate station-weight, normalization and calibration
                       comparisons are being checked.
Reference runs use 2 km source cells, accepted first-P correlations, 10 km station
    spacing
                       and dated station counts. The separate previous-day data check
                       returned 4,724 stations on 2026-12-03.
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
max/standard                    15.80              406.82                 3,525
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

All 25 reference P-array/band runs and eight long-period moment inversions have
finished. The separate station-weight, normalization and calibration comparisons are
being checked.

Compare the six reference earthquakes and method controls using the retained records,
inspect the maps and movies, then run the 401-event catalog at full resolution.

Finished 25 P-array/band combinations across the six reference earthquakes and eight
independent long-period inversions. The ordinary-time and station-weight controls use
the same records within each pair.

Full is the default. BP has root N=2. MUSIC uses the BP trace policy by default. Event
outputs record whether a station slowness correction passed the independent
calibration test.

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

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
