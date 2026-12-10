# Why MUSIC peaks early at Tohoku

**In short:** MUSIC is strongest at about 6 s for Tohoku, although BP peaks near 91 s. This is not an error. MUSIC measures how well the phases agree, and they agree best for the first P, before waves from different places overlap. Do not read the height of a MUSIC peak as radiated energy.

At the 2011-03-11 M9.1 Tohoku earthquake, the same North American stations give different times of strongest radiation. At 0.3–1 Hz (N=148), MUSIC peaks at 6 s, CS at 79 s and third-root BP at 91 s. At 0.1–0.2 Hz (N=144), MUSIC peaks at 8 s, CS at 116 s and third-root BP at 113 s. First-P alignment favors the first coherent arrival. Later radiation can be stronger at each station while sources at different locations overlap. [Tohoku stations and images](../compressive-sensing/events/Tohoku/README.md) · [Meng et al.](https://doi.org/10.1029/2011JB008702)

![Measured Tohoku histories and timing checks](Tohoku_MUSIC_timing.png)

**Top row.** A prescribed 30 s pulse is recorded on 50 North American stations with the Tohoku geometry. Solid lines use the original seismograms. Dashed lines delay signal and noise by 12 s. At the epicenter and 80 km east, 40 km north, both measured peaks move exactly 12 s. BP recovers the input peak at both locations. With its 10 s window MUSIC locates the maximum at 32 and 29 s. The off-epicenter calculation includes the −3.88 s mean differential P time. **Bottom row.** Observed peak strengths are divided by each method’s own post-origin maximum. Ten seconds before origin show the rise into the first P. The 30 s low-frequency window overlaps the origin even at −10 s. [Vector figure](Tohoku_MUSIC_timing.pdf) · [Synthetic measurements](prescribed_pulse.tsv) · [Complete pulse histories](pulse_curves.tsv)

## Was the early signal stronger relative to the noise?

At 0.3–1 Hz the median station SNR is 10 at the 6 s MUSIC peak and 197 at the 91 s BP peak. The fraction of spectral energy consistent with a single point source falls from 0.88 to 0.46. The early signal is weaker but more coherent across the array.

| Band and station count | Peak of | Time after origin | Median station RMS SNR | Fraction of energy matching a point source |
|---|---|---:|---:|---:|
| 0.3–1 Hz (N=148) | Third-root BP | 91 s | 197.1 | 0.46 |
| 0.3–1 Hz (N=148) | MUSIC | 6 s | 10.0 | 0.88 |
| 0.3–1 Hz (N=148) | CS | 79 s | 164.7 | 0.19 |
| 0.1–0.2 Hz (N=144) | Third-root BP | 113 s | 160.0 | 0.81 |
| 0.1–0.2 Hz (N=144) | MUSIC | 8 s | 19.5 | 0.88 |
| 0.1–0.2 Hz (N=144) | CS | 116 s | 163.0 | 0.75 |

SNR is the RMS waveform amplitude in the analysis window divided by the RMS from −33 to −12 s on the same station. Each row uses its peak location and the nearest aligned-P window. The energy fraction is the squared projection onto that location’s normalized steering vector, summarized across frequencies. [All measurements and coordinates](Tohoku_observed_SNR.tsv)

Multiplying every seismogram, including the noise, by seven left the MUSIC spectrum unchanged. BP power increased 49-fold. Higher signal-to-noise ratio can improve the MUSIC peak by making the phases more consistent. This gain test holds signal-to-noise ratio fixed. The prescribed signals constrain any fixed offset to at most two seconds in this test. [Timing test](../../codes/check_music_clock.py) · [Rank-one MUSIC calculation](../../codes/music.py) · [Print](../../pdfs/validation/music-timing/README.pdf)
