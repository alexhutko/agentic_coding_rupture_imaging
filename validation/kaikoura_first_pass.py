"""Compare first-pass filters and 25% versus 50% stack-amplitude windows at Kaikōura."""

from argparse import ArgumentParser
from pathlib import Path
import sys, csv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from obspy import UTCDateTime
from scipy.signal import butter, sosfiltfilt
import matplotlib.pyplot as plt
import bp_data, bp_stack, bp_align, bp_plots, bp_params


def pair_residual(records, t0, dt, delays, pairs):
    # This band is disjoint from the 0.025–0.25 Hz first pass and lies
    # above the imaging band, so it supplies an independent diagnostic.
    from scipy.signal import correlate, correlation_lags

    axis = t0 + np.arange(records.shape[1]) * dt
    t = np.arange(round(4 / dt), round(13 / dt) + 1) * dt
    waves = np.array([np.interp(t + delays[i], axis, r) for i, r in enumerate(records)])
    result = {}
    for a, b in pairs:
        x = waves[a] - waves[a].mean()
        y = waves[b] - waves[b].mean()
        c = correlate(x, y) / max(np.linalg.norm(x) * np.linalg.norm(y), 1e-30)
        lag = correlation_lags(len(x), len(y))
        c = c[abs(lag) * dt <= 2.4]
        im, peak = bp_align.parabola_peak(c[None, :])
        result[a, b] = (float((im[0] - (len(c) - 1) / 2) * dt), float(peak[0]))
    return result


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("original_stations", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    table = [
        l.split()
        for l in a.original_stations.read_text().splitlines()
        if not l.startswith("#") and l.strip()
    ]
    table = [r for r in table if r[15] == "1"]
    sta = {
        key: np.array([r[k] for r in table])
        for k, key in enumerate(("net", "sta", "loc", "cha"))
    }
    sta["loc"] = np.where(sta["loc"] == "--", "", sta["loc"])
    for k, key in ((4, "lat"), (5, "lon"), (6, "dist"), (7, "az")):
        sta[key] = np.array([float(r[k]) for r in table])
    sta["client"] = np.array(["LOCAL"] * len(table))
    ev = dict(
        time=UTCDateTime("2016-11-13T11:02:56.34"),
        lat=-42.7373,
        lon=173.054,
        depth=15.11,
        mag=7.8,
        place="Kaikōura, New Zealand",
    )
    sta = bp_data.add_dist_az(sta, ev)
    d, tt = bp_stack.tt_table(ev["depth"], cache_dir=a.cache)
    sta["tt_p"] = np.interp(sta["dist"], d, tt)
    idx = np.arange(len(table))
    bands = {}
    for highpass in (0.05, 0.025):
        low, bp, broad, t0, dt, keep, *_ = bp_data.preprocess(
            sta, idx, ev, a.cache, 150, 0.25, 1.0, 2.0, first_band=(highpass, 0.25)
        )
        bands[highpass] = low
    verify = sosfiltfilt(
        butter(3, [1.05, 1.7], btype="bandpass", fs=1 / dt, output="sos"), broad, axis=1
    )
    candidates = [
        (i, j)
        for i in idx
        for j in range(i)
        if bp_stack.dist_az(sta["lat"][i], sta["lon"][i], sta["lat"][j], sta["lon"][j])[
            0
        ]
        <= 8.0
    ]
    base = bp_params.event_parameters(ev)
    base.update(ccmin=0.55, fmin=0.25, fmax=1.0)
    tests = [
        ("original", 0.05, 5.0, None),
        ("lower corner", 0.025, 5.0, None),
        ("wider lag", 0.025, 7.5, None),
        ("25% window", 0.025, 7.5, 0.25),
        ("50% window", 0.025, 7.5, 0.5),
    ]
    records = []
    experiments = []
    for name, h, lag, frac in tests:
        par = dict(base, xc_maxlag=lag)
        initial, window = bp_align.coarse_alignment(
            bands[h],
            bp,
            t0,
            dt,
            keep,
            par,
            refine=False,
            fraction=frac,
            signal_end=150.0,
        )
        predicted, clean, residual, onset = bp_align.check_first_arrivals(
            broad, t0, dt, initial["shift"], initial["pol"], initial["keep"]
        )
        pair = pair_residual(verify, t0, dt, initial["shift"], candidates)
        experiments.append(
            dict(
                label=name,
                h=h,
                lag=lag,
                frac=frac,
                initial=initial,
                w=window,
                after=predicted,
                clean=clean,
                checks=residual,
                onset=onset,
                pairs=pair,
            )
        )
    # Compare precisely the same pairs at every setting. Both stations
    # must pass the low-band MCCC at every setting. A recognizable pulse
    # (CC >=0.65) is required in every independent-band measurement.
    common = [
        (i, j)
        for i, j in candidates
        if all(
            e["initial"]["keep"][i]
            and e["initial"]["keep"][j]
            and e["pairs"][i, j][1] >= 0.65
            for e in experiments
        )
    ]
    with (
        (a.out / "first-pass-settings.tsv").open("w") as f,
        (a.out / "first-pass-stations.tsv").open("w") as g,
    ):
        print(
            "setting\thighpass_Hz\tlowpass_Hz\tmax_lag_s\ttarget\ttarget_met\tfirst_50pct_crossing_s\twindow_start_s\twindow_end_s\tachieved_fraction\tstation_count_low_band\tstation_count_after_broadband\tcommon_pairs\tmedian_independent_pair_residual_s\tp90_independent_pair_residual_s",
            file=f,
        )
        print(
            "setting\tstation\tlow_band_shift_s\tlow_band_cc\tpassed_low_band\tpassed_broadband\tresidual_early_s\tresidual_extended_s",
            file=g,
        )
        for e in experiments:
            w = e["w"]
            v = np.array([abs(e["pairs"][pair][0]) for pair in common])
            stats = np.quantile(v, [0.5, 0.9]) if len(v) else [np.nan, np.nan]
            print(
                e["label"],
                e["h"],
                0.25,
                e["lag"],
                e["frac"] or "fixed",
                int(w["passed"]),
                round(
                    float(
                        w["time"][
                            np.flatnonzero((w["time"] >= 0) & (abs(w["stack"]) >= 0.5))[
                                0
                            ]
                        ]
                    ),
                    2,
                ),
                round(w["start_s"], 2),
                round(w["end_s"], 2),
                round(w["fraction_achieved"], 4),
                int(e["initial"]["keep"].sum()),
                int(e["clean"].sum()),
                len(common),
                *[round(x, 4) for x in stats],
                sep="\t",
                file=f,
            )
            for i in idx:
                print(
                    e["label"],
                    bp_data.station_id(sta, i),
                    "%.4f" % e["initial"]["shift"][i],
                    "%.4f" % e["initial"]["cc_lo"][i],
                    int(e["initial"]["keep"][i]),
                    int(e["clean"][i]),
                    *["%.4f" % z for z in e["checks"][i, :2]],
                    sep="\t",
                    file=g,
                )
    with (a.out / "first-pass-pairs.tsv").open("w") as f:
        print("station_a\tstation_b\tsetting\tresidual_s\tcc", file=f)
        for i, j in common:
            for e in experiments:
                print(
                    bp_data.station_id(sta, i),
                    bp_data.station_id(sta, j),
                    e["label"],
                    *["%.4f" % v for v in e["pairs"][i, j]],
                    sep="\t",
                    file=f,
                )
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 5.8))
    fig.subplots_adjust(
        left=0.1, right=0.98, bottom=0.09, top=0.85, wspace=0.3, hspace=0.55
    )
    fig.suptitle(
        "Kaikōura, New Zealand  ·  13 November 2016\nAntarctica and southern South America  ·  lower-frequency first-pass test",
        y=0.987,
        fontsize=11,
    )
    for ax, e in zip(axes[0], experiments[-2:]):
        w = e["w"]
        t = w["time"]
        ax.plot(t, w["stack"], color="k", lw=0.85)
        ax.axvspan(w["start_s"], w["end_s"], color="#74b7a1", alpha=0.28)
        for sign in (-1, 1):
            ax.axhline(sign * e["frac"], lw=0.65, ls="--", color="#9f3d40")
        ax.set(
            xlim=(-5, 35),
            ylim=(-1.08, 1.08),
            xlabel="Time after predicted P (s)",
            ylabel="Normalized stack amplitude",
        )
        ax.set_title(
            e["label"]
            + (" · ends" if w["passed"] else " · target missed")
            + " at %.1f s" % w["end_s"],
            loc="left",
            fontsize=9,
        )
    # Plot a specific Chilean and Antarctic record chosen before running
    # the comparisons, to expose the different paths and arrival shapes.
    for ax, st_id in zip(axes[1], ("C1.LL01", "IU.QSPA")):
        i = next(i for i in idx if ".".join(table[i][:2]) == st_id)
        tt = np.arange(-5, 30, dt)
        orig = t0 + np.arange(broad.shape[1]) * dt
        for e, col, style in zip(
            (experiments[0], experiments[-2], experiments[-1]),
            (".15", "#147aa5", "#b45129"),
            ("-", "-", "--"),
        ):
            y = np.interp(tt + e["initial"]["shift"][i], orig, broad[i])
            ax.plot(tt, y / max(abs(y)), lw=0.85, ls=style, color=col, label=e["label"])
        ax.set(
            xlim=(-5, 30),
            xlabel="Time after predicted P, MCCC shifted (s)",
            ylabel="Normalized amplitude",
        )
        ax.set_title(st_id + " · 0.02–2 Hz", loc="left", fontsize=9)
        ax.legend(fontsize=6, frameon=False)
    bp_plots.save_figure(
        fig,
        ev,
        a.out,
        "first_pass_windows",
        "Upper panels show the signed low-frequency stack after MCCC, normalized by its largest absolute amplitude from predicted P to +150 s. Shading marks the correlation window. Dashed lines mark the required fraction. The first 50% crossing is at +68.56 s. Lower panels show broadband P at LL01 in Chile and QSPA at the South Pole after each correction. Traces are normalized by peak amplitude. The regional imaging band is 0.25–1 Hz.",
        True,
    )


if __name__ == "__main__":
    main()
