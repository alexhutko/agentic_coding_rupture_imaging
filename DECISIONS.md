# Decisions affecting interpretation

The 2 December replacement follows the investigator-supplied Backprojection program. Older measurements and decisions are recorded in Project_iteration.md and the Git history. The following decisions govern the current calculations.

- Use all publicly available networks within 30°–90°. Retain one vertical component per station, preferring HHZ. Measure P-wave coherence before thinning closely spaced stations.
- Use a common spatial interval across magnitudes. Measure the resolving power of each array with a point source. Compare against EarthScope and published source histories.
- Show the same time interval in all P-alignment panels. Inspect Kaikōura across the Antarctic and South American paths.
- Publish the current reason for any delay and any decision needed from the investigator in Current_sticking_points.md. The full frozen catalog and the later methods are authorized.

For the Kaikōura Antarctic paths, use a 0.025–0.25 Hz first pass with a ±7.5 s lag search. Extend the first P window until its absolute stack amplitude reaches 25% of the maximum over the source interval. Recheck the fraction after alignment. Limit the end of this early window to +25 s after predicted P. Retain the independent broadband onset check. This test used one earthquake and array. [Measurements](validation/kaikoura/README.md)

Start catalog workers with one CPU per earthquake. Use spare CPUs for other earthquakes. For events with many arrays or repeated stacks, compare the elapsed time and CPU cost of the entire event before increasing CPUs per worker.
