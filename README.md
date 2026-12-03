# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

## Status

```text
RUPTURE IMAGING   2026-12-03 17:50:00 UTC
AI dollars, estimated  $322.66 cumulative | cap $1000
AI time, estimated     max/standard 8.95 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              121.9626 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved (0 nice + 0 non-nice) | 40.3 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           230.85 GB | cap 500 GB
AI estimate through    2026-12-03 17:43:48 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and iteration
                       max

Phase                  Conventional catalog imaging, Tohoku Alaska validation and the Figure
                       1 publication audit are complete. MUSIC remains in reference
                       validation.
Catalog                401 events = 9 original references + 2 additional comparisons + 390
                       catalog-only
Backprojection         11/11 reference images complete | 353/390 catalog-only imaged
50 Hz nearest sample   11/11 reference events | 353/390 catalog-only
10 km station spacing  11/11 reference events | 353/390 catalog-only
0.26 of shortest period 11/11 reference events | 353/390 catalog-only
Published BP media      364/401 earthquakes | 7,981 figures | 1,456 movies on GitHub
Development subsets    3 frozen event images | 0 imaging | separate from final event-wide
                       searches
Acquisition            374 federated inventories | 401 event requests finished
Other event outcomes   0 imaging | 0 insufficient data | 37 provider-limited or failed
                       acquisition | 0 execution errors
Current constraint     No investigator decision is pending. MUSIC remains in reference
                       validation.
Questions for operator  No decision pending. For the ambiguous first P arrivals see
                       validation/mccc-review/README.md. | Current_sticking_points.md
All 1,456 conventional catalog station figures are published on GitHub. The release audit
                       matched every Figure 1 with its local source and publication
                       manifest.
The Alaska-centered Tohoku stacks retained 82, 77 and 75 stations at 0.25–1, 0.4–1.5 and
                       0.4–2 Hz. The 72 common stations place the 22 s pulse within 6 km in
                       all bands. At 101 s the higher bands split into several lobes, 119 km
                       from the standard-band maximum.
Next milestone         The open MUSIC validation is a comparison of the authors’ MATLAB and
                       project Python pseudospectra on identical aligned seismograms,
                       delays, frequencies and time windows.
Forecast               For a compact M7.5 case, the measured four-CPU processing time is
                       about three minutes with prepared waveforms. Larger events have
                       separate estimates in validation/timing/README.md.
```

## Usage/resource caps

AI budget **$1,000** · CPUs **50** · RAM **500 GB** · Project disk **500 GB**

**[USAGE_CAP.txt](USAGE_CAP.txt)** sets the limits for all project jobs combined. CPU and RAM allocations account for other users and leave at least 20% of the host free. The monitor reads edits every minute. [Formatted limits](USAGE_CAP.md) · [PDF](pdfs/USAGE_CAP.pdf)

<!-- /live -->

## Results and programs

**[Catalog figures and animations](catalog_results/README.md)** covers all 401 earthquakes. Open an event for the station map, captioned figures, original movies and network credits.

**[Review the first P arrivals](validation/mccc-review/README.md)** shows the accepted seismograms from 1,553 arrays, with the ambiguous first arrivals first. Mandalay has a paired European record section. Gorkha and Tohoku have independent-array MUSIC comparisons. [Mandalay before and after](validation/mandalay-selection/README.md) · [MUSIC comparisons](validation/music-arrays/README.md)

**[Tohoku from Alaska](validation/tohoku-alaska/README.md)** compares three passbands on 75–82 stations. On the same 72 stations an early pulse agrees within 6 km across frequency. At 101 s the higher bands split into several lobes and their maxima move 119 km.

**[Next-session handoff](README_prompt.md)** records the current phase, publication counts, running services, files to read and the next scientific check. It updates on the UTC ten-minute marks.

The catalog origins are from the USGS. The reference observations come from the seismic networks listed for each earthquake. EarthScope supplied the archived backprojections used for comparison. Meng, Bao and Feng supplied the MUSICBP tutorial data and saved Palu solution. [Data, software and scientific references](REFERENCES.md) · [USGS ComCat](https://doi.org/10.5066/F7MS3QZH) · [IRIS DMC BackProjection](https://doi.org/10.17611/dp/bp.1) · [MUSICBP](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5)

[Reference earthquakes](reference_results/README.md) · [Backprojection guide](guides/backprojection.md) · [EarthScope station lists](validation/earthscope-stations/README.md)

During acquisition, up to six earthquakes share one local request queue. Every earthquake that needs network data first verifies a known EarthScope waveform minute. MUSIC is in reference development on Palu and Tohoku. At Palu, extending the first MCCC window from 10.6 to 30 s removed a 4.35 s split on the original 26 stations. On 44 reselected stations, the MUSIC maximum lies a median of 10 km from the archived conventional maximum over 20 matched window starts. [Download limits and live queue](guides/data-acquisition.md) · [MUSIC guide](guides/music.md) · [Palu alignment and timing comparison](validation/music-reference/palu-mccc/README.md) · [MUSIC reference maps and seismograms](validation/music-reference/README.md)

The programs and their tests are in [codes](codes/). [run_BP.py](codes/run_BP.py) processes one earthquake. [bp_align.py](codes/bp_align.py) measures station corrections and [bp_stack.py](codes/bp_stack.py) forms the beams. [run_catalog.py](codes/run_catalog.py) runs the frozen event list. Coastlines and plate boundaries are in [map_data](map_data/). Shared-host resource controls, status publication and print generation are in [resource_monitoring](resource_monitoring/).

The catalog saves station seismograms, peak histories and selected maps and encodes movies directly from memory. [Compact output and measured graphics times](validation/timing/compact-output.md) · [Wenchuan and Maule instrument-response tests](validation/instrument-response/README.md)

The catalog uses 50 Hz waveforms and nearest-sample P delays. Each point-source test uses the observed station weights. The Wenchuan beam-interval experiment tracks individual pulse locations and rupture velocity across European and Alaskan station sets. [Wenchuan beam sampling and measured peak shifts](validation/beam-interval/README.md) · [Hann taper tests and comparison movies](validation/hann-trimming/README.md) · [Paired source maps](validation/sampling/README.md) · [Event runtimes](validation/timing/README.md)

## Project documents

| Document | Contents | Read online | Print |
|---|---|---|---|
| Project overview | Scientific goal, current phase, resource use and links to results | [Markdown](README.md) | [PDF](pdfs/README.pdf) |
| Sources and acknowledgments | Recording networks, catalog origins, published methods, software and map data | [Markdown](REFERENCES.md) | [PDF](pdfs/REFERENCES.pdf) |
| Current status | Timestamp, estimated AI usage, CPU, RAM, disk and completed events | [Markdown](STATUS.md) | [PDF](pdfs/STATUS.pdf) |
| Detailed status | Four levels of detail, from the operating summary to current measurements and decisions | [Markdown](STATUS_detailed.md) | [PDF](pdfs/STATUS_detailed.pdf) |
| Next-session handoff | Current phase, published media, unresolved decisions and instructions for resuming | [Markdown](README_prompt.md) | [PDF](pdfs/README_prompt.pdf) |
| Shared resource limits | Editable project caps and available capacity on a shared host | [Markdown](USAGE_CAP.md) | [PDF](pdfs/USAGE_CAP.pdf) |
| Scientific specification | Scope, catalog, methods and required outputs | [Markdown](metaprompt.md) | [PDF](pdfs/metaprompt.pdf) |
| Project instructions | Working directory, resource guard and validation requirements | [Markdown](AGENTS.md) | [PDF](pdfs/AGENTS.pdf) |
| Investigator questions | Open questions, dependencies and decisions awaiting input | [Markdown](Current_sticking_points.md) | [PDF](pdfs/Current_sticking_points.pdf) |
| Decisions | Scientific and implementation choices and their consequences | [Markdown](DECISIONS.md) | [PDF](pdfs/DECISIONS.pdf) |
| Iteration history | Investigator criticisms, corrections and validation checks | [Markdown](Project_iteration.md) | [PDF](pdfs/Project_iteration.pdf) |
| Tillicum guide | Preparing data and submitting a Slurm catalog job | [Markdown](TILLICUM.md) | [PDF](pdfs/TILLICUM.pdf) |

The Markdown copies of text reports wrap for reading. The status reports, handoff and [editable limits](USAGE_CAP.txt) are also available as plain text.
