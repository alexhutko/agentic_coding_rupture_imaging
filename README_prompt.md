# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-03 18:20:00 UTC
AI dollars, estimated  $325.31 cumulative | cap $1000
AI time, estimated     max/standard 9.09 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              121.9985 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.96 GB | cap 500 GB
AI estimate through    2026-12-03 18:19:42 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Conventional catalog complete. Direct comparison of the reference
                       MUSICBP and project MUSIC solvers in progress.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. Preparing the local
    reference
                       runtime and identical inputs.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
The same-input MUSIC solver comparison started at 18:12 UTC. The pinned upstream MATLAB
    code
                       and Palu archive are local. The current turn is verified at max.
The Alaska-centered Tohoku stacks retained 82, 77 and 75 stations at 0.25–1, 0.4–1.5 and
                       0.4–2 Hz. The 72 common stations place the 22 s pulse within 6 km
    in
                       all bands. At 101 s the higher bands split into several lobes,
    119 km
                       from the standard-band maximum.
Next milestone         Execute the published MUSICBP MATLAB-language program and project
                       Python solver on matched waveforms, windows, passbands and source
                       grids. Compare both complete spatial fields and their maxima.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Resume here
Execute the published MUSICBP MATLAB-language program and project Python solver on
    matched
    waveforms, windows, passbands and source grids. Compare both complete spatial fields
    and
    their maxima.
Conventional backprojection has outcomes for all 401 catalog earthquakes. Published
    figures
    and movies cover 364 events and 1,456 array runs. The dedicated Tohoku Alaska study
    includes three additional passbands.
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
    separate development comparisons. validation/music-reference/palu-mccc/README.md
    gives
    the original and revised Palu record sections and all 20 time-matched source
    comparisons.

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
