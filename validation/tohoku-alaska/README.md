# M9.1 Tohoku, Japan · Alaska-centered backprojection

**In short:** Does the Tohoku rupture look the same from Alaska in three frequency bands? The early pulse does. Around 101 s, the higher bands pick different peaks. So Alaska alone does not give one reliable rupture speed.

The three passbands image the same mainshock through the Alaska aperture with third-root BP. The station and pulse tables show which parts of the inferred rupture survive the change in frequency. [Full event and station map](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md)

![Accepted stations in Alaska, peak beam-power histories, point-source half-power contours and frequency-dependent source locations](Tohoku_Alaska_frequency_comparison.png)

**Figure 1.** (a) Alaska stations that contributed to at least one passband. Color gives the median first-P correlation across the passbands that accepted each station. Triangles mark stations in all three passbands. (b) Peak third-root beam power normalized to each complete run’s own maximum. (c) Half-power contours at the strongest simulated point-source time on the independently selected stations. (d) Observed maximum in each band at the same five seconds after origin, using a fixed set of 74 stations, corrections and weights. Gray segments join estimates for one second. Symbols can coincide. [Vector figure](Tohoku_Alaska_frequency_comparison.pdf) · [Full-selection measurements](Tohoku_Alaska_passbands.tsv) · [Fixed-station source estimates and lobe counts](Tohoku_Alaska_common_snapshots.tsv)

## Station selection

The search of all FDSN data centers used all networks offering HHZ or BHZ at the origin time. The test selected the prepared vertical records within 1,500 km of 63°N, 150°W and within 30°–90° of Tohoku. This includes adjacent Canadian and Aleutian stations. The event-date inventory listed 188 distinct stations in this footprint. The prepared archive contained usable waveform and response pairs for 103. The other 85 did not enter this experiment. Each band started with those same 103 records. First-P alignment, signal-to-noise, imaging-band correlation and 10 km interstation spacing were then applied independently in each band. The 82-station standard-band stack contains 12 networks. The Alaska Geophysical Network supplied 30 of those stations. [Accepted standard-band stations](0.25-1Hz/stations.tsv) · [Recording network names and data citations](0.25-1Hz/networks.tsv) · [Alaska Geophysical Network](https://doi.org/10.7914/SN/AK)

The original Tohoku catalog partition assigned stations to the most populous source-azimuth windows first. Alaska shares much of its source azimuth with the continental United States. The original North American stack included 40 stations inside the Alaska circle. Of those, 37 also passed the independent Alaska selection at 0.25–1 Hz. Its other stations extend to nearly 90°. The original array identifier **AK_az000** was a geographical labeling error. Its 20 accepted stations were in Greenland and Arctic Canada. The corrected event map shows both groups. The overlapping Alaska study is kept separate from the catalog sum to avoid counting shared stations twice. [Catalog station coordinates](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/stations.tsv)

| Imaging band | Stations | Distance from Tohoku | Median first-P CCC in imaging band | Strongest beam | Seconds with an isolated maximum |
|---|---:|---:|---:|---:|---:|
| 0.25–1 Hz | 81 | 37.2°–57.7° | 0.944 | 22 s | 44 |
| 0.4–1.5 Hz | 76 | 44.0°–57.7° | 0.874 | 143 s | 23 |
| 0.4–2 Hz | 75 | 44.0°–57.7° | 0.868 | 143 s | 7 |

An isolated maximum has one half-power lobe, clears the 5% power threshold, and fits within the translated point-source footprint under the catalog overlap test. The strongest pulse in each independent run was broader than its own point-source response. Counts use one-second source maps. The 30 s smoothing window makes successive seconds strongly correlated. [Peak selection and spatial resolution](../../guides/backprojection.md) · [Per-second shape assessments at 0.25–1 Hz](0.25-1Hz/peak-shape_Alaska_root.tsv)

## What changes on the same stations?

Seventy-two stations passed in all three bands. The test held their standard-band P corrections, 250 km neighbor weights, −5 to +29.96 s normalization window, 0.12 s stack sampling interval, 5 s power window and 30 s smoothing window fixed. The grid is sampled every 2 km at the 29 km hypocentral depth. In each band the synthetic gives every station the same bandpassed 5 s triangular pulse, with the same station weights as the data. The values below summarize the connected half-power region at the simulated origin time. [Common stations, shifts and weights](Tohoku_Alaska_common_stations.tsv) · [Point-source widths and areas](Tohoku_Alaska_common_point_sources.tsv)

| Band | Major × minor half-power width | Half-power area |
|---|---:|---:|
| 0.25–1 Hz | 146 × 90 km | 10,107 km² |
| 0.4–1.5 Hz | 97 × 53 km | 3,708 km² |
| 0.4–2 Hz | 93 × 51 km | 3,464 km² |

On the same 74 stations, the largest separation from the 0.25–1 Hz maximum is 6 km at 22 s, 129 km at 101 s, 27 km at 143 s, 66 km at 152 s. A large change of position with multiple half-power lobes gives little constraint on a single rupture location.

Frequency-dependent radiation at Tohoku has also been reported from North American P waves filtered into overlapping bands. European and North American studies have shown that resolution differs with array azimuth. Those studies give context for interpreting the Alaska maxima. The present experiment uses its own station set and normalization. [Koper, Hutko and Lay (2011)](https://doi.org/10.1029/2011GL049689) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

## First-P alignment

![Accepted Alaska first P arrivals ordered by signed broadband correlation](Tohoku_Alaska_first_P.png)

**Figure 2.** MCCC-shifted 0.02–1 Hz vertical records, sampled across the accepted correlation range for each imaging band. The signed correlation with the stack of the other stations is printed at right. Traces are peak-normalized over −5 to +90 s. The signal builds slowly. In all three arrays the 30% and 50% low-frequency thresholds were first crossed at +34.8 and +49.2 s, beyond the +25 s limit of the sensitivity test. Median broadband first-P CCC was 0.947–0.955. That agreement supports the first arrival. The larger later amplitude would make a single threshold a poor way to choose the alignment window for this event. [Vector record sections](Tohoku_Alaska_first_P.pdf) · [All station coefficients and four MCCC trials](Tohoku_Alaska_first_P_stations.tsv) · [Window measurements](Tohoku_Alaska_first_P_windows.tsv) · [VanDecar and Crosson (1990)](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39)

## Full results

| Passband | Stations and seismograms | Beam power and migration | Array response and stack comparison | Movie and peak history |
|---|---|---|---|---|
| 0.25–1 Hz | [P waves](0.25-1Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.25-1Hz/stations.tsv) · [Networks and DOIs](0.25-1Hz/networks.tsv) | [Summary](0.25-1Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.25-1Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.25-1Hz/Tohoku_fig4_arf_Alaska.pdf) | [MP4](0.25-1Hz/Tohoku_anim_Alaska.mp4) · [N=3 peak history](0.25-1Hz/Tohoku_Alaska_PeakAmps.txt) |
| 0.4–1.5 Hz | [P waves](0.4-1.5Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.4-1.5Hz/stations.tsv) · [Networks and DOIs](0.4-1.5Hz/networks.tsv) | [Summary](0.4-1.5Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.4-1.5Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.4-1.5Hz/Tohoku_fig4_arf_Alaska.pdf) | [MP4](0.4-1.5Hz/Tohoku_anim_Alaska.mp4) · [N=3 peak history](0.4-1.5Hz/Tohoku_Alaska_PeakAmps.txt) |
| 0.4–2 Hz | [P waves](0.4-2Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.4-2Hz/stations.tsv) · [Networks and DOIs](0.4-2Hz/networks.tsv) | [Summary](0.4-2Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.4-2Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.4-2Hz/Tohoku_fig4_arf_Alaska.pdf) | [MP4](0.4-2Hz/Tohoku_anim_Alaska.mp4) · [N=3 peak history](0.4-2Hz/Tohoku_Alaska_PeakAmps.txt) |

Each MP4 opens and closes on the integrated image. The intervening 271 frames cover −30 to +240 s after origin. A circle marks an isolated maximum. A dot marks the strongest grid point in the other frames. The six peak-history columns give source time, latitude, longitude, peak observed power, median grid power and peak point-source power. [Captions for every figure and movie](Tohoku_Alaska_captions.tsv)

## Reproduce the comparison

Use the catalog Tohoku origin and its prepared waveform directory. Run the ordinary backprojection three times with `-prepared -nolf -arrays Alaska`, supplying `-fmin 0.25 -fmax 1`, `-fmin 0.4 -fmax 1.5` and `-fmin 0.4 -fmax 2` in separate output directories. Keep the temporary plot file until the fixed-station comparison is complete. Give the three resulting event directories in the same order to the two programs below. The first computes the fixed-station measurements. The second plots them alongside the independently selected arrays. The dedicated Alaska calculation reads the same event-date federated MiniSEED and StationXML as the main catalog. [Backprojection driver](../../codes/run_BP.py) · [Fixed-station comparison](../../codes/compare_tohoku_alaska.py) · [Comparison figure](../../codes/plot_tohoku_alaska.py) · [USGS origin](https://earthquake.usgs.gov/earthquakes/eventpage/official20110311054624120_30)

```text
python codes/compare_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
python codes/plot_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
```
