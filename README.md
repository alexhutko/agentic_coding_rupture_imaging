# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

## Status

```text
RUPTURE IMAGING   2026-12-03 00:40:00 UTC
AI dollars, estimated  $235.05 cumulative | cap $1000
AI time, estimated     max/standard 6.79 h | xhigh/fast 0.08 h | xhigh/standard 3.68 h
Local CPU              95.5801 core-h | now 29.6 busy | peak 48.9 | cap 50
CPU allocation         45 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           250.42 GB | cap 500 GB
AI estimate through    2026-12-03 00:39:41 UTC | unpriced or missing 0
Active worker groups   40 | within limits | reasoning floor xhigh; validation and iteration
                       max

Phase                  Backprojection catalog execution and MUSIC reference development
Catalog                401 events = 9 original references + 2 additional comparisons + 390
                       catalog-only
Backprojection         11/11 reference images complete | 94/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 94/390 catalog-only
10 km station spacing  11/11 reference events | 94/390 catalog-only
0.26 of shortest period 11/11 reference events | 94/390 catalog-only
Development subsets    3 frozen event images | 0 imaging | separate from final event-wide
                       searches
Acquisition            145 federated inventories | 139 event requests finished
Other event outcomes   37 imaging | 3 insufficient data | 0 execution errors
Current constraint     Ready events share available CPU and RAM. Other events await
                       federated input.
Questions for operator  None pending | Current_sticking_points.md
Backprojection workers are imaging completed station selections while the bounded shared
                       downloader acquires later events. MUSIC reference development is
                       active.
119 previously completed station selections were released with their provider gaps recorded.
                       EarthScope is first and its known waveform minute is checked before
                       each event makes live requests.
Next milestone         Check live download receipts and complete the first MUSIC comparisons
                       on Palu and Tohoku.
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

The catalog saves station seismograms, peak histories and selected maps and encodes movies directly from memory. [Compact output and measured graphics times](validation/timing/compact-output.md) · [Wenchuan and Maule instrument-response tests](validation/instrument-response/README.md)

The catalog uses 50 Hz waveforms and nearest-sample P delays. Each point-source test uses the observed station weights. The Wenchuan beam-interval experiment tracks individual pulse locations and rupture velocity across European and Alaskan station sets. [Wenchuan beam sampling and measured peak shifts](validation/beam-interval/README.md) · [Hann taper tests and comparison movies](validation/hann-trimming/README.md) · [Paired source maps](validation/sampling/README.md) · [Event runtimes](validation/timing/README.md)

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
