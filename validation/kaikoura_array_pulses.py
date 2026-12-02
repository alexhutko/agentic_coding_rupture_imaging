"""Compare the early and late Kaikōura P-wave radiation seen by independent arrays."""

import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import numpy as np
import bp_plots


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    state = json.loads((a.event / "render-state.json").read_text())
    ev = state["ev"]
    a.output.mkdir(exist_ok=True, parents=True)
    curves = []
    table = []
    for arr in state["arrays"]:
        name = arr["name"]
        rows = np.loadtxt(a.event / ("peaks_" + name + ".txt"))
        rows = rows[len(rows) // 2 :]
        t, power = rows[:, 0], rows[:, 3] / rows[:, 3].max()
        row = dict(
            array=name,
            stations=arr["n_used"],
            band_Hz=f"{arr['fmin']:g}-{arr['fmax']:g}",
            first_highpass_Hz=arr.get("first_highpass_Hz", "--"),
            first_window_end_s=round(arr["first_window_end_s"], 2),
            first_stack_fraction=round(arr["first_fraction_achieved"], 3)
            if "first_fraction_achieved" in arr
            else "--",
            strongest_time_s=float(t[np.argmax(power)]),
        )
        for part, lo, hi in [("early", 10, 20), ("late", 60, 80)]:
            indices = np.flatnonzero((t >= lo) & (t <= hi))
            i = indices[np.argmax(power[indices])]
            row[part + "_time_s"] = int(t[i])
            row[part + "_relative_power"] = round(float(power[i]), 4)
        table.append(row)
        curves.append((arr, t, power))
    with (a.output / "Kaikoura_array_pulses.tsv").open("w") as f:
        w = csv.DictWriter(
            f, fieldnames=table[0].keys(), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(table)
    fig, axs = plt.subplots(len(curves), 1, sharex=True, figsize=(7.4, 6.9))
    fig.subplots_adjust(left=0.30, right=0.95, top=0.91, bottom=0.115, hspace=0.16)
    fig.suptitle(
        "Kaikōura, New Zealand  ·  13 November 2016\nPeak beam power at independent arrays",
        fontsize=12,
        y=0.985,
    )
    for ax, (r, t, y) in zip(axs, curves):
        ax.axvspan(10, 20, color="#e5d0b8", alpha=0.80, lw=0)
        ax.axvspan(60, 80, color="#d2d9e9", alpha=0.80, lw=0)
        ax.plot(t, y, color="#263946", lw=0.9)
        region = (
            r.get("region", bp_plots.array_name(r["name"]))
            .replace(" (azimuth ", " (")
            .replace("Global (GSN)", "Global GSN")
        )
        ax.text(
            -0.035,
            0.56,
            region + "\n" + f"N stations = {r['n_used']}",
            ha="right",
            va="center",
            transform=ax.transAxes,
            fontsize=8,
        )
        ax.set_xlim(-5, 120)
        ax.set_ylim(0, 1.05)
        ax.set_yticks([0, 1])
        ax.tick_params(labelsize=7, length=2)
        ax.spines[["top", "right"]].set_visible(False)
    axs[-1].set_xlabel("Time after origin (s)", fontsize=9)
    bp_plots.save_figure(
        fig,
        ev,
        a.output,
        "early_late_pulses",
        "Peak power of the signed second-root beam at each second, normalized by the maximum for that array. Regional P waves are filtered at 0.25–1 Hz and the global stack at 0.05–0.25 Hz. The shaded intervals, 10–20 and 60–80 s, bracket the early pulse and the pulse near 70 s reported by Hollingsworth et al. (2017). Regional arrays use disjoint station sets. GSN stations may also occur in the regional arrays.",
        True,
    )


if __name__ == "__main__":
    main()
