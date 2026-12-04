"""Draw cumulative API cost and active AI hours from the project response ledger."""

import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, STATE


def draw(ledger, out):
    days = sorted(ledger["daily"])
    groups = sorted(ledger["dollars_by_level"], key=ledger["dollars_by_level"].get, reverse=True)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "AI_effort.tsv").open("w") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("day_UTC", "reasoning", "speed", "active_hours", "estimated_USD", "responses"))
        for day in days:
            for group, value in sorted(ledger["daily"][day].items()):
                writer.writerow((day, *group.split("."), f"{value['hours']:.5f}",
                                 f"{value['dollars']:.4f}", value["responses"]))
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.6))
    fig.subplots_adjust(left=.085, right=.98, top=.78, bottom=.27, wspace=.36)
    colors = ("#174c68", "#a34b21", "#397653", "#715286", "#856e27", "#396780")
    for ax, field, label in zip(axes, ("dollars", "hours"), ("Estimated API cost (USD)", "Active AI time (hours)")):
        for i, group in enumerate(groups):
            y, running = [], 0.
            for day in days:
                running += ledger["daily"][day].get(group, {}).get(field, 0.)
                y.append(running)
            ax.plot(range(len(days)), y, marker="o", ms=3, linewidth=1.6, color=colors[i % len(colors)],
                    label=group.replace(".", " / "))
        ax.set_ylabel(label)
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_locator(MaxNLocator(5))
        every=max(1,(len(days)+4)//5)
        marks=sorted(set(range(0,len(days),every))|{len(days)-1})
        ax.set_xticks(marks,[days[i][5:] for i in marks],fontsize=8)
        ax.grid(axis="y", lw=.4, color=".83")
    fig.suptitle("Rupture imaging project  ·  AI effort and cost", fontweight="bold", y=.98)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(.5,.91),
               ncol=min(4,len(groups)), fontsize=8, frameon=False)
    fig.text(.084,.05,f"UTC date of response, through {days[-1]}. Cost uses logged tokens and the applicable service tier.\nActive time excludes time spent waiting for tools. Local CPU time is reported separately.",size=8)
    for ext in ("png", "pdf"):
        fig.savefig(out / ("AI_effort." + ext), dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger",type=Path,default=STATE/"ai-account.json")
    parser.add_argument("--out",type=Path,default=REPO/"paper")
    args=parser.parse_args()
    draw(json.loads(args.ledger.read_text()),args.out)
