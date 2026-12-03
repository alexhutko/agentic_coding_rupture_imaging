# Handoff prompt

[Plain text](README_prompt) · [PDF](pdfs/README_prompt.pdf)

[Catalog figures and movies](catalog_results/README.md) · [Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · [Palu MUSIC review](validation/music-reference/README.md)

```text
Earthquake rupture imaging · next-session handoff
RUPTURE IMAGING   2026-12-03 17:30:00 UTC
AI dollars, estimated  $315.26 cumulative | cap $1000
AI time, estimated     max/standard 8.76 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              121.1882 core-h | now 5.6 busy | peak 48.9 | cap 50
CPU allocation         32 reserved (32 nice + 0 non-nice) | 50.0 available incl.
    reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.67 GB | cap 500 GB
AI estimate through    2026-12-03 17:30:00 UTC | unpriced or missing 0
Active worker groups   2 | within limits | reasoning floor xhigh; validation and
    iteration
                       max

Phase                  Catalog BP complete. Tohoku Alaska frequency validation
    completed.
                       Publishing revised station figures.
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
Current constraint     No investigator hold. Catalog figures are being rebuilt from
    archived
                       observations and saved station corrections.
Questions for operator  No decision pending. Review uncertain first-P alignments on the
                       catalog record-section page. | Current_sticking_points.md
The three-band Tohoku comparison is complete. The remaining catalog task is publishing
                       accepted-station Figure 1 maps.
Tohoku Alaska retained 82, 77 and 75 stations in three passbands. On 72 common stations
    the
                       fixed-time 101 s maxima shift 119 km and split into several
    lobes.
Next milestone         Verify all 1,456 revised Figure 1 PDFs against their
    accepted-station
                       records and GitHub manifests. Continue MUSIC reference validation
                       beyond the published two-array comparisons.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.

Resume here
Verify all 1,456 revised Figure 1 PDFs against their accepted-station records and GitHub
    manifests. Continue MUSIC reference validation beyond the published two-array
    comparisons.
All 401 acquisitions have outcomes. The catalog contains 1,456 conventional array
    images;
    the Alaska frequency study is separate.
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
