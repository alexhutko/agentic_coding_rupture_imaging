# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-04 21:20:00 UTC
AI dollars, estimated  $553.12 cumulative | cap $1000
AI time, estimated     max/standard 16.71 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              281.7147 core-h | now 23.6 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           324.96 GB | cap 500 GB
AI estimate through    2026-12-04 21:19:42 UTC | unpriced or missing 0
Active worker groups   49 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Full catalog with revised station selection and figures, 183/401
                       earthquakes complete.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      86/401 completed | 78 imaged | 8 insufficient recordings | 0
                       execution errors
50 Hz nearest sample   10/11 reference events | 348/390 catalog-only
10 km station spacing  10/11 reference events | 348/390 catalog-only
0.26 of shortest period 10/11 reference events | 348/390 catalog-only
BP, MUSIC and CS        Full-resolution catalog 183/401 outcomes | 59 verified on GitHub
Published BP media      364/401 earthquakes | 7,976 figures | 1,457 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   10 imaging | 0 insufficient data | 33 provider-limited or failed
                       acquisition | 0 execution errors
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
max/standard                    16.71              438.89                 3,868
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Resume here
Publish the full figures and movies as earthquakes finish. Count earthquakes with
    insufficient archived recordings separately.
Six four-method earthquakes, two further long-period benchmarks, station-treatment and
    parameter controls, then all 401 catalog earthquakes.
Current_sticking_points.md records open investigator decisions and the evidence needed
    to
    release a result. STATUS_detailed.txt gives the measurements and previous decisions.

Working files
On sermeq use the canonical agentic_coding_rupture_imaging checkout. Read AGENTS.md,
    USAGE_CAP.txt, metaprompt.md, the private original prompt, Project_iteration.md, and
    .status/restart-handoff.md. Verify max in the current turn before scientific
    validation
    or iteration. Other project work requires xhigh or higher.
catalog/events.csv is the frozen event list. catalog_results/README.md locates the BP
    figures, movies and data credits. catalog_comparisons/README.md tracks the BP, MUSIC
    and
    CS catalog. catalog_comparisons/README.md gives full-resolution results and the
    accepted
    arrays. reference_results/README.md contains the separate development comparisons.
    guides/README.md gives worked commands and all shared station controls.
    paper/README.md,
    paper/supporting-information.md and paper/comparisons/README.md give the
    interpretation,
    six-event measurements and movies. validation/README.md indexes data selection and
    BP
    parameter tuning.

Running operations
The host stores final BP outcomes under results/backprojection/progress in the project
    directory. Check existing workers and receipts before launching a job. Use the
    shared
    resource guard for local processing and the shared queue for live FDSN access. The
    host
    reporting job checks for completed event media every ten minutes. To reconcile a
    figure-only redraw, run python3 resource_monitoring/publish_catalog.py sync --force
    from
    the canonical checkout.
The host reporting job refreshes and pushes this handoff on the UTC :00, :10, :20, :30,
    :40
    and :50 marks. STATUS_detailed.txt contains the full operating history.
```
