"""Recover one and two known sources with the Wharton station geometry and pre-P noise."""

import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np
from cmt_inversion import Fit, Greens, UNIT_MOMENT, moment, read_records, solve_order
from run_multi_cmt import (
    catalog_event,
    dc_tensor,
    reference_sources,
    settings,
    subsample,
    table,
)


def check(records, greens, out):
    e = catalog_event("Wharton")
    tag, per, mode, duration, radius, z, _ = settings(e)
    d = read_records(records, e, per, mode)
    g = Greens(greens, per)
    template = Fit(e, d, g, np.arange(len(d.ids)), step=4)
    known = reference_sources(tag, template)
    # Use two different strike-slip mechanisms. Only locations, times and
    # durations are borrowed from the Wharton paper.
    x = np.array([dc_tensor(108, 80, -7) * 80, dc_tensor(23, 73, 174) * 37])
    rows = []
    for n in (1, 2):
        true = known[:n].copy()
        tensor = x[:n].copy()
        true[:, 4] = 20  # The blind search also trials this source duration.
        disp = np.zeros_like(d.zne)
        prediction = template.design(true) @ tensor.ravel() / template.w
        rng = np.random.default_rng(327)
        for s in range(len(d.ids)):
            for c in range(3):
                use = (template.s == s) & (template.c == c)
                it = np.rint((template.t[use] - d.time[0]) / 4).astype(int)
                noise = d.zne[s, c, (d.time >= d.p[s] - 450) & (d.time <= d.p[s] - 160)]
                noise = noise[np.isfinite(noise)]
                if len(noise) < 5:
                    raise ValueError("Missing pre-P noise")
                start = rng.integers(len(noise))
                # Reflect rather than join opposite ends of the pre-event record.
                series = np.r_[noise, noise[-2:0:-1]]
                added = series[(np.arange(len(it)) + start) % len(series)]
                disp[s, c, it] = prediction[use] + added
        synthetic = replace(d, zne=disp)
        fit = Fit(
            e, synthetic, g, subsample(np.flatnonzero(d.fold >= 2), d.az, 30), step=20
        )
        full = Fit(e, synthetic, g, np.flatnonzero(d.fold >= 2), step=12)
        test = Fit(e, synthetic, g, np.flatnonzero(d.fold == 0), step=12)
        one = solve_order(fit, 1, z, duration, radius, 20, True)
        two = solve_order(fit, 2, one, duration, radius, 20, True, one)
        for k, found in enumerate((one, two), 1):
            sol, _ = full.tensors(found)
            err = test.misfit(found, sol)
            for j, (s, w) in enumerate(zip(found, sol)):
                b = true[j] if k == n else None
                rows.append(
                    [
                        n,
                        k,
                        j + 1,
                        f"{s[0]:.2f}",
                        f"{s[1]:.2f}",
                        f"{s[2]:.2f}",
                        f"{moment(w):.5e}",
                        f"{err:.6f}",
                        f"{np.linalg.norm(s[:2] - b[:2]):.2f}" if b is not None else "NA",
                        f"{s[2] - b[2]:.2f}" if b is not None else "NA",
                    ]
                )
    table(
        out,
        "input_sources fitted_sources fitted_centroid east_km north_km time_s moment_Nm test_residual_energy location_error_km time_error_s",
        rows,
    )
    print(rows, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("records", type=Path)
    p.add_argument("greens", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    check(a.records, a.greens, a.out)
