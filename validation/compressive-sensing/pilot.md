# Compressive sensing of the 2011 Tohoku earthquake

**In short:** The first CS test, for Tohoku at a single frequency. It asks whether a few sources can predict the records of stations that were left out. The present CS images use more frequencies. [CS guide](../../guides/compressive-sensing.md)

This first test asks whether a sparse distribution of P-wave sources predicts observations at stations excluded from the fit. It used the North American array of 395 stations, the BP MCCC shifts and the same iasp91 grid geometry. The inversion fits complex Fourier coefficients at 0.5 Hz. A penalty on the sum of source magnitudes favors a small number of radiating regions. The original Tohoku study analyzed multiple frequencies and time windows. [Yao, Gerstoft, Shearer and Mecklenbräuker (2011)](https://doi.org/10.1029/2011GL049223) · [Original paper](https://igppweb.ucsd.edu/~shearer/mahi/PDF/2011/Yao_GRL_2011.pdf) · [Recording networks](../../catalog_results/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/README.md)

![Two prescribed sources and two observed Tohoku windows imaged by compressive sensing](Tohoku_North_America_compressive_sensing.png)

**Figure 1.** The left panel uses two known sources and the actual station geometry. Crosses mark their prescribed locations. The middle and right panels use 10 s windows of recorded P waves. Circles show fitted source coefficients on a 4 km grid. Circle area and color scale with squared amplitude within each panel. [Figure PDF](Tohoku_North_America_compressive_sensing.pdf) · [Known sources](Tohoku_CS_synthetic.tsv) · [Fitted sources and their corrected source times](Tohoku_CS_sources.tsv)

| Input | Withheld spectral residual | Nonzero grid coefficients |
|---|---:|---:|
| Two prescribed sources plus noise | 0.14 | 11 |
| P window centered at 30 s | 0.54 | 22 |
| P window centered at 60 s | 0.38 | 32 |

The residual is the norm of the spectral prediction error divided by the norm of the 79 withheld observations. A zero prediction gives 1. Of the other 316 stations, 79 selected the penalty strength before the final fit. The synthetic solution places strong coefficients at both prescribed sources and at a neighboring grid point. Eleven nonzero coefficients therefore cannot be interpreted as eleven subevents. The two observed windows provide an initial prediction test. A rupture velocity requires a time series and independent array coverage. [Station splits](Tohoku_CS_stations.tsv) · [Penalty selection](Tohoku_CS_tuning.tsv) · [Withheld errors and solver bounds](Tohoku_CS_validation.tsv)

Window centers are measured from the aligned P arrival. All three tuning splits favored the smallest penalty tried, 0.08 times the value that would suppress every source coefficient. The preferred penalty below that point remains undetermined.

Yin’s published MATLAB inversion and aligned Tohoku seismograms provide an independent reference. The comparison identified 148 channels common to the authors’ archive and this pilot. [Reference implementation, matched stations and published rupture comparisons](author-reference.md)

To repeat this pilot with the prepared Tohoku North America observations, run the following command from the checkout.

```sh
python codes/compressive_sensing.py --project /path/to/RUPTURE_IMAGING --out work/tohoku-cs
```

[Solver](../../codes/compressive_sensing.py) · [Print](../../pdfs/validation/compressive-sensing/pilot.pdf)
