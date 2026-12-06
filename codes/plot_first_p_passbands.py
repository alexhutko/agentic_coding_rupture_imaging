"""Compare the same P arrivals in two passbands on the Wharton and Wenchuan arrays."""

from figure_titles import heading as figure_heading

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from compare_imaging import write_table
from p_wave_sections import correlation_comb
from run_CS import read_case


def plot(project, cache, out):
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 6.9))
    fig.subplots_adjust(
        left=0.10, right=0.92, top=0.88, bottom=0.14, hspace=0.40, wspace=0.26
    )
    summary = []
    for i, (name, array, region) in enumerate(
        [("Wharton", "AU_az120", "Australia"), ("Wenchuan", "AK_az020", "Alaska")]
    ):
        cases = [
            read_case(project, cache, name, array, b) for b in ("published-HF", "HF")
        ]
        ids = [{r["station"]: j for j, r in enumerate(p["stations"])} for p in cases]
        common = sorted(set(ids[0]) & set(ids[1]))
        sample = correlation_comb(
            np.array(
                [float(cases[1]["stations"][ids[1][s]]["first_P_CCC"]) for s in common]
            ),
            7,
        )
        for ax, p, lookup in zip(axes[i], cases, ids, strict=True):
            t = p["t0"] + p["dt"] * np.arange(p["trace"].shape[1])
            keep = (t >= -10) & (t <= 30)
            lags = p["selection_window"]
            ax.axvspan(*lags, color=".93")
            ax.axvline(0, lw=0.6, color=".58")
            for rank, k in enumerate(sample):
                sid = common[k]
                j = lookup[sid]
                y = p["trace"][j, keep]
                ax.plot(
                    t[keep],
                    rank + 0.80 * y / max(abs(y).max(), 1.0e-30),
                    color=".13",
                    lw=0.64,
                )
                ax.text(
                    1.005,
                    rank,
                    f"{float(p['stations'][j]['first_P_CCC']):.2f}",
                    transform=ax.get_yaxis_transform(),
                    fontsize=7,
                    va="center",
                )
            # Stack all accepted records for this band, using the same peak normalization as the displayed traces.
            accepted = p["trace"][:, keep]
            normalized = accepted / np.maximum(np.abs(accepted).max(axis=1, keepdims=True), 1e-30)
            ax.plot(t[keep], -1 + 0.8 * normalized.mean(axis=0), color=".08", lw=1.55)
            cc = np.array([float(r["first_P_CCC"]) for r in p["stations"]])
            snr = np.array([float(r["peak_SNR"]) for r in p["stations"]])
            summary.append(
                (
                    name,
                    array,
                    *p["band"],
                    len(cc),
                    np.median(cc),
                    np.median(snr),
                    len(common),
                )
            )
            ax.set(
                yticks=range(-1, len(sample)),
                yticklabels=["Stack"] + [common[k].split(".")[1] for k in sample],
                xlim=(-10, 30),
                ylim=(-1.95, len(sample)),
                xlabel="Time from aligned P (s)",
            )
            ax.set_title(
                f"{str(p['ev']['time'])[:10]}  M{p['ev']['mag']:.1f} {name}\n"
                f"{region} (N={len(cc)})  ·  {p['band'][0]:g}–{p['band'][1]:g} Hz",
                fontsize=9,
            )
            ax.tick_params(labelsize=8)
    figure_heading(fig, "Frequency dependence of first-P coherence", fontsize=15, y=0.97)
    fig.text(
        0.06,
        0.036,
        "Both bands show the same seven stations, ordered by their lower-band CCC. Numbers give CCC with the other stations’ stack.\n"
        "Shading marks the MCCC window in each band. Traces are normalized by peak amplitude. The bold stack averages all accepted traces in that band.",
        fontsize=8,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("Wharton_Wenchuan_P_passbands." + ext), dpi=210)
    plt.close(fig)
    write_table(
        out / "passbands.tsv",
        (
            "event",
            "array",
            "low_Hz",
            "high_Hz",
            "accepted",
            "median_CCC",
            "median_peak_SNR",
            "common_stations",
        ),
        summary,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("project", "cache", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    a = parser.parse_args()
    plot(a.project, a.cache, a.out)
