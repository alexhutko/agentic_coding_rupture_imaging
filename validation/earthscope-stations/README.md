# EarthScope station lists

**In short:** Which stations did EarthScope use in its own images? This page lists them, so that we can compare images from the same or different stations.

The M7.4 Rat Islands earthquake of 30 November 2026 provides a check on station membership. EarthScope lists 51 different NET.STA pairs for its North American array. Each station was located using channel metadata at the event epoch. The final trace list supplies the network, station, location, channel, time window and federated data center. [EarthScope final trace list](https://data.earthscope.org/archive/seismology/products/back_projections/events/2026/es-dp-bp_eseid-us6000uee5/BP_NA_2026.11.30.03.07_stations.txt) · [Station coordinates](Rat_Islands_EarthScope_NA_stations.tsv)

![North American stations used by EarthScope for the Rat Islands earthquake](Rat_Islands_EarthScope_NA_stations.png)

Red triangles mark the 51 archived stations. [Vector figure](Rat_Islands_EarthScope_NA_stations.pdf)

| Reference earthquake | Australia | Europe | Global | North America |
|---|---:|---:|---:|---:|
| 2023 Elbistan | 25 | 64 | 47 | 64 |
| 2025 Mandalay | 71 | 48 | 29 | 38 |

These counts include every distinct network and station code in the final trace list. Station overlap is calculated by ID even when a coordinate is missing. [Elbistan archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2023/es-dp-bp_eseid-11654205/) · [Mandalay archive](https://data.earthscope.org/archive/seismology/products/back_projections/events/2025/es-dp-bp_eseid-11952284/)

The 2008 Wenchuan release and its complete downloadable bundle contain four peak-amplitude tables, six movies, four summary figures and two metadata files. They supply no station station list. The original European figure has many overlapping triangles and gives no numerical station count. The historical count and overlap are reported as unknown. [Event files](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/) · [Archived bundle](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/bundles/es-dp-bp_eseid-2695921.zip)

The source of the final station lists and comparison beams is the IRIS DMC BackProjection data product. Coordinates and maps on this page were assembled for this project. [IRIS DMC BackProjection](https://doi.org/10.17611/dp/bp.1) · [Trabant et al. (2012)](https://doi.org/10.1785/0220120032) · [Network datasets for the published station tables](../network_citations.tsv)
