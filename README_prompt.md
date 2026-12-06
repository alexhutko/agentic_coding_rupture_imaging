# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-06 04:50:00 UTC
AI dollars, estimated  $749.23 cumulative | cap $1000
AI time, estimated     max/standard 22.86 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              410.8070 core-h | now 37.8 busy | peak 50.9 | cap 50
CPU allocation         38 reserved (38 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           362.47 GB | cap 500 GB
AI estimate through    2026-12-06 04:45:51 UTC | unpriced or missing 0
Active worker groups   38 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Validating the revised station coverage and publishing the
    approved
                       figures and movies across the catalog.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      393/401 completed | 387 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
    GitHub
Catalog validation     401/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   395/401 earthquakes imaged | 8,395 figures | 1,907 movies |
    rebuilt
                       edition
W-phase windows        401/401 earthquakes checked | 370 accepted at +45 min
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  8 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     Catalog processing and publication are active within the shared
                       resource limits.
Questions for operator  Weak arrays remain visible and are flagged for investigator
    review.
                       See validation/cs-array-quality/README.md. |
                       Current_sticking_points.md
Validating the revised station coverage and publishing the approved figures and movies
                       across the catalog.
Redrawn on fixed data: 205/1838 BP–MUSIC–CS arrays and 682/1838 BP root comparisons.
    401/401
                       event overviews checked; 45/401 complete event updates verified
    on
                       GitHub.
Next milestone         Finish the three-day archive experiment, inspect Australian P
    records
                       and publish the remaining event media.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.

BP stacking roots      1,838/1,838 arrays compared at N=1, 2 and 3.

AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    22.86              635.01                 5,853
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Resume here
Finish the three-day archive experiment, inspect Australian P records and publish the
    remaining event media.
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
