# Earthquake rupture imaging

The goal is to image where and when large earthquakes radiate seismic waves and test each inference against observations and published studies. **This project is developed by AI using publicly available data.** The project is validating a new backprojection implementation based on the IRIS/EarthScope program. Palu tests reproducibility against the archived Australian-array product. The larger Maule, Tohoku and Wenchuan ruptures are the primary tests of source motion. Catalog production is awaiting those tests. [Current sticking points and questions](Current_sticking_points.md)

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 06:10:00 UTC
AI dollars, estimated  $112.66 cumulative | cap $1000
AI time, estimated     max/standard 1.24 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              6.2373 core-h | peak 47.3 busy CPUs | cap 80
Local memory peak      8.78 GB | cap 500 GB
Project disk           5.27 GB | cap 500 GB
AI estimate through    2026-12-02 05:59:14 UTC | unpriced or missing 0
Active reference jobs  0 | within limits | reasoning floor xhigh; validation and iteration max

Phase                  Backprojection reference validation | nine events imaged | catalog on hold
Catalog                401 events = 9 development + 392 production | post-restart production 0/392
Reason for hold        Tohoku’s strongest subevent remains processing-dependent. At Wenchuan, two almost equal maxima are 197 km apart. Other methods await BP qualification.
Questions for operator  None pending | Current_sticking_points.md
Reference results       9 earthquakes, 22 event–array images, 9 comparison movies. See reference_results/README.md.
Maule and Wenchuan reproduce published migration features. Tohoku’s European peak is 70 s versus 112 s in the archive.
Next milestone         Qualify when position, multiple candidate locations or timing alone can be reported across arrays and passbands.
Forecast               Measured scan medians (1/4 CPUs): Palu 0.472/0.201 s, Wenchuan EU 15.65/3.82 s. Acquisition, QC and rendering have separate costs.
```

<!-- /live -->

## Backprojection source and results

The numerical beamformer is the function named `backproject`. It shifts each P-wave record by the travel-time difference from a trial source, sums the signed square roots of the station samples and measures the power of that sum through time. Independent trial sources run simultaneously on the requested CPUs. [Read the beamformer](rupture_imaging/backprojection.py) · [Step-by-step method](guides/source-tracking.md)

The release includes 22 array images for nine reference earthquakes. Each earthquake has observed waveforms, receiver maps, a source-time table, injected-source tests and a movie. Maule, Tohoku and Wenchuan test source migration. Palu tests reproduction of EarthScope’s calculation on fixed inputs. [Open the reference results](reference_results/README.md) · [Validation and timings](validation/fine-grid/README.md) · [Current sticking points](Current_sticking_points.md)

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
