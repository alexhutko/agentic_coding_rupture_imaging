# Earthquake rupture imaging

The goal is to image where and when large earthquakes radiate seismic waves and to test each inference against observations and published studies. **This project is developed by AI using publicly available data.** The investigator withdrew the first implementation. Backprojection is being restarted from the published IRIS/EarthScope program. Conventional BP must pass reference-event review before work on MUSIC, compressive sensing, multiple centroid moment tensors or catalog production resumes.

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 03:28:23 UTC
AI dollars, estimated  $84.90 cumulative | cap $1000
AI time, estimated     max/standard 0.02 h | xhigh/fast 0.10 h | xhigh/standard 3.57 h
Local CPU              4.6415 core-h | peak 12.5 busy CPUs | cap 80
Local memory peak      8.78 GB | cap 500 GB
Project disk           1.41 GB | cap 500 GB
AI estimate through    2026-12-02 03:28:23 UTC | unpriced or missing 0
Active reference jobs  2 | within limits | reasoning floor xhigh; validation and iteration max

Square-root backprojection matches native output. Linear point-source control failed.
All 181 square-root observed rows match the independent native run. The signed linear recipe puts a known point source at -30 s, about 390 km from the injection. Its observed maximum is also on a time boundary.
Next milestone         At max effort, verify the two linear beam-power runs and both source injections, inspect the paired movies and publish measured results.
Forecast               Remaining Palu qualification estimated at 0.1–0.4 active AI hours at max/standard, about $3–$15. Catalog forecast pending qualification.
```

<!-- /live -->

## EarthScope reference

The first case is the 2018 Palu, Indonesia earthquake recorded towards Australia. The driver invokes the upstream main program on raw MiniSEED and epoch-matched StationXML. The source, package versions, settings, receiver list, input checksums and comparison with the historical EarthScope product belong with each result. [Reference guide](guides/backprojection.md) · [EarthScope implementation](https://github.com/iris-edu/backprojection) · [Palu archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/)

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
