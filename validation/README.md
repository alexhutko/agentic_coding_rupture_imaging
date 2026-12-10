# Tests behind the choices

These pages show how the stations and settings were chosen, and how the programs compare with published results. You do not need them to make an image.

[Five regional aperture tests, with BP, MUSIC and CS movies](regional-arrays/README.md) · [Multi-CMT source counts and record length](multi-cmt/source-tests/README.md)

[Four methods on six reference earthquakes](../paper/comparisons/README.md#four-methods-on-six-earthquakes) · [Multiple centroids, literature sources and independent predictions](multi-cmt/README.md)

## Downloading data

The program asks EarthScope and the other data centers for every broadband station at 30°–90°. Two ways to lose stations were found and fixed: giving up on slow data centers too early, and letting earthquakes use up each other's downloading time. [How earthquakes are downloaded](../guides/data-acquisition.md) · [Stations that returned data last week](../guides/station-availability.md)

[How long should a request wait for a data center?](download-timeouts/README.md) · [Several earthquakes downloading at once](concurrent-downloads/README.md) · [Which stations are missing from each array?](download-completeness/README.md) · [Australian P records recovered for Gorkha](gorkha-australia/README.md)

## Data selection

| Question | Evidence |
|---|---|
| Do the accepted stations align on the same first P pulse? | [Catalog record sections, ambiguous cases first](mccc-review/README.md) · [Mandalay before and after](mandalay-selection/README.md) · [Palu window lengths and cycle skipping](music-reference/palu-mccc/README.md) |
| How should an emergent first P be aligned? | [Kaikōura, Antarctica and the low-frequency first pass](kaikoura/README.md) |
| How many neighboring stations can be removed? | [Interstation spacing on three arrays](station-spacing/README.md) · [Sparse Japanese station geometries](station-density/README.md) |
| Can rejected stations form a second array? | [Six earthquakes, with Chignik maps](second-arrays/README.md) |
| Does the instrument response affect the location? | [Wenchuan Europe and Maule GSN, fixed and reselected stations](instrument-response/README.md) |
| Does the array support a higher frequency? | [Tohoku from Alaska in three passbands](tohoku-alaska/README.md) |
| Did EarthScope use the same stations? | [Published station lists and their provenance](earthscope-stations/README.md) |

## BP settings

| Question | Evidence |
|---|---|
| Do 25, 50 and 100 samples per second give the same peak? | [Sampling test](sampling/README.md) |
| How often should the stack be calculated? | [Wenchuan pulse positions, times and migration](beam-interval/README.md) |
| Can the ends of the averaging windows be cut off to save time? | [Window test on 25 and 100 stations](hann-trimming/README.md) |
| How much time, memory and disk does an earthquake need? | [Measurements](timing/README.md) · [Estimates for the catalog](timing/catalog-efficiency.md) |

[Do two halves of an array give the same CS source?](cs-array-quality/README.md)

## Comparisons between methods

[Six earthquakes with common station weights and source times](../paper/comparisons/README.md) · [Direct comparison with the authors’ MUSICBP solver](music-solver/README.md) · [Published example data](music-reference/README.md) · [Array aperture and migration](music-arrays/README.md) · [SEBP aftershock calibration](sebp/README.md)

[Third-root BP, MUSIC and compressive sensing on twelve arrays](compressive-sensing/README.md) · [Authors’ code and matched Tohoku stations](compressive-sensing/author-reference.md) · [Single-frequency pilot](compressive-sensing/pilot.md)

[Recording network citations](network_citations.tsv) · [Print this index](../pdfs/validation/README.pdf)

All links on these pages were checked on December 5, 2026. [Link checker](../resource_monitoring/check_links.py)
