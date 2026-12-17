# Teleseismic P-wave backprojection

Backprojection (BP) finds where the P waves recorded across an array came from, second by second. For each point on a map around the epicenter, it shifts the seismograms by the predicted P travel times and stacks them. Where the stack is strong, that point was radiating coherent P waves at that time.

**Three cautions before you interpret an image:**

- The same rupture can radiate differently toward Europe and toward North America. Compare more than one array.
- With some arrays, the brightest point can move as the P wave train changes, even when the source does not move.
- A single point source already looks smeared. Figure 4 of each result shows how much. [BP sources without smearing](#bp-sources-without-smearing) takes the smearing out.

**Is the image good enough?** Each array gets a [grade from A to D](grades.md), from its stations, its size, how clean the map is, and whether MUSIC agrees. [How several arrays are combined](combined-arrays.md)

[Ishii et al. (2005), Sumatra–Andaman](https://doi.org/10.1038/nature03675) · [Koper et al. (2012), Maule](https://doi.org/10.1029/2011JB008576)

**Time needed.** The Vanuatu example has 46 stations. It takes about 15 s with the fast settings and 20 s with the full settings on two processor cores, from seismograms on disk to finished figures and movie. The waves themselves take about 15 minutes to arrive after an earthquake. Downloading an older earthquake adds about 5 minutes. [How the times were measured](../validation/timing/README.md) · [How to install and run](README.md)

## BP sources without smearing

**New, in development.** The array and the 10 s time window smear every source into a stripe that moves across the map for many seconds, and a strong source can hide a weaker one. The deconvolution removes the waveform of the strongest source from the seismograms, one source after another. What is left is a list of sources: where, when and how strong.

![The 2026 Attu Station earthquake from two arrays, with BP and without the smearing](deconvolution/attu-station.png)

*M7.4 Attu Station, Alaska, 2026, seen from North America and Europe. **Left:** BP, the brightest point of each second. **Middle:** the same seismograms without the smearing. **Right:** strength of the sources, by seconds after the origin. Red oval: 25% of the peak of the array response function. The two arrays now agree on two groups of sources, near the epicenter and about 50 km to the northeast.*

On 2,379 real arrays it gave 27 dots per array that arrays in other directions confirm, against 21 for BP, 20 for MUSIC and 16 for CS, and 85% of its dots were confirmed, as for BP. [Compared with BP, MUSIC and CS, with examples](../validation/bp-without-smearing/README.md) On synthetic ruptures recorded by real arrays, it found 69–92% of the true sources, where BP found 24–71%. The catalog pages of 195 earthquakes already show it. Add `--deconvolve` to `codes/compare_imaging.py`. [How it works, the test and the settings](deconvolution.md)

## How the image is made

1. **Select stations** at 30°–90° in one direction from the earthquake, with one vertical broadband channel each.
2. **Remove the instrument response and filter.** Regional arrays use 0.25–1 Hz. The global array uses 0.05–0.25 Hz.
3. **Line up the first P** by cross-correlation. This removes the travel-time error of each station.
4. **Reject** stations that are noisy or whose first P does not match the others.
5. **Thin and weight** the stations, so that dense clusters do not dominate.
6. **Stack** for every point on the map, using the third-root stack.
7. **Average** the stack's power over time, and find the peaks.
8. **Repeat for a synthetic point source** with the same stations and weights.

## Stations and P arrival times

**Stations.** The program asks for vertical broadband channels from all networks, at all azimuths, and prefers HHZ over BHZ. Besides the directions with the most stations, the program always tries Japan–Korea, Taiwan, the Caribbean, Southeast Asia and West Asia. [How seismograms are downloaded](data-acquisition.md) · [Five regional arrays](../validation/regional-arrays/README.md)

**Predicted times** come from iasp91. [Kennett and Engdahl (1991)](https://doi.org/10.1111/j.1365-246X.1991.tb06724.x) · [Crotwell et al. (1999), TauP](https://doi.org/10.1785/gssrl.70.2.154)

**Aligning the first P.** Multichannel cross-correlation of the beginning of the P wave gives one time correction per station. Stations at least 100 km apart are matched first, and every station is then compared with their stack. [VanDecar and Crosson (1990)](https://digital.lib.washington.edu/bitstreams/b26231a2-5575-4599-a854-987d54967300/download#page=39) Always look at the broadband seismograms too. A strong later pulse can line up well while the first arrivals do not.

**Accepting a station.** Each aligned first P is correlated with the stack of the evenly spread core stations, in the band used for the image. The correlation must be at least 0.55 for a regional array, or 0.45 for the global array. Where two stations are within 10 km, the better one is kept. If two are equally good, the one with less noise is kept. [Full description, with figures](station-selection.md)

**How close may stations be?** The 10 km spacing was tested on six earthquakes against using every station. All six peaks stayed within 3 km and one second. A weaker source of the Mandalay earthquake moved 4.07 km between 10 and 5 km spacing. If 10 km would leave a usable array with fewer than ten stations, all accepted stations are kept. Use `-minspacing KM` to choose the spacing, or `-minspacing 0` for no thinning. [Spacing tests](../validation/station-spacing/README.md)

**Two special cases:**

- **Kaikōura from Antarctica.** A strong later pulse hid disagreement about the first arrival. This array is first aligned at 0.025–0.25 Hz, allowing shifts of ±7.5 s. The alignment window must contain at least 25% of the largest low-frequency amplitude. With 50% the window did not close until +68.56 s, in the later part of the rupture. [Kaikōura test](../validation/kaikoura/README.md)
- **Tohoku from Alaska.** Alaska and the western United States lie in nearly the same direction from Japan. Use `-arrays Alaska -nolf` to take only stations within 1,500 km of central Alaska. At 0.4–1.5 Hz the point-source response is narrower than at 0.25–1 Hz, but some peaks then split into several. [Tohoku from Alaska](../validation/tohoku-alaska/README.md)

**Does the instrument response matter?** For Wenchuan seen from Europe, images from raw counts and from corrected velocity agreed within 1.6 km. For Maule seen from the sparse global network, small changes in the first P changed which stations were accepted, and the strongest peak moved by more than 200 km at the same second. The catalog always uses corrected velocity. [Response tests](../validation/instrument-response/README.md)

### Station weights

Each station has the weight **1/(1 + N)**, where N is the number of other accepted stations within 250 km. A lone station counts fully, and a station in a dense cluster counts for less. The weights are then scaled to add up to 1.

For example, the Mandalay image from Europe uses 663 stations. WM.AVE has no neighbors and carries 4.36% of the total weight. FR.OGCN has 156 neighbors and carries 0.028%. The median station has 67 neighbors. [The calculation](../codes/bp_stack.py#L248-L259)

Other programs do this differently. EarthScope's BP lowers the weight of clusters using both distance and azimuth. MUSIC, as published, weights all stations equally. You can use either kind of weight with either method. [EarthScope's weights](https://github.com/iris-edu/backprojection/blob/f435643bb1be3387d273dae7b6e7ba22bca16eb2/lib/back_projection_lib.py#L357-L412) · [MUSICBP](https://github.com/lsmeng/MUSICBP/tree/3c415db41fcb7e478e9c440676b8b7936c97afa5) · [Maps with each choice](../validation/station-treatments/README.md#station-weights) · [Equations](../paper/supporting-information.md#station-influence)

Before stacking, each trace is divided by its early P peak, so that all stations have similar amplitudes.

## Stacking roots N=1, 2 and 3

- **N = 1** is the ordinary weighted mean of the shifted seismograms.
- **N = 2 or 3:** take the square root or cube root of each sample's size and keep its sign. Average the stations, then square or cube the result and restore the sign.

Arrivals that line up in time and sign at most stations survive. Arrivals seen at only some stations get weaker as N increases. [Muirhead and Datt (1976)](https://doi.org/10.1111/j.1365-246X.1976.tb01269.x)

**The standard is N = 3**, the third-root stack, for the data and for the point-source test. Figure 1 always shows an ordinary mean. An arrival that is identical at every station keeps its full amplitude for any N.

The choice affects how strong secondary pulses look. For Wharton Basin seen from Europe (747 stations), a second pulse appears at 101 s with all three roots. Its amplitude, relative to the largest pulse, is 0.82 with N = 1, 0.63 with N = 2 and 0.52 with N = 3. [Comparison of the three roots](../validation/bp-roots/README.md)

To compare all three on the same stations:

```sh
python codes/run_rupture_imaging.py --method compare --example --preset full --bp-root-comparison
```

## Time sampling

**Seismograms** are resampled once to 50 samples per second. The stack uses the sample nearest to each predicted time. At 75° distance and 10 km depth, the largest rounding error is 0.010 s, which is 0.192 km on the map. [Test at 25, 50 and 100 samples per second](../validation/sampling/README.md)

**The stack** is calculated every 0.26 s for regional arrays (0.25–1 Hz) and every 1.04 s for the global array (0.05–0.25 Hz). That is 0.26 of the shortest period in the band. For Wenchuan, 54 pulse times stayed within 1 s of a much finer calculation. Five pulse positions moved by more than 3 km, and the rupture speeds changed by less than 0.7%. Use `-beamfraction` to change it. [Sampling test](../validation/beam-interval/README.md)

**Two averages in time** are made at every map point, both with a Hann window:

1. *Power.* The stack is squared and averaged over 2.5 periods. This is 5 s for regional arrays and 22.4 s for the global array.
2. *Smoothing.* The power is averaged again over a window that grows with magnitude, 10 s for Wenchuan. This removes brief fluctuations, but it can also merge two pulses that are close in time. Use `-tavg 0` to leave it out.

**Neighboring one-second maps are not independent**, because they share most of the data in these windows. The maps are one second apart, but the image cannot resolve changes that fast.

**The peak-power curve** gives the largest value on each second's map. The place where that largest value occurs can change from one second to the next.

<details>
<summary>More measurements of the time sampling</summary>

- At 25 samples per second the largest rounding error is 0.020 s or 0.385 km, and at 100 samples per second it is 0.005 s or 0.096 km. iasp91 gives 5.778 s/degree (0.05196 s/km) at 75° and 4.639 s/degree (0.04172 s/km) at 90°, for 10 km depth.
- For nine pairs of Kaikōura stations, the relative P time changed by at most 0.000198 s between 50 and 25 samples per second, and 0.000024 s between 50 and 40. Picking a different arrival causes errors far larger than these. [Test of the sampling rate](../validation/sampling/README.md)
- Cutting the tails of both Hann windows at 10% left all 31 Wenchuan peaks in place but saved only 0.3 s, so the full windows are kept. [Test](../validation/hann-trimming/README.md)
- To repeat an earlier version of the regional calculation, use `-samplerate 25 -delay interpolated -beamfraction 0.08 -nolf`.

</details>

## Source grid

The map points are 2 km apart, at the catalog depth of the earthquake. All arrays for one earthquake use the same points. **The grid spacing is not the resolution.** The point-source response gives that. For Mandalay seen from Europe it is about 109 × 77 km wide at half power. [Grid calculation](../codes/bp_stack.py#L135-L165) · [Mandalay point-source result](../validation/station-spacing/README.md)

The magnitude sets the size of the map. Values in between are interpolated:

| Magnitude | From the epicenter to each edge (km) | Full width (km) |
|---:|---:|---:|
| 6.5 | 75 | 152 |
| 7.0 | 105 | 212 |
| 7.5 | 175 | 352 |
| 7.9 | 315 | 632 |
| 8.3 | 375 | 752 |
| 8.8 | 525 | 1,052 |
| 9.2 | 675 | 1,352 |

The M9.1 Sumatra–Andaman map is larger toward the north. It reaches 480 km west, 280 km east, 240 km south and 1,320 km north of the epicenter. [How the size is set](../codes/bp_params.py#L162-L192) · [Sumatra–Andaman map](../codes/bp_params.py#L249-L265)

## Image sampling and beam power

**The maps show power**, the mean of the squared stack. Amplitude is the square root of power, so a peak at 25% of the maximum power is at 50% of the maximum amplitude.

**The point-source test** gives every station the same simple synthetic P pulse at its predicted time. It then uses the same weights, stacking and averaging as the real data. The image is the **array response function (ARF)**, also called the point-source response. **The red oval on the BP maps is its contour at 25% of its peak power,** which is 50% of its peak amplitude. At this level it also shows sidelobes: more than one oval, or a long stripe, means that the array puts false copies of a source there. An oval at 50% is typically 1.4 times narrower and misses most sidelobes. The figures of [BP alone](../catalog_results/README.md), made on December 6, 2026, still show 50%.

Points where P would not be a direct arrival at some stations are left blank.

## Reading the figures

**Figure 1. Stations and seismograms.** Only accepted stations are shown. The colors give the correlation of each first P with the stack of the others, at 0.02–1 Hz. A few accepted stations have no usable value in that wider band. They are left off the map, and the figure says how many. [First-P records for the whole catalog](../validation/mccc-review/README.md)

**Figure 2. The rupture.** Colors give time, and are the same on the map and in the graphs. Thin gray lines mark 2, 3 and 4 km/s. The dashed line is a straight-line fit of distance from the epicenter against time, using stronger peaks more. It uses times after 10 s, needs at least five points, and is drawn only if the rupture length is resolved. If pulses jump from one side of the epicenter to the other, the slope is not a rupture speed. Check the map.

**Figure 3. Along the rupture.** Positions are projected onto the main direction of the rupture. A backward branch gets its own fit if it is longer than a quarter of the rupture. One of its two lines is forced through the origin and the other is not.

**Figure 4. Array response function (ARF).** The left side shows up to six moments from the data and the right side the same from the point source. Use it to judge how much of the apparent size and motion comes from the array.

**Dots on the maps** mark single, isolated peaks above 5% of the maximum power, with a size that fits the point-source response. Use `-peakfraction` to change the 5%. Their colors give the time, from dark blue (early) to dark red (late). [Station comparison with EarthScope](../validation/earthscope-stations/README.md) · The colors follow [Lay et al. (2016), Figure 3](https://doi.org/10.1002/2016GL069931).

## Resolution of the source extent

A rupture length is called *resolved* when all of these are true:

- It is longer than 1.5 times the width of the point-source response in that direction.
- The point-source response fits inside the map.
- The peaks last at least as long as the point source does at 25% of its power.

The factor 1.5 is a working rule, not a theoretical limit. An image can last longer than the point source even when its length is not resolved. Stations can be thinned only as far as the point-source response allows. [Test with 23 to 215 stations](../validation/station-density/README.md)

## Peak tables and plotted times

Each array has a text table in the same style as EarthScope's. Each line is one second after the origin time:

| Column | Meaning |
|---|---|
| Latitude, longitude | The strongest point on the map at that second |
| DataPeak, DataMedian | The largest and the median power on the map |
| ARFPeak | The largest power for the point source at that second |

The table includes weak times and times before the origin. Check the point-source width before you treat a change of position as rupture. [EarthScope's table for Wenchuan](https://data.earthscope.org/archive/seismology/products/back_projections/events/2008/es-dp-bp_eseid-2695921/2008.05.12.06.27.BP.N.2.0.25to1.0Hz.EU.PeakAmps.txt)

## Run an earthquake

For most uses, `run_rupture_imaging` is easier. [Examples](README.md#install-and-make-a-first-image) The command below calls the BP program directly, here for Wenchuan. The first line limits it to one processor core and 8 GB of memory, so that it does not slow down other users.

```sh
python3 resource_monitoring/resources.py --cpus 1 --ram-gb 8 -- python3 codes/run_BP.py \
  -lat 31.002 -lon 103.322 -depth 19 -time 2008-05-12T06:28:01.57 \
  -mag 7.9 -id 2008_05_12_M7.9_Wenchuan_usp000g650 -ncpu 1
```

The results folder has the station lists with the reason each station was accepted or rejected, the peak tables, figures and movies. `plot_event.py FOLDER` draws the figures again. To change the image itself later, run the earthquake again with `-prepared`, which uses the seismograms on disk. [What is kept](../validation/timing/compact-output.md)

## Runtime and inspection

| Example | Processor cores | Time |
|---|---:|---:|
| Kaikōura, 51 stations, with figures and movie | 1 | 157 s |
| The same | 4 | 88 s |
| Palu, six arrays, with figures and movies | 4 | 172 s |

More cores help one earthquake only a little, so the catalog gives each earthquake one core and runs many at once. Larger maps, longer ruptures and more stations take longer. [All timings](../validation/timing/README.md)

## Credit

The processing follows the investigator's Backprojection program and EarthScope's algorithm from the IRIS DMC Data Products Team. Ishii and colleagues introduced teleseismic rupture tracking, and Koper and colleagues applied it with several arrays. [Ishii et al. (2005)](https://doi.org/10.1038/nature03675) · [Koper et al. (2012)](https://doi.org/10.1029/2011JB008576) · [IRIS DMC software](https://doi.org/10.17611/dp/bp.code.1) · [EarthScope code, the version used for comparison](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2) · Coastlines from [Natural Earth](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-coastline/) · [Print this guide](../pdfs/guides/backprojection.pdf)
