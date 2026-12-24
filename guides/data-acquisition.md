# Downloading seismograms

The aim for each earthquake is one vertical P-wave seismogram, and its instrument response, from every broadband station 30°–90° from the source, at all azimuths. HHZ is preferred, and BHZ is used otherwise. Arrays are chosen afterwards, from the stations whose seismograms arrived.

The seismograms come from EarthScope and almost 20 other data centers of the International Federation of Digital Seismograph Networks (FDSN). On this page a *data center* is an organization that delivers seismograms. A *network* is a seismograph network, such as IU or CI. [FDSN data centers](https://www.fdsn.org/datacenters/)

## The short version

The program lists every broadband station that should have been running, asks EarthScope for its stations first, and then asks the other data centers for the rest. It asks for up to 200 stations at a time. If a data center is slow, the program asks for fewer stations at a time. If a data center says it has no data for a station, the program does not ask for that channel again. If time runs out, the earthquake goes back in line and later continues where it stopped.

## In this guide

| Section | What it covers |
|---|---|
| [Which stations are asked for?](#which-stations-are-asked-for) | Where the list of candidate stations comes from |
| [One earthquake, step by step](#one-earthquake-step-by-step) | From the station list to the finished records |
| [How data centers send their data](#how-data-centers-send-their-data) | A steady feed, or a long wait and then everything at once |
| [Time limits](#time-limits) | The values in use and why |
| [Signing in to EarthScope](#signing-in-to-earthscope-from-december-15-2026) | New limits from December 15, 2026 |
| [Several earthquakes at once](#several-earthquakes-at-once) | How earthquakes take turns |
| [What was received?](#what-was-received) | The tables written for each earthquake |

## Which stations are asked for?

**The candidates come from station lists, not from a test download.** EarthScope's FedCatalog and the European EIDA routing service list every HHZ and BHZ channel that the data centers say was operating at the origin time. Every station on those lists at 30°–90° is a candidate. The tables call this number `wanted`. [EarthScope FedCatalog](https://service.earthscope.org/irisws/fedcatalog/1/) · [EIDA routing](https://www.orfeus-eu.org/eidaws/routing/1/)

A listed station may still have no usable record for that day, because it was down, its data were never archived, or its record has gaps. In the December 9, 2026 downloads of 202 earthquakes, about 30% of the candidates had no usable record. Nearly always nothing was sent: in two test downloads of about 190 earthquakes on December 10, 2026, only 2.4% of these stations had sent a record that could not be used (6,167 of 257,598). A perfect download therefore never reaches 100% of `wanted`.

The weekly test of time limits uses a different list. Its *expected* stations are those that actually returned seismograms in a recent reference download with very long time limits. [Weekly test](../validation/download-timeouts/README.md)

## One earthquake, step by step

1. **List the stations**, as described above. The list is saved, so a later attempt does not ask for it again.
2. **Choose a data center for each station.** EarthScope comes first. Next comes a center that returned this station in the latest daily test. The remaining centers follow, from fastest to slowest. [The daily test](../validation/download-timeouts/README.md#which-stations-were-expected)
3. **Put the stations in order.** The global networks IU and II go first. Then comes one station from every 10 km cell, so that every region is covered early. The remaining stations of dense networks, such as those in Southern California and Texas, go last.
4. **Wait for a turn.** Only two earthquakes download at the same time.
5. **Check that EarthScope is working.** The program downloads one known minute (IU.MAJO.00.BHZ, June 1, 2025, 00:00 UTC). If that fails, it stops and tries again later.
6. **Ask for the seismograms.** Each runs from 2½ minutes before the predicted P arrival to 1 minute after the end of the imaging window.
7. **Ask for the instrument responses** of the stations whose seismograms arrived complete. If a response request fails, the seismograms are kept.
8. **Act on each answer:**

   | The data center | What the program does |
   |---|---|
   | sends a seismogram | Keeps it if it has no gaps around the P wave. |
   | says it has no data | Never asks that center for the channel again. It asks the other centers that list it once, and then tries the station's other channel, for example BHZ after HHZ. |
   | takes too long over a large request | Asks again for half as many stations at a time. This does not count as a failure. |
   | fails on a small request | Asks once more, then tries the next data center that has the station. |
   | fails three times | Leaves that center alone until the next round. |

9. **Stop after about 5 minutes of downloading.** This is one *round* (the tables call it a *pass*).
10. **Do another round if stations are left.** The earthquake goes to the back of the line. Its next round asks only for stations that have not answered. There are at most six rounds, and they stop when a round gains less than 1% of the candidates.

## How data centers send their data

Data centers behave in two different ways, and the time limits have to allow for both:

- **A long wait, then everything at once.** EarthScope and the Southern California center (SCEDC) first collect all the requested seismograms. During that time nothing arrives. Then the whole package comes within about a second.
- **A steady trickle.** INGV in Italy starts sending after about 3 seconds and continues slowly. The largest gap between pieces is typically 3 seconds, but 200 stations take about two minutes.

The times "per station" on these pages are averages, the total time divided by the number of stations. At EarthScope, 0.2 s per station means about 30 seconds of silence for 100 stations, then all of them together. At INGV, 0.8 s per station is a slow, continuous feed.

| Data center | Stations in a typical request | Wait before anything arrives | Time to receive it all after that | Pattern |
|---|---:|---:|---:|---|
| EarthScope | 100 | 29 s | 1 s | Wait, then all at once |
| SCEDC, Southern California | 143 | 23 s | 0.4 s | Wait, then all at once |
| INGV, Italy | 200 | 3 s | 121 s | Slow, steady feed |
| ORFEUS, Netherlands | 200 | 2 s | 72 s | Slow, steady feed |
| KOERI, Türkiye | 120 | 2 s | 45 s | Slow, steady feed |
| GEOFON, Germany | 138 | 2 s | 11 s | Steady feed |
| NCEDC, Northern California | 85 | 2 s | 6 s | Steady feed |
| AusPass, Australia | 171 | 1 s | 5 s | Fast |
| EPOS-France | 100 | 2 s | 2 s | Fast |

Medians for seismogram requests of 60 or more stations, December 9–10, 2026.

**Instrument responses** are slow at the two California centers. SCEDC needs about 1.4 s per station and NCEDC about 1.2 s, all of it silence before the package arrives. Those two are therefore asked for only 20 responses at a time, which takes about 30 seconds.

## Time limits

**These are the values in use for every download.** They are fixed in the program, so you do not need to set them. The weekly test repeats a download with all of them doubled and tripled, to check that they are long enough. [Where they are set](../codes/download_queue.py)

| Limit | Value in use |
|---|---|
| Time to make contact with a data center | 20 s |
| Longest silence during a request | **0.5 s for each station requested, and never less than 40 s.** That is 40 s for up to 80 stations, 50 s for 100 and 100 s for 200. |
| Total time for one request | No limit while data keep arriving |
| Downloading time for one earthquake, per round | 280 s, plus up to 20 s to finish requests under way |
| Longest time with no new data from any center | 150 s, then the round ends |
| Rounds per earthquake | Up to 6 |

**The silence limit is one rule that grows with the request.** It also covers the wait before the first data arrive. It has to grow because EarthScope stays silent longer when asked for more stations. It suits INGV too, whose pauses are only a few seconds.

**A request that is still receiving data is never cut off for being slow.** Until December 9, 2026 a request for 200 stations was stopped after 100 s in total. INGV needs about 150 s for that many stations, so nearly every INGV request was lost while its data were still arriving.

**Downloading time is a stopwatch for one earthquake.** It runs only while a data center is working on a request for that earthquake. It stops while the earthquake waits in line behind others. Before December 9, 2026 it kept running during the wait. That is why 4,046 of the 5,726 candidate stations for the 2021 M8.2 Chignik earthquake were never requested, including all 90 stations of the Texas network (TX). [What changed, and the test on eight earthquakes](../validation/concurrent-downloads/README.md)

### Being considerate to the data centers

| Rule | Value in use |
|---|---|
| Stations per request | Up to 200, and 20 for responses at SCEDC and NCEDC |
| Requests at one data center at the same time | 3, shared by all earthquakes |
| Time between the starts of two requests | At least 0.1 s |
| "Too many requests" from a data center | The program stops asking that center for the rest of the run |

## Signing in to EarthScope from December 15, 2026

**From December 15, 2026, EarthScope limits downloads without an account to 1 GiB per day. With a free account the limit is 1 TiB per day.** EarthScope first planned to end downloads without an account. It changed this on December 2. [EarthScope announcement](https://groups.google.com/a/earthscope.org/g/data-announcements/c/hkhVVHAnefU) · [EarthScope limits](https://docs.earthscope.org/user-limits)

| | Without an account | With a free account |
|---|---|---|
| Daily limit | 1 GiB | 1 TiB |
| Hourly limit | None stated | 200 GiB |
| Who shares the limit | Everyone at the same internet address, which can be a whole campus | Only you |
| Starts again | 00:00 UTC | 00:00 UTC |

Station lists and instrument responses need no account, but they count toward the limit.

**Is 1 GiB enough?** One earthquake takes about 44 MB from EarthScope (median), and the largest about 220 MB. So 1 GiB covers about 24 typical earthquakes, or 4 of the largest. It is enough for the examples in these guides and for a single earthquake. The full catalog needs about 22 GB, so it needs an account.

### Set up the account once

1. Create a free account at [earthscope.org/user](https://www.earthscope.org/user). You can sign in with Google, with your university login, or with an email address and password.
2. On the computer that downloads the data, in the same Python installation that runs these programs, type:

   ```sh
   python -m pip install earthscope-cli
   es login
   ```

3. `es login` shows a web address. Open it in any browser and approve the sign-in.

That is all. The programs here find the sign-in and use it for EarthScope seismograms. EarthScope's program keeps the sign-in on your computer and renews it. They never store it, print it, or send it to another data center. [EarthScope sign-in instructions](https://docs.earthscope.org/sdk/authentication) · [How the program uses it](../codes/earthscope_login.py)

**Not yet tested with a real account.** This was added on December 10, 2026 and tested only with a stand-in for EarthScope's program.

### If the daily limit is reached

EarthScope answers "too many requests" until 00:00 UTC. The program then stops asking EarthScope, keeps everything already received, and still asks the other data centers. The catalog program asks EarthScope for the missing stations the next time it runs. Start it again after 00:00 UTC, or sign in first.

### Using EarthScope from your own scripts

- **ObsPy:** EarthScope says sign-in will come with the next ObsPy release. Until then ObsPy downloads open data without an account, within the 1 GiB limit.
- **Command line:** Add the sign-in to a request like this:

  ```sh
  curl -L -H "Authorization: Bearer $(es user get-access-token)" -o data.mseed \
    'https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=COLA&loc=00&cha=BHZ&starttime=2026-08-01T00:00:00&endtime=2026-08-01T01:00:00'
  ```

## Several earthquakes at once

Suppose earthquakes A, B, C and D are ready to download:

| Time | What happens |
|---|---|
| Start | A and B download. C and D wait, and their stopwatches have not started. |
| A's first round ends | C takes A's place. If A still has stations left, it goes to the back of the line, behind D. |
| B finishes | D takes B's place. |
| Later | A gets a second round. It skips every station that is already on disk or had no data. |

Earthquakes whose downloads are complete are imaged in the meantime.

## What was received?

Each earthquake's [catalog page](../catalog_results/README.md) has a short table, "Download statistics". It gives the number of stations, the share from EarthScope, the downloading time and the slowest data center. Downloads before December 3, 2026 did not record request times.

The full record is in `data/backprojection/<earthquake>/`:

| File | Contents |
|---|---|
| `selected_channels.tsv` | Stations with a usable seismogram, and the data center that supplied each |
| `station_outcomes.tsv` | Every candidate station, with its distance, azimuth and what happened |
| `acquisition.tsv` | Totals for the earthquake (explained below) |
| `acquisition_passes.tsv` | The same totals for each round |
| `download_requests.tsv` | Every request: data center, number of stations, size and time taken |

Every answer of a data center is also kept as it came, in `data/restart/fdsn`, so that nothing has to be asked for twice. Station lists and instrument responses are packed there (`.gz`), which takes about 7% of the space. The programs read them directly.

The totals in `acquisition.tsv` count each candidate station once:

| Name in the file | Meaning |
|---|---|
| `wanted` | Candidate stations: listed as operating, 30°–90° from the source |
| `usable_stations` | Stations with a complete P-wave record and response |
| `no_data` | "No FDSNWS waveforms available" on the earthquake pages: no usable record. The data centers sent nothing for this station, or sent a record with gaps around the P wave, one that is too short, or one without an instrument response |
| `provider_error` | The station was requested, but every data center that lists it failed |
| `not_requested_center_closed` | Never requested, because its data center had failed three times or reached its limit |
| `not_requested_time_budget` | Never requested, because the time ran out |
| `cut_off_at_time_limit` | Requested, but the time ran out before the answer came |
| `download_elapsed_s` | Downloading time, in seconds |
| `turn_wait_s`, `slot_wait_s` | Time spent waiting behind other earthquakes |
| `limit_reached_at` | Data centers that answered "too many requests" |
| `coverage` | `search complete` means every station gave an answer |
| `search_version` | 6 is the current set of rules, in use since December 10, 2026 |

**Were the stations of one array downloaded completely?** A good worldwide total can hide a whole region that is missing. The outcomes are therefore also counted for every imaged array. [Completeness of every array](../validation/download-completeness/README.md)

## Less common problems

| Problem | What the program does |
|---|---|
| A data center refuses a request as too large | Asks for half as many stations |
| EarthScope gives up after 60 s on a large request ("gateway timeout") | Asks for half as many stations |
| A data center suddenly reports no data for everything | Tests it with a minute known to have data. If that is also empty, waits 5½ minutes. |
| AusPass reports no data for any time written with a final "Z" | Writes all times without the "Z". They are still UTC. Before December 10, 2026 no seismogram ever arrived from AusPass because of this. |
| The security certificate of a data center names a different address | Uses the address on the certificate. KOERI is the one known case. |

## Credit

Cite the seismograph network that recorded the data, as it operated on the date of the earthquake. The data center only delivered them. [FDSN network citations](https://www.fdsn.org/networks/citation/) · [Networks used here](../REFERENCES.md#earthquake-catalog-and-seismograms)

## For the person running the catalog

To watch the requests, run `watch -n 1 cat current_download_requests` in the project directory. It shows which earthquakes are downloading or waiting, and every request under way.

[Catalog program](../codes/run_catalog.py) · [Request rules](../codes/download_queue.py) · [Print this guide](../pdfs/guides/data-acquisition.pdf)
