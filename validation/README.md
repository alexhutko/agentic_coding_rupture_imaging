# Tests behind the choices

Each page answers one question about the data or the settings. You do not need them to make an image.

## Can the image be trusted?

| Question | Short answer |
|---|---|
| [How good is an image?](../guides/grades.md) | Grades A to D, from the stations, the clutter, and whether the methods agree |
| [What was set by hand?](../guides/special-cases.md) | A few settings for eleven earthquakes, listed with the reasons |
| [When is a BP map cluttered?](array-clutter/README.md) | When more than 20% of it is bright |
| [Which CS sources can be trusted?](cs-array-quality/README.md) | Those found again by each half of the stations |
| [Do BP, MUSIC and CS agree?](compressive-sensing/README.md) | Very well for Wenchuan, less so for Illapel |
| [BP smearing removed, compared with BP, MUSIC and CS](bp-smearing-removed/README.md) | Most confirmed sources. MUSIC is confirmed most often |
| [Do two arrays see the same rupture?](music-arrays/README.md) | Yes in direction, less so in detail |

## Stations and alignment

| Question | Short answer |
|---|---|
| [How close together may stations be?](station-spacing/README.md) | 10 km |
| [What could 23 stations in Japan see?](station-density/README.md) | The main pulse, twice as smeared |
| [What if the first P is weak?](kaikoura/README.md) | Check it in two windows, and start at longer periods |
| [How are bad matches rejected?](mandalay-selection/README.md) | The first P must correlate with the others by at least 0.55 |
| [In which band are stations lined up?](passband-selection/README.md) | In the band of the image |
| [Can rejected stations form a second array?](second-arrays/README.md) | Yes, if there are at least 50. Not used yet |
| [Must the instrument response be removed?](instrument-response/README.md) | Yes, to be safe |
| [Does the frequency band matter?](tohoku-alaska/README.md) | Yes, for the later part of Tohoku |
| [P waves of every array](mccc-review/README.md) | The unclear ones first |

## Settings

| Question | Short answer |
|---|---|
| [Which stacking root?](bp-roots/README.md) | The third |
| [Are 50 samples per second enough?](sampling/README.md) | Yes |
| [How often must the stack be calculated?](beam-interval/README.md) | Every 0.26 of the shortest period |
| [Can the averaging windows be cut short?](hann-trimming/README.md) | No |
| [What do weights and scaling change?](station-treatments/README.md) | Movies of each choice |
| [Can nearby earthquakes correct the positions?](sebp/README.md) | Usually, where there are enough of them. [Three ways compared](location-corrections/README.md) |

## MUSIC and moment tensors

| Question | Short answer |
|---|---|
| [Does the MUSIC program match the authors' program?](music-solver/README.md) | Yes, in all 23 windows |
| [Do the images match published ones?](music-reference/README.md) | Yes for Palu. [P waves of Palu](music-reference/palu-mccc/README.md) |
| [Why does MUSIC peak so early for Tohoku?](music-timing/README.md) | It measures agreement, not strength |
| [How many sources can long waves see?](multi-cmt/README.md) | One or two, for most earthquakes. First method. [Present method](../guides/multi-cmt.md) |

## Data and time

| Question | Short answer |
|---|---|
| [How soon are results ready after an earthquake?](timing/after-origin.md) | First images after about 30 minutes |
| [How long does the computing take?](timing/README.md) | Half a minute to two hours on one core |
| [How long should a request wait for a data center?](download-timeouts/README.md) | The limits in use are long enough |
| [Can several earthquakes download at once?](concurrent-downloads/README.md) | Yes, with a shared queue |
| [Which stations are missing from each array?](download-completeness/README.md) | Listed by array |
| [Australian stations recovered for Gorkha](gorkha-australia/README.md) | Two arrays instead of none |
| [Which stations did EarthScope use?](earthscope-stations/README.md) | Published lists, where they exist |

**More:** [Five regional arrays with movies](regional-arrays/README.md) · [Four methods on six earthquakes](../paper/comparisons/README.md#four-methods-on-six-earthquakes) · [Recording networks and DOIs](network_citations.tsv) · [Print this index](../pdfs/validation/README.pdf)
