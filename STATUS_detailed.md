# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 23:40:00 UTC
AI dollars, estimated  $593.21 cumulative | cap $1000
AI time, estimated     max/standard 18.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              324.3057 core-h | now 15.1 busy | peak 50.9 | cap 50
CPU allocation         41 reserved (41 nice + 0 non-nice) | 41.5 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           333.62 GB | cap 500 GB
AI estimate through    2026-12-04 23:40:00 UTC | unpriced or missing 0
Active worker groups   41 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog with revised station selection and figures, 350/401
                       matched event outcomes.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      352/401 completed | 349 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 350/401 outcomes | 134 verified on
    GitHub
BP archive on GitHub   374/401 earthquakes imaged | 8,114 figures | 1,577 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No decision pending. The full catalog uses the cached waveform
    and
                       response files.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Catalog execution, following the six-earthquake four-method comparison and the eight
                       independent full multi-CMT inversions.
All 25 reference array and passband runs, 12 BP/MUSIC array studies, eight long-period
                       inversions, and the two catalog acceptance events passed. All 81
    code
                       tests passed.
Next milestone         Publish the full figures and movies as earthquakes finish. Count
                       earthquakes with insufficient archived recordings separately.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    18.10              478.99                 4,257
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

2. Project progress

RUPTURE IMAGING   2026-12-04 23:40:00 UTC
AI dollars, estimated  $593.21 cumulative | cap $1000
AI time, estimated     max/standard 18.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              324.3057 core-h | now 15.1 busy | peak 50.9 | cap 50
CPU allocation         41 reserved (41 nice + 0 non-nice) | 41.5 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           333.62 GB | cap 500 GB
AI estimate through    2026-12-04 23:40:00 UTC | unpriced or missing 0
Active worker groups   41 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog with revised station selection and figures, 350/401
                       matched event outcomes.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      352/401 completed | 349 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 350/401 outcomes | 134 verified on
    GitHub
BP archive on GitHub   374/401 earthquakes imaged | 8,114 figures | 1,577 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No decision pending. The full catalog uses the cached waveform
    and
                       response files.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Catalog execution, following the six-earthquake four-method comparison and the eight
                       independent full multi-CMT inversions.
All 25 reference array and passband runs, 12 BP/MUSIC array studies, eight long-period
                       inversions, and the two catalog acceptance events passed. All 81
    code
                       tests passed.
Next milestone         Publish the full figures and movies as earthquakes finish. Count
                       earthquakes with insufficient archived recordings separately.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    18.10              478.99                 4,257
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog execution, following the six-earthquake four-method comparison and the eight
independent full multi-CMT inversions.

Publish the full figures and movies as earthquakes finish. Count earthquakes with
insufficient archived recordings separately.

Finished 25 P-array/band combinations across the six reference earthquakes and eight
independent long-period inversions. The ordinary-time and station-weight controls use
the same records within each pair.

Full is the default. BP has root N=2. MUSIC uses the BP trace policy by default. Event
outputs record whether a station slowness correction passed the independent
calibration test.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 23:40:00 UTC
AI dollars, estimated  $593.21 cumulative | cap $1000
AI time, estimated     max/standard 18.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              324.3057 core-h | now 15.1 busy | peak 50.9 | cap 50
CPU allocation         41 reserved (41 nice + 0 non-nice) | 41.5 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           333.62 GB | cap 500 GB
AI estimate through    2026-12-04 23:40:00 UTC | unpriced or missing 0
Active worker groups   41 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog with revised station selection and figures, 350/401
                       matched event outcomes.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      352/401 completed | 349 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 350/401 outcomes | 134 verified on
    GitHub
BP archive on GitHub   374/401 earthquakes imaged | 8,114 figures | 1,577 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No decision pending. The full catalog uses the cached waveform
    and
                       response files.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Catalog execution, following the six-earthquake four-method comparison and the eight
                       independent full multi-CMT inversions.
All 25 reference array and passband runs, 12 BP/MUSIC array studies, eight long-period
                       inversions, and the two catalog acceptance events passed. All 81
    code
                       tests passed.
Next milestone         Publish the full figures and movies as earthquakes finish. Count
                       earthquakes with insufficient archived recordings separately.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    18.10              478.99                 4,257
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog execution, following the six-earthquake four-method comparison and the eight
independent full multi-CMT inversions.

Publish the full figures and movies as earthquakes finish. Count earthquakes with
insufficient archived recordings separately.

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

RUPTURE IMAGING   2026-12-04 23:40:00 UTC
AI dollars, estimated  $593.21 cumulative | cap $1000
AI time, estimated     max/standard 18.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              324.3057 core-h | now 15.1 busy | peak 50.9 | cap 50
CPU allocation         41 reserved (41 nice + 0 non-nice) | 41.5 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           333.62 GB | cap 500 GB
AI estimate through    2026-12-04 23:40:00 UTC | unpriced or missing 0
Active worker groups   41 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog with revised station selection and figures, 350/401
                       matched event outcomes.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      352/401 completed | 349 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 350/401 outcomes | 134 verified on
    GitHub
BP archive on GitHub   374/401 earthquakes imaged | 8,114 figures | 1,577 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  14 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No decision pending. The full catalog uses the cached waveform
    and
                       response files.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Catalog execution, following the six-earthquake four-method comparison and the eight
                       independent full multi-CMT inversions.
All 25 reference array and passband runs, 12 BP/MUSIC array studies, eight long-period
                       inversions, and the two catalog acceptance events passed. All 81
    code
                       tests passed.
Next milestone         Publish the full figures and movies as earthquakes finish. Count
                       earthquakes with insufficient archived recordings separately.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    18.10              478.99                 4,257
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Catalog execution, following the six-earthquake four-method comparison and the eight
independent full multi-CMT inversions.

Publish the full figures and movies as earthquakes finish. Count earthquakes with
insufficient archived recordings separately.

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

The movie review found two superseded reduced-damping files for Wenchuan and Illapel.
The option pages now point to the full station sets and give the measured effect of
damping. All catalog comparison movies are also checked for the printed BP, MUSIC and
CS headings in the requested order.

Time is estimated from response timestamps, excluding tool waits. Dollar estimates use
recorded tokens, cached inputs, model and service tier. Unpriced records are omitted
from the dollar total.
```
