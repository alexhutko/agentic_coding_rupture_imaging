# Working on the restart

Use **xhigh as the minimum reasoning effort for every project task**. Check the effective setting in the active turn at handoff. A client setting can override the repository default. If the turn is below xhigh, stop project development until the requested setting is in effect. Record actual model usage separately from forecasts.

Read the current handoff, USAGE_CAP.txt, metaprompt.md, Project_iteration.md and the backprojection guide. Use the investigator’s original text locally as guidance. Keep the original prompt and its print copy private. Use the new rupture_imaging package and the pinned upstream EarthScope checkout. The earlier science code was withdrawn. Prior scientific products have historical status.

Run local scientific commands using `python3 operations/resources.py --cpus N --ram-gb GB -- COMMAND`. During baseline development the guard serializes reference jobs. It constrains the whole process tree and checks other users’ CPU and memory use throughout the run. The 80% ceilings concern the full host. Preserve at least 20% headroom and fit within the numeric project caps. Independent users can allocate resources between samples. Respect the caps before acquisition and scientific work. The global API estimate comes from logged project responses.

On the reporting host, `python3 operations/status.py start` installs the once-a-minute timer. `refresh` makes an immediate report. Only the named public reports and their PDFs are eligible for automatic publication. Review and commit project code separately. Keep the deploy key on the host. Use `python3 operations/print_docs.py` to rebuild the public print set in pdfs/. Keep status and handoff files at mode 0644 and the local cap file at 0666.

Use serialized FDSN access with a 0.05 s delay before each physical request and redirect. Each station or waveform bulk POST has at most 200 NSLC/time rows. On unexpected no data, probe one known minute of waveform at the same provider when available. A 330 s cooldown requires an empty known-data probe. Preserve rejected channels and failure reasons with the run. Review actual receiver geometry and waveform alignment before interpreting any peak.

The reference run uses the exact archived event origin, selected band and array, with the operator’s 30°–90° bounds. Test future changes individually against a fixed-input EarthScope baseline and independent event products. Quantify changes in timing, position, trajectory, sidelobes and receiver sensitivity. Inspect figures and print copies at reading size.
