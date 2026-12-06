"""Re-examine the 53 seismograms used in the supplied Kaikōura Antarctic-array figure."""

from figure_titles import heading as figure_heading

from argparse import ArgumentParser
from pathlib import Path

import bp_stack as bp
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bp_align import check_first_arrivals


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    with bp.array_products(a.source, "ANT_az160") as z:
        d = {k: z[k] for k in ("tr_t0","tr_dt","tr_bb","used_shift","used_dist")}
    t0, dt = float(d["tr_t0"]), float(d["tr_dt"])
    tr = d["tr_bb"]
    old = d["used_shift"]
    ids = []
    for ln in (a.source / "stations_ANT_az160.txt").read_text().splitlines():
        if not ln.startswith("#") and ln.split()[15] == "1":
            ids.append(".".join(ln.split()[:2]))
    assert len(ids) == len(tr)
    new, keep, checks, onset = check_first_arrivals(
        tr, t0, dt, old, np.ones(len(old)), np.ones(len(old), bool)
    )
    with (a.out / "onset-check.tsv").open("w") as f:
        print(
            "station\tdistance_deg\told_shift_s\tnew_shift_s\tearly_residual_s\textended_residual_s\tearly_cc\textended_cc\tcc_margin\tused",
            file=f,
        )
        for i, name in enumerate(ids):
            print(
                name,
                "%.2f" % d["used_dist"][i],
                "%.3f" % old[i],
                "%.3f" % new[i] if keep[i] else "NA",
                *["%.3f" % v for v in checks[i]],
                int(keep[i]),
                sep="\t",
                file=f,
            )
    fig, axes = plt.subplots(
        1, 3, figsize=(9.0, 4.1), sharex=True, sharey=True, layout="constrained"
    )
    times = t0 + np.arange(tr.shape[1]) * dt
    x = np.arange(-5, 30, dt)
    for ax, sel, shift, title in zip(
        axes,
        [np.ones(len(old), bool), keep, ~keep],
        [old, new, old],
        ["Original MCCC", "First-arrival check passed", "First-arrival check failed"],
    ):
        for i in np.flatnonzero(sel):
            w = np.interp(x + shift[i], times, tr[i])
            den = np.max(abs(w))
            ax.plot(x, d["used_dist"][i] + 1.45 * w / den, color="0.20", lw=0.42)
        ax.axvline(onset, color="#a83b3b", lw=0.8, ls="--")
        ax.set_xlim(-5, 30)
        ax.set_xlabel("Time after predicted P, shifted (s)", fontsize=8)
        ax.set_title(title + "\nN stations = " + str(sel.sum()), fontsize=9)
    axes[0].set_ylabel("Epicentral distance (°)")
    figure_heading(fig,
        "Kaikōura, New Zealand  ·  13 November 2016  ·  0.02–2 Hz", fontsize=11
    )
    import bp_plots

    bp_plots.save_figure(
        fig,
        {"place": "Kaikōura, New Zealand"},
        a.out,
        "first_arrivals",
        "Figure 1. Kaikōura, New Zealand. Vertical 0.02–2 Hz seismograms from the original station set plotted at epicentral distance. All records are normalized by peak amplitude. Left: original static corrections. Center: retained records after checking two first-arrival windows. Right: excluded records on their original shifts. The dashed line marks the onset on the median array envelope.",
        True,
    )
    corrected = checks[keep, 0]
    print(
        "original stations",
        len(old),
        "retained",
        keep.sum(),
        "onset s",
        onset,
        "median, max absolute residual among retained",
        np.quantile(abs(corrected), [0.5, 1]) if len(corrected) else None,
    )


if __name__ == "__main__":
    main()
