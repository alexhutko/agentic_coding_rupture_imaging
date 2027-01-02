# References, and how each was used

[Back to the main page](README.md). The longer list, with the tests and comparisons, is in the [development version](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/REFERENCES.md).

## Methods

| Reference | How it is used here |
|---|---|
| Ishii, M., P. M. Shearer, H. Houston and J. E. Vidale (2005). [Nature paper](https://doi.org/10.1038/nature03675) | Backprojection: following coherent P waves over a grid of sources |
| Koper, K. D., A. R. Hutko, T. Lay and O. Sufri (2012). [Article](https://doi.org/10.1029/2011JB008576) | The use of several arrays for one earthquake |
| VanDecar, J. C., and R. S. Crosson (1990). Determination of teleseismic relative phase arrival times using multi-channel cross-correlation and least squares. *Bull. Seismol. Soc. Am.* 80, 150–169 | Alignment of the first P, with its own choice of stations and checks of the onset |
| Muirhead, K. J., and R. Datt (1976). [Article](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x) | The third-root stack |
| Kennett, B. L. N., and E. R. Engdahl (1991). [Article](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · Crotwell, H. P., T. J. Owens and J. Ritsema (1999). [Article](https://doi.org/10.1785/gssrl.70.2.154) | P travel times: model iasp91, program TauP (in ObsPy) |
| Schmidt, R. (1986). [Article](https://doi.org/10.1109/TAP.1986.1143830) · Meng, L., A. Inbal and J.-P. Ampuero (2011). [Article](https://doi.org/10.1029/2011GL048118) | MUSIC, and its use for rupture images. Written here in Python and compared with the authors' program [MUSICBP](https://github.com/lsmeng/MUSICBP) |
| Yao, H., P. Gerstoft, P. M. Shearer and C. Mecklenbräuker (2011). [Article](https://doi.org/10.1029/2011GL049223) · Yin, J., M. A. Denolle and H. Yao (2018). [Article](https://doi.org/10.1002/2017JB014265) | Compressive sensing |
| Yao, H., P. M. Shearer and P. Gerstoft (2012). [Article](https://doi.org/10.1111/j.1365-246X.2012.05541.x) | The idea behind "BP smearing removed": taking out the waveforms of the strongest sources one after another |
| Meng, L., A. Zhang and Y. Yagi (2016). [Article](https://doi.org/10.1002/2015GL067034) | P travel-time corrections from nearby earthquakes (only with `CORRECTIONS=auto`) |
| Kanamori, H., and L. Rivera (2008). [Article](https://doi.org/10.1111/j.1365-246X.2008.03887.x) · Duputel, Z., L. Rivera, H. Kanamori and G. Hayes (2012). [Article](https://doi.org/10.1111/j.1365-246X.2012.05419.x) | W phase: the method, the periods for each magnitude, and the search for the source position |
| Tsai, V. C., M. Nettles, G. Ekström and A. M. Dziewonski (2005). [Article](https://doi.org/10.1029/2005GL023813) | Several moment tensors for one earthquake |
| Wang, R., S. Heimann, Y. Zhang, H. Wang and T. Dahm (2017). [Article](https://doi.org/10.1093/gji/ggx259) · Dziewonski, A. M., and D. L. Anderson (1981). [Article](https://doi.org/10.1016/0031-9201%2881%2990046-7) | Long-period Green's functions: program QSSP, Earth model PREM |

## Programs, maps and data

| Source | How it is used here |
|---|---|
| IRIS DMC (EarthScope) [backprojection program](https://github.com/iris-edu/backprojection), [Apache License 2.0](map_data/LICENSE-IRIS-DMC) | Frequency bands, time windows and station checks follow it. The file of trenches comes from it |
| [QSSP source](https://github.com/pyrocko/fomosto-qssp2017), revision `0b663dc` | Downloaded and compiled by `tools/setup.sh`; not in this repository |
| Beyreuther, M., R. Barsch, L. Krischer, T. Megies, Y. Behr and J. Wassermann (2010). [ObsPy](https://doi.org/10.1785/gssrl.81.3.530) | Reading and filtering seismograms |
| [Natural Earth](https://github.com/nvkelso/natural-earth-vector) | Coastlines |
| Haeussler, P. J. (2009). [USGS Data Series 422](https://doi.org/10.3133/ds422) | Trace of the 2002 Denali rupture, drawn on maps of that area |
| [USGS earthquake feeds](https://earthquake.usgs.gov/earthquakes/feed/) and [ComCat](https://doi.org/10.5066/F7MS3QZH) | Location, time and magnitude of each earthquake |
| EarthScope Data Services, ORFEUS/EIDA, SCEDC, NCEDC and other FDSN data centers | Seismograms. Each result folder names the networks and stations used |
| Ekström, G., M. Nettles and A. M. Dziewoński (2012). [Global CMT](https://doi.org/10.1016/j.pepi.2012.04.002) | Reference solutions of past earthquakes, for comparison in the multi-CMT figures |
