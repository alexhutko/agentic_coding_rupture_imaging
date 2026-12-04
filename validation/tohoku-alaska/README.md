# M9.1 Tohoku, Japan · Alaska-centered backprojection

**Use 0.25–1 Hz for the Alaska time history and 0.4–1.5 Hz to check the stronger pulses.** Both higher bands emphasize radiation southwest of the hypocenter at 142–143 s. Raising the upper corner from 1.5 to 2 Hz bought little additional point-source resolution, and the 2 Hz stack yielded no isolated one-second locations under the catalog criterion. The Alaskan data alone do not support a rupture-speed estimate. [Full event and station map](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md) · [Print report](../../pdfs/validation/tohoku-alaska/README.pdf)

![Accepted stations in Alaska, peak beam-power histories, point-source half-power contours and frequency-dependent source locations](Tohoku_Alaska_frequency_comparison.png)

**Figure 1.** (a) Stations that contributed to at least one passband. (b) Peak second-root beam power normalized to each complete run’s own maximum. (c) Half-power contours at the strongest simulated point-source time on the independently selected stations. (d) Observed maximum in each band at the same five seconds after origin, using a fixed set of 72 stations, corrections and weights. Gray segments join estimates for one second. The star marks the epicenter. Symbols can coincide. [Vector figure](Tohoku_Alaska_frequency_comparison.pdf) · [Full-selection measurements](Tohoku_Alaska_passbands.tsv) · [Fixed-station source estimates and lobe counts](Tohoku_Alaska_common_snapshots.tsv)

## Station selection

The federated search used all networks offering HHZ or BHZ at the origin time. We selected the prepared vertical records within 1,500 km of 63°N, 150°W and within 30°–90° of Tohoku. This includes adjacent Canadian and Aleutian stations. The event-date inventory listed 188 distinct stations in this footprint. The prepared archive contained usable waveform and response pairs for 103. The other 85 did not enter this experiment. Each band started with those same 103 records. First-P alignment, signal-to-noise, imaging-band correlation and 10 km interstation spacing were then applied independently in each band. The 82-station standard-band stack contains 12 networks. The Alaska Geophysical Network supplied 30 of those stations. [Accepted standard-band stations](0.25-1Hz/stations.tsv) · [Recording network names and data citations](0.25-1Hz/networks.tsv) · [Alaska Geophysical Network](https://doi.org/10.7914/SN/AK)

The original Tohoku catalog partition assigned stations to the most populous source-azimuth windows first. Alaska shares much of its source azimuth with the continental United States. The original North American stack included 40 stations inside the Alaska circle. Of those, 37 also passed the independent Alaska selection at 0.25–1 Hz. Its other stations extend to nearly 90°. The original array identifier **AK_az000** was a geographical labeling error. Its 20 accepted stations were in Greenland and Arctic Canada. The corrected event map shows both groups. The overlapping Alaska study is kept separate from the catalog sum to avoid counting shared stations twice. [Catalog station coordinates](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/stations.tsv)

| Imaging band | Stations | Distance from Tohoku | Median first-P CCC in imaging band | Strongest beam | Seconds with an isolated maximum |
|---|---:|---:|---:|---:|---:|
| 0.25–1 Hz | 82 | 37.2°–57.7° | 0.947 | 101 s | 36 |
| 0.4–1.5 Hz | 77 | 44.0°–57.7° | 0.877 | 143 s | 5 |
| 0.4–2 Hz | 75 | 44.0°–57.7° | 0.873 | 142 s | 0 |

An isolated maximum has one half-power lobe, clears the 5% power threshold, and fits within the translated point-source footprint under the catalog overlap test. The strongest pulse in each independent run was broader than its own point-source response. Counts use one-second source maps. The 30 s smoothing window makes successive seconds strongly correlated. [Peak selection and spatial resolution](../../guides/backprojection.md) · [Per-second shape assessments at 0.25–1 Hz](0.25-1Hz/peak-shape_Alaska_root.tsv)

## What changes on the same stations?

Seventy-two stations passed in all three bands. We held their standard-band P corrections, 250 km neighbor weights, −5 to +29.96 s normalization window, 0.12 s stack sampling interval, 5 s power window and 30 s smoothing window fixed. The grid is sampled every 2 km at the 29 km hypocentral depth. In each band the synthetic gives every station the same bandpassed 5 s triangular pulse, with the same station weights as the data. The values below summarize the connected half-power region at the simulated origin time. [Common stations, shifts and weights](Tohoku_Alaska_common_stations.tsv) · [Point-source widths and areas](Tohoku_Alaska_common_point_sources.tsv)

| Band | Major × minor half-power width | Half-power area |
|---|---:|---:|
| 0.25–1 Hz | 154 × 102 km | 11,919 km² |
| 0.4–1.5 Hz | 101 × 56 km | 4,360 km² |
| 0.4–2 Hz | 98 × 56 km | 4,116 km² |

At **22 s** all three maxima are within 6 km of the standard-band position, near the hypocenter. At **101 s** both higher bands place their largest maximum **119 km** from the standard-band maximum. The higher-band maps have four and three separate half-power lobes. This second cannot establish a unique source position. At **142–143 s** all three bands put the dominant radiation southwest of the hypocenter. The higher-band maxima are 20–29 km from the standard-band positions and each lobe is broader than the simulated point source. At **152 s** the between-band separation increases to 60–64 km. The five seconds comprise the standard-band early, middle and late maxima and both higher-band event maxima. The adjacent 142 and 143 s images sample the same pulse. [Locations, power and shape at all five times](Tohoku_Alaska_common_snapshots.tsv)

Frequency-dependent radiation at Tohoku has also been reported from North American P waves filtered into overlapping bands. European and North American studies have shown that resolution differs with array azimuth. Those studies give context for interpreting the Alaska maxima. The present experiment uses its own station set and normalization. [Koper, Hutko and Lay (2011)](https://doi.org/10.1029/2011GL049689) · [Meng, Inbal and Ampuero (2011)](https://doi.org/10.1029/2011GL048118)

## First-P alignment

![Accepted Alaska first P arrivals ordered by signed broadband correlation](Tohoku_Alaska_first_P.png)

**Figure 2.** MCCC-shifted 0.02–1 Hz vertical records, sampled across the accepted correlation range for each imaging band. The signed correlation with the stack of the other stations is printed at right. Traces are peak-normalized over −5 to +90 s. The signal builds slowly. In all three arrays the 30% and 50% low-frequency thresholds were first crossed at +34.8 and +49.2 s, beyond the +25 s limit of the sensitivity test. Median broadband first-P CCC was 0.947–0.955. That agreement supports the first arrival. The larger later amplitude would make a single threshold a poor way to choose the alignment window for this event. [Vector record sections](Tohoku_Alaska_first_P.pdf) · [All station coefficients and four MCCC trials](Tohoku_Alaska_first_P_stations.tsv) · [Window measurements](Tohoku_Alaska_first_P_windows.tsv) · [VanDecar and Crosson (1990)](https://doi.org/10.1785/BSSA0800010150)

## Full results

| Passband | Stations and seismograms | Beam power and migration | Array response and stack comparison | Movie and peak history |
|---|---|---|---|---|
| 0.25–1 Hz | [P waves](0.25-1Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.25-1Hz/stations.tsv) · [Networks and DOIs](0.25-1Hz/networks.tsv) | [Summary](0.25-1Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.25-1Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.25-1Hz/Tohoku_fig4_arf_Alaska.pdf) · [Linear and second-root](0.25-1Hz/Tohoku_fig6_linear_vs_root_Alaska.pdf) | [MP4](0.25-1Hz/Tohoku_anim_Alaska.mp4) · [Second-root](0.25-1Hz/Tohoku_Alaska_PeakAmps.txt) · [Linear](0.25-1Hz/Tohoku_Alaska_linear_PeakAmps.txt) |
| 0.4–1.5 Hz | [P waves](0.4-1.5Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.4-1.5Hz/stations.tsv) · [Networks and DOIs](0.4-1.5Hz/networks.tsv) | [Summary](0.4-1.5Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.4-1.5Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.4-1.5Hz/Tohoku_fig4_arf_Alaska.pdf) · [Linear and second-root](0.4-1.5Hz/Tohoku_fig6_linear_vs_root_Alaska.pdf) | [MP4](0.4-1.5Hz/Tohoku_anim_Alaska.mp4) · [Second-root](0.4-1.5Hz/Tohoku_Alaska_PeakAmps.txt) · [Linear](0.4-1.5Hz/Tohoku_Alaska_linear_PeakAmps.txt) |
| 0.4–2 Hz | [P waves](0.4-2Hz/Tohoku_fig1_data_Alaska.pdf) · [Stations](0.4-2Hz/stations.tsv) · [Networks and DOIs](0.4-2Hz/networks.tsv) | [Summary](0.4-2Hz/Tohoku_fig2_summary_Alaska.pdf) · [Migration](0.4-2Hz/Tohoku_fig3_velocity_Alaska.pdf) | [Snapshots and point source](0.4-2Hz/Tohoku_fig4_arf_Alaska.pdf) · [Linear and second-root](0.4-2Hz/Tohoku_fig6_linear_vs_root_Alaska.pdf) | [MP4](0.4-2Hz/Tohoku_anim_Alaska.mp4) · [Second-root](0.4-2Hz/Tohoku_Alaska_PeakAmps.txt) · [Linear](0.4-2Hz/Tohoku_Alaska_linear_PeakAmps.txt) |

Each MP4 opens and closes on the integrated image. The intervening 271 frames cover −30 to +240 s after origin. A circle marks an isolated maximum. A dot marks the strongest grid point in the other frames. The six peak-history columns give source time, latitude, longitude, peak observed power, median grid power and peak point-source power. [Captions for every figure and movie](Tohoku_Alaska_captions.tsv)

## Reproduce the comparison

Use the catalog Tohoku origin and its prepared waveform directory. Run the ordinary backprojection three times with `-prepared -nolf -arrays Alaska`, supplying `-fmin 0.25 -fmax 1`, `-fmin 0.4 -fmax 1.5` and `-fmin 0.4 -fmax 2` in separate output directories. Keep the temporary plot file until the fixed-station comparison is complete. Give the three resulting event directories in the same order to the two programs below. The first computes the fixed-station measurements. The second plots them alongside the independently selected arrays. The dedicated Alaska calculation reads the same event-date federated MiniSEED and StationXML as the main catalog. [Backprojection driver](../../codes/run_BP.py) · [Fixed-station comparison](../../codes/compare_tohoku_alaska.py) · [Comparison figure](../../codes/plot_tohoku_alaska.py) · [USGS origin](https://earthquake.usgs.gov/earthquakes/eventpage/official20110311054624120_30)

```text
python codes/compare_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
python codes/plot_tohoku_alaska.py OUTPUT STANDARD_EVENT HIGHER_EVENT WIDEST_EVENT
```
