# Broadband stations that returned seismograms last week

![Stations verified in the previous week's survey](figures/available_stations.png)

The map combines one-minute BHZ and HHZ records at 00 and 12 UTC on three dates in the preceding week. Each network and station counts once. The station list includes every return. The map thins triangles to 50 km for legibility. The North American detail shows coverage in the central United States. [Full map](figures/available_stations.pdf) · [Stations](figures/available_stations.tsv) · [Returned channel, time and archive](figures/available_stations_observations.tsv)

The survey first downloads a known EarthScope minute, then asks EarthScope for its stations and the other FDSN data centers for the stations routed to them. Stations from earlier lists are asked of the data center that returned them before. A station counts only when decoded waveform samples arrive. A request that runs out of time can leave a working station off the map. To reduce that, the North American stations were asked again in the following minute, in smaller requests holding one network each. [Search coverage](figures/available_stations_search.tsv) · [EarthScope-first download code](../codes/survey_broadband.py) · [FDSN services](https://www.fdsn.org/webservices/)

The six crosses locate Alaska, North America, Europe, East Asia, Australia and South America. Each cross has the color of the stations in its region. Automatic earthquake arrays follow concentrations in azimuth from the source, with a 30°–90° direct-P aperture, first-P quality checks and 10 km minimum station spacing. Searches also test Japan–Korea, Taiwan, the Caribbean, Southeast Asia and West Asia.

This availability survey excludes temporary FDSN network codes. A station within a permanent network can close or move. Earthquake searches include temporary networks that operated on the event date. [FDSN network codes](https://docs.fdsn.org/projects/source-identifiers/en/v1.0/network-codes.html) · [Downloading data and archive timeouts](../validation/README.md#downloading-data)

[Measured effect of timeout length](../validation/download-timeouts/README.md)
