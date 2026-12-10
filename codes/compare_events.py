#!/usr/bin/env python3
"""
compare_events.py - compare the backprojection results of all events run so far.

What it does
    Reads results/bp_catalog.csv (one line per event, array and stacking
    root, appended by run_BP.py) and plots duration, rupture length and
    rupture speed against magnitude, one symbol per event and array.

Usage
    ./compare_events.py                   (uses results/bp_catalog.csv)
    ./compare_events.py -catalog FILE -nroot 2 -out FILE.png

Inputs:   the catalog file.  If an event/array/root was run several times,
          the last line is used.
Outputs:  one PNG figure (default results/compare_events.png) and a
          printed table.

Assumptions and warnings
    Values of events flagged "not resolved" are blank in the catalog and
    are not plotted in the length and speed panels; their durations are
    plotted as open symbols.  The gray curve in the duration panel is the
    rule of thumb used by the code for scaling (bp_params.rupture_duration,
    shallow events), NOT a fit and not a reference result.
"""

from figure_titles import heading as figure_heading

import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
# matplotlib keeps a font cache; keep it inside the project.
os.environ.setdefault("MPLCONFIGDIR", os.path.join(HERE, "data_cache", "mpl"))
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

# Start again with the project's own Python if this one lacks the packages.
try:
    import numpy as np
    import matplotlib  # noqa: F401
except ImportError:
    venv_python = os.path.join(HERE, ".venv", "bin", "python")
    if os.path.exists(venv_python) and not sys.prefix.startswith(
        os.path.join(HERE, ".venv")
    ):
        os.execv(venv_python, [venv_python] + sys.argv)
    raise

import argparse  # noqa: E402
import csv  # noqa: E402

import bp_params  # noqa: E402


def main():
    p = argparse.ArgumentParser(
        description="Compare backprojection results of several events."
    )
    p.add_argument(
        "-catalog",
        default=os.path.join(HERE, "..", "results", "backprojection", "bp_catalog.csv"),
    )
    p.add_argument(
        "-nroot",
        type=int,
        default=bp_params.NROOT,
        help="stacking root to show (1 = linear)",
    )
    p.add_argument(
        "-out",
        default=os.path.join(
            HERE, "..", "results", "backprojection", "compare_events.png"
        ),
    )
    args = p.parse_args()

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Read the catalog; a later line replaces an earlier one for the same
    # event, array and root.
    rows = {}
    with open(args.catalog) as f:
        for row in csv.DictReader(f):
            if int(row["nroot"]) == args.nroot:
                rows[(row["id"], row["array"])] = row
    if len(rows) == 0:
        raise SystemExit("No lines with nroot = %d in %s" % (args.nroot, args.catalog))

    print(
        "%-22s %-12s %4s %5s %7s %7s %7s %6s %5s %8s"
        % (
            "event",
            "array",
            "mag",
            "nsta",
            "dur25",
            "length",
            "speed",
            "unilat",
            "grade",
            "resolved",
        )
    )
    for key in sorted(rows):
        r = rows[key]
        print(
            "%-22s %-12s %4s %5s %7s %7s %7s %6s %5s %8s"
            % (
                r["id"][:22],
                r["array"],
                r["mag"],
                r["n_sta"],
                r["duration_25"],
                r["length"],
                r["speed"],
                r["unilateral_pct"],
                r["grade"],
                "yes" if r["resolved"] == "1" else "NO",
            )
        )

    # One color per event (fixed order of first appearance), one marker per kind of array.
    events = []
    for key in rows:
        if key[0] not in events:
            events.append(key[0])
    colors = [
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#d62728",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#7f7f7f",
    ]
    plt.rcParams.update(
        {
            "font.size": bp_params.FONT_SIZE,
            "legend.fontsize": 6.5,
            "legend.frameon": False,
        }
    )
    fig, axes = plt.subplots(1, 3, figsize=(7.5, 3.3))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.86, wspace=0.33)
    panels = [
        ("duration_25", "Duration at the 25% level (s)"),
        ("length", "Rupture length (km)"),
        ("speed", "Rupture speed (km/s)"),
    ]
    for ax, (column, label) in zip(axes, panels):
        for key in sorted(rows):
            r = rows[key]
            value = float(r[column])
            if value != value:
                continue  # blank (not resolved or not measured)
            marker = (
                "s"
                if r["array"].startswith("GLOBAL")
                else ("D" if r["array"] == "COMBINED" else "o")
            )
            color = colors[events.index(key[0]) % len(colors)]
            resolved = r["resolved"] == "1"
            ax.plot(
                float(r["mag"]),
                value,
                marker=marker,
                ms=5,
                mec=color,
                mew=1.0,
                mfc=color if resolved else "none",
                ls="",
            )
        ax.set_xlabel("Magnitude")
        ax.set_ylabel(label)
        ax.grid(True, color="0.9", lw=0.4)
    mags = np.linspace(6.5, 9.3, 50)
    axes[0].plot(
        mags,
        [bp_params.rupture_duration(m, 0.0) for m in mags],
        color="0.6",
        lw=0.8,
        zorder=1,
    )
    axes[0].set_yscale("log")
    for k, name in enumerate(events):
        axes[2].plot(
            [], [], marker="o", ls="", ms=5, color=colors[k % len(colors)], label=name
        )
    axes[2].legend(loc="best")
    figure_heading(fig,
        ", ".join(events)
        + "\nBackprojection results, stacking root N = %d.  Circle: regional array; square: global "
        "low band; diamond: combined.\nOpen symbol: source not resolved.  Gray curve: scaling rule "
        "of thumb used by the code (not a fit)." % args.nroot,
        fontsize=7,
    )
    if len(events) <= 6:
        prefix = "_".join(str(v) for v in events)
        args.out = os.path.join(
            os.path.dirname(args.out), prefix + "_" + os.path.basename(args.out)
        )
    fig.savefig(args.out, dpi=bp_params.FIG_DPI)
    print("Figure written: %s" % args.out)


if __name__ == "__main__":
    main()
