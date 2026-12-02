# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 09:40:00 UTC
AI dollars, estimated  $136.74 cumulative | cap $1000
AI time, estimated     max/standard 2.24 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              7.4706 core-h | peak 47.3 busy CPUs | cap 50
Local memory peak      9.39 GB | cap 500 GB
Project disk           6.32 GB | cap 500 GB
AI estimate through    2026-12-02 09:39:47 UTC | unpriced or missing 0
Active worker groups   5 | within limits | reasoning floor xhigh; validation and iteration max

Phase                  Backprojection development and reference validation
Catalog                401 events = 9 original references + 2 additional comparisons + 390 catalog-only
Backprojection         0/11 reference images complete | 0/390 catalog-only imaged
Development subsets    1 frozen event images | 2 imaging | separate from final event-wide searches
Acquisition            9 federated inventories | 0 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 0 execution errors
Current constraint     Reference validation is in progress. The catalog follows the reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Checking reference earthquakes; federated data acquisition is active.
Kaikōura ANT: the 25% first-pass window reached +17.12 s; 50% was first reached at +68.56 s. Wenchuan has six arrays in a frozen validation subset.
Next milestone         Complete event-wide reference comparisons and then image the rest of the frozen catalog.
Forecast               Complete revised Kaikōura Antarctic run (51 stations, cached data, figures and movie): 157 s on one CPU, 88 s on four; a separate one-CPU run took 150 s.
```

<!-- /live -->

[Backprojection guide](guides/backprojection.md) · [Reference earthquakes](reference_results/README.md) · [Scientific specification](metaprompt.md) · [Iteration history](Project_iteration.md) · [Investigator decisions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.txt) · [Handoff](README_prompt) · [Resource limits](USAGE_CAP.txt) · [Tillicum](TILLICUM.md)

The program starts in run_BP.py. bp_data.py selects vertical seismograms, bp_align.py measures P arrival corrections, and bp_stack.py calculates linear and signed Nth-root beams. The working basis is the investigator-supplied Backprojection implementation.
