# Why MUSIC peaks early at Tohoku

On the North American array at 0.3–1 Hz, the strongest MUSIC signal is at **5 s**, CS at **71 s** and second-root BP at **98 s**. At 0.1–0.2 Hz the corresponding times are 24, 89 and 115 s. These are different measures of the same MCCC-shifted P waves. The MUSIC peak measures how closely the station phases fit radiation from a single point. First-P alignment favors the first coherent arrival. Later, stronger radiation can include several overlapping sources. The observations alone cannot distinguish their effects on the MUSIC peak. [Tohoku stations and images](../compressive-sensing/events/Tohoku/README.md) · [Meng et al.](https://doi.org/10.1029/2011JB008702)

![Measured Tohoku histories and timing checks](Tohoku_MUSIC_timing.png)

**Top row.** A prescribed 30 s pulse is recorded on 50 North American stations with the Tohoku geometry. Solid lines use the original seismograms. Dashed lines delay signal and noise by 12 s. At the epicenter and 80 km east, 40 km north, both measured peaks move exactly 12 s. BP recovers the input peak at both locations. With its 10 s window MUSIC locates the maximum at 32 and 29 s. The off-epicenter calculation includes the −3.88 s mean differential P time. **Bottom row.** Observed peak strengths are divided by each method’s own post-origin maximum. Ten seconds before origin show the rise into the first P. The 30 s low-frequency window overlaps the origin even at −10 s. [Vector figure](Tohoku_MUSIC_timing.pdf) · [Synthetic measurements](prescribed_pulse.tsv) · [Complete pulse histories](pulse_curves.tsv)

## Was the early signal stronger relative to the noise?

At 0.3–1 Hz the **median station SNR was 8.8 at the early MUSIC peak and 236 at the later BP peak**. The later signal was much stronger at individual stations. The fraction of spectral energy consistent with the P phases from the imaged point nevertheless fell from 0.89 to 0.43. In the low band coherence was high at both times. These measurements support an early advantage in interstation coherence at Tohoku.

| Band | Source time | Median station RMS SNR | Median fraction of spectral energy matching a point source |
|---|---:|---:|---:|
| 0.3–1 Hz · MUSIC peak | 5 s | 8.8 | 0.89 |
| 0.3–1 Hz · BP peak | 98 s | 236 | 0.43 |
| 0.1–0.2 Hz · MUSIC peak | 24 s | 69 | 0.96 |
| 0.1–0.2 Hz · BP peak | 115 s | 160 | 0.91 |

SNR is the RMS waveform amplitude in the analysis window divided by the RMS from −33 to −12 s on the same station. Each row uses its peak location and the nearest aligned-P window. The energy fraction is the squared projection onto that location’s normalized steering vector, summarized across frequencies. [All measurements and coordinates](Tohoku_observed_SNR.tsv)

Multiplying every seismogram, including the noise, by seven left the MUSIC spectrum unchanged. BP power increased 49-fold. Higher signal-to-noise ratio can improve the MUSIC peak by making the phases more consistent. This gain test holds signal-to-noise ratio fixed. Our prescribed signals constrain any fixed offset to at most two seconds in this test. [Timing test](../../codes/check_music_clock.py) · [Rank-one MUSIC calculation](../../codes/music.py) · [Print](../../pdfs/validation/music-timing/README.pdf)
