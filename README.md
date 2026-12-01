# Earthquake rupture imaging

Build readable Python implementations of backprojection, MUSIC, compressive sensing and multi-centroid moment tensor inversion. Compare their rupture histories against published earthquakes, then attempt all four methods on the global M7.0+ catalog since 2000.

<!-- status:start -->

## Current status

Planning complete. Scientific implementation is awaiting authorization. Estimate workbook complete. 0 of 4 methods implemented. 0 of 9 reference events and 0 of 392 remaining catalog events attempted.

Snapshot at 2026-12-01 13:10:00 PST.

```text
AI cost (est.)       $16.06 used  |  ~$900 remaining  |  ~$916 projected  |  cap $1,000
AI time used (est.)  xhigh/fast 5.9 min  |  xhigh/standard 30.9 min
AI time remaining    high/standard 19.5 h  |  medium/standard 19.5 h  (39 h total)
Local CPU            0.0000 core-h total  |  0.0 busy CPUs peak (sampled)  |  cap 80 CPUs
Local memory         0 B peak  |  cap 200 GB
Project disk         737 kB allocated  |  cap 500 GB
Cap check            within current guidance
```

Next milestone: After authorization, check data access and reproduce reference backprojection.

<!-- status:end -->

## Project files

- [Handoff prompt](README_prompt) — a self-contained brief for the next operator or coding session.
- [Detailed status](STATUS_detailed.txt) and [sysadmin summary](STATUS.txt) — the same timestamped measurements at two levels of detail.
- [Resource caps](USAGE_CAP.txt) and [operating instructions](AGENTS.md) — shared-host admission, accounting and budget rules.
- [Tillicum catalog guide](TILLICUM.md) — a first Slurm job, a one-event benchmark, a catalog array, costs and recovery.
- [Original project brief](metaprompt.txt) and [estimate workbook](rupture-imaging-estimate.xlsx) — scientific requirements, references and planning assumptions.

The local reporter refreshes the handoff, both status files and the summary above every ten minutes, and after a change to the numeric caps. The publishing host pushes dated snapshots of these four reports to GitHub when authenticated. Waveforms and results belong in the project data area outside Git.
