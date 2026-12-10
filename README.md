# Earthquake rupture imaging

We use teleseismic P waves to compare the path, extent and apparent speed of rupture with signed third-root backprojection (N = 3), MUSIC and compressive sensing. Long-period multiple centroid moment tensors (multi-CMT) give an independent estimate of moment release. This project was developed by AI using publicly available seismic data. The catalog contains 401 earthquakes.

## Catalog results

**[Browse rupture images and movies for 401 earthquakes](catalog_comparisons/README.md)**

Each event page opens with time-integrated BP, MUSIC and compressive-sensing maps, followed by rupture velocity. [Standalone BP and W-phase fits](catalog_results/README.md)

<!-- live -->

## Status

```text
RUPTURE IMAGING   2026-12-10 06:07:18 UTC
Codex dollars, est.    $922.92 cumulative | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50 h
Claude, at API prices  $50.75 | 1.47 h active | since 2026-12-08
Local CPU              591.0336 core-h | now 4.3 busy | peak 51.9 | cap 50
CPU allocation         13 reserved (13 nice + 0 non-nice) | 50.0 available incl. reserved
Local memory peak      119.60 GB | cap 500 GB
Project disk           468.75 GB | cap 500 GB
Phase                  Full catalog published. The six-minute download test and six-event
                       calibration review are complete.
Native BP rebuild      400/401 completed | 394 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on GitHub
BP archive on GitHub   395/401 earthquakes imaged | 9,562 figures | 2,198 movies | rebuilt
                       edition
Current constraint     All six reference earthquakes have calibration outcomes on two
                       arrays. The catalog and validation pages are available for review.
```

[Full status](STATUS.md) · [Detailed status](STATUS_detailed.md)

## Usage/resource caps

AI budget **$1,000** · CPUs **50** · RAM **500 GB** · Project disk **500 GB**

**[USAGE_CAP.txt](USAGE_CAP.txt)** sets the limits for all project jobs combined. CPU and RAM allocations account for other users and leave at least 20% of the host free. The monitor reads edits every minute. [Formatted limits](USAGE_CAP.md) · [PDF](pdfs/USAGE_CAP.pdf)

<!-- /live -->

## Where to start

[Working decisions and comparison figures](Working_Decisions.md)

[Choose a method](guides/README.md) · [Station selection and alignment](guides/station-selection.md) · [Full-resolution results by earthquake](catalog_comparisons/README.md)

**Method guides** · [Backprojection](guides/backprojection.md) · [MUSIC](guides/music.md) · [Compressive sensing](guides/compressive-sensing.md) · [Multiple centroid moment tensors](guides/multi-cmt.md). The guide tables give fast and full runtimes and the length of record needed. [Choose a method](guides/README.md) · [Four methods on six earthquakes](paper/comparisons/README.md)

**Scientific and software credit.** The BP code follows the investigator’s Backprojection implementation and the IRIS DMC algorithm. MUSIC follows Meng, Bao and Feng’s MATLAB release. CS follows Yin’s MATLAB implementation and the work of Yao, Gerstoft, Shearer and Mecklenbräuker and of Yin, Denolle and Yao. Multi-CMT is an independent Python implementation of the long-period methods of Tsai and colleagues and Duputel and colleagues, using Wang and colleagues’ Fortran QSSP. [IRIS DMC BP](https://doi.org/10.17611/dp/bp.code.1) · [MUSICBP](https://github.com/lsmeng/MUSICBP) · [CSBP](https://github.com/yinjiuxun/CSBP) · [Multi-CMT sources](guides/multi-cmt.md) · [References and data credits](REFERENCES.md)

| I want to… | Open |
|---|---|
| Run BP, MUSIC and CS on the same stations | [First run with run_rupture_imaging](guides/README.md) · [Regional array tests](validation/regional-arrays/README.md) |
| See effects of weighting and corrections | [BP and MUSIC on the same seismograms](validation/station-treatments/README.md) |
| Download waveform data and choose timeouts | [Download rules](guides/data-acquisition.md) · [Measured station returns at three timeout settings](validation/download-timeouts/README.md) |
| Estimate moment release and compare it with P radiation | [Run multi-CMT](guides/multi-cmt.md) · [Eight earthquakes and three literature benchmarks](validation/multi-cmt/README.md) · [Four-method figures and movies](paper/comparisons/README.md#four-methods-on-six-earthquakes) |
| Read what changes a rupture image | [Paper draft](paper/README.md) · [Supporting information](paper/supporting-information.md) |
| Compare the six reference earthquakes | [Tohoku, Illapel, Gorkha, Wharton Basin, Wenchuan and Maule](paper/comparisons/README.md) |
| Compare compressive sensing, third-root BP and MUSIC | [Six earthquakes, twelve arrays](validation/compressive-sensing/README.md) · [Run the Tohoku example](guides/compressive-sensing.md) |
| Find the figures, movies and station lists for an earthquake | [BP, MUSIC and CS catalog](catalog_comparisons/README.md) · [Original BP catalog](catalog_results/README.md) · [Reference events](reference_results/README.md) |
| Check station selection or a BP parameter | [Mandalay alignment before and after](validation/mandalay-selection/README.md) · [Data selection and BP parameter tuning](validation/README.md) |
| Find the implementation | [MUSIC and the slowness correction](guides/music.md#reference-windows-and-apparent-source-migration) · [Time-domain stacking](codes/bp_stack.py) · [MUSIC](codes/music.py) · [Calibration](codes/sebp.py) |
| Resume work or administer the project | [Session handoff](README_prompt.md) · [Questions for the investigator](Current_sticking_points.md) · [Project documents and PDFs](#project-documents) |

The recording networks are credited on each event page. EarthScope supplied the comparison backprojections. Meng, Bao and Feng supplied MUSICBP, and Jiuxun Yin supplied CSBP and the Tohoku records. The multi-CMT inversion follows Tsai, Duputel and colleagues and calculates Green functions with Wang and colleagues’ QSSP. [Sources and acknowledgments](REFERENCES.md) · [EarthScope data product](https://doi.org/10.17611/dp/bp.1) · [MUSICBP](https://github.com/lsmeng/MUSICBP)

## Project documents

<details>
<summary>Operating reports, specifications and print copies</summary>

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

</details>
