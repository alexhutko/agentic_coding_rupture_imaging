# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-03 16:50:02 UTC
AI dollars, estimated  $295.74 cumulative | cap $1000
AI time, estimated     max/standard 8.10 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              118.3671 core-h | now 16.9 busy | peak 48.9 | cap 50
CPU allocation         23 reserved | 39.8 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.04 GB | cap 500 GB
AI estimate through    2026-12-03 16:49:52 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection data-selection review. MUSIC development on
    Tohoku.
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         10/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   10/11 reference events | 353/390 catalog-only
10 km station spacing  10/11 reference events | 353/390 catalog-only
0.26 of shortest period 10/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Checking which published station corrections are sensitive to the
                       first-window length and the 0.30 or 0.50 stack-amplitude
    criterion.
Questions for operator  None required to begin. Ambiguous event and array alignments
    will
                       appear first on the visual review page. |
    Current_sticking_points.md
Reviewing first-P alignment across the catalog, testing Mandalay Europe and developing
    MUSIC
                       on Tohoku.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from
    4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Compare Mandalay Europe before and after station selection,
    inspect
                       the catalog alignment gallery and test Tohoku against two
    published
                       arrays.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Resume here
Compare Mandalay Europe before and after station selection, inspect the catalog
    alignment
    gallery and test Tohoku against two published arrays.
All 401 backprojection outcomes are final. MUSIC is in reference development on Palu and
    Tohoku. Later methods in the scientific specification are compressive sensing and
    multiple centroid moment tensors.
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
