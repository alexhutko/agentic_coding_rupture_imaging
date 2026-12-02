# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

```text
RUPTURE IMAGING   2026-12-02 15:57:51 UTC
AI dollars, estimated  $167.93 cumulative | cap $1000
AI time, estimated     max/standard 3.86 h | xhigh/fast 0.08 h | xhigh/standard 3.61 h
Local CPU              67.0178 core-h | now 2.0 busy | peak 47.3 | cap 50
CPU allocation         11 reserved | 50.0 available to project incl. reservations
Local memory peak      78.18 GB | cap 500 GB
Project disk           88.18 GB | cap 500 GB
AI estimate through    2026-12-02 15:57:49 UTC | unpriced or missing 0
Active worker groups   3 | within limits | reasoning floor xhigh; validation and iteration
                       max

Phase                  Backprojection reference comparisons and validation
Catalog                401 events = 9 original references + 2 additional comparisons + 390
                       catalog-only
Backprojection         10/11 reference images complete | 0/390 catalog-only imaged
50 Hz nearest sample   0/11 reference events | 0/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final event-wide
                       searches
Acquisition            87 federated inventories | 13 event requests finished
Other event outcomes   1 imaging | 0 insufficient data | 0 execution errors
Current constraint     The shared queue starts the 50 Hz series after the last original
                       reference calculation. Each subsequent event starts when its
                       federated acquisition and host resources are ready.
Questions for operator  None pending | Current_sticking_points.md
The 50 Hz nearest-sample catalog solver is ready. Reference and catalog imaging share the
                       local CPU and RAM allowance.
Palu took 317 s with the original solver and 172 s with 50 Hz sampling and the shared
                       point-source pulse on four CPUs, including the figures and movies.
Next milestone         Preserve the original reference runs, process the references and the
                       remaining events at 50 Hz, and compare reviewed reference products
                       with EarthScope.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```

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
