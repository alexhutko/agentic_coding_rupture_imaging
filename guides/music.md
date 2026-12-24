# Imaging coherent P waves with MUSIC

MUSIC (multiple signal classification) finds where P waves came from using the **phase differences between stations**. For each second, it searches the map for the point whose predicted phase differences best match the observed ones.

**Source.** The method is from Schmidt (1986), and Meng, Inbal and Ampuero (2011) applied it to teleseismic P waves. The program here follows the MATLAB program MUSICBP of Meng, Bao and Feng, rewritten in Python. [Papers and programs](#credit)

**What it is good for.** MUSIC follows the path of a rupture and can separate sources that BP smears together.

**What it cannot tell you.** The height of a MUSIC peak measures how well the phases agree. It does not measure slip, moment or radiated energy. At Tohoku, MUSIC is strongest for the earliest P waves, although BP power peaks much later. [Timing tests](../validation/music-timing/README.md)

**Time needed.** The Vanuatu example with 46 stations takes about 13 s with the fast settings and 17 s with the full settings on two processor cores, from seismograms on disk to finished figures and movie. The waves themselves take about 15 minutes to arrive after an earthquake. Downloading an older earthquake adds about 5 minutes. [How the times were measured](../validation/timing/README.md)

## Run MUSIC for an earthquake

```sh
run_rupture_imaging --method MUSIC --example --preset fast
run_rupture_imaging --method MUSIC --example --preset full
```

Fast uses a 4 km source grid and ordinary P travel times. Full uses a 2 km grid and checks whether nearby earthquakes support a slowness correction. Both give one map per second, the stations and aligned P waves, a summary of the rupture, the point-source response and a movie.

For another earthquake, replace `--example` with, for example, `--event Wenchuan`. Use `--method compare` to image the same seismograms with BP, MUSIC and CS. [How to install, and choosing an array](README.md) · [Six earthquakes compared](../paper/comparisons/README.md)

## Reference windows and apparent source migration

In some array images the source seems to drift, or *swim*, although it is not moving. MUSIC avoids this by using the same part of each seismogram for the whole map. The program follows the fixed reference window of Meng and colleagues. [Meng et al. (2012)](https://doi.org/10.5047/eps.2012.05.010)

This was tested with a synthetic source that does not move, using the Tohoku stations. An ordinary stack with moving windows drifted by 24 km. Both images with fixed windows stayed in place. [Tests of the MUSIC program](../validation/music-solver/README.md)

With a fixed window, the time of the source differs slightly from point to point on the map. The program corrects for this at each point, using its mean P travel time to the array.

## Common stations and weights

In the comparisons here, MUSIC uses exactly the same stations, time shifts, weights and travel times as BP and CS. A station's first P must correlate with the stack of the others by at least 0.55, or 0.45 for the global low-frequency array. The six-earthquake comparison with CS uses 0.55 throughout. This limit was chosen for this project. MUSIC itself does not require one. [How stations are selected](station-selection.md) · [First-P selection in each band](../validation/passband-selection/README.md)

| To do this | Add |
|---|---|
| Scale and weight as the MUSIC authors do: divide by the standard deviation of the first 30 s, and weight all stations equally | `--trace-policy music` |
| Scale and weight as in this project's BP: divide by the early P peak, and give dense clusters less weight | `--trace-policy bp` |
| Change only the weights | `--station-weights equal` or `density` |

[Maps and movies for each choice](../validation/station-treatments/README.md) · [P waves before and after alignment](../validation/music-reference/palu-mccc/README.md)

## Aftershock calibration with SEBP

Nearby earthquakes with known locations show how the P travel times to each station change across the source region. Correcting for this is called slowness-enhanced backprojection (SEBP). The same correction works for BP and MUSIC. The full settings use it only when it passes a location test.

Use `--calibrators prior` to use only earthquakes from before the mainshock, as you would have to in real time. [Tests with earthquakes left out](../validation/sebp/README.md) · [Meng, Zhang and Yagi (2016)](https://doi.org/10.1002/2015GL067034) · [Authors' SEBP program](https://github.com/lsmeng/MUSICBP/tree/SEBP)

## Implementation

For each frequency, MUSIC splits the recorded wavefield into signal and noise, then looks for the map point that fits the signal part. The program assumes **one source at a time** in each window. When two parts of a fault radiate together, or one large area does, this assumption fails. Before you give a rupture speed, look for competing peaks, check the point-source response, and compare with a second array.

Good examples to study: Palu for P-wave alignment, and Tohoku and Gorkha for comparisons with published results on two arrays. [Comparison with the authors' program](../validation/music-solver/README.md) · [Two arrays, P records and maps](../validation/music-arrays/README.md) · [MUSIC program](../codes/music.py)

## Credit

The method is from Schmidt (1986). Meng, Inbal and Ampuero applied it to teleseismic P waves. Lingsen Meng, Han Bao and Tian Feng share their MATLAB program MUSICBP and example records, which the Python program here follows. [Schmidt (1986)](https://doi.org/10.1109/TAP.1986.1143830) · [Meng et al. (2011)](https://doi.org/10.1029/2011GL048118) · [MUSICBP, the version used for comparison](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Print this guide](../pdfs/guides/music.pdf)
