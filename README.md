# Earthquake rupture imaging

This project compares four ways of imaging a large earthquake as its rupture unfolds. The goal is to validate each method against published cases and then attempt the global M7.0+ catalog since 2000, reporting the outcome for every event.

**This work was done by AI using only publicly available data and references.** The guides currently use original synthetic teaching figures. Validation on observed earthquakes and catalog processing await authorization.

<!-- status:start -->

## Current status

Planning complete. Scientific implementation is awaiting authorization. Estimate workbook complete. 0 of 4 methods implemented. 0 of 9 reference events and 0 of 392 remaining catalog events attempted.

Snapshot at 2026-12-01 13:52:19 PST.

```text
AI cost (est.)       $21.16 used  |  ~$900 remaining  |  ~$921 projected  |  cap $1,000
AI time used (est.)  xhigh/fast 5.9 min  |  xhigh/standard 47.6 min
AI time remaining    high/standard 19.5 h  |  medium/standard 19.5 h  (39 h total)
Local CPU            0.0000 core-h total  |  0.0 busy CPUs peak (sampled)  |  cap 80 CPUs
Local memory         647 kB peak  |  cap 500 GB
Project disk         246 MB allocated  |  cap 500 GB
Cap check            within current guidance
```

Next milestone: After authorization, build federated acquisition and validate backprojection and station-count sensitivity on reference events.

<!-- status:end -->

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
| Handoff prompt | [Text](README_prompt) | [PDF](pdf/README_prompt.pdf) |
| Resource guidance | [Text](USAGE_CAP.txt) | [PDF](pdf/USAGE_CAP.pdf) |
| Running on Tillicum | [Slurm guide](TILLICUM.md) | [PDF](pdf/TILLICUM.pdf) |
| Operating instructions | [Markdown](AGENTS.md) | [PDF](pdf/AGENTS.pdf) |
| Current specification | [Text](metaprompt.txt) | [PDF](pdf/metaprompt.pdf) |
| Original prompt, verbatim | [Text](metaprompt_original.txt) | [PDF](pdf/metaprompt_original.pdf) |
| Project overview | [README](README.md) | [PDF](pdf/README.pdf) |

The local reporter refreshes the two status files, the handoff, the overview and their PDFs every ten minutes without an AI call. Cap edits are checked every minute. The live reports show parsed limits. The cap file and its own PDF are published after review. The [estimate workbook](rupture-imaging-estimate.xlsx) contains cost scenarios and disk assumptions. Keep waveforms, private configuration and runtime state outside the public repository.
