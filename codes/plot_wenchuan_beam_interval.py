"""Plot the Wenchuan sampling experiment and tabulate individual pulse shifts."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import bp_stack as bp
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def figure_files(fig, dest, name, caption):
    fig.savefig(dest / (name + ".pdf"), bbox_inches="tight", pad_inches=0.09)
    fig.savefig(dest / (name + ".png"), dpi=250, bbox_inches="tight", pad_inches=0.09)
    (dest / (name + ".txt")).write_text(caption + "\n")
    plt.close(fig)


def main(dest):
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.labelsize": 9,
            "font.family": "DejaVu Sans",
            "pdf.fonttype": 42,
            "axes.spines.top": True,
            "axes.spines.right": True,
        }
    )
    history = {}
    for r in read(dest / "Wenchuan_histories.tsv"):
        if r["stack"] == "root" and r["phase_s"] == "0":
            key = r["region"], int(r["stations"]), float(r["interval_s"])
            history.setdefault(key, []).append(
                [float(r[k]) for k in ("time_s", "peak_power", "latitude", "longitude")]
            )
    history = {k: np.array(v) for k, v in history.items()}
    summaries = read(dest / "Wenchuan_summary.tsv")
    pulses = read(dest / "Wenchuan_peaks.tsv")
    velocities = read(dest / "Wenchuan_joint_velocity.tsv")
    names = {"EU": "Europe", "AK": "Alaska"}
    colors = {399: "#3655a0", 100: "#00796d", 50: "#cb642a", 25: "#853c73"}
    rates = {0.08: ("#172529", "-"), 0.26: ("#027469", "--"), 1.0: ("#bd5728", ":")}
    fig, axes = plt.subplots(
        3, 2, figsize=(9.4, 8.2), layout="constrained", height_ratios=[1.0, 0.94, 1.12]
    )
    fig.suptitle(
        "M7.9 Wenchuan, China  ·  Sampling the regional P-wave beam",
        fontsize=15,
        weight="medium",
    )
    for col, (region, counts) in enumerate(
        (("EU", (399, 100, 50, 25)), ("AK", (100, 50, 25)))
    ):
        dense = counts[0]
        ax = axes[0, col]
        # A narrow dashed curve lets the black reference show through at
        # times where the two calculations give the same power.
        for step in (0.08, 0.26, 1.00):
            color, style = rates[step]
            t, p, _, _ = history[region, dense, step].T
            ax.plot(
                t,
                p / history[region, dense, 0.08][:, 1].max(),
                color=color,
                ls=style,
                lw=1.1 if step == 0.26 else 1.4,
                label=f"{step:.2f} s",
            )
        selected = [
            r
            for r in pulses
            if r["region"] == region
            and int(r["stations"]) == dense
            and r["stack"] == "root"
            and r["interval_s"] == "0.08"
            and r["phase_s"] == "0"
        ]
        for r in selected:
            t = float(r["control_time_s"])
            power = float(r["control_power_pct"]) / 100.0
            ax.plot(t, power, "o", ms=4, mfc="white", mec="#172529", mew=0.9)
            ax.annotate(
                f"{int(t)}",
                (t, power),
                xytext=(0, 5),
                textcoords="offset points",
                ha="center",
                fontsize=7.5,
                bbox={"fc": "white", "ec": "none", "pad": 0.15},
            )
        ax.set(
            xlim=(-2, 150),
            ylim=(0, 1.60),
            xlabel="Time after origin (s)",
            title=f"{names[region]}  ·  N stations = {dense}",
        )
        if col == 0:
            ax.set_ylabel("Relative peak beam power")
        ax.legend(loc="upper right", frameon=False, fontsize=8)

        ax = axes[1, col]
        ax.axhline(3, color=".45", ls="--", lw=0.8)
        for n in counts:
            s = sorted(
                (
                    r
                    for r in summaries
                    if r["region"] == region
                    and int(r["stations"]) == n
                    and r["stack"] == "root"
                    and r["phase_s"] == "0"
                    and 0.08 <= float(r["interval_s"]) <= 0.50
                ),
                key=lambda v: float(v["interval_s"]),
            )
            ax.plot(
                [float(r["interval_s"]) for r in s],
                [float(r["max_shift_km"]) for r in s],
                "-o",
                ms=2.9,
                lw=1.05,
                color=colors[n],
                label=str(n),
            )
        ax.set(
            xlim=(0.07, 0.51),
            ylim=(-0.3, 13.3),
            xticks=[0.08, 0.16, 0.24, 0.32, 0.40, 0.50],
            yticks=[0, 3, 6, 9, 12],
            xlabel="Stack sampling interval (s)",
            title="Largest displacement among matched peaks",
        )
        if col == 0:
            ax.set_ylabel("Peak displacement (km)")
        ax.legend(
            title="N stations",
            loc="upper left",
            ncol=2,
            frameon=False,
            fontsize=7.4,
            title_fontsize=7.7,
            columnspacing=0.8,
            handlelength=1.4,
        )

        ax = axes[2, col]
        for n, marker in ((dense, "o"), (25, "^")):
            row = next(
                r
                for r in velocities
                if r["region"] == region
                and int(r["station_target"]) == (400 if n == 399 else n)
                and r["stack"] == "root"
                and r["phase_s"] == "0"
                and r["interval_s"] == "0.26"
            )
            keep = np.array([int(v) for v in row["included_seconds"].split(",")])
            for step in (0.08, 0.26):
                t, _, lat, lon = history[region, n, step].T
                ii = np.isin(t, keep)
                e, north = bp.local_km(31.002, 103.322, lat[ii], lon[ii])
                z = (e + north) / np.sqrt(2.0)
                if step == 0.08:
                    ax.scatter(
                        t[ii],
                        z,
                        s=17,
                        facecolors="none",
                        edgecolors=colors[n],
                        marker=marker,
                        linewidths=0.7,
                        zorder=3,
                    )
                else:
                    ax.scatter(
                        t[ii],
                        z,
                        s=7,
                        c=colors[n],
                        marker=marker,
                        linewidths=0,
                        zorder=4,
                    )
                    xmax = keep.max()
                    ax.plot(
                        [0, xmax],
                        [0, xmax * float(row["trial_speed_km_s"])],
                        lw=0.9,
                        color=colors[n],
                        ls="-" if n == dense else "--",
                        label=f"{n} stations  ·  {float(row['trial_speed_km_s']):.2f} km/s",
                    )
        ax.set(
            xlim=(-2, 94),
            ylim=(-6, 251),
            xlabel="Time after origin (s)",
            title="Migration along the common rupture track",
        )
        if col == 0:
            ax.set_ylabel("Distance along N45°E (km)")
        ax.legend(loc="upper left", frameon=False, fontsize=8)
    caption = (
        "M7.9 Wenchuan, China, 12 May 2008. Regional 0.25–1 Hz signed second-root beams, "
        "2 km source grid and one-second maps. The upper panels show peak beam power "
        "at each second, divided by the 0.08 s run’s maximum for that array. Open circles "
        "and labels mark the control pulses (time after origin in seconds). The middle panels give the largest "
        "distance between matched peak locations for each station count. The dashed line is "
        "3 km. The lower panels project peak locations northeast from the epicenter on "
        "the same 14 seconds and locations shared by all seven station sets in both regions and "
        "both sampling intervals. Open symbols show 0.08 s and filled symbols 0.26 s. Lines "
        "are the through-origin fits for the densest and sparsest station sets at 0.26 s."
    )
    figure_files(fig, dest, "Wenchuan_beam_interval", caption)

    fig, axs = plt.subplots(1, 2, figsize=(9.3, 3.75), layout="constrained")
    fig.suptitle(
        "M7.9 Wenchuan, China  ·  Stations used in the sampling test", fontsize=14
    )
    coast = np.loadtxt(Path(__file__).resolve().parents[1] / "map_data/coast_110m.txt")
    for ax, (reg, (cy, cx), dense) in zip(
        axs, (("EU", (55, 15), 400), ("AK", (66, -137), 100))
    ):
        rows = read(dest / f"Wenchuan_{reg}_stations.tsv")
        lat, lon = [
            np.array([float(r[k]) for r in rows])
            for k in ("latitude_deg", "longitude_deg")
        ]
        x, y = bp.local_km(cy, cx, lat, lon)
        c_x, c_y = bp.local_km(cy, cx, coast[:, 1], coast[:, 0])
        far = np.hypot(c_x, c_y) > 7000
        ax.plot(
            np.where(far, np.nan, c_x), np.where(far, np.nan, c_y), c=".45", lw=0.48
        )
        for target, face, size in ((dense, "#a5b2bc", 14), (25, "#b94132", 25)):
            keep = [r[f"used_at_target_{target}"] == "1" for r in rows]
            ax.scatter(
                x[keep],
                y[keep],
                s=size,
                facecolors=face,
                marker="^",
                edgecolors="white",
                linewidths=0.25,
                label=f"N stations = {sum(keep)}",
            )
        half = 1.07 * max(np.ptp(x) / 2, np.ptp(y) / 2)
        ax.set(
            xlim=(0.5 * (max(x) + min(x)) - half, 0.5 * (max(x) + min(x)) + half),
            ylim=(min(y) - 0.13 * half, max(y) + 0.15 * half),
            aspect="equal",
            title=names[reg],
        )
        ax.set_xticks([])
        ax.set_yticks([])
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        left = x0 + 0.06 * (x1 - x0)
        bottom = y0 + 0.07 * (y1 - y0)
        ax.plot([left, left + 1000], [bottom, bottom], color=".15", lw=1.7)
        ax.annotate(
            "1,000 km",
            (left + 500, bottom),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            fontsize=7,
        )
        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, 0.0),
            ncol=2,
            frameon=False,
            fontsize=8,
            borderpad=0.3,
        )
    cap = (
        "M7.9 Wenchuan, China, 12 May 2008. Locations of vertical broadband stations in the "
        "European and Alaskan azimuthal windows, including stations in Greenland and Canada. "
        "Gray triangles show the densest selection tested in each region and red triangles the "
        "25-station selection. Each selection starts from all stations passing waveform quality "
        "checks. Maps use regional azimuthal equidistant projections. Coastlines from Natural Earth."
    )
    figure_files(fig, dest, "Wenchuan_beam_interval_stations", cap)

    for key, title in (("root", "Signed second-root"), ("lin", "Linear")):
        lines = [
            f"# Wenchuan · {title.lower()} beam peak shifts",
            "",
            (
                "Each row is a local maximum of the 0.08 s control. Trial columns give the change in time (s) "
                "and great-circle displacement (km) at the matched pulse on the full 2 km grid. "
                "Percentages use the strongest control pulse in that station set. A dagger marks a trial "
                "peak below the 5% threshold. A dash marks a missing local maximum. Locations and results "
                "for every interval and clock phase are in the [full peak table](Wenchuan_peaks.tsv)."
            ),
            "",
        ]
        for region, counts in (("EU", (399, 100, 50, 25)), ("AK", (100, 50, 25))):
            for n in counts:
                rr = [
                    r
                    for r in pulses
                    if r["region"] == region
                    and int(r["stations"]) == n
                    and r["stack"] == key
                    and r["phase_s"] == "0"
                ]
                lines += [
                    f"## {names[region]} · N stations = {n}",
                    "",
                    "| Control time (s) | Power (%) | Isolated lobe | 0.10 s | 0.20 s | 0.26 s | 0.40 s | 1.00 s |",
                    "|---:|---:|:---:|---:|---:|---:|---:|---:|",
                ]
                for t in sorted({int(r["control_time_s"]) for r in rr}):
                    same = {
                        float(r["interval_s"]): r
                        for r in rr
                        if int(r["control_time_s"]) == t
                    }
                    base = same[0.08]
                    cells = [
                        str(t),
                        f"{float(base['control_power_pct']):.1f}",
                        "yes" if base["control_isolated"] == "1" else "no",
                    ]
                    for step in (0.10, 0.20, 0.26, 0.40, 1.0):
                        r = same[step]
                        cells.append(
                            "—"
                            if r["shift_km"] == "NA"
                            else f"{int(r['dt_s']):+d} / {float(r['shift_km']):.1f}"
                            + ("†" if r["match"] != "matched" else "")
                        )
                    lines.append("| " + " | ".join(cells) + " |")
                lines.append("")
        (dest / f"Wenchuan_{key}_peak_shifts.md").write_text("\n".join(lines).rstrip() + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    main(p.parse_args().results)
