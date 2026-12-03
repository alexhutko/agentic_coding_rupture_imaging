# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-03 05:40:06 UTC
AI dollars, estimated  $258.57 cumulative | cap $1000
AI time, estimated     max/standard 7.26 h | xhigh/fast 0.08 h | xhigh/standard 4.14 h
Local CPU              114.3317 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         2 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           309.91 GB | cap 500 GB
AI estimate through    2026-12-03 05:39:39 UTC | unpriced or missing 0
Active worker groups   1 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Backprojection catalog publication and MUSIC first-arrival review
Catalog                401 events = 9 original references + 2 additional comparisons +
    390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      244/401 earthquakes | 5,423 figures | 990 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final
    event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     Palu first-arrival validation requires a max-effort turn. Catalog
                       acquisition uses its separate EarthScope preflight.
Questions for operator  Resume this thread at max for scientific validation |
                       Current_sticking_points.md
Catalog backprojection has a final processing outcome for all 401 earthquakes.
    Publishing
                       the 364 imageable events. Palu MUSIC alignment remains under
    review.
The final BP inventory contains 7,981 figures and 1,456 animations. Acquisition failed
    for
                       27 events; ten further events had too few usable stations for any
                       array.
Next milestone         Reconcile the published catalog against the 364 completed BPs. At
                       verified max effort, measure the Palu first arrivals before
                       re-imaging its two MUSIC windows.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Resume here
Reconcile the published catalog against the 364 completed BPs. At verified max effort,
    measure the Palu first arrivals before re-imaging its two MUSIC windows.
401 frozen earthquakes. The BP catalog and later methods remain authorized. The open
    question concerns the active reasoning setting for Palu validation.
Read Current_sticking_points.md before interpreting Palu. It records the open first-P
    alignment issue and the evidence required to release the independent source
    positions.
    The 50-station MUSICBP comparison uses the authors’ own corrections.

Working files
On sermeq use the canonical agentic_coding_rupture_imaging checkout. Read AGENTS.md,
    USAGE_CAP.txt, metaprompt.md, the private original prompt, Project_iteration.md, and
    .status/restart-handoff.md. Verify max in the current turn before scientific
    validation
    or iteration. Other project work requires xhigh or higher.
catalog/events.csv is the frozen event list. catalog_results/README.md locates the
    production figures, movies and data credits. reference_results/README.md contains
    the
    separate development comparisons. validation/music-reference/README.md retains the
    original Palu seismograms and the two-window measurements.

Running operations
The host stores final BP outcomes under results/backprojection/progress in the project
    directory. Check existing workers and receipts before launching a job. Use the
    shared
    resource guard for local processing and the shared queue for live FDSN access. The
    catalog publication service checks for completed events every ten minutes. To
    reconcile
    a figure-only redraw, run python3 resource_monitoring/publish_catalog.py sync
    --force
    from the canonical checkout.
The separate status timer refreshes and pushes this handoff on the UTC :00, :10, :20,
    :30,
    :40 and :50 marks. STATUS_detailed.txt contains the full operating history.
```
