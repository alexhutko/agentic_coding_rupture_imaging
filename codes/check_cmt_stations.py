"""Predict displacement at newly downloaded stations using the published tensors without refitting."""

import argparse
import csv
from pathlib import Path
import numpy as np

from cmt_inversion import Fit, Greens, KM, geometry, read_records, UNIT_MOMENT
from run_multi_cmt import catalog_event, settings, table


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test(event, record_file, greens, result):
    tag, periods, mode, *_ = settings(event)
    fitted = {r["field"]: r["value"] for r in rows(result / "settings.tsv")}
    mode = fitted["window"]
    d = read_records(record_file, event, periods, mode)
    original = rows(result / "stations.tsv")
    first = np.array([[float(r["latitude"]), float(r["longitude"])] for r in original])
    use = np.array(
        [
            i
            for i, site in enumerate(d.sites)
            if np.min(geometry(*site, first)[0]) * KM >= 2
        ],
        dtype=int,
    )
    if not len(use):
        raise ValueError(
            "No additional independent stations with three usable components"
        )
    fit = Fit(
        event,
        d,
        Greens(greens, periods, mode == "orbits"),
        use,
        step=32 if mode == "orbits" else 12,
    )
    src = rows(result / "centroids.tsv")
    output = []
    sites = []
    roles = {
        r["model"] for r in src if r["model"].startswith(("free_", "published", "GCMT"))
    }
    for name in sorted(roles):
        entries = [r for r in src if r["model"] == name]
        geometry_source = np.array(
            [
                [
                    float(r[k])
                    for k in (
                        "east_km",
                        "north_km",
                        "centroid_s",
                        "depth_km",
                        "half_duration_s",
                    )
                ]
                for r in entries
            ]
        )
        x = np.array(
            [
                [
                    float(r[k + "_Nm"]) / UNIT_MOMENT
                    for k in ("Mrr", "Mtt", "Mrt", "Mrp", "Mtp")
                ]
                for r in entries
            ]
        )
        values = fit.design(geometry_source) @ x.ravel()
        err = fit.y - values
        output.append([name, len(use), f"{err @ err / fit.norm:.6f}"])
        for i in use:
            take = fit.s == i
            sites.append(
                [
                    name,
                    d.ids[i],
                    *d.sites[i],
                    f"{d.snr[i]:.2f}",
                    f"{err[take] @ err[take] / (fit.y[take] @ fit.y[take]):.5f}",
                ]
            )
    table(result / "new_station_test.tsv", "model new_stations residual_energy", output)
    table(
        result / "new_station_predictions.tsv",
        "model FDSN_station latitude longitude signal_to_noise residual_energy",
        sites,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument("records", type=Path)
    p.add_argument("greens", type=Path)
    p.add_argument("result", type=Path)
    a = p.parse_args()
    test(catalog_event(a.event), a.records, a.greens, a.result)
