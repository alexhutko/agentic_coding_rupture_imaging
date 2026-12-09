# Data selection and BP parameter tuning

[Five regional aperture tests, with BP, MUSIC and CS movies](regional-arrays/README.md) · [Multi-CMT source counts and record length](multi-cmt/source-tests/README.md)

[Four methods on six reference earthquakes](../paper/comparisons/README.md#four-methods-on-six-earthquakes) · [Multiple centroids, literature sources and independent predictions](multi-cmt/README.md)

## Downloading data

Each earthquake asks for every HHZ and BHZ station 30°–90° from the source, through EarthScope FedCatalog and EIDA routing, EarthScope first. Up to 200 stations go in one request. At most two earthquakes download at once, every request on the host starts at least 0.1 s after the previous one, and each data center has at most three requests under way. A clean "no data" reply is final for that channel. A failed request is retried once in smaller requests, then at the next data center. Three failures close a data center for the rest of the pass, and HTTP 429 (too many requests) closes it for the catalog run.

A single request has 20 s to connect and may pause 40 s without data for every 80 stations it asks for. A request that keeps receiving data is not cut off. A request that times out as a whole is sent again in half-size requests, down to 25 stations. A pass ends after 280 s of **network time**, counted only while one of the earthquake's own requests is being transferred, or after 150 s of network time with no new data. Stations not reached are requested in another pass, until a pass adds fewer than 1% of the candidates. [How one or several earthquakes are downloaded](../guides/data-acquisition.md) · [Weekly waveform coverage](../guides/station-availability.md)

[Which stations return with standard, double or triple time limits?](download-timeouts/README.md) · [Old and new rules with eight earthquakes downloading at once](concurrent-downloads/README.md) · [Station outcomes for each imaged array](download-completeness/README.md) · [Australian P records recovered for Gorkha](gorkha-australia/README.md)

## Data selection

| Question | Evidence |
|---|---|
| Do the accepted stations align on the same first P pulse? | [Catalog record sections, ambiguous cases first](mccc-review/README.md) · [Mandalay before and after](mandalay-selection/README.md) · [Palu window lengths and cycle skipping](music-reference/palu-mccc/README.md) |
| How should an emergent first P be aligned? | [Kaikōura, Antarctica and the low-frequency first pass](kaikoura/README.md) |
| How many neighboring stations can be removed? | [Interstation spacing on three arrays](station-spacing/README.md) · [Sparse Japanese station geometries](station-density/README.md) |
| Does the instrument response affect the location? | [Wenchuan Europe and Maule GSN, fixed and reselected stations](instrument-response/README.md) |
| Does the array support a higher frequency? | [Tohoku from Alaska in three passbands](tohoku-alaska/README.md) |
| Did EarthScope use the same stations? | [Published station lists and their provenance](earthscope-stations/README.md) |

## BP parameter tuning

| Question | Evidence |
|---|---|
| Do 25, 50 and 100 Hz samples give the same peak? | [Delay interpolation and subgrid checks](sampling/README.md) |
| How often should the beam be formed? | [Wenchuan pulse positions, times and migration](beam-interval/README.md) |
| Can the tails of the Hann windows be dropped? | [Hann thresholds on 25 and 100 stations](hann-trimming/README.md) |
| What are the memory, storage and CPU requirements? | [Complete-event measurements](timing/README.md) · [Catalog estimates](timing/catalog-efficiency.md) |

[Which CS locations repeat on independent station halves?](cs-array-quality/README.md)

## Comparisons between methods

[Six earthquakes with common station weights and source times](../paper/comparisons/README.md) · [Direct comparison with the authors’ MUSICBP solver](music-solver/README.md) · [Published example data](music-reference/README.md) · [Array aperture and migration](music-arrays/README.md) · [SEBP aftershock calibration](sebp/README.md)

[Third-root BP, MUSIC and compressive sensing on twelve arrays](compressive-sensing/README.md) · [Authors’ code and matched Tohoku stations](compressive-sensing/author-reference.md) · [Single-frequency pilot](compressive-sensing/pilot.md)

[Recording network citations](network_citations.tsv) · [Print this index](../pdfs/validation/README.pdf)

On 5 December 2026 the repository link check covered all Markdown pages and 789 external destinations, including 31 links verified against their DOI registration. It also checked 1,437 URLs in the public data tables. Of 20 historical waveform-service addresses, 15 were verified from their archive records only. [Link checker](../resource_monitoring/check_links.py)
