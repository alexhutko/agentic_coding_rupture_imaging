# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-04 06:50:00 UTC
AI dollars, estimated  $445.06 cumulative | cap $1000
AI time, estimated     max/standard 13.51 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              178.5923 core-h | now 43.1 busy | peak 50.9 | cap 50
CPU allocation         49 reserved (49 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           276.72 GB | cap 500 GB
AI estimate through    2026-12-04 06:49:58 UTC | unpriced or missing 0
Active worker groups   49 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Six-event validation, one-second movie replacement and active
    catalog
                       processing.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Paired BP and MUSIC     Fast 401/401 event outcomes | full 277/401 | aftershock
    calibration
                       only in full
One-second revisions   316 earlier event/preset runs checked | 288 pushed
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Rebuilding older paired movies from the seismograms. Multi-CMT
                       depends on completion of this revision and the $525 check. No
                       investigator decision is pending.
Questions for operator  No investigator decision is pending. |
    Current_sticking_points.md
Validating the six-event BP, MUSIC and compressive-sensing comparison and replacing
    older
                       movies with one-second source maps.
The synthetic MUSIC peak follows a 12 s shift by 12 s at both tested source positions.
                       Wharton in Australia and Wenchuan in Alaska now have
    lower-frequency
                       first-P selection. Every comparison uses common accepted
    stations.
Next milestone         Verify the six event pages, station-treatment movies, travel-time
                       calibration and measured runtimes. Check cumulative AI cost after
                       these revisions. Multi-CMT is conditional on an estimate below
    $525.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Resume here
Verify the six event pages, station-treatment movies, travel-time calibration and
    measured
    runtimes. Check cumulative AI cost after these revisions. Multi-CMT is conditional
    on an
    estimate below $525.
Catalog production and replacement of earlier paired movies are active at nice +10. The
    six
    reference earthquakes are Tohoku, Illapel, Gorkha, Wharton Basin, Wenchuan and
    Maule.
Current_sticking_points.md records open investigator decisions and the evidence needed
    to
    release a result. STATUS_detailed.txt gives the measurements and previous decisions.

Working files
On sermeq use the canonical agentic_coding_rupture_imaging checkout. Read AGENTS.md,
    USAGE_CAP.txt, metaprompt.md, the private original prompt, Project_iteration.md, and
    .status/restart-handoff.md. Verify max in the current turn before scientific
    validation
    or iteration. Other project work requires xhigh or higher.
catalog/events.csv is the frozen event list. catalog_results/README.md locates the
    production figures, movies and data credits. reference_results/README.md contains
    the
    separate development comparisons. guides/README.md gives worked commands and all
    shared
    station controls. paper/README.md, paper/supporting-information.md and
    paper/comparisons/README.md give the interpretation, four-event measurements and
    movies.
    validation/README.md indexes data selection and BP parameter tuning.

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
