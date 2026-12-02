# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

## Status

```text
RUPTURE IMAGING   2026-12-02 18:20:00 UTC
AI dollars, estimated  $183.98 cumulative | cap $1000
AI time, estimated     max/standard 4.63 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              75.9369 core-h | now 10.0 busy | peak 47.3 | cap 50
CPU allocation         17 reserved | 50.0 available to project incl. reservations
Local memory peak      88.30 GB | cap 500 GB
Project disk           132.24 GB | cap 500 GB
AI estimate through    2026-12-02 18:19:28 UTC | unpriced or missing 0
Active worker groups   12 | within limits | reasoning floor xhigh; validation and iteration
                       max

Phase                  Backprojection catalog execution
Catalog                401 events = 9 original references + 2 additional comparisons + 390
                       catalog-only
Backprojection         0/11 reference images complete | 3/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 3/390 catalog-only
10 km station spacing  0/11 reference events | 3/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final event-wide
                       searches
Acquisition            108 federated inventories | 14 event requests finished
Other event outcomes   11 imaging | 0 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Station-spacing validation is complete. The catalog uses 50 Hz nearest-sample waveforms and
                       a 10 km minimum interstation spacing after SNR and MCCC checks.
Across six observed sources, all peak times were unchanged and the largest shift was 2.70 km
                       at 10 km station spacing. The projected reduction in complete
                       Wenchuan and Mandalay runtimes is 0.7% and 1.4%.
Next milestone         Preserve the earlier 50 Hz inputs and results, bring completed
                       catalog events to the reviewed settings and continue processing new
                       federated data.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```

## Usage/resource caps

AI budget **$1,000** · CPUs **50** · RAM **500 GB** · Project disk **500 GB**

**[USAGE_CAP.txt](USAGE_CAP.txt)** sets the limits for all project jobs combined. CPU and RAM allocations account for other users and leave at least 20% of the host free. The monitor reads edits every minute. [Formatted limits](USAGE_CAP.md) · [PDF](pdfs/USAGE_CAP.pdf)

<!-- /live -->

## Results and programs

[Reference earthquakes](reference_results/README.md) · [Backprojection guide](guides/backprojection.md) · [EarthScope station lists](validation/earthscope-stations/README.md)

The programs and their tests are in [codes](codes/). [run_BP.py](codes/run_BP.py) processes one earthquake. [bp_align.py](codes/bp_align.py) measures station corrections and [bp_stack.py](codes/bp_stack.py) forms the beams. [run_catalog.py](codes/run_catalog.py) runs the frozen event list. Coastlines and plate boundaries are in [map_data](map_data/). Shared-host resource controls, status publication and print generation are in [resource_monitoring](resource_monitoring/).

The catalog uses 50 Hz waveforms and nearest-sample P delays. Each point-source test uses the observed station weights. The European Wenchuan and Mandalay arrays provide the compact-peak sampling comparisons. [Paired source maps](validation/sampling/README.md) · [Event runtimes](validation/timing/README.md)

## Project documents

| Document | Contents | Read online | Print |
|---|---|---|---|
| Project overview | Scientific goal, current phase, resource use and links to results | [Markdown](README.md) | [PDF](pdfs/README.pdf) |
| Current status | Timestamp, estimated AI usage, CPU, RAM, disk and completed events | [Markdown](STATUS.md) | [PDF](pdfs/STATUS.pdf) |
| Detailed status | Four levels of detail, from the operating summary to current measurements and decisions | [Markdown](STATUS_detailed.md) | [PDF](pdfs/STATUS_detailed.pdf) |
| Handoff prompt | Current work, supporting files and instructions for resuming | [Markdown](README_prompt.md) | [PDF](pdfs/README_prompt.pdf) |
| Shared resource limits | Editable project caps and available capacity on a shared host | [Markdown](USAGE_CAP.md) | [PDF](pdfs/USAGE_CAP.pdf) |
| Scientific specification | Scope, catalog, methods and required outputs | [Markdown](metaprompt.md) | [PDF](pdfs/metaprompt.pdf) |
| Project instructions | Working directory, resource guard and validation requirements | [Markdown](AGENTS.md) | [PDF](pdfs/AGENTS.pdf) |
| Investigator questions | Open questions, dependencies and decisions awaiting input | [Markdown](Current_sticking_points.md) | [PDF](pdfs/Current_sticking_points.pdf) |
| Decisions | Scientific and implementation choices and their consequences | [Markdown](DECISIONS.md) | [PDF](pdfs/DECISIONS.pdf) |
| Iteration history | Investigator criticisms, corrections and validation checks | [Markdown](Project_iteration.md) | [PDF](pdfs/Project_iteration.pdf) |
| Tillicum guide | Preparing data and submitting a Slurm catalog job | [Markdown](TILLICUM.md) | [PDF](pdfs/TILLICUM.pdf) |

The Markdown copies of text reports wrap for reading. The status reports, handoff and [editable limits](USAGE_CAP.txt) are also available as plain text.
