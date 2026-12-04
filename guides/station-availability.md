# Broadband stations that returned waveforms yesterday

![Broadband stations with data in the previous UTC day's test minute](figures/available_stations.png)

**Read the map.** The date and station counts are printed on the figure. Each plotted triangle represents an open station that returned HHZ or BHZ MiniSEED for the minute starting at 12:00 UTC. We count each network and station once. The complete station list includes sites omitted at the 50 km plotting spacing. A gap can reflect archive latency or an unsuccessful request. Closed and credentialed networks are outside this map. Event searches use all available networks and determine the usable aperture from first-P quality and 10 km station spacing. [Full map](figures/available_stations.pdf) · [Dated list of verified stations](figures/available_stations.tsv)

The crosses mark four geographic centers. Three are EarthScope array choices that can be requested explicitly. North America is centered at 38.9°N, 98.4°W, Europe at 51.6°N, 20.6°E, and Australia at 24.3°S, 134.4°E. Automatic arrays follow the concentration of stations in azimuth from each earthquake. The Alaska-centered option uses 63°N, 150°W. Japan–Korea, Taiwan, the Caribbean, Southeast Asia and West Asia use geographic bounds. The global low-frequency array spans all azimuths. [Choosing an array](README.md#choose-your-earthquake-and-array) · [Regional bounds and station selection](../codes/bp_data.py)

The daily map checks EarthScope with a known waveform minute, then queries the EarthScope and European routing services and requests explicit channel windows. The timestamp advances only after waveforms have been verified. [Search code](../codes/plot_available_stations.py) · [Archive request limits](data-acquisition.md)
