# Does this MUSIC program give the same answer as the authors' program?

**Yes.** With the same seismograms and the same frequencies, both choose the same map point in all 23 time windows. The maps differ by less than one part in ten billion.

| Earthquake and array | Windows | With each program's own frequencies | With the same frequencies |
|---|---:|---|---|
| 2018 M7.5 Palu, Australia, 50 records | 21 | Same point in all 21 | Same point in all 21 |
| 2011 M9.1 Tohoku, North America, 103 stations | 2 | 4 and 18 km apart | Same point in both |

The authors' program is [MUSICBP](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5), by Lingsen Meng, Han Bao and Tian Feng. It was run unchanged, in Octave.

![Tohoku at 60–70 s: MUSICBP, this program, and this program with the same frequencies](Tohoku_MUSICBP_matched_maps.png)

*Tohoku, 60 to 70 s after the first P. Circle: the strongest point.* [Print version](Tohoku_MUSICBP_matched_maps.pdf) · [The same for Palu](Palu_MUSICBP_matched_maps.png)

**Why did Tohoku differ at first?** A ten-second window gives frequencies 0.1 Hz apart. The lower limit, 0.25 Hz, lies exactly between two of them. MUSICBP rounds down and uses 0.2, 0.4, … 1.0 Hz. This program stays inside the band and uses 0.3, 0.5, 0.7 and 0.9 Hz.

**What this does not show:** that the position itself is right. That needs a second array. [Two arrays for Gorkha and Tohoku](../music-arrays/README.md)

<details>
<summary>Measurements and how to repeat the test</summary>

Every window: [Palu](Palu_MUSICBP_grid_comparison.tsv) · [Tohoku](Tohoku_MUSICBP_grid_comparison.tsv). Octave needs its signal package. MATLAB works with `--runtime matlab --engine matlab`.

```sh
python3 codes/compare_musicbp_solvers.py Palu /path/to/MUSICBP/code scratch comparison
python3 codes/compare_musicbp_solvers.py Tohoku /path/to/MUSICBP/code scratch comparison
python3 codes/plot_musicbp_solvers.py Tohoku /path/to/MUSICBP/code scratch comparison
```

</details>

[Meng et al. (2011), Tohoku](https://doi.org/10.1029/2011GL048118) · [Bao et al. (2019), Palu](https://doi.org/10.1038/s41561-018-0297-z) · [MUSIC guide](../../guides/music.md) · [Print this page](../../pdfs/validation/music-solver/README.pdf)
