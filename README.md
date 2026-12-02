# Earthquake rupture imaging

The goal is to image where and when large earthquakes radiate seismic waves and to test each inference against observations and published studies. **This project is developed by AI using publicly available data.** The investigator withdrew the first implementation. Backprojection is being restarted from the published IRIS/EarthScope program. Conventional BP must pass reference-event review before work on MUSIC, compressive sensing, multiple centroid moment tensors or catalog production resumes.

<!-- live -->

```text
RUPTURE IMAGING   2026-12-01 18:57:20 PST
AI dollars, estimated  $75.20 cumulative | cap $1000
AI time, estimated     xhigh/fast 0.10 h | xhigh/standard 3.21 h
Local CPU              2.4880 core-h | peak 12.5 busy CPUs | cap 80
Local memory peak      2.21 GB | cap 500 GB
Project disk           1.34 GB | cap 500 GB
AI estimate through    2026-12-01 18:57:18 PST | unpriced or missing 0
Active reference jobs  4 | within limits | reasoning floor xhigh

Palu backprojection reference qualification in progress.
A frozen-input 169-point run reproduced the original EarthScope peak table and station file byte for byte. Its 36 final records include 27 BHZ and 9 HHZ channels. Full-resolution comparison pending.
Next milestone         Compare square-root and linear results on 3,782 points, verify both movies, and test the point-source weights against station-specific synthetics.
Forecast               First matched-case benchmark, roughly 0.5–1.5 active AI h at xhigh/standard and $10–40 additional (planning estimate). Whole-catalog forecast pending rebenchmark.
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
