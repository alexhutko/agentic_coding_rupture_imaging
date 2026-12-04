# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-04 11:20:00 UTC
AI dollars, estimated  $480.35 cumulative | cap $1000
AI time, estimated     max/standard 14.63 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              199.8764 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         4 reserved (4 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           292.72 GB | cap 500 GB
AI estimate through    2026-12-04 08:20:56 UTC | unpriced or missing 0
Active worker groups   4 | within limits | reasoning floor xhigh; validation and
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
Paired BP and MUSIC     Fast 401/401 event outcomes | full 374/401 | aftershock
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

Resume here
Continue the full paired catalog on the existing resource-limited controller. Inspect
    per-array correction evidence and publish completed figures and movies on the
    ten-minute
    cycle.
The four-method reference suite is Tohoku, Illapel, Gorkha, Wharton Basin, Wenchuan and
    Maule. Multi-CMT also covers Sumatra–Andaman and Kaikōura. The catalog run is BP and
    MUSIC.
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
    paper/comparisons/README.md give the interpretation, six-event measurements and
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
