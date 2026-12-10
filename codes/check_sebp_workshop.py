#!/usr/bin/env python3
"""Reproduce the 141-station Maduo workshop fit and compare with the original Octave output."""

import argparse
import re
import subprocess
from tempfile import TemporaryDirectory
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from obspy import read
from scipy.io import loadmat, savemat

from check_music_reference import distance
from compare_imaging import write_table
from fit_sebp import fit
from sebp import COLUMNS, correct

AFTERSHOCKS = ("af04_M51", "af06_M52", "af08_M52")


def verticals(z, prefix):
    """One vertical per network and station, matched to the mainshock direct-P aperture."""
    result = {}
    for name in sorted(z.namelist()):
        if not name.startswith(prefix) or not name.endswith(".SAC"):
            continue
        tr = read(io.BytesIO(z.read(name)), headonly=True, format="SAC")[0]
        h = tr.stats
        if h.channel not in ("HHZ", "BHZ"):
            continue
        lat, lon = float(h.sac.stla), float(h.sac.stlo)
        if not 30 <= distance(34.6202641954, 98.3622588499, lat, lon) <= 90:
            continue
        site = h.network + "." + h.station
        if site not in result or (h.channel == "HHZ" and result[site][0].endswith("BHZ")):
            result[site] = (tr.id, lat, lon)
    return result


def run(src, reference, out, engine):
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(src / "AU_workshop.zip") as main, ZipFile(src / "Calibrate.zip") as after:
        definition = after.read("Calibrate/create_ca.m").decode()
        loc = {
            k: np.fromstring(
                re.search(k + r"\s*=\s*\[([^]]+)", definition).group(1).replace(";", " "), sep=" "
            )
            for k in ("lat_ca", "lat_ap", "lon_ca", "lon_ap")
        }
        for name in ("Ptimesdepth.mat", "phtime2d.m", "distance22.m", "get_dS_2Dplus.m"):
            (reference / name).write_bytes(main.read("AU_workshop/funcLib/libBP/" + name))
        primary = verticals(main, "AU_workshop/Data/")
        common = set(primary)
        for label in AFTERSHOCKS:
            common.intersection_update(verticals(after, "Calibrate/" + label + "/Data/"))
    roster = [primary[s] for s in sorted(common)]
    ng = len(roster)
    if ng != 141 or roster[24][0] != "AU.KORDA..BHZ":
        raise ValueError(
            "The workshop array and its timing reference differ from the pinned example"
        )
    savemat(
        reference / "observations.mat",
        dict(**loc, lat_sta=[r[1] for r in roster], lon_sta=[r[2] for r in roster]),
        oned_as="column",
    )
    # The authors' workshop fixes all three depths and uses station 25 (one-based).
    driver = """load observations.mat
    depths=7.607*ones(3,1);
    c=get_dS_2Dplus(lat_sta,lon_sta,mean(lat_ap),mean(lon_ap),7.607,lat_ca,lon_ca,depths,lat_ap,lon_ap,25);
    c0=c.dS0; cN=c.dSx; cE=c.dSy;
    save('-mat7-binary','coefficients.mat','c0','cN','cE');
    """
    (reference / "compare_workshop.m").write_text(driver)
    subprocess.run([engine, "--quiet", "compare_workshop.m"], cwd=reference, check=True)
    keys = ("event", "apparent_lat", "apparent_lon", "catalog_lat", "catalog_lon")
    events = [
        dict(zip(keys, r, strict=True))
        for r in zip(
            AFTERSHOCKS, loc["lat_ap"], loc["lon_ap"], loc["lat_ca"], loc["lon_ca"], strict=True
        )
    ]
    stations = [dict(station=s, latitude=y, longitude=x) for s, y, x in roster]
    write_table(out / "Maduo_stations.tsv", ("station", "latitude", "longitude"), roster)
    write_table(out / "Maduo_calibrators.tsv", keys, (r.values() for r in events))
    ref = primary["AU.KORDA"][0]
    center, coef, _, _ = fit(events, stations, 7.607, ref, mat=reference / "Ptimesdepth.mat")
    upstream = loadmat(reference / "coefficients.mat", simplify_cells=True)
    old = np.column_stack([upstream[key] for key in ("c0", "cN", "cE")])
    errors = np.max(np.abs(coef - old), axis=0)
    np.testing.assert_allclose(coef, old, atol=1e-9, rtol=0)
    write_table(
        out / "Maduo_SEBP.tsv",
        COLUMNS,
        (("Maduo", "AU", s, *center, *c) for (s, _, _), c in zip(roster, coef, strict=True)),
    )
    lat, lon = np.meshgrid(np.linspace(34, 35, 31), np.linspace(97, 100, 61), indexing="ij")
    y, x = lat.ravel(), lon.ravel()
    # Recompute the authors' corrected, reference-station-independent steering
    # delays directly from their three coefficient columns, independently of correct().
    north = 111.195 * (center[0] - y)
    east = 111.195 * (center[1] - x) * np.cos(np.radians((center[0] + y) / 2))
    ref_delays = -(old[:, 0] + north[:, None] * old[:, 1] + east[:, None] * old[:, 2])
    ref_delays -= ref_delays.mean(axis=1, keepdims=True)
    measured = correct(np.zeros_like(ref_delays), y, x, center, coef)
    maxerr = np.max(abs(measured - ref_delays))
    if maxerr > 1e-8:
        raise ValueError("Corrected steering delays differ from the workshop")
    write_table(
        out / "Maduo_parity.tsv",
        ("quantity", "value"),
        [
            ("stations", ng),
            ("calibrators", len(events)),
            ("reference_station", ref),
            ("depth_km", 7.607),
            ("tested_source_points", len(y)),
            *zip(
                ("max_offset_error_s", "max_north_error_s_per_km", "max_east_error_s_per_km"),
                errors,
            ),
            ("max_differential_delay_error_s", maxerr),
            ("independent_withheld_events", 0),
        ],
    )
    print(ng, ref, errors, maxerr)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument(
        "--engine", default="octave-cli", help="Octave executable, on PATH or an absolute filename"
    )
    a = p.parse_args()
    with TemporaryDirectory() as work:
        run(a.source, Path(work), a.out, a.engine)
