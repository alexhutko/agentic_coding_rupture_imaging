# Kaikōura beam calculation on one and four CPUs

The same 48 observed station seismograms were stacked at 10,201 locations, 2 km apart, for 46 one-second output times. Trial positions were distributed among the available CPU threads. The median of three warmed runs was 2.107 s with one CPU and 1.097 s with four, a speedup of 1.92. Both complete power fields matched bit for bit in all six runs. These measurements exclude waveform acquisition, response removal, drawing and movie encoding. The separate fixed-input run took 86 s end to end with six CPUs reserved. [Measurements and checksums](Kaikoura_stack.tsv)

Four CPUs saved 1.010 s per call and used approximately 3.11 CPU-seconds, compared with 2.11 CPU-seconds on one core. For an isolated call the saving is negligible. The catalog default is one CPU per event, with spare CPUs assigned to other earthquakes. Multiple CPUs within an event can be worthwhile when the same calculation is repeated or several independent arrays dominate elapsed time. Measure the complete event including seismogram processing, point-source tests, figures and movie encoding before reserving additional CPUs.

## Complete 51-station calculation

The revised Kaikōura Antarctic-array calculation included response removal, both MCCC passes, the broadband arrival check, the observed and point-source scans, the figures and the 183-frame movie. The following runs used the same observations and settings. Each observed and point-source scan used 281 × 281 grid points at 2 km spacing and produced 181 one-second images. Network acquisition was excluded.

| CPUs | Complete event (s) | Observed and point-source scans (s) | Conditions |
|---:|---:|---:|---|
| 1 | 150 | 97.5 | First run with these settings |
| 1 | 157 | 109.1 | Cached travel-time table |
| 4 | 88 | 43.9 | Same cached table |

On the two runs that read the same table, all four complete power fields matched bit for bit. Four CPUs saved 69 s per event against that one-CPU run. The first one-CPU run gave the same reported peak and station count. Small field differences arose because the earlier travel-time writer rounded to four decimal places on disk. The current writer preserves full precision. These are single measurements on a shared host. Four CPUs can reduce latency for a repeated full-grid reference calculation. For many independent earthquakes, assign one CPU to each by default. [Timings and checksums](Kaikoura_complete_event.tsv) · [Resulting images](../kaikoura/lower-frequency/README.md)
