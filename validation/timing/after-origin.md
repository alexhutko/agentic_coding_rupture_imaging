# Timing of results after the origin time

**The first rupture images can be ready about 30 minutes after an earthquake. The W-phase magnitude follows, then the multi-CMT.** Most of the time is spent waiting for the waves, not computing.

![Timeline of each result for three magnitude ranges](after-origin/timeline.png)

| Magnitude | Result | Waves recorded | + reach the centers | + download | + calculate and draw | = ready after |
|---|---|---:|---:|---:|---:|---:|
| M7.0–7.4 | BP, MUSIC and CS | 16 | 5 | 4 (2–11) | 5 (2–14) | **30 min** |
| M7.0–7.4 | First W phase | 30 | 5 | <1 (<1–1) | <1 | **35 min** |
| M7.0–7.4 | W phase | 45 | 5 | <1 (<1–1) | <1 | **50 min** |
| M7.0–7.4 | Multi-CMT | 90 | 5 | <1 (<1–1) | <1 (<1–1) | **96 min** |
| M7.5–7.9 | BP, MUSIC and CS | 16 | 5 | 3 (2–5) | 6 (2–18) | **30 min** |
| M7.5–7.9 | First W phase | 30 | 5 | 1 (<1–1) | <1 | **36 min** |
| M7.5–7.9 | W phase | 45 | 5 | 1 (<1–1) | <1 | **51 min** |
| M7.5–7.9 | Multi-CMT | 90 | 5 | 1 (<1–1) | 2 (2–2) | **98 min** |
| M8.0 and larger | BP, MUSIC and CS | 17 | 5 | 4 (3–7) | 15 (8–31) | **41 min** |
| M8.0 and larger | First W phase | 30 | 5 | <1 | <1 | **35 min** |
| M8.0 and larger | W phase | 45 | 5 | <1 | <1 | **50 min** |
| M8.0 and larger | Multi-CMT | 90 | 5 | <1 | 1 (1–3) | **97 min** |

*Minutes. Middle value, and in brackets the range: for downloads the middle 80% of the earthquakes, for calculations the smallest and the largest.*

**These are sums of measured parts, for earthquakes of 2010 and later.** The program does not yet start by itself when an earthquake happens.

## What each result waits for

| Result | Waves it needs |
|---|---|
| BP, MUSIC and CS | P at 90° (13 min), plus the duration of the rupture: 100 s at M7.0, 150 s at M7.5, 180 s at M8.0, 250 s at M8.5 and 600 s at M9.0, plus 1 min. Images of an M9 are therefore ready several minutes later than those of an M8 |
| First W phase | The first 30 minutes. Fewer distant stations, so a less certain magnitude |
| W phase | The first 45 minutes |
| Multi-CMT | The first 90 minutes: the W phase and the first surface waves |

The USGS location starts everything. It came out 9 minutes after the origin time (middle value of 176 earthquakes since 2014), before the P waves are complete. The first USGS W-phase solution came out after 27 minutes, and after 18 minutes since 2024.

## How the parts were measured

- **Download:** 39 earthquakes, downloaded again from nothing in December 2026. Together they asked 20 data centers. Time spent waiting for other earthquakes in the queue is left out. W-phase and multi-CMT records are one request to EarthScope for about 50 stations.
- **Calculate and draw:** 15 earthquakes chosen at random. BP, MUSIC and CS used 8 processor cores, for all arrays, with all maps and movies. W phase and multi-CMT used one core. Green functions were on disk: a new depth adds 1 to 3 minutes.
- **Records reach the centers:** 5 minutes are allowed. The next table shows why.

## How quickly do seismograms reach the data centers?

On December 11, 2026, up to 40 stations per center were asked for their last 40 minutes.

| Data center | Stations asked | Sent data | Within 5 min | Within 10 min | Typical delay |
|---|---:|---:|---:|---:|---:|
| EarthScope | 40 | 38 | 38 | 38 | under 1 min |
| ORFEUS | 40 | 38 | 38 | 38 | under 1 min |
| INGV | 40 | 40 | 40 | 40 | 4 min |
| SCEDC | 40 | 40 | 40 | 40 | under 1 min |
| EPOS-France | 40 | 26 | 0 | 0 | 36 min |
| NCEDC | 40 | 39 | 39 | 39 | under 1 min |
| NOA | 40 | 39 | 14 | 39 | 7 min |
| KOERI | 40 | 39 | 39 | 39 | 5 min |
| Bergen | 40 | 40 | 39 | 39 | 4 min |
| GEOFON | 40 | 37 | 37 | 37 | 5 min |
| BGR | 40 | 36 | 36 | 36 | under 1 min |
| INFP | 40 | 39 | 37 | 38 | 5 min |
| ETH | 40 | 39 | 39 | 39 | 4 min |
| Munich | 40 | 38 | 33 | 33 | 4 min |
| IGN Spain | 34 | 0 | 0 | 0 | – |
| ICGC | 4 | 4 | 4 | 4 | 4 min |

Records that come later than this are missing from the first images. For the W phase, 57 of the 100 GSN+ stations were at EarthScope within 5 minutes, and 82 within 15.

[All measured times, by magnitude and result](after-origin/timeline.tsv) · [How long the calculations take](README.md)
