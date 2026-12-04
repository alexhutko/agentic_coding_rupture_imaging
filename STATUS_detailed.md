# Detailed project status

[Plain text](STATUS_detailed.txt) · [PDF](pdfs/STATUS_detailed.pdf)

```text
1. High-level status

RUPTURE IMAGING   2026-12-04 09:20:04 UTC
AI dollars, estimated  $480.35 cumulative | cap $1000
AI time, estimated     max/standard 14.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              198.2007 core-h | now 0.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           289.45 GB | cap 500 GB
AI estimate through    2026-12-04 08:20:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Four-method reference comparisons complete. Full BP/MUSIC catalog
    in
                       production.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 344/401 | aftershock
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
Current constraint     No investigator decision is pending. Published multi-CMT limits
                       include the late northern Sumatra rupture and the late Tohoku
                       centroid.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Reference validation is complete for second-root BP, MUSIC, compressive sensing and
                       multi-CMT. The full paired BP/MUSIC catalog continues at nice
    +10.
Eight multi-CMT inversions were tested on independently downloaded stations. The same
    six
                       earthquakes have four-method maps and one-second movies.
Next milestone         Continue the full paired catalog on the existing resource-limited
                       controller. Inspect per-array correction evidence and publish
                       completed figures and movies on the ten-minute cycle.
Forecast               One-CPU multi-CMT on prepared displacement and PREM Green
    functions
                       took 4.5–5.4 s fast on three cases and 7.8–17.2 s full for
    ordinary
                       reference records. Nine-hour Sumatra took 127 s. Downloads took
                       2.5–3.9 minutes.

2. Project progress

RUPTURE IMAGING   2026-12-04 09:20:04 UTC
AI dollars, estimated  $480.35 cumulative | cap $1000
AI time, estimated     max/standard 14.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              198.2007 core-h | now 0.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           289.45 GB | cap 500 GB
AI estimate through    2026-12-04 08:20:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Four-method reference comparisons complete. Full BP/MUSIC catalog
    in
                       production.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 344/401 | aftershock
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
Current constraint     No investigator decision is pending. Published multi-CMT limits
                       include the late northern Sumatra rupture and the late Tohoku
                       centroid.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Reference validation is complete for second-root BP, MUSIC, compressive sensing and
                       multi-CMT. The full paired BP/MUSIC catalog continues at nice
    +10.
Eight multi-CMT inversions were tested on independently downloaded stations. The same
    six
                       earthquakes have four-method maps and one-second movies.
Next milestone         Continue the full paired catalog on the existing resource-limited
                       controller. Inspect per-array correction evidence and publish
                       completed figures and movies on the ten-minute cycle.
Forecast               One-CPU multi-CMT on prepared displacement and PREM Green
    functions
                       took 4.5–5.4 s fast on three cases and 7.8–17.2 s full for
    ordinary
                       reference records. Nine-hour Sumatra took 127 s. Downloads took
                       2.5–3.9 minutes.

All 401 catalog earthquakes have a BP outcome. Figures and movies were possible for
364. The paired fast catalog has completed its 401 outcomes. The controller continues
the full paired catalog at low priority, testing nearby earthquakes for corrections
when records permit.

All six reference earthquakes have two independent P arrays, identical MCCC-shifted
stations within each three-method comparison, and a separate global moment inversion.
Eight multi-CMT event pages include the long-period stations, physical waveform fits,
centroid tensors and moment-rate movies. Three cases have direct literature
comparisons.

The source model was frozen before predicting 94 new earthquake–station records.
Independent station fits distinguish stable centroid times from weak locations. A
complete audit of revision 4f04dc0d3 verified all 10,166 movies, including the
fourteen centroid and four-method releases. Each interior frame advances one source
second, with integrated opening and closing maps.

3. Detailed status and measurements

RUPTURE IMAGING   2026-12-04 09:20:04 UTC
AI dollars, estimated  $480.35 cumulative | cap $1000
AI time, estimated     max/standard 14.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              198.2007 core-h | now 0.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           289.45 GB | cap 500 GB
AI estimate through    2026-12-04 08:20:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Four-method reference comparisons complete. Full BP/MUSIC catalog
    in
                       production.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 344/401 | aftershock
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
Current constraint     No investigator decision is pending. Published multi-CMT limits
                       include the late northern Sumatra rupture and the late Tohoku
                       centroid.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Reference validation is complete for second-root BP, MUSIC, compressive sensing and
                       multi-CMT. The full paired BP/MUSIC catalog continues at nice
    +10.
Eight multi-CMT inversions were tested on independently downloaded stations. The same
    six
                       earthquakes have four-method maps and one-second movies.
Next milestone         Continue the full paired catalog on the existing resource-limited
                       controller. Inspect per-array correction evidence and publish
                       completed figures and movies on the ten-minute cycle.
Forecast               One-CPU multi-CMT on prepared displacement and PREM Green
    functions
                       took 4.5–5.4 s fast on three cases and 7.8–17.2 s full for
    ordinary
                       reference records. Nine-hour Sumatra took 127 s. Downloads took
                       2.5–3.9 minutes.

All 401 catalog earthquakes have a BP outcome. Figures and movies were possible for
364. The paired fast catalog has completed its 401 outcomes. The controller continues
the full paired catalog at low priority, testing nearby earthquakes for corrections
when records permit.

All six reference earthquakes have two independent P arrays, identical MCCC-shifted
stations within each three-method comparison, and a separate global moment inversion.
Eight multi-CMT event pages include the long-period stations, physical waveform fits,
centroid tensors and moment-rate movies. Three cases have direct literature
comparisons.

The source model was frozen before predicting 94 new earthquake–station records.
Independent station fits distinguish stable centroid times from weak locations. A
complete audit of revision 4f04dc0d3 verified all 10,166 movies, including the
fourteen centroid and four-method releases. Each interior frame advances one source
second, with integrated opening and closing maps.

The three-method suite includes 24 runs across 12 event–array pairs. The 0.3–1 Hz
Tohoku MUSIC maximum occurs at 5 s, the CS maximum at 71 s and the second-root BP
maximum at 98 s. A known pulse shifted by 12 s moved both MUSIC and BP by 12 s.
Increasing all amplitudes sevenfold multiplied BP power by 49 and left MUSIC
unchanged.

Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz after checking first P
across passbands. On intervals shared by all three methods, Wenchuan gives 2.81–3.06
km/s in Alaska and 2.81–2.97 km/s in Europe. At Wharton individual bursts can be
located but the intervening path is poorly constrained.

P travel-time corrections are measured on up to eight nearby M5.0–6.2 earthquakes
spread over the source area. The user may choose earlier earthquakes, aftershocks or
both. Four locations are needed for an independent test. At Wharton, Europe located
two earlier earthquakes. The uncorrected errors were 14 and 48 km. At Wenchuan the
European array located three aftershocks with uncorrected errors of 3.7–10.0 km. The
earlier earthquake returned 62 seismograms but supplied no accepted first-P picks.

Synthetic tests recover two prescribed sources within 3 km and 0.7 s in the same Earth
model. Independent QSSP predictions at off-grid locations agree on twelve signed
displacement components. Separate stations favor two Wharton centroids, but the late
position moves 143 km. At Tohoku the late centroid shifts 382 km and 61 s with the
same search on different stations. The five-source Sumatra literature solution carries
substantially more northern moment than this inversion.

4. Very detailed status, decisions and assumptions

RUPTURE IMAGING   2026-12-04 09:20:04 UTC
AI dollars, estimated  $480.35 cumulative | cap $1000
AI time, estimated     max/standard 14.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              198.2007 core-h | now 0.1 busy | peak 50.9 | cap 50
CPU allocation         3 reserved (3 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           289.45 GB | cap 500 GB
AI estimate through    2026-12-04 08:20:56 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Four-method reference comparisons complete. Full BP/MUSIC catalog
    in
                       production.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 344/401 | aftershock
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
Current constraint     No investigator decision is pending. Published multi-CMT limits
                       include the late northern Sumatra rupture and the late Tohoku
                       centroid.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Reference validation is complete for second-root BP, MUSIC, compressive sensing and
                       multi-CMT. The full paired BP/MUSIC catalog continues at nice
    +10.
Eight multi-CMT inversions were tested on independently downloaded stations. The same
    six
                       earthquakes have four-method maps and one-second movies.
Next milestone         Continue the full paired catalog on the existing resource-limited
                       controller. Inspect per-array correction evidence and publish
                       completed figures and movies on the ten-minute cycle.
Forecast               One-CPU multi-CMT on prepared displacement and PREM Green
    functions
                       took 4.5–5.4 s fast on three cases and 7.8–17.2 s full for
    ordinary
                       reference records. Nine-hour Sumatra took 127 s. Downloads took
                       2.5–3.9 minutes.

All 401 catalog earthquakes have a BP outcome. Figures and movies were possible for
364. The paired fast catalog has completed its 401 outcomes. The controller continues
the full paired catalog at low priority, testing nearby earthquakes for corrections
when records permit.

All six reference earthquakes have two independent P arrays, identical MCCC-shifted
stations within each three-method comparison, and a separate global moment inversion.
Eight multi-CMT event pages include the long-period stations, physical waveform fits,
centroid tensors and moment-rate movies. Three cases have direct literature
comparisons.

The source model was frozen before predicting 94 new earthquake–station records.
Independent station fits distinguish stable centroid times from weak locations. A
complete audit of revision 4f04dc0d3 verified all 10,166 movies, including the
fourteen centroid and four-method releases. Each interior frame advances one source
second, with integrated opening and closing maps.

The three-method suite includes 24 runs across 12 event–array pairs. The 0.3–1 Hz
Tohoku MUSIC maximum occurs at 5 s, the CS maximum at 71 s and the second-root BP
maximum at 98 s. A known pulse shifted by 12 s moved both MUSIC and BP by 12 s.
Increasing all amplitudes sevenfold multiplied BP power by 49 and left MUSIC
unchanged.

Wharton in Australia and Wenchuan in Alaska use 0.2–0.6 Hz after checking first P
across passbands. On intervals shared by all three methods, Wenchuan gives 2.81–3.06
km/s in Alaska and 2.81–2.97 km/s in Europe. At Wharton individual bursts can be
located but the intervening path is poorly constrained.

P travel-time corrections are measured on up to eight nearby M5.0–6.2 earthquakes
spread over the source area. The user may choose earlier earthquakes, aftershocks or
both. Four locations are needed for an independent test. At Wharton, Europe located
two earlier earthquakes. The uncorrected errors were 14 and 48 km. At Wenchuan the
European array located three aftershocks with uncorrected errors of 3.7–10.0 km. The
earlier earthquake returned 62 seismograms but supplied no accepted first-P picks.

Synthetic tests recover two prescribed sources within 3 km and 0.7 s in the same Earth
model. Independent QSSP predictions at off-grid locations agree on twelve signed
displacement components. Separate stations favor two Wharton centroids, but the late
position moves 143 km. At Tohoku the late centroid shifts 382 km and 61 s with the
same search on different stations. The five-source Sumatra literature solution carries
substantially more northern moment than this inversion.

On 4 December at 07:33:59 UTC, cumulative estimated model cost was $456.37, with zero
unpriced responses. Work on multiple centroid moment tensors started after the
verified movie publication, within the investigator’s $525 entry condition.

The active turn was verified at gpt-6.2-astra max. The raw station list, signed leave-
one-out first-P correlations, timing and frequency band are published with each three-
method result. A first-P peak-to-noise ratio of at least 2 and signed first-P CCC of
at least 0.55 are required. The record sections show accepted stations with their
actual imaging delays.

The Tohoku North American first-arrival test compares the same 148 stations at the
strongest MUSIC and BP times. Median station RMS SNR was 8.8 at 5 s and 236 at 98 s.
The single-source model accounts for 0.89 and 0.43 of the spectral energy,
respectively. The stationary-pulse clock tests include sources at the epicenter and
away from it.

Every new four-method and CMT movie has one source second per interior frame and
integrated bookends. The three P methods are compared on accepted first-P records in
the same frequency band. Multi-CMT uses calibrated three-component displacement in
metres and returns moment in N m.

Centroid locations and tensors, selection and original independent waveform
predictions were reproduced without a numerical change after tightening instrument-
response checks and matching the search on the disjoint station group. Overlapping
gains differed by more than 5% on four already unused station records. Withholding the
remaining Wenchuan independent station with a 3.1% discrepancy leaves the preferred
two-source result ahead.

The 2004 Sumatra calculation uses up to nine hours of 200–500 s displacement. The
three fitted sources sum to 4.08 × 10²² N m. Tsai et al. obtained 1.17 × 10²³ N m in
five sources. The Wharton and Kaikōura records cover W and early surface waves
appropriate to each published experiment. Centroid comparisons and their residual
tables are in validation/multi-cmt/README.md.
```
