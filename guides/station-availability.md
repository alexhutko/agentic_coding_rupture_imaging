# Broadband stations that returned seismograms last week

![Stations verified in the previous week's survey](figures/available_stations.png)

**Each triangle is a station that returned data.** We asked for one minute of BHZ and HHZ at 00 and 12 UTC on three days of the past week. A station counts if any of those minutes contained a seismogram, and it counts once. The map shows one station per 50 km so that it stays readable. The list has all of them. [Full map](figures/available_stations.pdf) · [All stations](figures/available_stations.tsv) · [Channel, time and data center for each](figures/available_stations_observations.tsv)

**A missing station may still be working.** It may have had a gap, or its data center may have been too slow to answer. To reduce this, we asked again for the North American stations in the following minute, with smaller requests. [What was asked for](figures/available_stations_search.tsv)

**Temporary networks are left out of this map.** Earthquake images do use temporary networks that were operating on the day of the earthquake. Permanent stations can also close or move. [FDSN network codes](https://docs.fdsn.org/projects/source-identifiers/en/v1.0/network-codes.html)

**The six crosses** mark the centers of Alaska, North America, Europe, East Asia, Australia and South America. Each has the color of the stations in its region.

**How the search works.** The program first checks that EarthScope is answering. It then asks EarthScope for its stations, and the other data centers for theirs. Stations on earlier lists are asked for at the data center that had them before. [The program](../codes/survey_broadband.py) · [How earthquakes are downloaded](data-acquisition.md) · [How long to wait for a data center](../validation/download-timeouts/README.md)
