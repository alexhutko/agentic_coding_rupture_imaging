# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-06 07:50:01 UTC
AI dollars, estimated  $804.42 cumulative | cap $1000
AI time, estimated     max/standard 24.16 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              520.6270 core-h | now 33.0 busy | peak 51.9 | cap 50
CPU allocation         42 reserved (42 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           379.36 GB | cap 500 GB
AI estimate through    2026-12-06 07:49:09 UTC | unpriced or missing 0
Active worker groups   42 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Recalculating the 401-event third-root BP catalog and the matched
    BP,
                       MUSIC and CS comparisons. Verifying the published reference
    figures
                       and movies.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      218/401 completed | 215 imaged | 3 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 266/401 outcomes | 262 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 9,266 figures | 2,124 movies |
    includes
                       earlier pages
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  18 imaging | 0 failed requests awaiting selection from disk | 20
                       imaged from those cached records
Current constraint     The native and matched catalog jobs are running on cached
                       seismograms. Independent checks use the same stations, weights
    and P
                       shifts.
Questions for operator  No outstanding investigator decision. |
    Current_sticking_points.md
Recalculating the 401-event catalog with third-root BP and validating the reference
                       earthquakes.
Third-root BP: 218/401 native event outcomes; 265/401 matched event outcomes (1202
    arrays);
                       262 matched events verified on GitHub.
Next milestone         Finish and verify third-root event and reference images, then
    retire
                       superseded products.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,840/1,840 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    24.16              690.20                 6,407
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Resume here
Finish and verify third-root event and reference images, then retire superseded
    products.
Native BP and matched BP, MUSIC and CS on all usable arrays. The root-order review
    covers
    the six reference earthquakes, January 2010 Haiti and both June 2026 Venezuela
    origins.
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
    parameter tuning. Working_Decisions.md gives the investigator the current
    before-and-after figures and the agreed settings. guides/wphase.md gives the
    elapsed-time magnitude checks.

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
