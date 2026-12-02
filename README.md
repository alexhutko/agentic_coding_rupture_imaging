# Earthquake rupture imaging

The goal is to image where and when large earthquakes radiate seismic waves and test each inference against observations and published studies. **This project is developed by AI using publicly available data.** The project is validating a new backprojection implementation based on the IRIS/EarthScope program. Palu tests reproducibility against the archived Australian-array product. The larger Maule, Tohoku and Wenchuan ruptures are the primary tests of source motion. Catalog production is awaiting those tests. [Current sticking points and questions](Current_sticking_points.md)

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 05:40:41 UTC
AI dollars, estimated  $105.93 cumulative | cap $1000
AI time, estimated     max/standard 0.94 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              5.9695 core-h | peak 47.3 busy CPUs | cap 80
Local memory peak      8.78 GB | cap 500 GB
Project disk           4.34 GB | cap 500 GB
AI estimate through    2026-12-02 05:40:40 UTC | unpriced or missing 0
Active reference jobs  1 | within limits | reasoning floor xhigh; validation and iteration max

Phase                  Developing and validating backprojection | catalog production on hold
Catalog                401 events = 9 development + 392 production | post-restart production 0/392
Reason for hold        Source tracking, spatial resolution and array dependence are unqualified. Other methods await backprojection validation.
Questions for operator  None pending | Current_sticking_points.md
Reference testing       All nine have observed images. Comparing arrays, reference products, source-grid spacing and station counts.
The independent Wenchuan EU scan took 15.65 s on one CPU and 3.82 s on four. Its European and North American arrays recover northeastward migration.
Next milestone         Finish the array and station-count comparisons, review the printed figures and decoded movies, and publish the reference series.
Forecast               Measured scan-only timings are available. Whole-catalog costs depend on acquisition, array count and output rendering.
```

<!-- /live -->

## EarthScope reference

On identical inputs, all 181 square-root frames match an independent invocation of the pinned EarthScope program. The 2018 archive and the current run both place the strongest burst at 9 s, 11.1 km apart. The later burst shifts from 30 to 34 s and by 35.2 km. Both calibrated stacks recover a stationary injection, yet its apparent location migrates in later frames. The single array supports early and later southern radiation. It leaves rupture speed unresolved. [Palu comparison, waveforms and movies](guides/backprojection.md) · [Captioned figure plates](pdfs/guides/palu-figures.pdf) · [Numerical evidence](validation/palu-au) · [2018 archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

| Project document | Print |
|---|---|
| [Scientific specification](metaprompt.md) | [PDF](pdfs/metaprompt.pdf) |
| [Investigator’s criticisms and iteration history](Project_iteration.md) | [PDF](pdfs/Project_iteration.pdf) |
| [Backprojection reference guide](guides/backprojection.md) | [PDF](pdfs/guides/backprojection.pdf) |
| [System status](STATUS.txt) and [detailed status](STATUS_detailed.txt) | [Status PDF](pdfs/STATUS.pdf) · [Detailed PDF](pdfs/STATUS_detailed.pdf) |
| [Handoff](README_prompt) and [operator decisions](DECISIONS.md) | [Handoff PDF](pdfs/README_prompt.pdf) · [Decisions PDF](pdfs/DECISIONS.pdf) |
| [Resource limits](USAGE_CAP.txt) and [operating instructions](AGENTS.md) | [Limits PDF](pdfs/USAGE_CAP.pdf) · [Instructions PDF](pdfs/AGENTS.pdf) |
| [Tillicum guide](TILLICUM.md) | [PDF](pdfs/TILLICUM.pdf) |

The limits apply to the entire project. Shared hosts must leave at least 20% of CPU and RAM available after accounting for other users. The status timer checks limits every minute and publishes every ten minutes without an AI call. Raw data, private credentials and the verbatim original prompt stay outside Git.
