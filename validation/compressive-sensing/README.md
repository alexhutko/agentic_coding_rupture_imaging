# Rupture extent and migration on common P seismograms

The summary below reports the N=2 reference measurements. The N=3 calculations are being published by array. [Current progress](../../STATUS.md).

The Python solver follows Yao, Gerstoft, Shearer and Mecklenbräuker and the MATLAB implementation released by Jiuxun Yin. The Illapel tests use Yin, Denolle and Yao’s reported passbands and time windows. [CS user guide](../../guides/compressive-sensing.md) · [Yao et al. (2011)](https://doi.org/10.1029/2011GL049223) · [Yin et al. (2018)](https://doi.org/10.1002/2017JB014265) · [Released code and records](https://github.com/yinjiuxun/CSBP/tree/a7cd021c9037928c745497a61fd18e399ff7f37a)

Second-root BP, MUSIC and compressive sensing use the same MCCC-shifted stations, frequency band, source grid and clock within each array. Each event has two arrays. The maps begin 10 s before origin and advance one second per frame. Open an earthquake for the P arrivals, movies, station table and measured rupture path. [Run these comparisons](../../guides/compressive-sensing.md)

The same six earthquakes now include independent long-period moment tensors. The four-method figures have both P arrays on common map limits and the moment-rate history in N m/s. [Four-method figures and movies](../../paper/comparisons/README.md#four-methods-on-six-earthquakes)

| Earthquake | Common observations on the two arrays |
|---|---|
| [2011-03-11 Tohoku](events/Tohoku/README.md) | Europe (N=616, 0.3–1 Hz) has 53 common source times. North America (N=148, 0.3–1 Hz) has 55 common source times. |
| [2015-09-16 Illapel](events/Illapel/README.md) | Antarctica (N=94, 0.3–1 Hz) has 31 common source times and speeds of -0.80 / -0.76 / — km/s (BP / MUSIC / CS). North America (N=707, 0.3–1 Hz) has 47 common source times. |
| [2015-04-25 Gorkha](events/Gorkha/README.md) | Alaska (N=36, 0.3–1 Hz) has 17 common source times. Europe (N=362, 0.3–1 Hz) has 29 common source times and speeds of — / 2.06 / 2.44 km/s (BP / MUSIC / CS). |
| [2012-04-11 Wharton](events/Wharton/README.md) | Australia (N=64, 0.2–0.6 Hz) has 27 common source times. Europe (N=744, 0.3–1 Hz) has 27 common source times. |
| [2008-05-12 Wenchuan](events/Wenchuan/README.md) | Alaska (N=102, 0.2–0.6 Hz) has 51 common source times and speeds of 2.89 / 2.65 / 2.69 km/s (BP / MUSIC / CS). Europe (N=611, 0.3–1 Hz) has 48 common source times and speeds of 2.79 / 2.89 / 3.02 km/s (BP / MUSIC / CS). |
| [2010-02-27 Maule](events/Maule/README.md) | Antarctica (N=47, 0.3–1 Hz) has 47 common source times. North America (N=794, 0.3–1 Hz) has 27 common source times. |

![Illapel rupture on common North American stations](events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.png)

**2015-09-16 M8.3 Illapel, North America (N=690), 0.08–0.5 Hz.** On 53 common times from 13 to 99 s, northwestward speeds are BP 2.22, MUSIC 1.43, CS 1.02 km/s. Contours enclose 20%, 50% and 80% of each method’s maximum integrated radiation. [Illapel rupture imaged by BP, MUSIC and CS](events/Illapel/NA_az345/LF/Illapel_NA_az345_LF_rupture.mp4) · [Yin, Denolle and Yao (2018)](https://doi.org/10.1002/2017JB014265)

## Reading the tracks

First P must exceed twice the pre-P noise peak and correlate at least 0.55 with the other accepted stations in the imaging band. The usual regional band is 0.3–1 Hz. Australia at Wharton and Alaska at Wenchuan use 0.2–0.6 Hz. Tohoku also tests 0.1–0.2 Hz. Named literature controls retain the published bands. [Accepted counts and velocities for all 25 runs](common_stations_and_migration.tsv) · [Station selection by frequency](../passband-selection/README.md)

Each map uses the same 2 km grid and 6 km Gaussian spatial smoothing. A time dot requires a half-height patch inside the observed grid, a peak above 5% of the event maximum, and no second patch above 80% of the first. Velocity uses common times after 10 s and a consistently migrating lobe. BP power, MUSIC coherence and CS coefficient strength have different scales. None measures slip. [Tohoku timing test](../music-timing/README.md)

## Reference tests

The public CSBP release fits the phases of P-wave spectra in overlapping windows with a penalty that favors a small number of sources. We first used the released Tohoku observations and settings, then the published Illapel bands and grid. The North American Tohoku comparison uses 148 exactly matched channels from the authors’ archive. Illapel uses our station selection. We compare with the adaptive-grid results in Figures 5a and 5c of the Illapel paper. The additional moving-reference realignment used in Figures 5b and 5d is absent from the public release. We ran a Python implementation and independently checked its solver and grid search. [Reference tests in Python](../../codes/check_cs_reference.py) · [Author code and station matching](author-reference.md) · [Original CS study](https://doi.org/10.1029/2011GL049223) · [Single-frequency pilot](pilot.md)

| Check | Result |
|---|---|
| [Independent optimization](reference-tests/independent_solver.tsv) | A real-valued case has a separate linear-program solution. Its objective agrees with the complex solver to a relative difference of 1.5 × 10⁻¹⁰. |
| [Released Tohoku data](reference-tests/Tohoku_adaptive_grid.tsv) | At 0.625 Hz, 30 and 60 s, the adaptive search and the full 5,913-cell grid put the strongest source in the same cell both times. The search visited 128 and 139 cells. [Native-grid spectra and diagnostics](reference-tests/Tohoku-HF/solver.tsv) |
| [Published Illapel settings](reference-tests/Illapel-NA_az345-LF-reference/settings.tsv) | On a 432 km square, we tested the reported 6 km final grid, 14 s low-frequency and 8 s high-frequency windows, each advancing by 2 s. [Low-frequency sources](reference-tests/Illapel-NA_az345-LF-reference/sources.tsv) · [High-frequency sources](reference-tests/Illapel-NA_az345-HF-reference/sources.tsv) |
| [Known migrating source](reference-tests/Illapel_known_rupture.tsv) | Four pulses made from observed Illapel P wavelets were prescribed 42 km apart and 20 s apart. Recovered end-to-end span was 123 km of 126 km and fitted speed was 1.99 km/s of 2.10 km/s. Individual locations missed by 18–27 km even with the same Earth model used for synthesis and inversion. |
| [Stations withheld from the inversion](reference-tests/withheld_penalty.tsv) | Reducing the CS penalty from 0.6 to 0.4 times the station count lowers median withheld phase error from 0.64 to 0.52 for Tohoku high frequency and from 0.53 to 0.37 for Illapel low frequency. Illapel high frequency remains near 1. A zero prediction gives 1. |

[Source imaging code](../../codes/run_CS.py) · [Print](../../pdfs/validation/compressive-sensing/README.pdf)
