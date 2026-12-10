# Decisions affecting interpretation

These choices apply to the present images. Dated decisions, with their figures, are in [Working decisions](Working_Decisions.md). Older choices are in [Project_iteration.md](Project_iteration.md).

- **Starting point.** Since December 2, 2026 the calculation follows the Backprojection program supplied by the investigator.
- **Stations.** We use every public network at 30°–90°, with one vertical channel per station, HHZ if available. We check that the P waves agree *before* we thin dense clusters.
- **Source grid.** All earthquakes use the same grid spacing, whatever their magnitude.
- **Resolution.** We measure what each array can resolve with a synthetic point source, and compare with EarthScope's images and published rupture histories.
- **Alignment figures.** All panels show the same length of time.
- **Open questions.** Anything that waits for a decision by the investigator is in [Current sticking points](Current_sticking_points.md).

**Kaikōura seen from Antarctica** needs special treatment, because some paths cross Antarctica and others South America. The first alignment uses 0.025–0.25 Hz and allows shifts of ±7.5 s. Its window grows until the stack reaches 25% of its largest amplitude, but not beyond 25 s after the predicted P. The separate check of the first arrival still applies. This was tested on one earthquake and one array. [Measurements](validation/kaikoura/README.md)

**Computing.** Each catalog earthquake uses one processor core, and many run at the same time. Give one earthquake more cores only if the whole run, including figures, becomes clearly faster.
