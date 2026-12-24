# How completely was each array downloaded?

A good worldwide total can hide a whole region that is missing. So for every imaged array this page lists the stations that could have been part of it, and what happened to each one in the download.

**Which stations could be part of an array?** Those within ±25° of its azimuth from the earthquake, at 30°–90° distance. For the global low-frequency array they are the II, IU and IC stations. For the special Alaska array they are the stations within 1,500 km of central Alaska.

Each station has one of four outcomes:

- **received**: a usable P-wave seismogram arrived
- **no usable record** (`no_data` in the table): the data centers sent nothing for this station, or sent a record that cannot be used, because it has gaps around the P wave, is too short, or has no instrument response
- **data center failed**: the data center did not answer properly, or had already failed three times (`provider_error` in the table)
- **never requested**: the download ended before this station was requested

1,849 arrays from 395 earthquakes were checked. Counting a station once for each array that includes it, 684,259 candidates were received, 320,114 had no usable record, 1,199 were lost because a data center failed, and 0 were never requested. **No array** has more than 5% of its candidates never requested, and **15 arrays in 10 earthquakes** lost more than 5% to data-center failures. [Open problems](../../Current_sticking_points.md) · [Download guide](../../guides/data-acquisition.md)

Before the downloads were repeated on December 9 and 10, 2026, 708 arrays in 173 earthquakes had more than 5% of their candidates never requested. The images now in the catalog were made on December 11, with the stations gained. The counts on this page are for the arrays of the older images, of December 6.

The [table of every array](array_completeness.tsv) has one row per earthquake and array, with the number of stations in each group above.
