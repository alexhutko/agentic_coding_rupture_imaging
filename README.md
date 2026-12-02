# Earthquake rupture imaging

This project compares four ways of imaging a large earthquake as its rupture unfolds. The goal is to validate each method against published cases and then attempt the global M7.0+ catalog since 2000, reporting the outcome for every event.

**This work was done by AI using only publicly available data and references.** The guides distinguish synthetic teaching figures from observed-event measurements. CPU development and reference validation are underway.

<!-- status:start -->

## Current status

Backprojection reference validation. Sumatra EU cluster thinning reproduced the 74 s main burst. Palu and Tohoku comparisons are published. The Tohoku absolute peak discrepancy remains open.

Snapshot at 2026-12-01 17:40:00 PST.

```text
AI cost (est.)       $64.86 used  |  $935.14 budget left of $1,000
AI usage             last record 2026-12-01 17:21:44 PST  |  0 new responses (+$0.00) since previous report
AI time used (est.)  xhigh/fast 5.9 min  |  xhigh/standard 2.7 h
AI time remaining    high/standard 29.0 h  |  xhigh/standard 10.0 h  (39 h total)
Local CPU            1.7601 core-h total  |  12.5 busy CPUs peak (sampled)  |  cap 80 CPUs
Local memory         1.95 GB peak  |  cap 500 GB
Project disk         1.11 GB allocated  |  cap 500 GB
Local seismic jobs   0 running
AI cost forecast     ~$900 additional  |  ~$965 total
Cap check            within current guidance
```

Next milestone: Check Tohoku burst locations against independent regional waveforms and event-specific array resolution before clearing BP for catalog execution.

<!-- status:end -->

## Run a reference event

Install the repository in a Python environment with `python -m pip install -e .`. Install FFmpeg for movies. From the checkout, run `./run_BP.py palu --cpus 4` for the published Australian array or `./run_BP.py tohoku --cpus 4` for North America. The first run fetches the pinned public SAC example and later runs reuse its quality-controlled traces. `./run_MUSIC.py` and `./run_CS.py` accept the same event and array options. On the shared project host, invoke scientific scripts through the resource wrapper in AGENTS.md. The [frozen USGS catalog](catalog/events.csv) contains 401 origins. Nine are marked as reference events.

Event folders use the UTC origin date, magnitude to one decimal place, locality and complete USGS ID. For example, the Tohoku earthquake is `2011_03_11_M9.1_Tohoku_official20110311054624120_30`. The four run commands accept the full name, original ID, catalog alias or short reference name. The inventory lists all 401 names. [Frozen catalog](catalog/events.csv)

Open `figures/stations.png` and `figures/waveforms.png` inside a method result to see the receivers and observations behind that image. The adjacent `stations.csv` lists each receiver, coordinates, epicentral distance and role. For an example, see the [Palu station map](guides/figures/backprojection-palu-stations.png) and [Palu waveforms](guides/figures/backprojection-palu-waveforms.png).

The investigator’s review of the Tohoku and Palu backprojections records the problems found in the data selection, figures, code and scientific interpretation, with the evidence required to resolve them. [Project iteration](Project_iteration.md) · [PDF](pdf/Project_iteration.pdf)

## Method guides

| Method | What to look for | Print |
|---|---|---|
| [Backprojection](guides/backprojection.md) | Coherent P-wave radiation, array response and how to choose station count | [PDF](pdf/guides/backprojection.pdf) |
| [MUSIC](guides/music.md) | Subspace peaks and their stability under a change of signal rank | [PDF](pdf/guides/music.pdf) |
| [Compressive sensing](guides/compressive-sensing.md) | Sparse bursts, held-out predictions and regularization sensitivity | [PDF](pdf/guides/compressive-sensing.pdf) |
| [Multi-CMT](guides/multi-cmt.md) | Long-period moment release, waveform fit and resolvable subevents | [PDF](pdf/guides/multi-cmt.pdf) |

Each guide includes a clean and a low-trust example and per-event CPU, RAM and disk estimates. The [comparison conventions](guides/comparisons.md) define common map and plot limits, resource estimates and validation measurements. [Print version](pdf/guides/comparisons.pdf)

## Data and shared resources

Discover channels across providers through EarthScope FedCatalog and EIDA routing. Request station metadata and waveforms from their actual data centers. A federated access check retrieved a GEOFON waveform and its instrument response from Germany. Cache serial bulk downloads and record provenance and missing coverage. For Japan, NIED publishes F-net station and moment-tensor information. Treat registered waveform access separately from anonymous FDSN coverage. [EarthScope federation](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA routing](https://www.orfeus-eu.org/data/eida/webservices/routing/) · [NIED data access](https://www.hinet.bosai.go.jp/about_data/?LANG=en)

The values in USAGE_CAP.txt are ceilings for the **entire project**, shared across methods, simultaneous events and hosts. Each host must also keep at least 20% of CPU and RAM available, counting every user's load. On a 96-CPU host with 60 CPUs busy on unrelated jobs, about 16.8 CPUs remain under the host ceiling even with a project cap of 80. RAM works the same way using available memory and outstanding reservations. Other users can change the headroom between samples. Disk use must fit both the project budget and actual free/quota space. Charge only project AI activity to the shared dollar and time budgets. Declare overlapping local/cluster reservations before submission. [Live limits](USAGE_CAP.txt) · [Operating instructions](AGENTS.md)

## Project files and print copies

| Document | Source | PDF |
|---|---|---|
| Sysadmin status | [Text](STATUS.txt) | [PDF](pdf/STATUS.pdf) |
| Detailed status | [Text](STATUS_detailed.txt) | [PDF](pdf/STATUS_detailed.pdf) |
| Operator decisions and assumptions | [Decision register](DECISIONS.md) | [PDF](pdf/DECISIONS.pdf) |
| Handoff prompt | [Text](README_prompt) | [PDF](pdf/README_prompt.pdf) |
| Resource guidance | [Text](USAGE_CAP.txt) | [PDF](pdf/USAGE_CAP.pdf) |
| Running on Tillicum | [Slurm guide](TILLICUM.md) | [PDF](pdf/TILLICUM.pdf) |
| Operating instructions | [Markdown](AGENTS.md) | [PDF](pdf/AGENTS.pdf) |
| Current specification | [Markdown](metaprompt.md) | [PDF](pdf/metaprompt.pdf) |
| Project overview | [README](README.md) | [PDF](pdf/README.pdf) |

The local reporter refreshes the two status files, the handoff, the overview and their PDFs every ten minutes without an AI call. Cap edits are checked every minute. The live reports show parsed limits. The cap file and its own PDF are published after review. The [estimate workbook](rupture-imaging-estimate.xlsx) contains cost scenarios and disk assumptions. Keep waveforms, private configuration and runtime state outside the public repository.
