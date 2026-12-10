# What 23 Japanese station geometries would resolve

**In short:** What could 23 stations in Japan see? Their layout was imitated with European records of the Wenchuan earthquake. The main pulse keeps its time, but the point-source response becomes about twice as wide, 155 × 131 km instead of 76 × 48 km. Fifty or 100 well-spread stations do as well as all 215.

A request to all FDSN data centers on 1 June 2025 returned one minute of BHZ or HHZ at 25 Japanese stations. Merging locations within 2 km left 23 sites. To test the effect of that aperture using actual seismograms, the test used the European recordings of the Wenchuan earthquake. It selected European stations whose horizontal direct-P slownesses approximated those from Denali to the 23 Japanese sites, after centering each array in slowness. Other subsets spread 50 and 100 stations over the available European aperture. All runs used the same measured station corrections and 0.25–1 Hz passband.

| Array | Stations | Strongest pulse (s) | Half-power dimensions (km) | Median / 90th percentile separation from full-array peaks (km) |
|---|---:|---:|---:|---:|
| Full Europe | 215 | 57 | 76 × 48 | 0 / 0 |
| Japanese aperture approximation | 23 | 57 | 155 × 131 | 10 / 25 |
| Distributed European subset | 50 | 57 | 73 × 45 | 2 / 4 |
| Distributed European subset | 100 | 57 | 76 × 48 | 2 / 3 |

On 51 shared time slices with a single isolated source, the 23-site proxy retained the dominant pulse but broadened the point-source response. For an earthquake with comparable geometry, the public stations could be sufficient for timing the strongest pulse. Additional F-net coverage merits testing when the objective is to separate nearby sources or resolve motion over a few tens of kilometres. Actual Japanese waveform coherence and the gain from adding F-net remain unmeasured. [NIED F-net data access](https://www.fnet.bosai.go.jp/faq/?LANG=en)

The sensitivity calculation used the saved aligned seismograms and their available interval from 0 to 110 s. Its time sampling used the nearest internal beam sample. Comparisons across its four subsets share that convention. It can shift individual peak positions by a grid cell compared with the separately rendered Wenchuan result. The 2 km grid spacing is finer than the physical point-source response. [Full measurements](Wenchuan_station_density.tsv) · [Station subsets and slowness misfits](Wenchuan_station_subsets.tsv) · [Japanese station geometry](Japan_station_geometry.tsv) · [Present full-station European array](../../reference_results/2008_05_12_M7.9_Wenchuan_usp000g650/EU_az320/README.md)

The synthetic Japanese geometries are evaluated using observed Wenchuan seismograms. The direct-P slownesses come from iasp91. [USGS Wenchuan](https://earthquake.usgs.gov/earthquakes/eventpage/usp000g650) · [USGS Denali](https://earthquake.usgs.gov/earthquakes/eventpage/ak002e435qpj) · [Kennett and Engdahl (1991)](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [Network datasets for the published station tables](../network_citations.tsv)
