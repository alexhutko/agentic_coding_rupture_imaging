# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-02 15:50:00 UTC
AI dollars, estimated  $165.41 cumulative | cap $1000
AI time, estimated     max/standard 3.73 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              66.6087 core-h | now 5.2 busy | peak 47.3 | cap 50
CPU allocation         16 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           84.32 GB | cap 500 GB
AI estimate through    2026-12-02 15:49:57 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            85 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     Reference validation is in progress. The catalog follows the
                       reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Validating backprojection for the reference events. Federated waveform acquisition and
                       reference imaging are running.
Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
    has a
                       six-column peak file, with station lists where EarthScope
    published
                       them.
Next milestone         Complete event-wide reference comparisons and then image the rest
    of
                       the frozen catalog.
Forecast               Complete revised Kaikōura Antarctic run (51 stations, cached
    data,
                       figures and movie): 157 s on one CPU, 88 s on four; a separate
                       one-CPU run took 150 s.

2. Project progress

RUPTURE IMAGING   2026-12-02 15:50:00 UTC
AI dollars, estimated  $165.41 cumulative | cap $1000
AI time, estimated     max/standard 3.73 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              66.6087 core-h | now 5.2 busy | peak 47.3 | cap 50
CPU allocation         16 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           84.32 GB | cap 500 GB
AI estimate through    2026-12-02 15:49:57 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            85 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     Reference validation is in progress. The catalog follows the
                       reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Validating backprojection for the reference events. Federated waveform acquisition and
                       reference imaging are running.
Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
    has a
                       six-column peak file, with station lists where EarthScope
    published
                       them.
Next milestone         Complete event-wide reference comparisons and then image the rest
    of
                       the frozen catalog.
Forecast               Complete revised Kaikōura Antarctic run (51 stations, cached
    data,
                       figures and movie): 157 s on one CPU, 88 s on four; a separate
                       one-CPU run took 150 s.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

The programs and tests are in codes/, coastlines in map_data/ and shared-host controls
in resource_monitoring/. The public status and handoff have wrapped Markdown and PDF
copies.

The Kaikōura fixed-input comparison includes a station map, broadband and filtered P
seismograms, a source map and a decoded movie. The Antarctic group originally included
southern South America. The event-wide runs cast a new federated network-wide search.

The 0.025–0.25 Hz Antarctic first pass reduced median pair residuals from 0.394 to
0.367 s in an independent band. Catalog workers default to one CPU per earthquake.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-02 15:50:00 UTC
AI dollars, estimated  $165.41 cumulative | cap $1000
AI time, estimated     max/standard 3.73 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              66.6087 core-h | now 5.2 busy | peak 47.3 | cap 50
CPU allocation         16 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           84.32 GB | cap 500 GB
AI estimate through    2026-12-02 15:49:57 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            85 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     Reference validation is in progress. The catalog follows the
                       reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Validating backprojection for the reference events. Federated waveform acquisition and
                       reference imaging are running.
Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
    has a
                       six-column peak file, with station lists where EarthScope
    published
                       them.
Next milestone         Complete event-wide reference comparisons and then image the rest
    of
                       the frozen catalog.
Forecast               Complete revised Kaikōura Antarctic run (51 stations, cached
    data,
                       figures and movie): 157 s on one CPU, 88 s on four; a separate
                       one-CPU run took 150 s.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

The programs and tests are in codes/, coastlines in map_data/ and shared-host controls
in resource_monitoring/. The public status and handoff have wrapped Markdown and PDF
copies.

The Kaikōura fixed-input comparison includes a station map, broadband and filtered P
seismograms, a source map and a decoded movie. The Antarctic group originally included
southern South America. The event-wide runs cast a new federated network-wide search.

The 0.025–0.25 Hz Antarctic first pass reduced median pair residuals from 0.394 to
0.367 s in an independent band. Catalog workers default to one CPU per earthquake.

Thirteen Kaikōura seismograms had native sampling at 50 Hz or higher. Nine nearby
station pairs passed CC ≥0.65. At 90 degrees the iasp91 direct P slowness was 0.04172
s/km. A 0.04 s sample therefore spans about 0.96 km along the source-to-station
direction. Each accepted relative delay is refined between samples.

In the frozen station-set alignment, five original traces failed the first-arrival
checks; accepted adjustments reached 2.35 s. Validation and catalog outputs have
separate counts.

The one- and four-CPU runs using the same cached travel times have identical observed
and point-source linear and Nth-root power fields. Both retained 36 one-second
positions and peaked at +66 s.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-02 15:50:00 UTC
AI dollars, estimated  $165.41 cumulative | cap $1000
AI time, estimated     max/standard 3.73 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              66.6087 core-h | now 5.2 busy | peak 47.3 | cap 50
CPU allocation         16 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           84.32 GB | cap 500 GB
AI estimate through    2026-12-02 15:49:57 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            85 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     Reference validation is in progress. The catalog follows the
                       reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Validating backprojection for the reference events. Federated waveform acquisition and
                       reference imaging are running.
Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
    has a
                       six-column peak file, with station lists where EarthScope
    published
                       them.
Next milestone         Complete event-wide reference comparisons and then image the rest
    of
                       the frozen catalog.
Forecast               Complete revised Kaikōura Antarctic run (51 stations, cached
    data,
                       figures and movie): 157 s on one CPU, 88 s on four; a separate
                       one-CPU run took 150 s.

Reference results include Wenchuan, Palu and the seven-array Kaikōura run. Each array
has a six-column peak file, with station lists where EarthScope published them.

The M7.9 Wenchuan European stack has its largest peak at 57 s. Figure 4 uses actual
observed local maxima, with the same times for the point-source tests.

The programs and tests are in codes/, coastlines in map_data/ and shared-host controls
in resource_monitoring/. The public status and handoff have wrapped Markdown and PDF
copies.

The Kaikōura fixed-input comparison includes a station map, broadband and filtered P
seismograms, a source map and a decoded movie. The Antarctic group originally included
southern South America. The event-wide runs cast a new federated network-wide search.

The 0.025–0.25 Hz Antarctic first pass reduced median pair residuals from 0.394 to
0.367 s in an independent band. Catalog workers default to one CPU per earthquake.

Thirteen Kaikōura seismograms had native sampling at 50 Hz or higher. Nine nearby
station pairs passed CC ≥0.65. At 90 degrees the iasp91 direct P slowness was 0.04172
s/km. A 0.04 s sample therefore spans about 0.96 km along the source-to-station
direction. Each accepted relative delay is refined between samples.

In the frozen station-set alignment, five original traces failed the first-arrival
checks; accepted adjustments reached 2.35 s. Validation and catalog outputs have
separate counts.

The one- and four-CPU runs using the same cached travel times have identical observed
and point-source linear and Nth-root power fields. Both retained 36 one-second
positions and peaked at +66 s.

The 2008 Wenchuan EarthScope release and its complete ZIP bundle contain no station
roster. The count and overlap are reported as unknown. The modern example listed 51
individual network and station codes, all with epoch coordinates.

EarthScope-format peak tables include every output time. DataPeak, DataMedian and
ARFPeak retain computed power. Captioned previews and movies are checked against their
saved grid fields.

The supplied example selected 53 of 57 candidate stations. A leave-one-out median of
the corrected P motions provides a check on the original delays. The first detectable
array onset was 4.8 s after predicted P. C1.LL01 needed a −2.35 s correction; AI.JUBA
was rejected because its two estimated residuals differed by 0.37 s.

Every figure and animation must name the event on the artwork and in its filename.
Kaikōura was inspected at the beginning and during the movie. The 183 frames contain
181 one-second maps and a time-integrated map at each end. All 13 synthetic tests of
the basis program passed after correcting an end-sample interpolation error. Reference
and production comparisons remain in progress.

The 25% test captured 43.7% of the signed low-frequency stack peak. Residuals at the
90th percentile were 1.52 s on 167 common station pairs. The 50% target was missed by
the +25 s limit on the first-arrival window. The independent two-window broadband
check remains in the complete calculation.

Germany and neighboring areas contribute to the Wenchuan European array, which
retained 215 stations. Its strongest source maximum lies 86 km from the EarthScope
European maximum, on different pulses. The two Australian subsets agree with
EarthScope on the strongest pulse to within about 3 s. Archived raster station counts
are lower bounds.
```
