# Earthquake rupture imaging

Build readable Python implementations of backprojection, MUSIC, compressive sensing and multi-centroid moment tensor inversion. Compare their rupture histories against published earthquakes, then attempt all four methods on the global M7.0+ catalog since 2000.

<!-- status:start -->
<!-- status:end -->

## Project files

- [Handoff prompt](README_prompt) — a self-contained brief for the next operator or coding session.
- [Detailed status](STATUS_detailed.txt) and [sysadmin summary](STATUS.txt) — the same timestamped measurements at two levels of detail.
- [Resource caps](USAGE_CAP.txt) and [operating instructions](AGENTS.md) — shared-host admission, accounting and budget rules.
- [Tillicum catalog guide](TILLICUM.md) — a first Slurm job, a one-event benchmark, a catalog array, costs and recovery.
- [Original project brief](metaprompt.txt) and [estimate workbook](rupture-imaging-estimate.xlsx) — scientific requirements, references and planning assumptions.

The local reporter refreshes the handoff, both status files and the summary above every half hour, and after a change to the numeric caps. Git commits capture dated snapshots. Waveforms and results belong in the project data area outside Git.
