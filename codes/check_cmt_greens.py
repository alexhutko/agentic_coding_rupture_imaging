"""Compare the rotated basis with an independent QSSP run at four geographic stations."""

import argparse
import csv
from pathlib import Path
import tempfile
import numpy as np
from cmt_greens import compile_qssp, parameters, run_qssp
from cmt_inversion import (
    Greens,
    bandpass,
    geocentric,
    geometry,
    paths,
    sample_green,
    six,
)


def check(executable, root):
    sites = np.array([[42.1, 140.2], [-28.3, -173.1], [61.8, -45.4], [-29.25, -92.7]])
    lat, lon = 22.1, -123.4
    coords = list(zip(np.degrees(geocentric(sites[:, 0])), sites[:, 1]))
    x = np.array([1.8, -1.1, 0.5, -0.7, 1.3])
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        inp = parameters(25, False, six(x), coords, True, "direct")
        inp = inp.replace(
            " 0 0 25 -0.5 1", f" {np.degrees(geocentric(lat))} {lon} 25 -0.5 1"
        )
        t, enz = run_qssp(executable, Path(tmp), inp, "direct")
    green = Greens(root, (100, 450))
    d, t0, g = green.read(25)
    dt = t0[1] - t0[0]
    out = []
    for i in range(len(sites)):
        delta, az, baz = geometry(lat, lon, sites[i : i + 1])
        for k, ch in enumerate("ZNE"):
            tt = t[(t > 250) & (t < 4300)]
            a = sample_green(
                np.ascontiguousarray(g),
                (delta - d[0]) / (d[1] - d[0]),
                (tt - t0[0]) / dt,
                paths(az),
                baz,
                np.zeros(len(tt), int),
                np.full(len(tt), k),
            )
            pred = a @ x
            obs = bandpass(enz[i, [0, 2, 1][k]], dt, (100, 450))[(t > 250) & (t < 4300)]
            err = np.linalg.norm(obs - pred) / np.linalg.norm(obs)
            out.append(
                [
                    i + 1,
                    ch,
                    round(delta[0], 3),
                    round(np.degrees(az[0]) % 360, 2),
                    round(np.corrcoef(obs, pred)[0, 1], 7),
                    round(err, 6),
                ]
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("greens", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    rows = check((a.greens / "qssp").resolve(), a.greens)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            (
                "station",
                "component",
                "distance_deg",
                "azimuth_deg",
                "correlation",
                "relative_rms_error",
            )
        )
        w.writerows(rows)
    print(rows, flush=True)
    if min(row[-2] for row in rows) < 0.998 or max(row[-1] for row in rows) > 0.06:
        raise SystemExit(
            "Inspect the rotation, distance sampling and waveform residuals"
        )
