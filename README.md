# Earthquake rupture imaging

This AI-developed project images teleseismic P waves from large earthquakes using publicly available observations. The frozen catalog contains 401 earthquakes. Regional backprojection and a lower-frequency global stack are compared with EarthScope and published source histories before catalog interpretation.

<!-- live -->

## Status

```text
RUPTURE IMAGING   2026-12-03 16:10:00 UTC
AI dollars, estimated  $284.69 cumulative | cap $1000
AI time, estimated     max/standard 7.74 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Local CPU              116.5851 core-h | now 0.0 busy | peak 48.9 | cap 50
CPU allocation         0 reserved | 50.0 available to project incl. reservations
Local memory peak      119.60 GB | cap 500 GB
Project disk           311.60 GB | cap 500 GB
AI estimate through    2026-12-03 15:26:40 UTC | unpriced or missing 0
Active worker groups   0 | within limits | reasoning floor xhigh; validation and iteration
                       max

Phase                  Backprojection catalog and figure revisions complete. MUSIC in
                       reference validation.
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
Current constraint     Aperture sensitivity limits interpretation of Palu’s later 20–30 s
                       window. Withholding three eastern stations moves its MUSIC maximum
                       192 km.
Questions for operator  None. The next validation uses the existing authorization. |
                       Current_sticking_points.md
Validated the Palu MUSIC first-P alignment and matched 20 archived source windows. The
                       catalog backprojection figure revisions are verified.
M7.5 Palu, same 26 stations: a 30 s first MCCC window reduces the P crest split from 4.35 s
                       to 0.01 s. On 44 stations the median MUSIC separation from the
                       archived conventional maximum is 10.0 km over 20 matched windows.
Next milestone         Check MUSIC source positions against an independent array and its
                       point-source response before interpreting rupture migration or
                       scaling MUSIC to the catalog. See
                       validation/music-reference/palu-mccc/README.md.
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
