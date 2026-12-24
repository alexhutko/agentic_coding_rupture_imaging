# Earthquake rupture imaging

## Six methods, the same 401 earthquakes, tested against each other

| Method | What it shows | Earthquakes | Guide |
|---|---|---:|---|
| **Backprojection (BP)** | Where coherent P waves came from, second by second | 398 | **[BP guide](guides/backprojection.md)** |
| **BP smearing removed** (new) | The BP sources, with the smearing of the array taken out | 394 | **[Guide](guides/deconvolution.md)** · **[Compared with the others](validation/bp-smearing-removed/README.md)** |
| **MUSIC** | The same from the phase differences between stations, often sharper | 398 | **[MUSIC guide](guides/music.md)** |
| **Compressive sensing (CS)** | A few compact sources that explain the P-wave spectra | 398 | **[CS guide](guides/compressive-sensing.md)** |
| **W-phase magnitude** | Mw and one moment tensor, from long-period waves | 401 | **[W-phase guide](guides/wphase.md)** |
| **Multi-CMT** | When and where moment was released, from long-period waves | 130 of M7.5 and larger | **[Multi-CMT guide](guides/multi-cmt.md)** |

**How the methods are tested.** Every array gets a [grade from A to D](guides/grades.md). [Arrays in other directions](guides/combined-arrays.md) confirm or reject each source. [BP smearing removed, BP, MUSIC and CS on 2,379 arrays](validation/bp-smearing-removed/README.md), [synthetic ruptures](guides/deconvolution.md) and [six well-studied earthquakes](paper/comparisons/README.md) show what each method finds and misses. [All tests](validation/README.md) · [Which method to use](guides/README.md)

The four P-wave methods use the same seismograms, and show the path, length and apparent speed of each rupture. Three of the 401 earthquakes had too few recordings for an image.

> **In development.** The methods, images and grades are still being tested and can change. Since December 11, 2026, all images are being made again, so some pages are newer than others.

AI wrote the programs and these pages, directed by the investigator. All seismograms are public.

## Scientific questions

| Question | Short answer | Compared with |
|---|---|---|
| **[Do all large strike-slip earthquakes rupture faster than the S wave?](science/supershear/README.md)** | Not all, but some do over part of their length. With all four methods and each array tested on its own, 7 of 74 strike-slip earthquakes of M7 and larger show a supershear segment of 50 km or more (Mandalay 2025 among them); about 3 would be expected by chance. A looser rule calls 15. The test misses many supershear segments. |  Wang, Mori and Koketsu (2016); Bao and others (2022) |
| **[In great subduction earthquakes, do high frequencies come from deeper on the fault than low frequencies?](science/megathrust-depth/README.md)** | Probably, but only by about 2 km on average. With the same stations for both frequency bands, two of the four methods (BP smearing removed and CS) show it, MUSIC shows no difference, and BP depends on its settings. The answers of BP and MUSIC also change with the side from which the earthquake is recorded. 104 earthquakes of M7 and larger. | Yin and Denolle (2021) |

<!-- latest -->

## Latest earthquakes

**[M7.4 Attu Station, Alaska](catalog_comparisons/2026/2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5/full/README.md)** · 2026-11-30 03:07 UTC · [All maps and movies](catalog_comparisons/2026/2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5/full/README.md) · [W phase: Mw 7.4](guides/wphase/events/2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5/README.md) · [USGS](https://earthquake.usgs.gov/earthquakes/eventpage/us6000uee5)

[![Attu Station, Alaska: maps from BP, MUSIC, CS and BP smearing removed](latest/us6000uee5.png)](catalog_comparisons/2026/2026_11_30_M7.4_Attu_Station_Alaska_us6000uee5/full/README.md)

**[M7.0 Nagqu, China](catalog_comparisons/2026/2026_10_22_M7.0_Nagqu_China_us6000u43g/full/README.md)** · 2026-10-22 14:33 UTC · [All maps and movies](catalog_comparisons/2026/2026_10_22_M7.0_Nagqu_China_us6000u43g/full/README.md) · [W phase: Mw 7.0](guides/wphase/events/2026_10_22_M7.0_Nagqu_China_us6000u43g/README.md) · [USGS](https://earthquake.usgs.gov/earthquakes/eventpage/us6000u43g)

[![Nagqu, China: maps from BP, MUSIC, CS and BP smearing removed](latest/us6000u43g.png)](catalog_comparisons/2026/2026_10_22_M7.0_Nagqu_China_us6000u43g/full/README.md)

*The two newest earthquakes of M7.0 and larger in the catalog. Circles show where each method finds the source, second by second. Red oval: 25% of the peak of the array response function, the image of a synthetic point source. BP smearing removed: the BP sources after the deconvolution, sized by strength, in development.* [When is each result ready?](#timing-of-results-after-the-origin-time) · [BP smearing removed, compared with the other methods](validation/bp-smearing-removed/README.md)

<!-- /latest -->

## Catalog results

**[Browse rupture images and movies for 401 earthquakes](catalog_comparisons/README.md)**

Each page starts with maps from the three methods, summed over the whole rupture, and then shows how the rupture moved with time. [BP alone, W-phase magnitudes and download statistics](catalog_results/README.md)

<!-- timing -->

## Timing of results after the origin time

| Result | Download | Calculate and draw | Ready, M7.0–7.4 | Ready, M7.5–7.9 | Ready, M8.0 and larger |
|---|---:|---:|---:|---:|---:|
| **BP, MUSIC and CS** | 3–4 min | 5–15 min | **30 min** | **30 min** | **41 min** |
| **First W phase** | about 1 min | under 1 min | **35 min** | **36 min** | **35 min** |
| **W phase** | about 1 min | under 1 min | **50 min** | **51 min** | **50 min** |
| **Multi-CMT** | about 1 min | 1–2 min | **96 min** | **98 min** | **97 min** |

*Middle values for earthquakes of 2010 and later, from measured parts. Waiting for the waves takes most of the time. The program does not start by itself yet.* [Every step, by magnitude](validation/timing/after-origin.md)

<!-- /timing -->

<!-- live -->

## Resources & Status

```text
RUPTURE IMAGING   2026-12-24 21:00:00 UTC | 2026-12-24 13:00:00 PST
Codex dollars, est.    $924.28 cumulative for 1379.3 M tokens | cap $1000 | Astra 6.2
Codex time, est.       max/standard 27.24 h | xhigh/fast 0.08 h | xhigh/standard 4.50
                       h
Claude, at API prices  $433.99 cumulative for 1198.4 M tokens | since 2026-12-08 |
                       Opus 5.5 and Opus 5.6 | 40 replies without a known price are
                       left out
Claude time, est.      xhigh (Opus 5.5) 5.82 h | high (Opus 5.5) 4.05 h | xhigh (Opus
Phase                  Every page and program is being read again for clarity and
                       honesty, and disk use is being reduced (December 24).
Native BP rebuild      401/401 completed | 395 imaged | 6 insufficient recordings | 0
                       execution errors
BP, MUSIC and CS        Full-resolution catalog 401/401 outcomes | 401 verified on
                       GitHub
BP archive on GitHub   395/401 earthquakes imaged | 9,598 figures | 2,207 movies |
                       rebuilt edition
Current constraint     Rule changes wait for the investigator's decisions
                       (Current_sticking_points.md). Each is prepared on its own
                       branch and worktree.
```

[Full status](STATUS.md) · [Detailed status](STATUS_detailed.md)

### Usage caps

AI budget **$1,000** · CPUs **50** · RAM **500 GB** · Project disk **600 GB**

**[USAGE_CAP.txt](USAGE_CAP.txt)** sets the limits for all project jobs combined. CPU and RAM allocations account for other users and leave at least 20% of the host free. The monitor reads edits every minute. [Formatted limits](USAGE_CAP.md) · [PDF](pdfs/USAGE_CAP.pdf)

<!-- /live -->

## Where to start

**New here?** Read [how to choose a method](guides/README.md). It explains the terms, and shows how to install the programs and make a first image.

**Guides to the methods:** [BP](guides/backprojection.md) · [BP smearing removed](guides/deconvolution.md) · [MUSIC](guides/music.md) · [CS](guides/compressive-sensing.md) · [W phase](guides/wphase.md) · [Multi-CMT](guides/multi-cmt.md)

**Other guides:** [Choosing and aligning stations](guides/station-selection.md) · [Grades A to D](guides/grades.md) · [Combining arrays](guides/combined-arrays.md) · [Comparing methods and station choices](guides/comparing-methods.md) · [Downloading seismograms](guides/data-acquisition.md)

**What changed recently, and why:** [Working decisions](Working_Decisions.md)

| To do this | Open |
|---|---|
| Image an earthquake with BP, MUSIC and CS | [First image](guides/README.md) · [Regional array tests](validation/regional-arrays/README.md) |
| Judge whether an image can be trusted | [Grades for BP, MUSIC and CS](guides/grades.md) · [What was set by hand, and what can mislead](guides/special-cases.md) |
| See what station weights and travel-time corrections do to an image | [The same seismograms with each choice](validation/station-treatments/README.md) |
| Download seismograms, or sign in to EarthScope | [Download guide](guides/data-acquisition.md) · [How long to wait for a data center](validation/download-timeouts/README.md) |
| Find the magnitude, or when and where moment was released | [W phase, one or two sources, or multi-CMT?](guides/multi-cmt.md#one-source-two-or-several) · [Solutions for 130 earthquakes of M7.5 and larger](guides/multi-cmt/events/README.md) · [Four-method figures and movies](paper/comparisons/README.md#four-methods-on-six-earthquakes) |
| Read the scientific summary | [Paper draft](paper/README.md) · [Supporting information](paper/supporting-information.md) |
| Compare the six reference earthquakes | [Tohoku, Illapel, Gorkha, Wharton Basin, Wenchuan and Maule](paper/comparisons/README.md) |
| Compare the three P-wave methods | [Six earthquakes, twelve arrays](validation/compressive-sensing/README.md) · [Run the Tohoku example](guides/compressive-sensing.md) |
| Find the figures, movies and station lists for an earthquake | [BP, MUSIC and CS catalog](catalog_comparisons/README.md) · [Original BP catalog](catalog_results/README.md) · [Reference events](reference_results/README.md) |
| See the tests behind the choices | [Mandalay alignment before and after](validation/mandalay-selection/README.md) · [Data selection and BP parameter tuning](validation/README.md) |
| Read the programs | [MUSIC and the slowness correction](guides/music.md#reference-windows-and-apparent-source-migration) · [Time-domain stacking](codes/bp_stack.py) · [MUSIC](codes/music.py) · [Calibration](codes/sebp.py) |
| Run or continue the project | [Session handoff](README_prompt.md) · [Questions for the investigator](Current_sticking_points.md) · [Project documents and PDFs](#project-documents) |

## Credits

Each earthquake page credits the seismograph networks that recorded it.

- **BP** follows the investigator's Backprojection program and the IRIS DMC algorithm. EarthScope supplied the images used for comparison. [IRIS DMC BP](https://doi.org/10.17611/dp/bp.code.1) · [EarthScope data product](https://doi.org/10.17611/dp/bp.1)
- **MUSIC** follows the MATLAB program of Meng, Bao and Feng. [MUSICBP](https://github.com/lsmeng/MUSICBP)
- **CS** follows Jiuxun Yin's MATLAB program, and the work of Yao, Gerstoft, Shearer and Mecklenbräuker and of Yin, Denolle and Yao. Yin also supplied the Tohoku records. [CSBP](https://github.com/yinjiuxun/CSBP)
- **Multi-CMT** was written for this project. It follows the long-period methods of Tsai and colleagues and of Duputel and colleagues, and uses Wang and colleagues' QSSP. [Sources](guides/multi-cmt.md)

[All references and data credits](REFERENCES.md)

## Project documents

<details>
<summary>Status reports, project rules and print copies</summary>

| Document | Contents | Read online | Print |
|---|---|---|---|
| Project overview | Scientific goal, current phase, resource use and links to results | [Markdown](README.md) | [PDF](pdfs/README.pdf) |
| Sources and acknowledgments | Recording networks, catalog origins, published methods, software and map data | [Markdown](REFERENCES.md) | [PDF](pdfs/REFERENCES.pdf) |
| Current status | Timestamp, estimated AI usage, CPU, RAM, disk and completed events | [Markdown](STATUS.md) | [PDF](pdfs/STATUS.pdf) |
| Detailed status | Four levels of detail, from the operating summary to current measurements and decisions | [Markdown](STATUS_detailed.md) | [PDF](pdfs/STATUS_detailed.pdf) |
| Next-session handoff | Current phase, published media, unresolved decisions and instructions for resuming | [Markdown](README_prompt.md) | [PDF](pdfs/README_prompt.pdf) |
| Shared resource limits | Editable project caps and available capacity on a shared host | [Markdown](USAGE_CAP.md) | [PDF](pdfs/USAGE_CAP.pdf) |
| Starting plan | What the AI programs were asked to do in December 2026. A record; parts have changed since | [Markdown](metaprompt.md) | [PDF](pdfs/metaprompt.pdf) |
| Project instructions | Working directory, resource guard and validation requirements | [Markdown](AGENTS.md) | [PDF](pdfs/AGENTS.pdf) |
| Investigator questions | Open questions, dependencies and decisions awaiting input | [Markdown](Current_sticking_points.md) | [PDF](pdfs/Current_sticking_points.pdf) |
| Decisions | Scientific and implementation choices and their consequences | [Markdown](DECISIONS.md) | [PDF](pdfs/DECISIONS.pdf) |
| Old notebook | Corrections and checks of December 1 to 6, 2026. A record; not needed to use the programs | [Markdown](Project_iteration.md) | [PDF](pdfs/Project_iteration.pdf) |
| Tillicum guide | Preparing data and submitting a Slurm catalog job | [Markdown](TILLICUM.md) | [PDF](pdfs/TILLICUM.pdf) |

</details>
