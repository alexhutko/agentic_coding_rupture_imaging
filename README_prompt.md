# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-05 02:20:00 UTC
AI dollars, estimated  $657.05 cumulative | cap $1000
AI time, estimated     max/standard 20.15 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              353.3697 core-h | now 2.0 busy | peak 50.9 | cap 50
CPU allocation         5 reserved (5 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           337.81 GB | cap 500 GB
AI estimate through    2026-12-05 02:20:01 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Matched catalog imaging complete. Verifying the BP archive,
    first-P
                       sections and GitHub release.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 316 verified on
    GitHub
Catalog validation     400/401 travel-time checks | 401/401 first-P window checks
BP archive on GitHub   374/401 earthquakes imaged | 8,114 figures | 1,577 movies |
    includes
                       earlier pages
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Data downloads         401 federated inventories | 401 event requests finished
Native BP in progress  0 imaging | 0 failed requests awaiting selection from disk | 27
                       imaged from those cached records
Current constraint     No investigator decision is pending. The local jobs reuse
    archived
                       mainshock and calibration records.
Questions for operator  No decision is pending from the investigator. |
                       Current_sticking_points.md
Full-resolution catalog execution and independent checks of first-P alignment,
                       nearby-earthquake calibration and the published figures.
All 25 reference array and band comparisons and eight long-period inversions ran. The
                       Wenchuan and Illapel reduced-damping movies now show the same
    station
                       sets as the default. The 83 tests passed, including reuse of
    earlier
                       and later calibration records.
Next milestone         Complete the 401 event outcomes, compare each applied correction
    with
                       its withheld locations, publish the first-P review and verify the
                       catalog figures and movies on GitHub.
Forecast               With the Vanuatu raw P records in hand, compute and plots took
    15/20
                       s for BP, 13/17 s for MUSIC and 31/39 s for all three P methods
                       (fast/full). On one CPU Sumatra multi-CMT took 10/33 s with one
    hour
                       of records or 14/127 s with nine hours fitted.


AI effort / service       Active hours       Estimated USD      Priced responses
max/standard                    20.15              542.82                 4,914
xhigh/fast                       0.08                4.46                    23
xhigh/standard                   4.50              109.76                 1,015

Resume here
Complete the 401 event outcomes, compare each applied correction with its withheld
    locations, publish the first-P review and verify the catalog figures and movies on
    GitHub.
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
