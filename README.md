# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 09:00:00 UTC
AI dollars, estimated  $122.71 cumulative | cap $1000
AI time, estimated     max/standard 1.58 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              6.3488 core-h | peak 47.3 busy CPUs | cap 50
Local memory peak      8.78 GB | cap 500 GB
Project disk           2.09 GB | cap 500 GB
AI estimate through    2026-12-02 09:00:00 UTC | unpriced or missing 0
Active reference jobs  1 | within limits | reasoning floor xhigh; validation and iteration max

Phase                  Backprojection development and reference validation
Catalog                401 events = 9 development + 392 production | post-restart production 0/392
Current constraint     Reference validation is in progress. The catalog follows the reference comparisons.
Questions for operator  None pending | Current_sticking_points.md
Checking reference earthquakes; federated data acquisition is active.
Kaikōura fixed-input check: 48/53 original stations passed; 25 versus 50 Hz changed pair lags by at most 0.00020 s.
Next milestone         Complete event-wide reference comparisons and then image the rest of the frozen catalog.
Forecast               Kaikōura fixed-input run: 86 s end to end on a six-CPU reservation. It used a single array of 48 stations and cached observations. Large-event costs are being measured.
```

<!-- /live -->

[Reference earthquakes](reference_results/README.md) · [Scientific specification](metaprompt.md) · [Iteration history](Project_iteration.md) · [Investigator decisions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.txt) · [Handoff](README_prompt) · [Resource limits](USAGE_CAP.txt) · [Tillicum](TILLICUM.md)

The program starts in run_BP.py. bp_data.py selects vertical seismograms, bp_align.py measures P arrival corrections, and bp_stack.py calculates linear and signed Nth-root beams. The working basis is the investigator-supplied Backprojection implementation.
