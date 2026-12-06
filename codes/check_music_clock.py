"""Test MUSIC source time with a prescribed P pulse on the Tohoku station geometry."""

from figure_titles import heading as figure_heading

import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import bp_params
from bp_stack import bandpass, stack
from compare_imaging import write_table
from cs_figures import source_clock
from music import source_maps
from run_CS import read_case, spectra


def histories(data, delay, amplitude_scale=1.0):
    """Measure BP power and MUSIC coherence at the prescribed source grid point."""
    p = {
        **data,
        "trace": data["trace"] * amplitude_scale,
        "delay": delay[None, :],
        "mean": np.array([delay.mean()]),
        "valid": np.array([True]),
    }
    freq, _, _, observed = spectra(p)
    music, _ = source_maps(observed, freq, p["delay"], include_conventional=False)
    mu, _ = source_clock(music - len(freq), p)
    bp = stack(
        resample_poly(p["trace"], 5, 2, axis=1).astype("f4"),
        p["t0"],
        0.02,
        p["delay"].astype("f4"),
        np.zeros(len(delay)),
        np.ones(len(delay)),
        p["times"][0],
        p["times"][-1],
        0.26,
        1.0,
        bp_params.NROOT,
        p["width"],
        0,
        sampling="nearest",
        root_only=True,
    )["root"][0]
    return np.asarray(bp), np.asarray(mu[:, 0])


def run(project, cache, out):
    p = read_case(project, cache, "Tohoku", "NA_az040", "HF")
    stations = np.arange(0, len(p["stations"]), 3)
    time = p["t0"] + np.arange(p["trace"].shape[1]) * p["dt"]
    tiled = bandpass(
        np.random.default_rng(20110311).normal(size=(len(stations), len(time))),
        p["dt"],
        0.3,
        1.0,
        poles=2,
    )
    tiled /= tiled.std(axis=1, keepdims=True)
    p = dict(p, clock=np.arange(-25, 110, 1.0), times=np.arange(-10, 91, 1.0))
    rows = []
    samples = []
    for location, east, north in [("epicenter", 0, 0), ("off_epicenter", 80, 40)]:
        lati = p["ev"]["lat"] + north / 111.195
        loni = p["ev"]["lon"] + east / (111.195 * np.cos(np.deg2rad(p["ev"]["lat"])))
        k = np.argmin((p["glat"] - lati) ** 2 + (p["glon"] - loni) ** 2)
        delays = p["delay"][k, stations]
        t = time[None, :] - 30.0 - delays[:, None]
        pulse = np.exp(-0.5 * (t / 1.8) ** 2) * (
            np.cos(2 * np.pi * 0.55 * t) + 0.75 * np.cos(2 * np.pi * 0.82 * t)
        )
        trace = pulse + 0.12 * tiled
        for label, advance, scale in [
            ("known", 0, 1.0),
            ("12_s_later", 12, 1.0),
            ("sevenfold_amplitude", 0, 7.0),
        ]:
            # Shift both noise and signal in the translation test to keep SNR identical.
            w = np.roll(trace, round(advance / p["dt"]), axis=1).astype("f4")
            bp, mu = histories(dict(p, trace=w), delays, scale)
            masked = abs(p["times"] - (30 + advance)) <= 9
            for method, h in [("BP", bp), ("MUSIC", mu)]:
                maximum = np.argmax(np.where(masked, h, -np.inf))
                rows.append(
                    (
                        location,
                        label,
                        method,
                        30 + advance,
                        p["times"][maximum],
                        delays.mean(),
                        h[maximum],
                    )
                )
                samples.extend(
                    (location, label, method, t, v)
                    for t, v in zip(p["times"], h, strict=True)
                )
    out.mkdir(exist_ok=True, parents=True)
    write_table(
        out / "prescribed_pulse.tsv",
        (
            "source",
            "experiment",
            "method",
            "injected_s",
            "measured_s",
            "mean_differential_P_s",
            "peak",
        ),
        rows,
    )
    write_table(
        out / "pulse_curves.tsv",
        ("source", "experiment", "method", "source_s", "value"),
        samples,
    )


def timing_figure(out, suite):
    """Compare translated test pulses with the three measured Tohoku strength histories."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def records(path):
        with path.open() as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    sim = records(out / "pulse_curves.tsv")
    fig, axes = plt.subplots(2, 2, figsize=(9.4, 6.4))
    fig.subplots_adjust(
        left=0.09, right=0.98, top=0.84, bottom=0.18, wspace=0.16, hspace=0.48
    )
    colors = {"BP": "#9b4d19", "MUSIC": "#176b88", "CS": "#723e8a"}
    for j, source in enumerate(("epicenter", "off_epicenter")):
        ax = axes[0, j]
        for experiment, style in (("known", "-"), ("12_s_later", "--")):
            for method in ("BP", "MUSIC"):
                rr = [
                    r
                    for r in sim
                    if (r["source"], r["experiment"], r["method"])
                    == (source, experiment, method)
                ]
                times = np.array([float(r["source_s"]) for r in rr])
                power = np.array([float(r["value"]) for r in rr])
                ax.plot(times, power / power.max(), style, color=colors[method], lw=1.4)
        for t in [30, 42]:
            ax.axvline(t, color=".6", lw=0.65)
        ax.set(
            xlim=(18, 56),
            title=("Pulse at the epicenter", "Pulse at 80 km east, 40 km north")[j],
        )
    band_counts = {}
    for j, band in enumerate(("HF", "LF")):
        ax = axes[1, j]
        folder = suite / "Tohoku" / "NA_az040" / band
        band_counts[band] = len(records(folder / "stations.tsv"))
        rr = records(folder / "track.tsv")
        for method in ("BP", "MUSIC", "CS"):
            yy = [
                (float(r["source_s"]), float(r["relative_peak"]))
                for r in rr
                if r["method"] == method
            ]
            ax.plot(
                *zip(*yy),
                color=colors[method],
                lw=1.25,
                label=(f"BP (N={bp_params.NROOT})" if method == "BP" else method),
            )
        ax.axvspan(-10, 0, color=".93")
        ax.set(
            xlim=(-10, 175),
            title=f"North America (N={band_counts[band]})  ·  " + ("0.3–1 Hz", "0.1–0.2 Hz")[j],
        )
    for pair in axes:
        for ax in pair:
            ax.tick_params(labelsize=8)
            ax.grid(axis="y", lw=0.4, alpha=0.35)
            ax.set_xlabel("Time after origin (s)", fontsize=9)
        pair[0].set_ylabel("Relative peak strength", fontsize=9)
    figure_heading(fig, "2011-03-11 M9.1 Tohoku  ·  MUSIC source time and the first P", fontsize=15, y=0.985)
    fig.legend(
        *axes[1, 0].get_legend_handles_labels(),
        loc="upper center",
        ncol=3,
        bbox_to_anchor=(0.5, 0.94),
        frameon=False,
    )
    fig.text(
        0.055,
        0.041,
        f"Prescribed pulse on {len(range(0, band_counts['HF'], 3))} North American stations. Dashed lines delay the pulse and noise by 12 s. Vertical lines mark the prescribed times.\n"
        "Each observed curve is divided by its maximum after origin. Shading precedes origin. All three methods share the stations and P shifts in each band.",
        fontsize=8,
    )
    for ext in ("png", "pdf"):
        fig.savefig(out / ("Tohoku_MUSIC_timing." + ext), dpi=210)
    plt.close(fig)


def observed_peaks(project, cache, suite, out):
    """Compare P-wave SNR and interstation coherence at the early and late Tohoku maxima."""
    from cs_figures import METHODS, images

    output = []
    for label in ("HF", "LF"):
        p = read_case(project, cache, "Tohoku", "NA_az040", label)
        folder = suite / "Tohoku" / "NA_az040" / label
        cubes, _ = images(p, folder)
        by_method = dict(zip(METHODS, cubes, strict=True))
        with (folder / "track.tsv").open() as stream:
            measured = list(csv.DictReader(stream, delimiter="\t"))
        frequencies, _, _, values = spectra(p)
        time = p["t0"] + np.arange(p["trace"].shape[1]) * p["dt"]
        noise = (time >= -33) & (time <= -12)
        noise_rms = np.sqrt(np.mean(p["trace"][:, noise] ** 2, axis=1))
        for method in ("BP", "MUSIC", "CS"):
            field = by_method[method]
            # Select the post-origin maximum exactly as in the published images.
            flattened = field.reshape(len(p["times"]), -1)
            at, g = np.unravel_index(
                np.argmax(np.where(p["times"][:, None] >= 0, flattened, -np.inf)),
                flattened.shape,
            )
            source = p["times"][at]
            peak = max((row for row in measured if row["method"] == method and float(row["source_s"]) >= 0),
                       key=lambda row: float(row["relative_peak"]))
            if source != float(peak["source_s"]):
                raise ValueError(f"{label} {method}: reconstructed peak at {source:g} s differs from the published track at {peak['source_s']} s.")
            u = int(np.argmin(abs(p["clock"] - (source + p["mean"][g]))))
            center = p["clock"][u]
            wave = (time >= center - p["width"] / 2) & (time <= center + p["width"] / 2)
            snr = np.sqrt(np.mean(p["trace"][:, wave] ** 2, axis=1)) / noise_rms
            d = values[u][:, :, 0]
            phase = np.exp(-2j * np.pi * frequencies[:, None] * p["delay"][g][None, :])
            # Fraction of spectral energy along the unit-norm plane-wave
            # steering vector, evaluated in each Fourier bin at this grid cell.
            projection = abs((phase * d.conj()).sum(axis=1)) ** 2 / (
                d.shape[1] * np.sum(abs(d) ** 2, axis=1)
            )
            output.append(
                [
                    label,
                    *p["band"],
                    len(snr),
                    method,
                    source,
                    center,
                    p["glat"][g],
                    p["glon"][g],
                    *np.percentile(snr, [25, 50, 75]),
                    np.median(projection),
                ]
            )
    write_table(
        out / "Tohoku_observed_SNR.tsv",
        (
            "band",
            "low_Hz",
            "high_Hz",
            "stations",
            "peak_of",
            "source_s",
            "aligned_window_center_s",
            "lat",
            "lon",
            "rms_SNR_q25",
            "rms_SNR_median",
            "rms_SNR_q75",
            "median_projected_energy_fraction",
        ),
        output,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("project", "cache", "out"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--observed-suite", type=Path)
    a = parser.parse_args()
    if a.observed_suite:
        observed_peaks(a.project, a.cache, a.observed_suite, a.out)
    else:
        run(a.project, a.cache, a.out)
