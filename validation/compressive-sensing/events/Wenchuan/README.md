# 2008 Wenchuan, China, M7.9

Europe shows northeastward rupture migration in all three methods. With the published CS damping, the speeds are 2.94, 2.71 and 2.63 km/s for CS, BP and MUSIC. Reducing the damping admits later radiation and gives 2.85, 2.83 and 2.81 km/s on 28 common source times. BP and MUSIC use identical images in the two tests. Their speed estimates change because more times enter the common fit. The Alaskan array supplies seven common times, insufficient for a velocity. [Xu et al., Wenchuan rupture](https://doi.org/10.1029/2008GC002335)

![Station locations and sample P seismograms for Wenchuan](Wenchuan_station_arrays_and_P.png)

**Figure 1. Stations and first P.** The map distinguishes the two arrays. Each seismogram is normalized by peak amplitude and displayed with its correlation against the stack of the other stations. All three imaging methods use the same stations and P alignment within each array. [Figure PDF](Wenchuan_station_arrays_and_P.pdf) · [Recording networks](../../../../catalog_results/2008/2008_05_12_M7.9_Wenchuan_usp000g650/README.md)

## Migration on common source times

The span is the 10th to 90th percentile of projected, accepted positions in km. The speed is the signed slope in km/s. The three entries in each column are in the order CS / second-root BP / MUSIC. A dash marks an undetermined estimate.

| Array and band | N stations | Common times | Time after origin (s) | Span (km) | Speed (km/s) |
|---|---:|---:|---|---|---|
| Europe · 0.5–1.0 Hz | 160 | 16 | 10–62 | 134 / 128 / 125 | 2.94 / 2.71 / 2.63 |
| Europe · 0.5–1.0 Hz · reduced damping | 160 | 28 | 10–100 | 217 / 209 / 212 | 2.85 / 2.83 / 2.81 |
| Alaska · 0.5–1.0 Hz | 102 | 7 | 18–40 | 33 / 91 / 56 | — / — / — |

## Europe · 0.5–1.0 Hz

![Three rupture images and migration histories for Wenchuan, Europe · 0.5–1.0 Hz](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.png)

**Figure 2. Wenchuan, Europe, N stations = 160.** Contours enclose 20, 50 and 80% of each method’s peak time-integrated strength. Colored circles give the source times of isolated radiation. The lower panels show their projected positions and the relative strength through time. The movie opens and closes with the integrated image. Each intermediate panel gives its strength as a percentage of the event maximum. [Figure PDF](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.pdf) · [Movie](EU_az320/HF/Wenchuan_EU_az320_HF_rupture.mp4)

[Stations and P shifts](EU_az320/HF/stations.tsv) · [Parameters](EU_az320/HF/settings.tsv) · [Source positions and quality flags](EU_az320/HF/track.tsv) · [Extent at three contours](EU_az320/HF/extent.tsv) · [Migration and velocity](EU_az320/HF/migration.tsv) · [Grid coverage](EU_az320/HF/coverage.tsv) · [Sparse coefficients](EU_az320/HF/sources.tsv) · [Inversion diagnostics](EU_az320/HF/solver.tsv) · [Withheld-station residuals](EU_az320/HF/withheld.tsv)

## Europe · 0.5–1.0 Hz · reduced damping

![Three rupture images and migration histories for Wenchuan, Europe · 0.5–1.0 Hz · reduced damping](EU_az320/HF-lambda04/Wenchuan_EU_az320_HF_rupture.png)

**Figure 3. Wenchuan, Europe, N stations = 160.** Contours enclose 20, 50 and 80% of each method’s peak time-integrated strength. Colored circles give the source times of isolated radiation. The lower panels show their projected positions and the relative strength through time. The movie opens and closes with the integrated image. Each intermediate panel gives its strength as a percentage of the event maximum. [Figure PDF](EU_az320/HF-lambda04/Wenchuan_EU_az320_HF_rupture.pdf) · [Movie](EU_az320/HF-lambda04/Wenchuan_EU_az320_HF_rupture.mp4)

[Stations and P shifts](EU_az320/HF-lambda04/stations.tsv) · [Parameters](EU_az320/HF-lambda04/settings.tsv) · [Source positions and quality flags](EU_az320/HF-lambda04/track.tsv) · [Extent at three contours](EU_az320/HF-lambda04/extent.tsv) · [Migration and velocity](EU_az320/HF-lambda04/migration.tsv) · [Grid coverage](EU_az320/HF-lambda04/coverage.tsv) · [Sparse coefficients](EU_az320/HF-lambda04/sources.tsv) · [Inversion diagnostics](EU_az320/HF-lambda04/solver.tsv) · [Withheld-station residuals](EU_az320/HF-lambda04/withheld.tsv)

## Alaska · 0.5–1.0 Hz

![Three rupture images and migration histories for Wenchuan, Alaska · 0.5–1.0 Hz](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.png)

**Figure 4. Wenchuan, Alaska, N stations = 102.** Contours enclose 20, 50 and 80% of each method’s peak time-integrated strength. Colored circles give the source times of isolated radiation. The lower panels show their projected positions and the relative strength through time. The movie opens and closes with the integrated image. Each intermediate panel gives its strength as a percentage of the event maximum. [Figure PDF](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.pdf) · [Movie](AK_az020/HF/Wenchuan_AK_az020_HF_rupture.mp4)

[Stations and P shifts](AK_az020/HF/stations.tsv) · [Parameters](AK_az020/HF/settings.tsv) · [Source positions and quality flags](AK_az020/HF/track.tsv) · [Extent at three contours](AK_az020/HF/extent.tsv) · [Migration and velocity](AK_az020/HF/migration.tsv) · [Grid coverage](AK_az020/HF/coverage.tsv) · [Sparse coefficients](AK_az020/HF/sources.tsv) · [Inversion diagnostics](AK_az020/HF/solver.tsv) · [Withheld-station residuals](AK_az020/HF/withheld.tsv)

[Six-event comparison](../../README.md) · [Print this page](../../../../pdfs/validation/compressive-sensing/events/Wenchuan/README.pdf)
