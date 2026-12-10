# Downloading seismograms from FDSN data centers

For each earthquake we want one continuous vertical P seismogram (HHZ, otherwise BHZ) and its instrument response from every broadband station 30°–90° from the source, at all azimuths. Arrays are chosen after the download, from the stations that returned usable records. The seismograms come from EarthScope and the other FDSN data centers. [FDSN data centers](https://www.fdsn.org/datacenters/)

**Each earthquake gets about 5 minutes of network time per pass.** Network time counts only the seconds while at least one of that earthquake's own requests is being transferred. Waiting for a free slot behind other earthquakes, and local work such as travel-time tables, do not count. If the time runs out before every station has been requested, the earthquake goes back in the queue for another pass that asks only for the stations not yet tried. Before December 9, 2026 the clock also ran while an earthquake waited behind others. In the 2021 M8.2 Chignik search, 4,046 of the 5,726 candidate stations were never requested, including all 90 TX stations in Texas. [The Chignik decision](../Working_Decisions.md) · [Old and new rules on the same eight earthquakes](../validation/concurrent-downloads/README.md)

## Downloading one earthquake, step by step

1. **Find the stations.** Ask EarthScope's FedCatalog, then the EIDA routing service, for every HHZ and BHZ channel 30°–90° from the source that was operating at the origin time. Each channel comes with the data center that holds it. The list is saved, so a repeat or a later pass does not ask again. [EarthScope FedCatalog](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA routing](https://www.orfeus-eu.org/eidaws/routing/1/)
2. **Order the data centers for each station.** HHZ before BHZ, and the primary location code first. Then EarthScope, then a center that returned this station in the last daily control, then the other centers from fastest to slowest. The daily control records which center returned each station and how fast each center answers. [Station directory](../validation/download-timeouts/station_directory.tsv) · [Center speeds](../validation/download-timeouts/center_speed.tsv)
3. **Order the stations.** First the IU and II stations of the global network. Then one station in every 10 km cell, the spacing kept after quality selection, so every region is covered early. Then the remaining stations in dense clusters such as Texas or Southern California.
4. **Wait for a download turn.** At most two earthquakes download at the same time on this host. An earthquake waiting for a turn uses none of its network time.
5. **Check EarthScope.** Download a known minute, IU.MAJO.00.BHZ from 00:00 to 00:01 UTC on June 1, 2025, and check that it decodes without gaps. If EarthScope cannot return it, this pass makes no further requests. After three failed checks in a row on the host, earthquakes that have not started wait until one shared check succeeds. [EarthScope dataselect](https://service.earthscope.org/fdsnws/dataselect/1/)
6. **Request the seismograms.** Each request asks one data center for up to 200 stations, from 2½ minutes before the predicted P arrival to 1 minute after the end of the imaging window, and then the instrument responses of the stations whose P record arrived complete. Requests to EarthScope go first. A station is finished when a usable record arrives. Responses have their own request size, because two centers assemble them slowly: SCEDC about 1.4 s and NCEDC about 1.2 s per station, so those two are asked for 20 stations at a time. A response request that fails does not discard the other stations' seismograms.
7. **Handle each reply.**
   - *Data:* keep the record if it covers the P window without gaps and has a response at that time.
   - *No data:* the data center has nothing for that channel and time. This is final. The same channel is not requested again at any data center, in this pass or a later one. The next channel at that station (for example BHZ after HHZ) is still requested.
   - *Whole request timed out:* a data center can take a minute or more to assemble 200 records before it sends anything. When a request of more than 25 stations times out as a whole, its stations are sent again in requests half as large, and the rest of that center's requests in the pass are halved too, down to 25 stations. This is not counted as a failure.
   - *Failure* (timeout of a small request, server error, broken reply): ask once more for just the failed stations, in smaller requests, then try the next data center that holds the station. After three failures a data center is skipped for the rest of the pass, and its unsent stations wait for the next pass.
8. **End the pass** when every station has a record, has no data on every channel, or has failed at every data center. A pass also ends after 280 s of network time, or after 150 s of network time with no new data from any center.
9. **Resume if stations were left unsent.** If the time ran out, or a data center was skipped after three failures, the earthquake gives up its turn and waits for another. The next pass asks only for stations not yet requested or whose data center failed, the never-requested ones first. Passes continue until no station is left unsent, a pass neither adds nor newly requests at least 1% of the candidate stations, or six passes have run.
10. **Write the receipts** described below. Station quality checks and array selection then use the records on disk.

## Downloading several earthquakes

The catalog prepares many earthquakes at once. With A, B, C and D ready to download:

| Time | What happens |
|---|---|
| Start | A and B get the two download turns. C and D wait; their clocks have not started. |
| | A and B share each data center's three request slots. While A's request waits for a slot that B is using, A's network time does not advance. |
| A's first pass ends | A releases its turn. C gets it. If A reached its time limit with stations left, A joins the end of the line behind D. |
| B finishes | D gets B's turn. |
| Later | A's second pass starts when a turn is free. It skips every station already on disk or already answered "no data". |

Every request from every earthquake goes through one queue on the host. Requests start at least 0.1 s apart, and at most three are active at any data center. Alternate host names at EarthScope, GEOFON, EPOS-France and KOERI count as one data center. Imaging of earthquakes whose download is complete runs at the same time, within the shared CPU and memory limits.

## Time limits and request rules

| Rule | Setting | What it means for the data |
|---|---|---|
| Connect | 20 s | The data center must answer within 20 s. |
| Pause in incoming data | 40 s per 80 stations | A request is abandoned if no data arrive for this long, including before the first byte. A 200-station request may wait 100 s: EarthScope needs about 0.25–0.3 s per station to assemble records before sending any. |
| One request | no limit while data arrive | A request that keeps receiving data is not cut off; only a pause or the end of the pass's network time ends it. INGV sends steadily but slowly, about 0.75 s per station. Until December 9, 2026 requests were cut off at 40 s per 80 stations, and nearly every INGV request was lost that way. |
| A whole request of more than 25 stations times out | send its stations again in requests half as large | Later requests to that center in the pass are halved too, down to 25 stations. Not counted as a failure. |
| "Gateway timeout" (HTTP 504) on a request of more than 80 stations | treated like a whole request timing out | EarthScope's own gateway gives up after 60 s while it assembles a large request. The stations are sent again in half-size requests, and the reply is not counted as a failure. |
| A request of 25 stations or fewer fails | retry the failed stations once in smaller requests | Then try the next data center that holds them. |
| Station lists from the federators | 20 s connect, 60 s pause, 80 s total | For the FedCatalog and EIDA routing replies. |
| Network time per pass | 280 s, plus 20 s for requests under way | Counted only while a request is being transferred. After that, the earthquake waits for another pass. |
| No new data | 60 s per 80 stations of network time | The pass ends if no data center sends seismograms, responses or station lists for this long: 150 s with 200-station requests. Before December 9, 2026 it was 60 s and ran while the earthquake waited behind others. |
| Passes | up to 6 | More passes run while each adds, or asks for the first time, at least 1% of the candidate stations. |
| Earthquakes downloading at once | 2 | The others wait for a turn without using their time. |
| Requests at one data center | 3 at a time, host-wide | Shared by all earthquakes. |
| Request spacing | at least 0.1 s | Across every request on the host. |
| Stations per request | 200 | The FDSN limit used here. |
| Stations per response request | 200; 20 at SCEDC and NCEDC | A request that times out or is too large is sent again in halves, down to 10 stations, and only a timeout at 10 stations counts as a failure. Until December 9, 2026 responses were requested with the seismograms, up to 200 stations at once. None of SCEDC's 667 response requests for more than 30 stations succeeded. |
| Times in a request | UTC, without a final "Z" | AusPass answers "no data" to every time that ends in "Z". Until December 9, 2026 all times were sent that way, so AusPass never returned a record. |
| Three failed requests | that data center is skipped for the rest of the pass | "No data" replies do not count as failures. Stations not yet sent there are tried again in the next pass. |
| "Request too large" (HTTP 413) | split the request in halves until the center accepts it | Not counted as a failure. EPOS-France accepts fewer than 200 stations in one metadata request. |
| "Too many requests" (HTTP 429) | that data center is dropped for the rest of the catalog run | Also honors the center's Retry-After time, at least 330 s. |
| An unexpected "no data" reply | check a known minute at that center | If the known minute is also empty, pause that center for 330 s. |
| Certificate does not match the address | skip that address and record a configuration problem | Not counted as a data-center failure. KOERI's `eida-service.koeri.boun.edu.tr` is requested as `eida.koeri.boun.edu.tr`, the name its certificate covers. |

Each week the limits are tested at their standard values, doubled and tripled, on the same stations and minutes. The December 4–6 test set the current connect, pause and one-request rules. Repeated with those rules, standard limits returned 97.9% of the expected stations and doubled limits 98.0%. In single minutes the standard search sometimes ran out of network time while INGV was still sending; an earthquake sends those stations again in its next pass. [Measured station returns](../validation/download-timeouts/README.md)

## Receipts for each earthquake

The files are in `data/backprojection/<earthquake>/` in the project directory.

| File | Contents |
|---|---|
| `acquisition.tsv` | Totals for the whole search. **wanted** is the number of candidate stations. **received** were downloaded and **in_cache** were already on disk. **no_data**: every channel was answered "no data". **provider_error**: requested, but every data center holding it failed. **not_requested_center_closed**: never requested because its data center was skipped after three failures in the last pass. **not_requested_time_budget**: never requested because the time ran out. **cut_off_at_time_limit**: requested, then cancelled when the time ran out. **requested** counts stations actually sent to a data center. **coverage** is `search complete`, `time budget reached` or `provider failures outstanding`. **passes**, **download_elapsed_s** (network time), **turn_wait_s** and **slot_wait_s** show where the time went. **configuration_errors** lists problems such as a certificate mismatch. |
| `acquisition_passes.tsv` | The same counts for each pass. |
| `station_outcomes.tsv` | Each candidate station with its distance, azimuth and outcome. |
| `selected_channels.tsv` | The stations with usable records, the route and the data center that supplied each. |
| `download_requests.tsv` | Every request: pass, data center, number of stations, HTTP status, bytes, time waiting for a slot and transfer time. |
| `download_checks.tsv` | The known-minute checks and their results. |
| `request_log.txt`, `waveforms/index.txt` | The outcome for every channel at every data center. |

Each earthquake's [catalog page](../catalog_results/README.md) summarizes these files under "Download statistics": stations obtained, the share from EarthScope, download time, and the data center and single request that took longest. Searches before December 3, 2026 did not log request times. `python3 codes/download_statistics.py` refreshes the summaries.

`search_version` 6 marks the current rules. Version 5 searches (December 9, 2026) asked for responses in large requests and sent times ending in "Z". Older searches have version 4 or lower. Their "errors" count also included stations that were never requested.

## How completely was each array downloaded?

For every imaged array, the candidate stations inside its azimuth window are counted by outcome. Arrays with more than 5% of candidates never requested are listed in [Current_sticking_points.md](../Current_sticking_points.md). [Every array](../validation/download-completeness/README.md)

## Credits

For waveform credit, use the recording network and deployment active on the earthquake date. The service address identifies the data center that delivered the data. [FDSN network citation service](https://www.fdsn.org/networks/citation/) · [Published network credits](../REFERENCES.md#earthquake-catalog-and-seismograms)

## Operating the catalog

To watch requests on the host, run `watch -n 1 cat current_download_requests` from the project directory. It lists the earthquakes holding or waiting for a download turn, and each waiting and active request with its data center, service, number of stations and worker. It reads a local file and makes no network request.

A process whose command starts with `resources.py --cpus 1 --ram-gb 5` supervises one earthquake under the shared CPU and memory limits. It usually sleeps while its worker downloads or computes. [Controller](../resource_monitoring/paired_catalog.py) · [Resource accounting](../resource_monitoring/resources.py) · [Catalog driver](../codes/run_catalog.py) · [Queue](../codes/download_queue.py) · [Print guide](../pdfs/guides/data-acquisition.pdf)
