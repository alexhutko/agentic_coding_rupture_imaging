# Tohoku seen from Alaska, in three frequency bands

**The early part of the rupture is the same in all bands. The later part is not.** So Alaska alone does not give one reliable rupture speed for the 2011 M9.1 Tohoku earthquake.

![Stations, peak power, width of a single point, and positions in three bands](Tohoku_Alaska_frequency_comparison.png)

*(a) Stations, colored by how well the first P matches. (b) Peak power, each band divided by its own maximum. (c) Image of a single point, at half of its peak. (d) Strongest point at the same five seconds, with the same 74 stations. Gray lines join the bands.* [Print version](Tohoku_Alaska_frequency_comparison.pdf)

| Band | Width of a single point, same stations | Seconds with one clear source |
|---|---:|---:|
| 0.25–1 Hz | 146 × 90 km | 44 |
| 0.4–1.5 Hz | 97 × 53 km | 23 |
| 0.4–2 Hz | 93 × 51 km | 7 |

- **Higher frequencies give a sharper image, but split it into several spots.** Then fewer seconds have one clear source.
- **The strongest point moves with the band:** by 6 km at 22 s, 129 km at 101 s, 27 km at 143 s and 66 km at 152 s.
- **The first P lines up well** (correlation 0.95), although the signal grows slowly. [P waves](Tohoku_Alaska_first_P.png)

[Koper et al. (2011)](https://doi.org/10.1029/2011GL049689) and [Meng et al. (2011)](https://doi.org/10.1029/2011GL048118) also found that the radiation of this earthquake depends on frequency.

| Band | Figures | Movie | Stations |
|---|---|---|---|
| 0.25–1 Hz | [P waves](0.25-1Hz/Tohoku_fig1_data_Alaska.pdf) · [rupture](0.25-1Hz/Tohoku_fig2_summary_Alaska.pdf) · [migration](0.25-1Hz/Tohoku_fig3_velocity_Alaska.pdf) · [single point](0.25-1Hz/Tohoku_fig4_arf_Alaska.pdf) | [Movie](0.25-1Hz/Tohoku_anim_Alaska.mp4) | [List](0.25-1Hz/stations.tsv) · [networks](0.25-1Hz/networks.tsv) |
| 0.4–1.5 Hz | [P waves](0.4-1.5Hz/Tohoku_fig1_data_Alaska.pdf) · [rupture](0.4-1.5Hz/Tohoku_fig2_summary_Alaska.pdf) · [migration](0.4-1.5Hz/Tohoku_fig3_velocity_Alaska.pdf) · [single point](0.4-1.5Hz/Tohoku_fig4_arf_Alaska.pdf) | [Movie](0.4-1.5Hz/Tohoku_anim_Alaska.mp4) | [List](0.4-1.5Hz/stations.tsv) · [networks](0.4-1.5Hz/networks.tsv) |
| 0.4–2 Hz | [P waves](0.4-2Hz/Tohoku_fig1_data_Alaska.pdf) · [rupture](0.4-2Hz/Tohoku_fig2_summary_Alaska.pdf) · [migration](0.4-2Hz/Tohoku_fig3_velocity_Alaska.pdf) · [single point](0.4-2Hz/Tohoku_fig4_arf_Alaska.pdf) | [Movie](0.4-2Hz/Tohoku_anim_Alaska.mp4) | [List](0.4-2Hz/stations.tsv) · [networks](0.4-2Hz/networks.tsv) |

<details>
<summary>How to repeat the test</summary>

Run `codes/run_BP.py` for Tohoku three times with `-prepared -nolf -arrays Alaska`, and `-fmin 0.25 -fmax 1`, `-fmin 0.4 -fmax 1.5` or `-fmin 0.4 -fmax 2`. Then:

```sh
python codes/compare_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
python codes/plot_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
```

[Positions with the same stations](Tohoku_Alaska_common_snapshots.tsv) · [Captions of all figures](Tohoku_Alaska_captions.tsv)

</details>

[Tohoku from all directions](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md)
