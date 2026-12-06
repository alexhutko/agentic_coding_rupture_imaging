# Downloading seismograms from FDSN centers

Each earthquake that needs network data starts with a fresh one-minute waveform request to EarthScope. The control is IU.MAJO.00.BHZ from 00:00 to 00:01 UTC on 1 June 2025. The downloader decodes the MiniSEED and checks the channel, sample continuity and time coverage. A verified minute permits that event to proceed. An empty or inconclusive check closes network access for that event. A cached image or a fully prepared station selection can proceed directly to backprojection. [EarthScope dataselect](https://service.earthscope.org/fdsnws/dataselect/1/)

Search EarthScope FedCatalog first, then EIDA routing, for all networks with HHZ or BHZ in the 30°–90° direct-P annulus. A saved event inventory supplies the same routing information on replay. For a channel listed at several centers, try EarthScope first. Channels routed exclusively to another center go to that center. The same station can have several candidate channels. Try alternate routes for HHZ before falling back to BHZ. Retain one continuous P seismogram and its epoch-matched response per station. Geographic and waveform quality selection follows download. The July 2025 Taiwan control recovered seven BATS stations by trying BHZ after HHZ returned no samples. [EarthScope FedCatalog](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA routing](https://www.orfeus-eu.org/eidaws/routing/1/)

The `CLIENT` column in an archived station table records the data-center address used for those seismograms. For a new earthquake, the federators return the advertised service addresses. The FDSN directory lists each operator and the services it maintains. [FDSN data centers](https://www.fdsn.org/datacenters/)

For waveform credit, use the recording network and deployment active on the earthquake date. The service URL identifies the center that delivered the data. The public reference events list the network datasets beside the station rosters. [FDSN network citation service](https://www.fdsn.org/networks/citation/) · [Published network credits](../REFERENCES.md#earthquake-catalog-and-seismograms)

## What a sleeping process is doing

A process whose command starts with `resources.py --cpus 1 --ram-gb 5` supervises an event worker. Those numbers limit the worker to one core and 5 GB. The supervisor usually sleeps while the child downloads, computes or draws figures. Before launching a child it briefly locks the shared reservation file to account for other jobs. Check `current_download_requests` for active HTTP transfers, including the center, event or aftershock ID and request type. The full catalog admits at most three new aftershock sequences at a time. Events with a completed calibration assessment can start imaging while those sequences are in progress. [Controller](../resource_monitoring/paired_catalog.py) · [Resource accounting](../resource_monitoring/resources.py)

The timeout comparison requests the same six waveform minutes at all three settings. The whole-search limits are 280, 560 and 840 seconds. The independent 10× reference allows 2,800 seconds. [Measured station returns and the reference list](../validation/download-timeouts/README.md)

## Request limits

| Operation | Catalog setting |
|---|---|
| Starts across all events and centers on this host | At least 0.1 s apart. Includes metadata, controls, redirects and retries. |
| Simultaneous requests | Three per data center across all local event workers. Independent centers can transfer concurrently. |
| Bulk POST | Normally 80 channel windows, at most 200. |
| Retry for missing channels | Two attempts per channel at one center for each service. Only missing channels enter the second request, in batches at most half the original size. A single channel can retry alone. |
| Center errors | After three request failures, stop starting requests to that center for this earthquake. An ordinary no-data reply does not count as a transport or server error. |
| HTTP 429 | Cancel requests to that center and retire it for the rest of the catalog run, including later events. A separate run also honors Retry-After, with a 330 s minimum. |
| Connection and read limits | Connect within 10 s. A read may wait 20 s, including the first byte. A waveform or metadata transfer has a 40 s deadline even if bytes keep arriving. |
| Federator lookup | 10 s to connect and 60 s without an incoming read, with a 70 s request deadline. |
| Event-wide limits | Stop after 60 s without useful data from any center. Close admission at 280 s and cancel remaining transfers by 300 s. |

An event awaiting release of an existing EarthScope cooldown stays in the catalog queue. Once its turn for the mandatory EarthScope check arrives, the event network clock starts and includes waiting for a transfer slot. Subsequent waits and a possible second control stay inside that same budget. Newly arriving successful waveform, metadata and routing payloads reset the stall clock. Health probes and error pages cannot keep a stalled event alive. Local travel-time calculations run before acquisition. Local decoding, integrity checks and disk writes can finish after the network deadline. Elapsed network time and elapsed event time are reported separately.


Backprojection takes one CPU per event when many earthquakes are ready. With only a few ready, the local scheduler can assign up to four to an event within the shared CPU and RAM limits. Travel-time tables for the 401 events use 204 distinct catalog focal depths. Preparing the missing tables in advance calculated 124 depths and reused identical tables for 125 other events. This work is local and does not use a data-center request. [Shared-host scheduler](../resource_monitoring/catalog_queue.py) · [Travel-time preparation](../codes/prepare_catalog_travel_times.py) If other users need every available CPU, a running calculation pauses in memory and resumes when CPU time returns. If other users need its RAM as well, the job releases its reservation and retries.
An unexpectedly empty response prompts a one-minute waveform check at that same center when a known channel is available. An empty known minute pauses further requests there for 330 s. At EarthScope the availability service provides a supplementary check. A timeout or server outage is inconclusive. EarthScope event preflights proceed one at a time. A transient failure permits one more control within the same 60 s stall and 280 s admission limits. The shared preflight pause is at least 20 s or the server’s longer Retry-After. An unreadable body closes that event’s network access. A 429 closes the center immediately, without sending another probe. After three consecutive inconclusive controls across the host, hold unstarted earthquakes in the queue. One shared known-minute check can reopen admission. Failed service checks are spaced by at least 60 s or a longer Retry-After. An earthquake admitted after recovery still performs its own fresh check. A successful preflight records what EarthScope could serve at that moment. A later empty request is checked again when appropriate.

[Station counts with standard, double and triple timeouts](../validation/download-timeouts/README.md) · [Gorkha BHZ recovery and the expanded Australian array](../validation/gorkha-australia/README.md#expanded-australian-array)

## Six concurrent catalog downloads

In the first six events measured with both HTTP clocks, all six known-minute checks returned verified EarthScope seismograms. The 310 client starts were at least 0.1009 s apart. The minimum interval between transmitted headers was 0.1011 s. At most three transfers at a time were active at any center. Network elapsed time ranged from 260.7 to 293.6 s. Stations in hand include previously cached, verified records. The remaining provider gaps are in each earthquake’s receipt.

| Earthquake | UTC date | HTTP starts | Stations in hand | Network elapsed |
|---|---|---:|---:|---:|
| M7.7 Sola, Vanuatu | 2009-10-07 | 44 | 452 | 293.6 s |
| M7.8 Sola, Vanuatu | 2009-10-07 | 39 | 411 | 277.3 s |
| M7.4 Sola, Vanuatu | 2009-10-07 | 39 | 387 | 277.1 s |
| M7.3 Ba, Fiji | 2009-11-09 | 36 | 381 | 269.0 s |
| M7.1 Gizo, Solomon Islands | 2010-01-03 | 40 | 341 | 291.9 s |
| M7.0 Léogâne, Haiti | 2010-01-12 | 112 | 618 | 260.7 s |

## Watching the running catalog

On the local host, run this in a second terminal. It reads a local text file and makes no network or AI request.

```sh
watch -n 1 cat /home/ahutko/RUPTURE_IMAGING/current_download_requests
```

The file lists waiting and active requests by earthquake, provider, service, number of channels, UTC and worker PID. A short local transaction reserves each transfer slot. Two host-wide clocks pace client dispatch and transmission of the HTTP headers, including when several TLS connections become ready together. Alternate hostnames at EarthScope, GEOFON, EPOS-France and KOERI share their respective center limits. Each worker releases its transfer slot before decoding large MiniSEED or StationXML files. The shared CPU and memory guard limits the acquisition and imaging jobs together.

Under the project’s local `data/backprojection/<event>/` directory, `download_checks.tsv` records the live control channel, minute and result. `download_requests.tsv` lists each admitted HTTP transfer, status, bytes, queue wait, client start, header transmission and duration. `selected_channels.tsv` identifies the stations actually available for imaging. For new selections, the advertised route and the source recorded when the waveform was saved occupy separate columns. Older cached files are checked for interior gaps before reuse. `acquisition.tsv` records totals, elapsed time and outstanding coverage. Older runs retain their original receipts. A completed search with missing providers can still supply an image, and its receipt identifies that limitation. If provider failures leave too few usable stations to image, the catalog records that acquisition outcome separately from a fully searched event with insufficient data. [Catalog driver](../codes/run_catalog.py) · [Queue implementation](../codes/download_queue.py) · [Print guide](../pdfs/guides/data-acquisition.pdf)
