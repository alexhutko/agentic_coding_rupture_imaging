# Data selection and BP parameter tuning

[Five regional aperture tests, with BP, MUSIC and CS movies](regional-arrays/README.md) · [Multi-CMT source counts and record length](multi-cmt/source-tests/README.md)

[Four methods on six reference earthquakes](../paper/comparisons/README.md#four-methods-on-six-earthquakes) · [Multiple centroids, literature sources and independent predictions](multi-cmt/README.md)

## Downloading data

Start at EarthScope with a known one-minute seismogram. Search all networks through EarthScope FedCatalog and EIDA. Request HHZ and BHZ in bulk, at most 200 channel windows at a time. The host spaces requests by 0.1 s and allows three simultaneous transfers per center. A channel gets at most two attempts at one center, with smaller batches on retry. Three request errors stop that center for the event. HTTP 429 retires it for the run.

An event request has 10 s to connect, 20 s without incoming bytes and 40 s total. Routing gets 60 s to read. A 60 s stall across all centers stops the event. No new request starts after 280 s. An empty search prompts a known waveform check when data were expected. Only an empty known minute triggers a 330 s cooldown. [Request rules and receipts](../guides/data-acquisition.md) · [Gorkha, Australia](gorkha-australia/README.md) · [Weekly waveform coverage](../guides/station-availability.md)

[Which stations return with standard, double or triple timeouts?](download-timeouts/README.md) · [Australian P records recovered for Gorkha](gorkha-australia/README.md)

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
