# Working decisions

## 2026-12-27 03:48 UTC · Waveform download limits

<!-- matched-timeouts 2026-12-20 -->
For the test week ending 2026-12-20, **2,191, 5,526 and 5,528** of 5,648 expected stations returned waveforms at the standard, double and triple limits. The searches had 280, 560 and 840 seconds, respectively. For individual minutes, doubling returned over 1% more stations in 6 of 6. Changes ranged from 185.3% to 566.8%. [Six minutes and station counts](validation/download-timeouts/README.md)

## 2026-12-24 · Download statistics: the row for stations without a waveform

**The row "No data at any data center" on the earthquake pages is now "No FDSNWS waveforms available" (investigator decision).** The numbers do not change. The count includes stations that sent a record with gaps around the P wave, a short record, or one without an instrument response: 2.4% of these stations in two test downloads of December 10. [What each count means](guides/data-acquisition.md)

## 2026-12-23 · Megathrust depth: lone far dots of a weaker array ignored, results by magnitude

**A weaker array's dots far from everything the best array sees are ignored (investigator decision).** For each earthquake, the best array is the grade A regional array with the most stations. A dot of any other array, the GSN included, more than 100 km from every dot of the best array (all methods, both bands) is ignored. Prompted by the Mentawai 2010 trench-side array, whose CS result of −162 km down the dip rested on three far dots; it is now −4 km. The rule drops 1–4% of the dots. Before → after, high minus low band, same regional array: BP −3.0 → −2.5 km, BP smearing removed +2.1 → +2.1, MUSIC +0.2 → +0.2, CS +2.8 → +2.4. The largest change: BP with the GSN in both bands, +3.6 → +1.1 km. [Megathrust depth](science/megathrust-depth/README.md)

**The results table is split by magnitude, with the number of earthquakes and arrays (investigator request).** For BP smearing removed and CS, the high band lies deeper for larger earthquakes: about 2 km for M7.0–7.4 and about 5 km for M8.0 and larger (16 earthquakes). [Results](science/megathrust-depth/README.md#results)

## 2026-12-22 · Megathrust depth with all four methods

**All four P-wave methods, not BP alone (investigator request).** The 629 arrays were rerun with BP, BP smearing removed, MUSIC and CS: the high band in a 10 s window, and the low band in a 10 s and a 40 s window (1,887 runs, none failed). Result: BP smearing removed and CS put the high band 2–4 km deeper, the sign Yin and Denolle report. BP smearing removed puts it 6–7 km farther down the dip from every direction; BP, MUSIC and CS depend on the array's side. BP's opposite sign in the 10 s window comes from the low band's wider spread and disappears in the 40 s window (−3.0 km becomes −0.2 km). [Megathrust depth](science/megathrust-depth/README.md)

**Supershear: segments, all four methods, a single good array can suffice (investigator request).** Each array's fastest stretch of 50 km or more, in BP, BP smearing removed, MUSIC and CS, is compared with a limit for its class (ahead of, beside or behind the rupture; 100 stations or more, or fewer). The limits come from slow synthetic ruptures on all 437 arrays. One array passing with two methods, or two arrays with one, is enough. The rule is tuned so that 3.5 km/s ruptures are called in at most 5% of earthquakes. Result: 7 of 74 earthquakes have a supershear segment, 11 possibly; a looser rule calls 15. The whole-branch BP measure it replaces gave 3. The stretch must be one front: a first run without that rule gave impossible speeds (10–40 km/s) from jumps between bright spots. [Supershear](science/supershear/README.md)

## 2026-12-22 · Scientific questions, and the status below the methods

**The project page opens with the methods, then the scientific questions; the status follows, as "Resources & Status" (investigator decision).** A status at the very top is for projects that are just starting. [Project page](README.md)

**Two questions from the literature, answered with the catalog (investigator request).**
- Supershear: the rupture speed of 73 strike-slip earthquakes, tested on synthetic ruptures of known speed, and compared with Bao and others (2022). [Supershear](science/supershear/README.md)
- Megathrust depth and frequency: 104 earthquakes on Slab2, each array imaged in two bands with the same stations, with and without an aftershock calibration, and compared with Yin and Denolle (2021). [Megathrust depth](science/megathrust-depth/README.md)

## 2026-12-20 03:16 UTC · Waveform download limits

<!-- matched-timeouts 2026-12-13 -->
For the test week ending 2026-12-13, **5,102, 5,536 and 5,537** of 5,685 expected stations returned waveforms at the standard, double and triple limits. The searches had 280, 560 and 840 seconds, respectively. For individual minutes, doubling returned over 1% more stations in 6 of 6. Changes ranged from 5.2% to 24.6%. [Six minutes and station counts](validation/download-timeouts/README.md)

## 2026-12-17 · BP smearing removed, the methods first, and the status times

**The deconvolution is called "BP smearing removed" (investigator decision).** The name is used in the guides, the figures and the catalog pages. [Guide](guides/deconvolution.md)

**The latest-earthquake figures on the project page get a fourth panel, BP smearing removed (investigator decision).** [Project page](README.md#latest-earthquakes)

**BP smearing removed for every earthquake that has an array of grade A or B (investigator decision, with 20 more CPUs for this step).** The 199 earthquakes imaged before the option existed were computed from the same aligned seismograms; six published arrays recomputed this way gave identical tables. It is now on the pages of 394 of the 401 earthquakes. [Compared with BP, MUSIC and CS on 2,379 arrays](validation/bp-smearing-removed/README.md)

**The project page opens with the six methods, their guides and how they are tested (investigator decision).** [Project page](README.md)

**The status gives the time in UTC and in local time, and lists the newest work first (investigator decisions).** [Status](STATUS.md)

## 2026-12-14 · W phase below M7.5, clutter, distance limits and figure order

**Below M7.5 the W-phase source may move to fit the magnitude, but the published location stays the catalog location (investigator decision).** Large magnitude errors against the Global CMT fell from 22 to 9 earthquakes in the test.

**Below M7.5, clutter is measured on the drawn map again (investigator decision).** On the wide map, 182 arrays rose from D to A or B, but other arrays confirmed their dots only 62% of the time, against 82% for A.

**The proposed distance limits are accepted for BP (investigator decision):** one letter below 20° of distance range, two below 15°, left out below 8°. MUSIC and CS show the same pattern (arrays with 10 to 15° are confirmed like a D), so the same limits are proposed for them.

**Figures with several arrays show them by grade, then by the number of stations (investigator decision).**

**Every dot map has an arrow toward its array; maps that combine arrays have one arrow per array (investigator decision).** Grades are colored letters on each BP, MUSIC and CS map and on the rupture-migration panels: green A, orange B, red C. Maps show the USGS moment tensor instead of a star at the epicenter, or the calculated W-phase tensor where USGS has none.

**Map details (investigator decision).** Coastlines are 70% transparent on every map, and global maps use the coarse coastline. Where dots are drawn, the epicenter star is the top layer and half transparent. Station maps are centered on the longitude of the earthquake. The deconvolution is called "BP smearing removed" (renamed 17 December).

**Earthquakes are called by their name, not by the nearest town (investigator decision).** Titles, captions and indexes use the USGS name of a named earthquake (Nias–Simeulue, not Singkil), else an established name (Haiti 2010, Kashmir 2005, Bhuj 2001 and others; [list](catalog/earthquake_names.tsv)), else the place in the catalog title without the distance (Iquique, Chile, not 27 km SSW of Iquique, Chile). The catalog indexes use the names now; page headings and figure titles change with the next catalog images. Folder and file names of the catalog stay as they are, because links point to them.

These rule changes are prepared on branches and applied when the catalog images are made again.

## 2026-12-13 01:48 UTC · Waveform download limits

<!-- matched-timeouts 2026-12-06 -->
For the test week ending 2026-12-06, **5,583, 5,583 and 5,583** of 5,667 expected stations returned waveforms at the standard, double and triple limits. The searches had 280, 560 and 840 seconds, respectively. For individual minutes, doubling returned over 1% more stations in 2 of 6. Changes ranged from 0.0% to 5.0%. The two longer settings returned exactly the same station list. [Six minutes and station counts](validation/download-timeouts/README.md)

## 2026-12-11 22:00 UTC · Test on the whole catalog first, and branches for rule changes

**The agreement test and the new dot rule are tested on the whole catalog before they are used for BP and CS (investigator decision).** The agreement test keeps a dot only if the stations agree on its waveform. The new dot rule allows several dots in one second. A variant lets each station move by up to 1 s far from the hypocenter instead of 0.4 s, because the agreement falls with distance along long ruptures.

**Changes that alter results are prepared on branches (investigator decision).** Each one is tested from its own working copy (git worktree), so the catalog keeps running from main. It is merged after the investigator's decision. Urgent fixes go to main directly, as before, and the catalog images are published on main only.

## 2026-12-11 18:20 UTC · Bright time colors everywhere, and rejected stations on the map

**All circles and time scales use the bright colors (investigator decision).** The catalog images get them with the recalculation. In the older figures of the guides, tests and reference earthquakes the colors were exchanged in the vector files. Nothing else in these figures changed. Older test movies keep the colors they were made with.

**The station map also shows rejected stations (investigator decision):** stations whose records were received and processed, but not used. They are gray and half transparent, under all others. Stations of arrays left out with grade D are open gray triangles. Stations that were only left out because a better one stands within 10 km are not shown. A table on each earthquake page lists every rejected station with its reason.

**Four ruptures have a wider map** than others of their magnitude, because the slip of the USGS finite fault reaches beyond it: Sumatra 2004 (as before), Kunlun 2001, the Scotia Sea 2013 and Mandalay 2025. For the other 217 earthquakes with a USGS model, the slip fits inside the map.

## 2026-12-11 15:10 UTC · Evenly spread stations define the P wave

**Stations at least 100 km apart now decide what the first P looks like, and every station is compared with their stack (investigator's proposal).** Before, every station had one vote, so a dense network could decide alone. For Chignik, 241 of 287 stations were in or near California.

Tested on 40 earthquakes with 338 arrays, against no change, one vote per region, and distances of 50 and 250 km. Most arrays hardly change. Where the list of stations changes by more than 10% (62 arrays), BP and MUSIC agree for 11% more seconds, and 12% more BP sources are confirmed by the largest array in another region. Arrays with grade D fall from 40 to 30. Arrays are still thinned to 10 km afterwards. [How stations are chosen](guides/station-selection.md#step-by-step)

**All catalog images are being made again (investigator decision)** with the stations gained on December 9 to 11, this rule, and the grades. The landing page says that the project is in development.

## 2026-12-11 10:00 UTC · Grade D is left out, a new CPU rule, and the word smearing

**Arrays with BP grade D are left out of the catalog (investigator decision).** If no array of an earthquake is better, the one whose methods agree longest stays, with a note. The rule that an array gets a D when the ARF, at 50% of its peak, is larger than the map is confirmed. [Grades](guides/grades.md#bp)

**The catalog images will be made again with the new stations (investigator decision).** The older images are then removed from the current version of the repository.

**CPU rule (investigator decision):** all jobs together use at most 50 CPUs (5,000% in top), and only actual use counts. A new job starts when the measured use of the others leaves room. Before, a job counted with all the CPUs it had asked for, also while it waited.

**The word is "smearing", not "blur",** for the way an array turns one point into a patch.

## 2026-12-11 08:00 UTC · Red oval at 25% of the peak

**The red oval on all BP maps is the contour at 25% of the peak of the array response function (ARF), the image of a synthetic point source (investigator decision).** It was 50%. At 25% it also shows the sidelobes. The maps of all arrays on the 395 earthquake pages now have it. They were drawn again from the published images, with the brighter time colors and larger circles. No position changed. The figures of BP alone keep the old oval until the catalog images are made again. [Definition](guides/backprojection.md#image-sampling-and-beam-power) · [Example: Maule](catalog_comparisons/2010/2010_02_27_M8.8_Maule_official20100227063411530_30/full/README.md)

**One grade rule still uses 50%:** an array gets a D when the ARF, at 50% of its peak, is larger than the map. With 25%, 16 more arrays would be left out. [Grades](guides/grades.md#bp)

## 2026-12-11 07:10 UTC · Multi-CMT: new method and grades in the program

**The new multi-CMT method replaces the first one, for all earthquakes of M7.5 and larger (investigator decision).** It uses the 100 GSN+ stations, the W phase and the first surface waves, and one shared mechanism. It tries one to five sources and tests their number with left-out stations. **Grade D is left out.** Of 144 earthquakes, 130 have a published solution, 9 have grade D, and 5 have too few clear records. [All solutions](guides/multi-cmt/events/README.md) · [Method and grades](guides/multi-cmt.md)

**Which method, by magnitude:** one W-phase source for the magnitude, at every magnitude. Multi-CMT for the parts of a rupture, from M7.7, and only as a hint at M7.5 and 7.6. No W phase with two sources, except the test for the magnitude from Mw 8.5. [Comparison by magnitude](guides/multi-cmt.md#one-source-two-or-several)

**Check of the program:** it was compared with the test that the decision was based on. The number of sources is the same for 134 of 139 earthquakes, and the grade for 128. The others lie near a limit.

The figures with all four methods for six earthquakes use the new solutions. [Four methods](paper/comparisons/README.md)

## 2026-12-11 06:30 UTC · Only grade A is combined, and one name for the red oval

**Only arrays with grade A are combined (investigator decision).** Before, grades A and B took part. The rule holds for the combined positions of BP, MUSIC and CS, each by its own grade, and for the combined BP map. In the images of December 6, 53% of the earthquakes have at least two such arrays for BP. With more stations it is 88%, for the 225 earthquakes calculated so far. The published images still include all arrays until they are made again. [Effect on Denali and on the catalog](guides/combined-arrays.md#example-the-2002-denali-earthquake)

**The red oval on BP maps** is now described in the same way on every page: the contour at 50% of the peak of the array response function (ARF), the image of a synthetic point source. The level was changed to 25% later, see above. [Definition](guides/backprojection.md#image-sampling-and-beam-power)

**Table of all arrays:** 188 arrays with grade D now also list the reason "the image of one point is larger than the map". No grade changed. [Grades](guides/grades.md#what-it-means-for-the-catalog)

## 2026-12-11 03:15 UTC · One more reason for grade D, and corrected multi-CMT results

**New rule, for the investigator to confirm.** An array gets grade D when the image of a single point source is larger than the map. Such an array cannot show where the source is. In the images with more stations, 7 of 36 such arrays agreed with the largest array (19%), against 61% for grade C. (An earlier version of this note said none of 147. That count was wrong: on the smaller maps such arrays never have a clear source, so they could not agree.) The rule became necessary because clutter is now measured on a wider map, which alone would be too lenient. It changes none of the 1,640 grades of the December images. [Rules](guides/grades.md)

**Multi-CMT, corrected.** All earthquakes were calculated again with the wider search for the start time. Of 139 earthquakes of M7.5 and larger, 30 need more than one source (26 before). Grades A or B rose from 78 to 81% for M7.7 and larger. One W-phase source is still best for the magnitude and the position. [Comparison](guides/multi-cmt.md#one-source-two-or-several)

## 2026-12-11 02:35 UTC · Map size, a stricter test of the grades, and a fix for multi-CMT

**Map size (investigator decision).** Figures below M7.5 keep their small maps. The calculation now covers at least 560 km, and clutter is measured there, so smearing counts the same for small and large earthquakes.

**The test of the grades is now the same for BP, MUSIC and CS:** two arrays must agree on time *and* place, within 50 km. For BP, the earlier page tested only the time. The test is also repeated without the first 10 seconds, because the alignment puts the start of the rupture at the hypocenter for every array. The shares are then much lower: 55% instead of 85% for BP with grade A. [Test](guides/grades.md#do-the-grades-work)

**Multi-CMT.** The search for a single source began at only one time. For 4 of 327 earthquakes, the 2011 Tohoku earthquake among them, it settled half a cycle too late, with the mechanism reversed. The program now tries the whole range of times first. The comparison with the W phase is being calculated again.

## 2026-12-11 02:10 UTC · New stations repair the earthquakes without a good array

Under the [new grades](guides/grades.md), 25 earthquakes would lose every regional array. All 25 were imaged again with the stations downloaded on December 9 and 10. **23 of them now have at least one array of grade A or B.** The 2009 Honduras earthquake, for example, went from 56 to 648 stations in its best array.

**Small earthquakes have maps that are too small.** A map is about 240 km wide at M7.0 and 720 km at M8, so the same smearing counts as more clutter. On maps twice as wide, 13 of 15 arrays went from grade D to A or B.

**For the investigator:** use wider maps below M7.5, and then make all catalog images again?

## 2026-12-11 01:20 UTC · Grades for every image, and brighter colors

**Grades (investigator decision).** Every BP image gets a grade from A to D, from the number of stations, the distance and azimuth range, clutter, and whether BP and MUSIC agree. Grade D is left out. This replaces the clutter limits of December 10 at 19:32. The rules were checked by eye on 94 images, and on every image that would be left out. MUSIC and CS have grades of their own. [Rules, examples and test](guides/grades.md)

**Combined positions use only grades A and B.** For the 2002 Denali earthquake, the worst tenth of the BP positions moves from 40 to 27 km from the mapped rupture. [How arrays are combined](guides/combined-arrays.md)

**Moment release.** One W-phase source is as good as or better than two, for the magnitude and the position. Multi-CMT shows the parts of a rupture from about M7.7. [Comparison for 386 earthquakes](guides/multi-cmt.md#one-source-two-or-several)

**Figures.** Time after origin now runs from dark blue to dark red, with circles 1.5 times as wide (investigator decision).

The program applies these rules to new images. The catalog images still date from December 6.

**New on the front page:** the two latest earthquakes, and [how soon each result is ready](validation/timing/after-origin.md).

## 2026-12-10 23:06 UTC · "No data" at one data center is not "no data" everywhere

All 401 earthquakes are being downloaded again from scratch to test the rules (investigator request). Among the first 24, 169 of 36,987 stations were missing that earlier downloads had found. Nearly all are European stations that EarthScope also lists. EarthScope answered "no data", and the program then skipped the home center. When 40 of them were asked for again at the home center, all 40 sent data.

**New rule:** a "no data" answer counts only for the center that gave it. The other centers that list the station are asked once. For the 2011 Tohoku earthquake this recovered 74 of 75 missing stations in 69 seconds. [How earthquakes are downloaded](guides/data-acquisition.md)

## 2026-12-10 20:57 UTC · Better W-phase magnitudes for the whole catalog

All 401 earthquakes were calculated again in two passes, with 100 selected stations (GSN+). The first pass gives a magnitude. The second uses the periods that Duputel et al. (2012) recommend for that magnitude. From Mw 7.5 the source may move away from the hypocenter (investigator decision). From Mw 8.5 a second source is tried.

| 45 minutes of records | Earlier | Now |
|---|---:|---:|
| Earthquakes with a magnitude | 370 | 393 |
| Off by more than 0.15 (of the same 370) | 56 | 26 |
| Off by more than 0.2 | 30 | 14 |

Two earthquakes became clearly worse: the 2015 M7.1 on the northern Mid-Atlantic Ridge, and the 2021 M7.5 South Sandwich Islands. [Method and results](guides/wphase.md)

## 2026-12-10 19:32 UTC · Cluttered BP maps lose a grade, or are left out

A BP (N=3) map is cluttered when much of it is bright. Above 20% clutter, an array loses one letter. Above 40%, it is left out (investigator decision). The grades are for BP (N=3) only, not for MUSIC or CS.

The rule applies to every new image. The published catalog has not been changed yet. **For the investigator:** is 40% or 50% the better limit for leaving an array out? [Figure and limits](validation/array-clutter/README.md)

## 2026-12-10 16:51 UTC · Writing rules for every page

No page uses the first person, singular or plural (investigator decision). Pages, captions and code comments name the program, the test or the project instead. An automatic test checks every page.

A raw table is linked only where the sentence says what it contains. The guides and the download pages now follow this rule. The "Earlier tests" section was removed from the [time-limit test](validation/download-timeouts/README.md). Many older test pages still link bare tables.

## 2026-12-10 06:50 UTC · A second array from rejected stations: tested, not yet adopted

Stations with good records are rejected when their first P does not look like the others in their array. This test put those stations through the same alignment and checks as an array of their own, for six earthquakes (investigator request).

Second arrays with at least 50 stations were as good as the main arrays, or better. For Chignik the second North America array (154 stations) shows one clear BP source for 63 seconds, against 25 for the main array. For Tohoku it agrees better with arrays in other directions (58 km against 92 km). Second arrays with 30 or fewer stations were mostly poor.

**For the investigator:** adopt second arrays with at least 50 stations, and make the catalog images again with the new downloads? [Maps and all results](validation/second-arrays/README.md)

## 2026-12-10 06:30 UTC · New images for the 2021 Chignik earthquake

The investigator compared the old and new images and chose to publish the new ones.

| | Earlier images | New images |
|---|---:|---:|
| Arrays | 4 | 13 |
| Stations used | 566 | 1,998 |
| Seconds with a combined BP location, first 70 s | 26 of 71 | 68 of 71 |

All three methods now show the rupture moving east-northeast, to about 110–160 km from the epicenter at 60–75 s. The earlier array at azimuth 105° (29 stations) showed a chain of false peaks. The array that replaces it has 287 stations and one main source.

Three cautions: CS locations after about 70 s are unreliable, the Pacific array (24 stations) is mostly noise, and no station of the Texas network is used. The pages that compare stacking roots and first-P alignments still show the four earlier arrays. [Chignik images](catalog_comparisons/2021/2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm/full/README.md)

## 2026-12-10 06:20 UTC · Signing in to EarthScope

From December 15, 2026, EarthScope limits downloads without an account to 1 GiB per day. With a free account the limit is 1 TiB. One earthquake needs about 44 MB from EarthScope (median), and the whole catalog about 22 GB, so catalog downloads need an account.

The download program now uses an EarthScope sign-in if one is set up on the computer, and works as before if not. It sends the sign-in only to EarthScope. If a daily limit is reached during an earthquake, the missing stations are asked for in a later run. This has been tested only with a stand-in for EarthScope's program, not with a real account. [What to do](guides/data-acquisition.md#signing-in-to-earthscope-from-december-15-2026)

## 2026-12-10 00:48 UTC · Ask for instrument responses in smaller requests, and write times without "Z"

<!-- response requests 2026-12-10 -->
Two causes explain most of the stations still missing after the December 9 downloads.

| Cause | Measurement | Change |
|---|---|---|
| SCEDC and NCEDC assemble instrument responses slowly | SCEDC takes 1.37 s and NCEDC 1.21 s per station (medians). 703 of 1,780 response requests at SCEDC and 294 of 860 at NCEDC timed out. Timeouts of 80 stations or fewer counted as failures, three failures closed the center for the pass, and the seismograms that had arrived with each request were discarded. | Responses are requested separately, only for stations whose P record is complete, 20 stations at a time at these two centers. A response request that times out is halved, down to 10 stations, without counting as a failure. |
| AusPass answers "no data" to a time that ends in "Z" | The same request returned a record without the "Z" and an empty reply with it. No earthquake had a record from AusPass, though 1,183 of its stations had been requested. | Every time is sent in UTC without the "Z". Earlier AusPass "no data" replies are forgotten. |

On three earthquakes every candidate station now got an answer in one pass, with no failures: usable stations rose from 854 to 2,571 for the 2017 M8.2 Tehuantepec earthquake, 375 to 1,027 for 2013 M7.4 Tonga, and 3,667 to 3,963 for 2025 M7.6 Cayman Islands.

Searches that left any station unanswered, or that failed before requesting stations, are repeated (investigator request). Passes now also continue while they reach stations not asked before. A failed search no longer replaces the receipt of one that finished.

**Result.** 373 earthquakes were downloaded again on December 10, from 00:47 to 05:56 UTC. None failed. Counting a station once for each earthquake:

| | Stations | Share |
|---|---:|---:|
| Candidates | 765,400 | |
| Usable seismogram | 515,544 | 67.4% |
| No FDSNWS waveforms available | 248,698 | 32.5% |
| Data center failed, or was skipped after failing | 1,158 | 0.15% |
| Never requested because time ran out | 0 | 0% |

In the whole catalog of 401 earthquakes, usable station records rose from 489,259 to 581,570 (+19%). AusPass, which had never delivered a record before, supplied 6,087. Every earthquake now has stations from EarthScope; 38 had none before. No imaged array has more than 5% of its possible stations never requested; before December 9 there were 708. **The images do not use the new stations yet, except for Chignik.** [Download guide](guides/data-acquisition.md) · [Each array](validation/download-completeness/README.md)

## 2026-12-09 21:50 UTC · Download statistics on every earthquake page

Each catalog page now lists, below its station map, the stations obtained, the share from EarthScope and from each other data center, the download time, and the data center and single request that took longest (investigator request). A station is credited to the data center that delivered its usable record, not to the one first listed for it. Download time counts seconds with a request in progress; time including waiting is given beside it. Searches before December 3 did not log request times, so their pages say "Not recorded". Where the download was repeated after the images were made, the page says so. [Example: Chignik](catalog_results/2021/2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm/README.md) · [Download guide](guides/data-acquisition.md)

All 401 pages have the table. On every page the counts by data center, plus any stations whose center was not recorded, add up to the usable stations. EarthScope supplied a median of 66% of the stations. 38 earthquakes have none from EarthScope.

## 2026-12-09 06:42 UTC · A request is no longer cut off while its data arrive

<!-- request limits 2026-12-09 -->
The weekly comparison for December 4–6 ran under the new download rules with 200-station requests. Standard limits returned 5,124 of the 5,664 expected stations (90.5%), double limits 5,547 (97.9%) and triple limits 5,548 (98.0%). No search reached its downloading time. All 423 stations gained by doubling were at INGV (319 in the IV network). INGV sends steadily but slowly. In the eight-earthquake test every INGV request that failed was cut off at the one-request limit while data were still arriving, at about 0.75 s per station against the 0.5 s allowed. Double limits still lost INGV in two of six minutes; triple limits never did. EarthScope, separately, needed about 0.25–0.3 s per station before its first byte, right at the old pause limit. [Weekly comparison](validation/download-timeouts/README.md) · [Eight earthquakes](validation/concurrent-downloads/README.md)

| Decision | Setting |
|---|---|
| One-request limit | Removed for waveform and response requests. A request that keeps receiving data continues until it finishes, pauses too long, or the pass's 280 s of downloading time (plus 20 s) runs out. Station lists from the federators keep their total limit. |
| Longest silence during a request | 0.5 s per station and never less than 40 s, so 100 s for 200 stations (was half that). It includes the wait before the first data arrive. |
| Connect | 20 s (was 10 s), as in the doubled setting that was tested. |
| Gateway timeout (HTTP 504) on a request of more than 80 stations | Treated like a whole request timing out: its stations go again in half-size requests, and it does not count toward the three-failure limit. With the longer pause limit, the first repeat of the eight-earthquake test waited for EarthScope's own gateway, which gives up after 60 s on 200-station requests. Three 504 replies closed EarthScope for each pass, and received stations fell from 11,668 to 4,380. A center's reduced request size now also carries into the next pass. |
| Downloading time per pass | Unchanged at 280 s. An earthquake that reaches it gets another pass that sends the unfinished stations again; see the repeat of the weekly test below. |

With these limits and the gateway-timeout rule, the same eight earthquakes downloading together received 13,064 stations, against 11,668 under the earlier limits and 2,730 under the rules before December 9. Provider errors fell from 2,077 to 338, and no station was left unrequested. Chignik received 3,784 of its 5,725 candidates with no provider errors; 86 of the 90 TX stations arrived and the other four had no data. [Eight earthquakes](validation/concurrent-downloads/README.md)

The weekly comparison, repeated with these limits on the same 5,664 stations and six minutes, returned 5,545 stations (97.9%) with standard limits, 5,548 (98.0%) doubled and 5,548 tripled. Doubling now adds 3 stations instead of 423. In single minutes, standard limits still returned up to 420 fewer stations than doubled ones. In 5 of the 6 standard searches, INGV requests were still receiving data, for up to 145 s, when the search's 280 s of downloading time ran out. A slow center now reaches the pass's time limit instead of its own per-request limit. The weekly test makes one pass per minute. An earthquake sends those stations again in its next pass, and all eight earthquakes in the concurrent test ended with every route tried. Downloading time per pass therefore stays at 280 s; doubling it would only help a single-pass search. [Weekly comparison](validation/download-timeouts/README.md)

## 2026-12-09 05:08 UTC · Download time no longer runs while an earthquake waits behind others

<!-- download rules 2026-12-09 -->
At Chignik, 4,046 of 5,726 candidate stations were never requested, including all 90 TX stations in Texas. The 280 s download time also ran while the earthquake waited for slots that eight other earthquakes were using at the same time. Across the catalog, 179 of 401 searches stopped on that limit. Before the change, 708 of 1,840 imaged arrays in 173 earthquakes had more than 5% of the candidate stations in their window never requested. With the new rules, the same eight earthquakes downloading together received 11,668 stations instead of 2,730, and none was left unrequested (10,449 before). At Chignik, 86 of the 90 TX stations arrived and the other four had no data at the data center. The 202 earthquakes that stopped on the old limits were downloaded again under the new rules on December 9, 10:08–22:44 UTC. Counting a station once for each earthquake, there were 581,197 candidates: 390,212 (67.1%) have a usable record, 173,167 (29.8%) had no data, 8,204 (1.4%) were lost to data-center failures, and 9,614 (1.7%) were never requested or were cut off. Arrays with more than 5% of their candidates never requested fell from 708 to 16. Three losses remain. (1) SCEDC takes about 1.3–1.4 s per station to send instrument responses. None of its 667 response requests for more than 30 stations succeeded, so it was often skipped after three timeouts. (2) 21 earthquakes have a December 3 search that failed, 17 of them because EarthScope did not answer the check before the download. They keep records from an earlier search. The repeat covered only searches that ran out of time, so these were not included. (3) 38 earthquakes have no station from EarthScope, all from December 3 searches. Images have not been remade with the new stations. The weekly time-limit comparison that followed changed the per-request limits; see the entry above. [Eight earthquakes under the old and new rules](validation/concurrent-downloads/README.md) · [Arrays by download outcome](validation/download-completeness/README.md) · [How earthquakes are now downloaded](guides/data-acquisition.md)

| Decision (investigator request, 2026-12-08) | Setting chosen where the request left a choice |
|---|---|
| Do not charge an earthquake for waiting behind others | Both: the 280 s and no-data limits count only time with the earthquake's own request in flight, **and** at most two earthquakes download at once. A pass also stops after 30 minutes of wall-clock time as a safety limit. |
| Resume earthquakes that run out of time | Up to six passes, until a pass ends without reaching its time limit or adds fewer than 1% of the candidate stations. Only searches made under the earlier rules are resumed automatically: the 179 that stopped on the 280 s limit and the 23 that stopped on the 60 s no-data limit, which also ran while waiting. |
| Never re-request after a clean "no data" | Final for that channel at every data center, in later passes too. The next channel at the station (BHZ after HHZ) is still requested, because it is different data; this recovered seven Taiwan stations in July 2025. A failed request is retried once in smaller requests and then at the next data center. |
| Use the daily control to choose data centers | EarthScope first, then a center that returned the station in the latest control, then the others from fastest to slowest. A station absent from the control list (for example one that closed years ago) keeps the federators' routes. The daily survey asks EarthScope only for stations it routes or has returned, and stations not yet seen. |
| Request order | IU and II stations, then one station per 10 km cell, then dense clusters. |
| 200 stations per request | For every data center. The first live test showed that EarthScope sends nothing for more than 20 s while it assembles 200 six-minute records, and three such timeouts closed EarthScope for the pass. The pause limit, tested on 80-station requests, now grows in proportion to the number of stations. A "request too large" reply (EPOS-France, HTTP 413) is split in halves and does not count as a failure. The limits themselves were changed after the weekly test; see the entry above. |
| A 200-station request that times out as a whole | Its stations are sent again in requests half as large, and that center's later requests in the pass are halved too, down to 25. This is not counted as a failure. In the second trial, South Sandwich lost 510 stations as "provider errors" because EarthScope was only slow to assemble 200 records. |
| No-data limit | 60 s per 80 stations, so 150 s with 200-station requests. With 60 s, South Sandwich ended its passes while EarthScope was still assembling large replies. |
| Records already on disk | Checked on every channel before any request, so a station received in an earlier pass is never asked for again. |
| Order within a later pass | Stations never sent before go ahead of retries at centers that failed before. In the second trial, Chignik's fifth pass spent its time on repeated NCEDC and SCEDC failures and left 118 stations unsent. |
| A data center skipped after three failures | Its unsent stations are tried again in the next pass, counted as `not_requested_center_closed` meanwhile. |
| KOERI address | Requested as `eida.koeri.boun.edu.tr`, the name its certificate covers. A certificate mismatch is recorded under `configuration_errors` and does not count toward the three-failure limit. |
| Aftershock calibration | Takes a download turn like a mainshock, in one pass. Each aftershock asks only for the mainshock's accepted stations, so the time limit rarely applies. |
| Receipts and arrays | `acquisition.tsv` reports `not_requested_time_budget`, `provider_error`, `no_data` and `cut_off_at_time_limit`; `requested` counts stations actually sent. Arrays with more than 5% of their window never requested are listed in [Current_sticking_points.md](Current_sticking_points.md). |
| Daily control | It had failed on December 7–9 because the scheduled job lacked the session settings the resource guard needs. Fixed and re-run on December 9. |

## 2026-12-08 18:11 UTC · Texas stations for the 2021 Chignik earthquake

All 133 Texas stations in the federated inventory lay inside this array’s azimuth window (55°–105°) at distances of 41.5°–50.9°. The 280 s download limit expired for 110, including all 90 stations of network TX. For 14 more, the archive returned no continuous P record with a matching response. Nine stations from network 2T reached alignment, all with SNR above 260. Two fell below the 0.55 low-frequency correlation threshold. At the other seven, the early and longer first-P windows gave shifts differing by 0.90–1.04 s. The regional limit is 0.35 s. None reached the 10 km spacing test. [Texas station outcomes](decisions/Chignik_Texas_station_selection.tsv)

Across the array, all 129 assigned records passed the SNR and continuity checks, 90 passed the P-wave checks, and 86 remained after thinning. BP, MUSIC and CS used those same 86 stations. [Published station map and seismograms](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/33ea6c86f1fe494b8ddfaf983620849b75677b23/catalog_comparisons/2021/2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm/full/NA_az080/2021_07_29_M8.2_Chignik_Alaska_ak0219neiszm_NA_az080_stations_and_P.pdf) · [Station selection](guides/station-selection.md)

## 2026-12-07 02:42 UTC · Extended calibration search

Among the withheld Tohoku BP locations, 20 of 28 in Europe and 12 of 21 in North America had three other calibration earthquakes within 100 km. The figures also compare the errors from station travel times, one map shift and locally smoothed shifts on both arrays for all six mainshocks. Wenchuan yielded 13 independent BP locations in Europe and 12 in Alaska. [Errors on common earthquakes](validation/location-corrections/extended/same_earthquake_errors.png) [Six-event figure](validation/location-corrections/extended/withheld_location_errors.png) · [Calibration earthquake spacing](validation/location-corrections/extended/calibration_earthquake_density.png) · [Mainshock results](validation/location-corrections/extended/README.md)

## 2026-12-07 02:24 UTC · Compare Tohoku corrections on the same earthquakes

<!-- matched Tohoku location corrections -->
For Europe (N=618 stations), 17 withheld BP earthquakes supported all three corrections. Median epicentral errors were 25.5 km before correction, 10.0 km with station travel times, 10.1 km with a single spatial shift and 9.4 km with local spatial shifts. [Location errors for BP and MUSIC](validation/location-corrections/extended/same_earthquake_errors.png)

## 2026-12-07 01:56 UTC · Waveform download limits

<!-- matched-timeouts 2026-11-29-full-route -->
For the test week ending 2026-11-29, **5,334, 5,449 and 5,449** of 5,539 expected stations returned waveforms at the standard, double and triple limits. The searches had 280, 560 and 840 seconds, respectively. For individual minutes, doubling returned over 1% more stations in 5 of 6. Changes ranged from -20.3% to 15.5%. The two longer settings returned exactly the same station list, 115 more stations than standard (+2.16%). [Six minutes and station counts](validation/download-timeouts/README.md)

## 2026-12-07 01:23 UTC · Bulk waveform errors after a successful control

<!-- archive bulk errors after a successful control -->
For November 28 at 00:00 UTC, EarthScope returned the control waveform at all three settings. It then reached the three-error limit in the 280 and 560 s searches. Across all archives, 3,342, 2,664 and 5,274 stations returned at 280, 560 and 840 s. [Archives and skipped requests](validation/download-timeouts/archive_stops.tsv)

## 2026-12-06 23:59 UTC · Correct the Spanish waveform archive address

<!-- Spain broadband route -->
Four 10× control minutes returned 59 additional stations after correcting the Spanish archive address. The verified list now contains 5,539 stations. The 5,480-station test below used the original list. All 18 searches have now been repeated on the wider list. [Four corrected 10× counts](validation/download-timeouts/control_minutes.tsv) · [Spanish stations](validation/download-timeouts/fallback_archive_check.tsv) · [Timeout results](validation/download-timeouts/README.md)

## 2026-12-06 23:54 UTC · Waveform download limits

<!-- matched-timeouts 2026-11-29 -->
For the test week ending 2026-11-29, **5,387, 5,391 and 5,391** of 5,480 expected stations returned waveforms at the standard, double and triple limits. The searches had 280, 560 and 840 seconds, respectively. Doubling yielded over 1% more stations in 5 of 6 minutes, with gains up to 10.9%. [Counts for this 5,480-station test](validation/download-timeouts/original_5480_test_minutes.tsv)

## 2026-12-06 23:09 UTC · Tohoku calibration earthquake spacing

<!-- Tohoku density and withheld locations -->
Checking 18 additional archived earthquakes gave 13 usable locations in Europe (N=618 stations) and 11 in North America (N=394). When each earthquake was withheld, none had three others within 100 km. The subsequent search sampled three denser areas along the rupture. [Calibration earthquake spacing](validation/location-corrections/Tohoku/additional_recordings/earthquake_spacing.png)

## 2026-12-06 23:08 UTC · Station weights and P travel times

<!-- six-event station-treatment comparisons -->
Tohoku, Gorkha, Wenchuan, Maule, Wharton Basin and Illapel now have the same six comparisons. Each holds the accepted stations fixed while testing trace normalization and weights, weights alone, or corrected P travel times. BP uses N=3. MUSIC uses the cross spectrum. Each event page identifies the origin of its travel-time correction. [Figures and movies](validation/station-treatments/README.md) · [Tohoku, North America (N=394)](validation/station-treatments/Tohoku/README.md)

## 2026-12-06 23:00 UTC · Station travel times and spatial corrections

The 12-candidate test located five Wenchuan earthquakes on each array. It yielded no usable first-P image on either Denali array. Each of the 17 catalog arrays using corrected P times now has a figure comparing its mainshock rupture and the earthquakes withheld from calibration. [Six-event figure](validation/location-corrections/withheld_location_errors.png) · [Calibration earthquake spacing](validation/location-corrections/calibration_earthquake_density.png) · [Mainshock results](validation/location-corrections/README.md)

## 2026-12-06 22:48 UTC · Check each calibrated array against independent earthquakes

All 17 catalog arrays using a station travel-time correction now show mainshock BP and MUSIC distances beside the independent location errors. For Tohoku, North America (N=394), 3 of 5 withheld earthquakes moved closer to their catalog locations. Median error changed from 27.3 to 19.5 km. [Tohoku comparison](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/657809ab932fe80965863a10ca19115171c59df2/catalog_comparisons/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/full/NA_az040/2011_03_11_M9.1_Tohoku_official20110311054624120_30_NA_az040_mainshock_and_calibration.png) · [All Tohoku arrays](catalog_comparisons/2011/2011_03_11_M9.1_Tohoku_official20110311054624120_30/full/README.md)

## 2026-12-06 22:30 UTC · Taiwan passband

For M8.4 Bengkulu, Taiwan retained 27 stations at 0.25–1 Hz, 15 at 0.5–1.5 Hz and 13 at 0.5–2 Hz. None of the three bands produced an isolated interior peak above 5% in BP, MUSIC or CS. Keep 0.25–1 Hz as the starting band for this array. [Point-source responses](validation/regional-arrays/TW/Bengkulu_Taiwan_point_source_passbands.png) · [Seismograms and movies](validation/regional-arrays/README.md)

At Mandalay the old West Asia overview showed a pairwise MCCC of 0.22. The smallest correlation with the aligned stack was 0.67 in that matched run. Use the stack correlation for regional station colors. [Mandalay alignment measurements](validation/passband-selection/Mandalay_West_Asia_alignment.tsv)

## 2026-12-06 22:09 UTC · Download limits, calibration and figure conventions

| Decision | Evidence or current test |
|---|---|
| Double and triple **all** download time limits, including the whole search. Compare 280, 560 and 840 s on the same six minutes and station list. | The original 10× list contained 5,480 stations. [Original baseline counts](validation/download-timeouts/original_5480_control_minutes.tsv) · [Timeout experiment](validation/download-timeouts/README.md) |
| Try 12 nearby earthquakes and up to 100 stations per calibration earthquake. Use independent earthquakes to compare station travel times, one spatial shift and a map of shifts. | Tested two arrays each for Gorkha, Wenchuan, Haiti, Tohoku, Denali and Mandalay. [Six mainshocks and two arrays per earthquake](validation/location-corrections/README.md). [Earlier location tests](validation/sebp/README.md) |
| Use third-root BP in the station-weight and correction comparisons. MUSIC has its own spectral estimator. Show the effect of each option on the same mainshock stations. | [Weights and corrections](validation/station-treatments/README.md) · [Stacking roots](validation/bp-roots/README.md) |
| Report calculated W-phase Mw to two decimal places. At Maule the +20, +30 and +45 min estimates are 8.71, 8.68 and 8.76. Positive variance reduction means the inversion explains some of the waveform variance. | [Maule W-phase fits](catalog_results/2010/2010_02_27_M8.8_Maule_official20100227063411530_30/README.md) · [Variance reduction](guides/wphase.md) |
| Show the arithmetic stack below the first-P traces. Use a multicolor station correlation scale. | [First-P seismograms](validation/passband-selection/Wharton_Wenchuan_P_passbands.png) · [Data selection](guides/station-selection.md) |

## 2026-12-06 06:14 UTC

Use N=3 for production BP. The first-P data figure shows individual traces and their arithmetic mean. Compare N=1, 2 and 3 on the six reference earthquakes, Haiti 2010 and both 2026 Venezuela origins. [Amplitude histories and rupture extents](validation/bp-roots/README.md)

## 2026-12-05 20:10 PST · Investigator decisions

| Decision | Evidence |
|---|---|
| Red marks late source time. A dashed line gives the fitted velocity, without a plus sign. Keep the 50% margin in zoomed maps. | [Approved Sumatra colors](decisions/figures/2004-12-26_Sumatra_Andaman_Europe_late_red.png) |
| Keep geographic map proportions and wrapped station keys. Remove redundant captions. The GSN alone may reverse first-P polarity within ±5 s. | [Kamchatka station section](decisions/figures/Kamchatka_Europe_stations_and_P.png) · [GSN test](guides/station-selection.md) |
| Include equal and quality-weighted array locations and both combined movies wherever two arrays resolve a common source time. Flag weak results for review. | [Denali](decisions/figures/Denali_equal_and_quality_weighted_arrays.png) · [Independent CS station halves](validation/cs-array-quality/README.md) |
| Test calibrated P times on Wenchuan, Tohoku and Sumatra–Andaman as well as Gorkha. | [Withheld locations](validation/sebp/README.md) |
| Show station fits for each W-phase magnitude, use ±0.8 for the residual plots and order earthquakes by magnitude. | [W-phase guide](guides/wphase.md) |
| Compare BP stack orders on Tohoku and Sumatra. Use a closer map for a well-defined track and include relative peak amplitude through time. | [BP roots, amplitude histories and movies](validation/bp-roots/README.md) |
| Recheck Australian waveform availability for Gorkha. | [47-station array, P records and three-method movies](validation/gorkha-australia/README.md#australian-p-seismograms-and-rupture-images) |
| Verify three dates at 00 and 12 UTC, with EarthScope first, and test archived waveform returns at three timeout settings. | [Last-week station map](guides/station-availability.md) · [Measured timeout effects](validation/download-timeouts/README.md) |

## 2026-12-05 19:10 PST · For review

| Choice | What the test shows | Figures |
|---|---|---|
| Time colors | Late source time in red or yellow. | [Red, Sumatra–Andaman EU (N=239)](decisions/figures/2004-12-26_Sumatra_Andaman_Europe_late_red.png) · [Original yellow](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/a2955a60b/catalog_comparisons/2004/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30/full/EU_az325/2004_12_26_M9.1_Sumatra_Andaman_official20041226005853450_30_EU_az325_comparison.mp4) |
| Geographic maps | Keep geographic proportions and wrap station labels. | Sungai Penuh [before](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/a2955a60b/catalog_comparisons/2010/2010_10_25_M7.8_Sungai_Penuh_Indonesia_usp000hnj4/full/2010_10_25_M7.8_Sungai_Penuh_Indonesia_usp000hnj4_station_arrays.png)/[after](catalog_comparisons/2010/2010_10_25_M7.8_Sungai_Penuh_Indonesia_usp000hnj4/full/2010_10_25_M7.8_Sungai_Penuh_Indonesia_usp000hnj4_station_arrays.png) · Kablalan [before](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/a2955a60b/catalog_comparisons/2026/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/full/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_station_arrays.png)/[after](catalog_comparisons/2026/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/full/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_station_arrays.png) |
| Available stations | Use matching triangles and crosses for Alaska, North America, Europe, East Asia, Australia and South America. On 5 Dec 2026, 4,578 stations returned waveforms. The figure shows 1,879 at 50 km plotting spacing. Six archives had incomplete coverage. | [Previous map](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/a2955a60b/guides/figures/available_stations.png) · [Current map](guides/figures/available_stations.png) · [Archive coverage](guides/figures/available_stations_search.tsv) |
| First-P records | Add epicentral distance to 0.1° and show the mean of all accepted, normalized traces. | Kamchatka EU (N=562) [before](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/a2955a60b/catalog_comparisons/2025/2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60/full/EU_az335/2025_07_29_M8.8_Kamchatka_Peninsula_Russia_us6000qw60_EU_az335_stations_and_P.png)/[after](decisions/figures/Kamchatka_Europe_stations_and_P.png) |
| Station selection | Hubbard Glacier: the published array kept 64 at 90°, 50 at 55°. All three window starts kept 64 at 90°. The original download missed all 27 central N4/US stations. A targeted request recovered two and added one to the array. | [Window and distance test](decisions/figures/Hubbard_Glacier_station_coverage_and_windows.png) · [Data selection](guides/station-selection.md) · [Gorkha Australia, 13 recovered and accepted](validation/gorkha-australia/README.md) |
| Global first P | Compare recorded signs and allowed reversals at ±2 or ±5 s. The gain depends on the earthquake. | [Station counts](decisions/figures/GSN_Maule_Tohoku_Wharton_polarity_and_windows.png) · [Observed signs vs GCMT mechanisms](decisions/figures/Maule_Tohoku_Wharton_GSN_P_polarity.png) |
| Rupture velocity and zoom | Four layouts use the same data. Zoom adds 50% around all three tracks, up to the original grid. Some scattered tracks occupy the full map. | [Wenchuan velocity](catalog_comparisons/2008/2008_05_12_M7.9_Wenchuan_usp000g650/full/2008_05_12_M7.9_Wenchuan_usp000g650_rupture_velocity.png) · Gorkha WA [maps](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/9ac9269846f29b6904e3d14000682ef15e24d851/catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/WA_az300/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_WA_az300_comparison.mp4) / [velocity](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/9ac9269846f29b6904e3d14000682ef15e24d851/catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/WA_az300/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_WA_az300_comparison_velocity.mp4) / [zoom](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/9ac9269846f29b6904e3d14000682ef15e24d851/catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/WA_az300/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_WA_az300_comparison_zoom.mp4) / [zoom & velocity](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/9ac9269846f29b6904e3d14000682ef15e24d851/catalog_comparisons/2015/2015_04_25_M7.8_Bharatpur_Nepal_us20002926/full/WA_az300/2015_04_25_M7.8_Bharatpur_Nepal_us20002926_WA_az300_comparison_zoom_velocity.mp4) |
| Weak arrays and CS | Proposed review flag: neither half independently reproduces a location within one point-source radius at any active time. Denali Pacific (215°) meets it for all three methods. Kablalan CS agrees within 49 km in 8 of 22 jointly isolated slices. Keep it visible for your judgment. | [Independent halves](decisions/figures/Kablalan_Denali_independent_station_halves.png) · [Denali Pacific movie](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/c3d0c375ec7a635322b5dcba330f15c795593ade/catalog_comparisons/2002/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj/full/PAC_az215/2002_11_03_M7.9_Denali_Fault_Alaska_ak002e435qpj_PAC_az215_comparison.mp4) · [Kablalan WA](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/b7a4f21be3f3f8f55ca2d60d382a81b953e036e2/catalog_comparisons/2026/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1/full/WA_az308/2026_06_07_M7.8_Kablalan_Philippines_us7000srb1_WA_az308_comparison.mp4) |
| Combine arrays | Weighting reduced the larger Denali BP and CS offsets from the mapped rupture. The median offsets did not improve. | [Equal vs weighted Denali](decisions/figures/Denali_equal_and_quality_weighted_arrays.png) · [Distances to mapped rupture](decisions/figures/Denali_distance_to_mapped_rupture.tsv) · [Movie](decisions/figures/Denali_combined_arrays.mp4) / [with velocity](decisions/figures/Denali_combined_arrays_velocity.mp4) |
| W-phase Mw | At +20, +30 and +45 min, 176, 350 and 370 of 401 earthquakes qualified. The median change from +30 to +45 min was 0.01 Mw. Lebu and Lata show why low variance reduction matters. | [Residuals](guides/wphase/W_phase_elapsed_time_residuals.png) · [Method and counts](guides/wphase.md) |
| Catalog and BP roots | Sort by date, earthquake, magnitude or array count. Kaikōura and Nias–Simeulue use their earthquake names. All 1,838 arrays have N=1, 2 and 3 comparisons. N=2 reproduced every archived BP peak. | [Sort by magnitude](catalog_comparisons/sort/magnitude-desc.md) · [N=1, 2 and 3](validation/bp-roots/README.md) |

## Earlier decisions · Newest first

| Date (2026) | Decision | Evidence |
|---|---|---|
| Dec 5 | Full is the catalog default. Matched panels use BP, MUSIC, CS, then CMT when available. Compare tracks on the same stations and spatial reference. | [Four-method results](paper/comparisons/README.md) · [Wenchuan, 102 Alaska stations](paper/comparisons/Wenchuan/Wenchuan_four_methods.png) |
| Dec 4 | Test nearby earthquakes for a slowness correction. Use it only when withheld locations support it. Default to BP trace normalization and density weighting in matched P comparisons. | [Gorkha calibration](validation/sebp/Gorkha_MUSIC_mainshock_and_calibration.png) · [Station weights](validation/station-treatments/Gorkha_EU_az315_MUSIC_station_weights.png) |
| Dec 4 | Compare rupture direction, extent and speed on the same stations. CS power and MUSIC power are relative. Use beachballs for moment tensors and compare their locations with published solutions. | [Published centroid comparison](validation/multi-cmt/Wharton_Kaikoura_Sumatra_published_centroids.png) · [MUSIC timing](validation/music-timing/Tohoku_MUSIC_timing.png) |
| Dec 4 | Try Alaska, Japan–Korea, Australia, Taiwan, South America and other coherent arrays when direct P is available. Verify open data by requesting seismograms. | [Regional station maps](validation/regional-arrays/Regional_arrays_M7.8_and_larger.png) · [Asian archives and access](guides/asian-arrays.md) |
| Dec 3 | Use one-second source-time frames. Compare the earlier P with the MCCC-shifted records and mark the alignment window. Review uncertain arrays first. | [Mandalay before and after](validation/mandalay-selection/Mandalay_Europe_first_P_before_after.png) · [First-P gallery](validation/mccc-review/README.md) |
| Dec 3 | Check slow first arrivals on a longer-period first pass. Compare alternative windows and bands on the same stations. | [Kaikōura first arrivals](validation/kaikoura/Kaikoura_first_arrivals.png) · [Wharton and Wenchuan frequency tests](validation/passband-selection/Wharton_Wenchuan_P_passbands.png) |
| Dec 2 | Check sample interpolation and instrument response against the location and timing of resolved peaks. | [Two source-time slices](validation/sampling/Wenchuan_Mandalay_paired_snapshots.png) · [Wenchuan](validation/instrument-response/Wenchuan_instrument_response.png) · [Maule GSN](validation/instrument-response/Maule_instrument_response.png) |
| Dec 2 | Use a 2 km grid and increase its extent with magnitude. Use signed second-root BP, 50 Hz seismograms, 10 km minimum station spacing, and a stack interval of 0.26 times the shortest period. Retain the full Hann tapers. | [Station spacing](validation/station-spacing/Elbistan_Illapel_Mandalay_station_spacing.png) · [Time sampling](validation/beam-interval/Wenchuan_beam_interval.png) · [Hann tapers](validation/hann-trimming/Wenchuan_Hann_taper_comparison.png) |
| Dec 1 | Search all networks for HHZ or BHZ from 30°–90°. Prefer HHZ at the same station. Define arrays by azimuth and coherence. Compare with EarthScope and use a point-source response. | [Station selection](guides/station-selection.md) · [Alaska first P](validation/tohoku-alaska/Tohoku_Alaska_first_P.png) |
| Dec 1 | Measure the full event wall time, including download, figures and movies. Use additional CPUs for independent arrays and events when the saving warrants it. | [Runtime measurements](guides/README.md) |
| Dec 1 | Try EarthScope first and share one download queue across events. Check a known waveform before a cooldown. A 429 retires that center for the run. | [Downloading data and limits](guides/data-acquisition.md) |
| Dec 1 | Publish figures and captions, station maps, aligned seismograms and movies. Keep the original prompt local. Report AI time, costs, disk, memory and nice CPU use every ten minutes. | [Project status](STATUS.md) · [Resource caps](USAGE_CAP.md) |

[Project record](Project_iteration.md) · [Scientific limitations](Current_sticking_points.md) · [Print page](pdfs/Working_Decisions.pdf)
