# Why does MUSIC peak so early for Tohoku?

**Because MUSIC measures how well the phases agree, not how strong the waves are.** They agree best for the very first P, before waves from different places overlap. This is not an error.

| 2011 M9.1 Tohoku, from North America, 0.3–1 Hz | Strongest at | Signal above noise there | Energy that fits one point source |
|---|---:|---:|---:|
| MUSIC | **6 s** | 10 times | 88% |
| CS | 79 s | 165 times | 19% |
| BP (N=3) | **91 s** | 197 times | 46% |

At 0.1–0.2 Hz it is the same: MUSIC peaks at 8 s, BP at 113 s and CS at 116 s.

![A synthetic pulse, and the strength of each method through time for Tohoku](Tohoku_MUSIC_timing.png)

*Top: a synthetic pulse at 30 s (solid), and the same 12 s later (dashed). Both methods move by exactly 12 s, so their clocks are right. Bottom: Tohoku. Each curve is divided by its own maximum.* [Print version](Tohoku_MUSIC_timing.pdf)

**Another check:** all seismograms were multiplied by seven. BP power grew 49 times. MUSIC did not change at all.

**So:** use MUSIC for the position of the source, and BP for how much short-period energy came out when.

[Signal, noise and position of each peak](Tohoku_observed_SNR.tsv) · [Synthetic pulses](prescribed_pulse.tsv) · [The test as a program](../../codes/check_music_clock.py) · [Tohoku results](../compressive-sensing/events/Tohoku/README.md) · [Meng et al.](https://doi.org/10.1029/2011JB008702) · [Print this page](../../pdfs/validation/music-timing/README.pdf)
