"""When is each result ready after an earthquake? Table, figure and page from measured times, for earthquakes of 2010 and later.

Inputs in validation/timing/after-origin/:
  downloads.tsv     fresh P-wave downloads, one row per earthquake
  calculations.tsv  wall time of the calculations, for a random sample
  delays.tsv        age of the newest seismogram at each data center
  usgs.tsv          first USGS location and W-phase solution
"""

from pathlib import Path

import numpy as np
import pandas as pd

from bp_params import scale_by_magnitude

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "validation/timing/after-origin"
CLASSES = (("M7.0–7.4", 6.9, 7.45), ("M7.5–7.9", 7.45, 7.95), ("M8.0 and larger", 7.95, 10))
P_AT_90_DEG = 13.0  # minutes
ARCHIVE = 5.0  # minutes allowed for seismograms to reach the data centers
PRODUCTS = (("BP, MUSIC and CS", "p"), ("First W phase", "w30"), ("W phase", "w45"), ("Multi-CMT", "cmt"))
COLORS = {"waves": "#9db8c4", "archive": "#d9d2bf", "download": "#e09a2b", "calculate": "#c8501e"}


def part(d, low, high):
    return d[(d.M > low) & (d.M <= high)]


def measure():
    down, calc = (pd.read_csv(DATA / n, sep="\t", na_values="-") for n in ("downloads.tsv", "calculations.tsv"))
    rows = []
    for label, low, high in CLASSES:
        a, c = part(down, low, high), part(calc, low, high)
        # Last P wave at 90 degrees, the imaged source time, and one more minute for filtering.
        waves = P_AT_90_DEG + np.median([scale_by_magnitude(m, 20.0)["t_end"] for m in a.M]) / 60 + 1
        for product, key in PRODUCTS:
            if key == "p":
                w, d, k = waves, a.download_s, c.align_s + c.maps_s
            else:
                w = {"w30": 30.0, "w45": 45.0, "cmt": 90.0}[key]
                d = c.cmt_download_s if key == "cmt" else c.wphase_download_s
                k = c.cmt_s if key == "cmt" else c.wphase_s
            d, k = d / 60, k / 60
            total = w + ARCHIVE + d.median() + k.median()
            rows.append(dict(magnitude=label, product=product, waves=w, archive=ARCHIVE, download=d.median(),
                             download_low=d.quantile(.1), download_high=d.quantile(.9), calculate=k.median(),
                             calculate_low=k.min(), calculate_high=k.max(), ready=total,
                             n_download=len(d), n_calculate=len(k), stations=a.stations.median()))
    return pd.DataFrame(rows)


def figure(t):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 1, figsize=(11.5, 8.6), sharex=True)
    for ax, (label, *_) in zip(axes, CLASSES):
        for i, r in enumerate(t[t.magnitude == label].itertuples()):
            left = 0
            for name, value in (("waves", r.waves), ("archive", r.archive), ("download", r.download), ("calculate", r.calculate)):
                ax.barh(i, value, left=left, color=COLORS[name], height=.68)
                left += value
            ax.text(left + 1, i, f"{left:.0f} min", va="center", fontsize=15, fontweight="bold")
        ax.set_yticks(range(4), [p for p, _ in PRODUCTS], fontsize=13.5)
        ax.invert_yaxis()
        ax.set_title(label, loc="left", fontsize=15.5, fontweight="bold")
        ax.set_xlim(0, 112)
        ax.tick_params(axis="x", labelsize=13)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(left=False)
        ax.grid(axis="x", color=".9")
        ax.set_axisbelow(True)
    axes[-1].set_xlabel("Minutes after the origin time", fontsize=14.5)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[k]) for k in COLORS]
    fig.legend(handles, ["Waves are recorded", "Records reach the centers", "Download", "Calculate and draw"], ncol=4,
               loc="upper center", frameon=False, fontsize=13.5)
    fig.tight_layout(rect=(0, 0, 1, .955))
    fig.savefig(DATA / "timeline.png", dpi=90)
    plt.close(fig)


def number(x):
    return "<1" if x < .95 else f"{x:.0f}"


def minutes(x):
    return "under 1 min" if x < .95 else f"{x:.0f} min"


def summary(t):
    """The short table for the project page."""
    lines = ["| Result | Download | Calculate and draw | " + " | ".join("Ready, " + c[0] for c in CLASSES) + " |",
             "|---|---:|---:|" + "---:|" * 3]
    for product, _ in PRODUCTS:
        r = t[t["product"] == product].set_index("magnitude")
        # One entry for all magnitudes: lowest to highest of the three middle values.
        def across(column):
            low, high = r[column].min(), r[column].max()
            if high < 1.5:
                return minutes(high) if high < .95 else "about 1 min"
            return f"{max(1, round(low))}–{number(high)} min"
        lines.append(f"| **{product}** | {across('download')} | {across('calculate')} | "
                     + " | ".join(f"**{r.ready[c[0]]:.0f} min**" for c in CLASSES) + " |")
    return "\n".join(lines)


def details(t):
    lines = ["| Magnitude | Result | Waves recorded | + reach the centers | + download | + calculate and draw | = ready after |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for r in t.itertuples():
        span = f"{number(r.download)} ({number(r.download_low)}–{number(r.download_high)})" if r.download_high >= .95 else "<1"
        work = f"{number(r.calculate)} ({number(r.calculate_low)}–{number(r.calculate_high)})" if r.calculate_high >= .95 else "<1"
        lines.append(f"| {r.magnitude} | {r.product} | {r.waves:.0f} | {r.archive:.0f} | {span} | {work} | **{r.ready:.0f} min** |")
    return "\n".join(lines)


def centers():
    d = pd.read_csv(DATA / "delays.tsv", sep="\t", na_values="-")
    lines = ["| Data center | Stations asked | Sent data | Within 5 min | Within 10 min | Typical delay |", "|---|---:|---:|---:|---:|---:|"]
    for r in d.itertuples():
        typical = "–" if pd.isna(r.median_min) else "under 1 min" if r.median_min < 1 else f"{r.median_min:.0f} min"
        lines.append(f"| {r.center} | {r.asked} | {r.came} | {r.within_5} | {r.within_10} | {typical} |")
    return "\n".join(lines)


def main():
    t = measure()
    t.round(2).to_csv(DATA / "timeline.tsv", sep="\t", index=False)
    figure(t)
    u = pd.read_csv(DATA / "usgs.tsv", sep="\t", na_values="-")
    u = u[u.first_origin_min > 0]
    recent = u[u.event.str[:4].astype(int) >= 2024]
    n_down, n_calc = (int(t[t["product"] == PRODUCTS[0][0]][k].sum()) for k in ("n_download", "n_calculate"))
    page = f"""# Timing of results after the origin time

**The first rupture images can be ready about {t.ready.min():.0f} minutes after an earthquake. The W-phase magnitude follows, then the multi-CMT.** Most of the time is spent waiting for the waves, not computing.

![Timeline of each result for three magnitude ranges](after-origin/timeline.png)

{details(t)}

*Minutes. Middle value, and in brackets the range: for downloads the middle 80% of the earthquakes, for calculations the smallest and the largest.*

**These are sums of measured parts, for earthquakes of 2010 and later.** The program does not yet start by itself when an earthquake happens.

## What each result waits for

| Result | Waves it needs |
|---|---|
| BP, MUSIC and CS | P at 90° (13 min), plus the duration of the rupture: 100 s at M7.0, 150 s at M7.5, 180 s at M8.0, 250 s at M8.5 and 600 s at M9.0, plus 1 min. Images of an M9 are therefore ready several minutes later than those of an M8 |
| First W phase | The first 30 minutes. Fewer distant stations, so a less certain magnitude |
| W phase | The first 45 minutes |
| Multi-CMT | The first 90 minutes: the W phase and the first surface waves |

The USGS location starts everything. It came out {u.first_origin_min.median():.0f} minutes after the origin time (middle value of {len(u)} earthquakes since 2014), before the P waves are complete. The first USGS W-phase solution came out after {u.first_mww_min.median():.0f} minutes, and after {recent.first_mww_min.median():.0f} minutes since 2024.

## How the parts were measured

- **Download:** {n_down} earthquakes, downloaded again from nothing in December 2026. Together they asked 20 data centers. Time spent waiting for other earthquakes in the queue is left out. W-phase and multi-CMT records are one request to EarthScope for about 50 stations.
- **Calculate and draw:** {n_calc} earthquakes chosen at random. BP, MUSIC and CS used 8 processor cores, for all arrays, with all maps and movies. W phase and multi-CMT used one core. Green functions were on disk: a new depth adds 1 to 3 minutes.
- **Records reach the centers:** {ARCHIVE:.0f} minutes are allowed. The next table shows why.

## How quickly do seismograms reach the data centers?

On December 11, 2026, up to 40 stations per center were asked for their last 40 minutes.

{centers()}

Records that come later than this are missing from the first images. For the W phase, 57 of the 100 GSN+ stations were at EarthScope within 5 minutes, and 82 within 15.

[All measured times, by magnitude and result](after-origin/timeline.tsv) · [How long the calculations take](README.md)
"""
    (DATA.parent / "after-origin.md").write_text(page)
    front = REPO / "README.md"
    before, start, tail = front.read_text().partition("<!-- timing -->")
    _, end, after = tail.partition("<!-- /timing -->")
    if start and end:
        section = ("## Timing of results after the origin time\n\n" + summary(t)
                   + "\n\n*Middle values for earthquakes of 2010 and later, from measured parts. Waiting for the waves takes "
                     "most of the time. The program does not start by itself yet.* "
                     "[Every step, by magnitude](validation/timing/after-origin.md)")
        front.write_text(before + start + "\n\n" + section + "\n\n" + end + after)
    print(summary(t))


if __name__ == "__main__":
    main()
