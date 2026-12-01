# Operator decisions and working assumptions

This is the decision register for the M7+ rupture-imaging project. Section 4 of the detailed status records the current work and the evidence behind each checkpoint. The choices below distinguish decisions already made from questions that could change the project. [Live detailed status](STATUS_detailed.txt) · [Print copy of this register](pdf/DECISIONS.pdf)

The spending and computing decisions below apply when their stated triggers occur. The operator’s publication decision for the original prompt is recorded under the settled instructions.

## Decisions that need an explicit instruction

| Decision | Current action | What your answer would change |
|---|---|---|
| AI budget | Follow the current cap file. If estimated total spending will exceed it, stop and give options with remaining dollars and time. | At that point you can increase the budget, prioritize M7.5+ cases, reduce sensitivity experiments or narrow the products. |
| Tillicum and GPUs | Run locally on CPUs. Use the 1- and 4-CPU measurements to set concurrency. | A paid cluster or GPU run requires authorization. Include queue time and full-event timings when deciding whether to switch. |

## Choices where observations will inform a decision

| Scientific or operational question | Working choice and reason | Evidence or operator preference that would change it |
|---|---|---|
| Does Japan need F-net? | Use the publicly routed Japanese sites for initial timing. Seventeen independent sites passed QC for Chignik. Eight 17-site Tohoku subsets chosen to resemble that geometry recovered the strongest burst within 4 s of the 105-site result. Their 90th-percentile bright-frame location shifts ranged from 692 to 1,184 km. | For a claim about fine rupture migration, use an independent array or compare actual F-net waveforms if access is authorized. Adding 73 F-net site coordinates in the Chignik point-source test left the east–west footprint unchanged and broadened the north–south footprint by one grid cell. Actual noise, continuity and coherent signal at those additional sites are unknown. [Tests and data](guides/backprojection.md#japanese-coverage-for-chignik) |
| Which 2023 Türkiye rupture? | Use the 10:24 UTC Mw7.5 Elbistan event as the supershear development case. Keep the earlier Mw7.8 event in the catalog. Pin the publication, phase, frequency and segment for each comparison. | A different intended event or segment changes the reference assignment. Both earthquakes retain catalog entries. |
| How many stations and arrays? | Cull by SNR, MCCC and site independence before selecting nested subsets. Compare 25, 50, 75, 100 and larger sets through all usable sites. Preserve aperture and azimuth and give M7.5+ cases priority. | A stable time history can coexist with an unstable position. When directions, secondary bursts or sidelobes change appreciably, retain larger arrays or report lower confidence by feature. Additional independent arrays can test a disputed feature. |
| What counts as scientific agreement? | Compare like periods and quantities first. Use an off-origin injected source to check sign and timing. Compare observed tracks, point-source resolution, published features and parameter sensitivity. Record RMS or separation with the number of matched frames. | A match in a couple of bright frames supports only those frames. If quantitative publication-level thresholds are important for a particular region, state the desired feature and tolerance. |
| Which Green's functions for multi-CMT? | Use a shared cache of Syngine elementary responses for long-period displacement. Check tensor orientation and amplitude against a direct synthetic before observed inversions. Test an additional centroid using held-out stations. | A preferred Earth model or public Green's-function library, or persistent coherent residuals in a region, would justify another model. A cloud-service outage changes acquisition timing. |
| How much weight should small or ambiguous subevents receive? | Give priority to the main rupture and reproducible secondary sources. Show unresolved alternatives and the simplest model supported by withheld waveforms. | If a particular phase, band or subevent is important to you, identify it before interpreting a marginal source. |
| What if an event has little usable coverage? | Keep its identity, actual returned/accepted sites, reason and retry status. An empty provider selection triggers a separate waveform control. Only an empty known one-minute control starts the 330 s cooldown. | New routed data, a local file with public provenance or permission to use a registration-only dataset can change a missing-data outcome. A failed attempt remains distinct from a validated result. |
| Which time span and origin revisions define the catalog? | Freeze the USGS preferred origins at 2026-12-01 00:00 UTC. Preserve IDs, aliases, magnitude type and origin revisions; nine reference events leave 392 other events in this snapshot. | A new freeze or a different magnitude/catalog convention changes the denominator. Keep the original snapshot reproducible when updating. |
| What should survive a disk squeeze? | Budget separately for shared input data, Green's functions, scratch, final figures, compact arrays, movies and the result archive. Reuse the input cache. | If the measured peak threatens the cap, present retention options before discarding data needed to reproduce results. |

## Method and publication choices

| Question | Working decision | When it merits operator input |
|---|---|---|
| Which moment-tensor components, source counts and time scales should be reported? | Start with a zero-trace tensor for a tectonic earthquake. Fit a full tensor as a sensitivity test. For at least 12 sites, reserve separate stations for selecting the source count and for measuring the final prediction. Keep the simplest supported source count. | A specific target involving an isotropic source or a preferred published Earth model warrants an explicit alternative. A poorly predicted event retains its quality flags. |
| Which extra phases, bands or arrays deserve extended work? | Use direct P for the primary high-frequency comparison. Test a second geometry when a result depends on a weakly resolved direction. A different phase requires suitable arrivals, its own alignment and its own resolution test. | A named phase, segment or earthquake can be prioritized if resolving it would require a substantial expansion of the reference study. |
| What can a public release include? | Publish the code, guides, progress, reviewed derived figures and validation tables. Keep source URLs and acquisition selections so public observations can be reacquired. Check redistribution terms for any additional dataset in a result archive. | Approval would be needed to distribute privately supplied or registration-only data. Repository write access and credential handling stay independent of that decision. |
| What happens if different methods disagree? | Report the discrepancy by feature. Compare imaging period, observable, time reference, spatial resolution, stable direction and independent stations. Keep both outcomes and their quality flags. | If a combined catalog label or a single preferred rupture model is required, the choice of observable and acceptable uncertainty changes which result should lead. |

### What would hold a method back from catalog interpretation?

The initial 2012 Indian Ocean fit found a centroid at 32 s but did not recover the published 106 s secondary source. Holding the published positions and times fixed at 30 km changed independent prediction by +1.2 percentage points in the surface-wave window and −0.4 points in the W-phase window when adding the second source. The current decision is to record the failed secondary-source check and test sensitivity to period band, coverage and search resolution. An operator choice becomes relevant if the discrepancy persists and reproducing that feature would require a substantially more expensive method. Catalog tables should keep reference agreement, withheld prediction and successful execution as separate fields. [Observed example and publication](guides/multi-cmt.md#2012-indian-ocean-validation-in-progress)

## Instructions already settled

On December 1, 2026, the operator authorized removal of the verbatim prompt and its PDF from GitHub history. A fresh clone of the rewritten branch contained neither original in any commit. The local originals matched their pre-rewrite checksums, and the cleaned Markdown and its print copy remained intact. At verification, GitHub still served the originals via their old commit URLs. GitHub controls retention of those unreferenced objects. Use a fresh clone when synchronizing another checkout to avoid reintroducing the old history. [GitHub’s guidance on history rewrites and retained copies](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)

- The limits in USAGE_CAP.txt apply across the whole project. Account for other users and retain at least 20% CPU and RAM headroom on each host.
- Send data requests serially from the staging host. Pause 0.05 s before every request including metadata, controls, redirects and retries. Use at most 200 selection rows per bulk waveform or metadata request.
- Name each earthquake using its frozen UTC date, magnitude, locality and complete preferred ID. Tohoku occurred on 2011-03-11. Include the chosen stations and observed waveforms in each method’s figures directory.
- Use the same event map and time/distance axes across methods. Identify the units, frequency band and station differences on the product.
- Keep the four methods scientifically distinct. A high-frequency radiation maximum and a long-period moment centroid can occur at different positions and times.
- Keep raw observations, private state and the verbatim original prompt outside public artifacts. Publish the cleaned Markdown specification and the reviewed project reports.

Add an entry when a choice changes the event set, measurements, cost, interpretation, or publication permissions. Record the chosen option, the reason, and what observation would warrant revisiting it.
