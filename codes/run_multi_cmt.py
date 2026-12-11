"""Describe a large earthquake with one to five moment tensors (cmt_sources.py), and save the result.

Records: the GSN+ stations, 90 minutes from the origin time. The W phase uses the
same stations, so a record is requested only once.
"""

import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import time

import numpy as np

import cmt_sources
from cmt_greens import QSSP_REVISION, compile_qssp
from cmt_inversion import KM, UNIT_MOMENT, moment, six
from cmt_records import prepare
from run_rupture_imaging import catalog_event

NAMES = {
    "sumatra": "official20041226005853450_30",
    "wharton": "official20120411083836720_20",
    "kaikoura": "us1000778i",
    "kaikōura": "us1000778i",
    "gorkha": "us20002926",
    "wenchuan": "usp000g650",
    "illapel": "us20003k7a",
    "tohoku": "official20110311054624120_30",
    "maule": "official20100227063411530_30",
}


def reference_event(query):
    """A catalog earthquake by name or ID. Eight well-known ones have a short name."""
    return catalog_event(NAMES.get(str(query).casefold(), query))


def table(file, fields, rows):
    with file.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def source_checkout(folder):
    """Download the published QSSP revision once. Building needs git and gfortran."""
    folder = Path(folder)
    from federated import exclusive

    with exclusive(folder.parent / (folder.name + ".checkout.lock")):
        if not (folder / ".git").is_dir():
            folder.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
                path = Path(tmp) / "qssp2017"
                subprocess.run(
                    [
                        "git",
                        "clone",
                        "--quiet",
                        "https://github.com/pyrocko/fomosto-qssp2017.git",
                        str(path),
                    ],
                    check=True,
                )
                subprocess.run(
                    ["git", "-C", str(path), "checkout", "--quiet", QSSP_REVISION],
                    check=True,
                )
                path.rename(folder)
    rev = subprocess.check_output(
        ["git", "-C", str(folder), "rev-parse", "HEAD"], text=True
    ).strip()
    if rev != QSSP_REVISION:
        raise ValueError("The QSSP checkout differs from the documented revision")
    return folder


def coordinates(event, east, north):
    lat = float(event["lat"]) + north / KM
    return lat, float(event["lon"]) + east / (KM * np.cos(np.radians((float(event["lat"]) + lat) / 2)))


def global_cmt(event, file):
    """The Global CMT solution, for comparison only. It is never used in the search."""
    if not file or not Path(file).is_file():
        return None
    with Path(file).open() as f:
        row = next((r for r in csv.DictReader(f, delimiter="\t") if r["event_id"] == event["id"]), None)
    if row is None:
        return None
    lat, lon = float(row["latitude"]), float(row["longitude"])
    north = (lat - float(event["lat"])) * KM
    away = (lon - float(event["lon"]) + 180) % 360 - 180
    east = away * KM * np.cos(np.radians((float(event["lat"]) + lat) / 2))
    return dict(east=east, north=north, time=float(row["centroid_s"]),
                mw=(2 / 3) * (np.log10(float(row["moment_Nm"])) - 9.1))


def write_tables(out, event, records, models, best, facts, known):
    """Everything needed to redraw the figures and to judge the solution."""
    model, half = models[best], cmt_sources.halves(records.az)
    table(
        out / "stations.tsv",
        "FDSN_station latitude longitude distance_deg azimuth_deg P_s end_s signal_to_noise half",
        [[n, *xy, f"{d:.2f}", f"{a:.2f}", f"{p:.1f}", f"{stop:.0f}", f"{sn:.2f}", h + 1]
         for n, xy, d, a, p, stop, sn, h in zip(records.ids, records.sites, records.delta, records.az,
                                                records.p, records.ends, records.snr, half)],
    )
    table(
        out / "models.tsv",
        "model sources fit_all_stations fit_left_out_stations largest_move_km smallest_share moment_sum_over_net Mw",
        [[name, m.count, f"{m.all.fit:.4f}", f"{m.left_out:.4f}", f"{m.moved:.1f}", f"{m.all.shares.min():.3f}",
          f"{m.cancel:.3f}", f"{cmt_sources.ws.magnitude(m.all.tensors):.3f}"] for name, m in models.items()],
    )
    rows = []
    for name, m in models.items():
        for j, (s, x, share) in enumerate(zip(m.all.sources, m.all.tensors, m.all.shares), 1):
            lat, lon = coordinates(event, *s[:2])
            rows.append([name, j, f"{lat:.4f}", f"{lon:.4f}", f"{s[0]:.1f}", f"{s[1]:.1f}", f"{s[2]:.1f}",
                         f"{s[3]:g}", f"{s[4]:g}", f"{share:.3f}", f"{float(moment(x)):.4e}",
                         *[f"{v:.4e}" for v in six(x) * UNIT_MOMENT]])
    table(
        out / "centroids.tsv",
        "model source latitude longitude east_km north_km centroid_s depth_km half_duration_s share scalar_moment_Nm"
        " Mrr_Nm Mtt_Nm Mpp_Nm Mrt_Nm Mrp_Nm Mtp_Nm",
        rows,
    )
    a, b = (h.sources for h in model.halves)
    table(
        out / "station_sensitivity.tsv",
        "source half_1_east_km half_1_north_km half_1_s half_2_east_km half_2_north_km half_2_s shift_km",
        [[j, *[f"{v:.1f}" for v in (*p[:3], *q[:3])], f"{d:.1f}"]
         for j, (p, q, d) in enumerate(zip(a, b, model.moves), 1)],
    )
    from cmt_figures import moment_curves

    t, _, rates = moment_curves(model.all.sources, model.all.tensors)
    table(
        out / "moment_rate.tsv",
        "time_after_origin_s " + " ".join(f"centroid_{j + 1}_Nm_s" for j in range(model.count)) + " sum_Nm_s",
        [[ti, *[f"{v:.5e}" for v in r], f"{r.sum():.5e}"] for ti, r in zip(t, rates.T)],
    )
    mw = cmt_sources.ws.magnitude(model.all.tensors)
    settings = dict(
        event=event["event_name"], catalog_id=event["id"], origin_utc=event["utc"], origin_latitude=event["lat"],
        origin_longitude=event["lon"], magnitude=event["mag"], Mw=f"{mw:.2f}", grade=facts["grade"],
        letters_lost_for="; ".join(facts["reasons"]) or "-", preferred=best, sources=model.count,
        first_pass_Mw=f"{facts['first_mw']:.2f}", period_short_s=facts["periods"][0],
        period_long_s=facts["periods"][1], minutes_of_records=cmt_sources.MINUTES, depth_km=f"{facts['depth']:g}",
        most_sources_tried=facts["most"], allowed_move_km=f"{facts['limit']:g}", largest_move_km=f"{model.moved:.0f}",
        fit_left_out_stations=f"{model.left_out:.3f}", stations=len(records.ids), azimuth_gap_deg=f"{facts['gap']:.0f}",
    )
    if known:
        share = model.all.shares
        center = share @ model.all.sources[:, :2]
        settings["km_from_Global_CMT"] = f"{np.hypot(center[0] - known['east'], center[1] - known['north']):.0f}"
        settings["Mw_minus_Global_CMT"] = f"{mw - known['mw']:.2f}"
    table(out / "settings.tsv", "field value", settings.items())
    return settings


def run(event, record_file, greens, out, most=None, full=True, movie=True, reference=None, cpus=1):
    """Find the sources from prepared displacement records. Write tables, figures and a movie."""
    if most is not None and most < 1:
        raise ValueError("The largest number of sources must be at least one")
    started = time.monotonic()
    records, green, models, best, facts = cmt_sources.solve(event, record_file, greens, most, full, cpus)
    seconds = time.monotonic() - started
    out.mkdir(parents=True, exist_ok=True)
    known = global_cmt(event, reference)
    settings = write_tables(out, event, records, models, best, facts, known)
    from cmt_figures import render

    render(out, event, records, green, models, best, facts, settings, known, movie)
    print(f"{event['event_name']}  {models[best].count} source(s)  Mw {settings['Mw']}  grade {facts['grade']}"
          f"  {len(records.ids)} stations  {seconds:.0f} s", flush=True)
    return out


def execute(event, work, out, preset="full", max_sources=None, movie=True, offline=False, greens=None,
            record_file=None, cpus=1):
    """Download the records if needed, prepare the Green functions, and run."""
    from run_rupture_imaging import distributed_file
    from gsn_plus import request_once

    work, name = Path(work), event["event_name"]
    if float(event["mag"]) < cmt_sources.LEAST_MAGNITUDE:
        print(f"Below M{cmt_sources.LEAST_MAGNITUDE:g}, use --method wphase. "
              "Several sources are seldom resolved there.", flush=True)
    if record_file is not None and not record_file.is_file():
        raise FileNotFoundError(f"Displacement file does not exist: {record_file}")
    if record_file is None:
        raw = work / "data/wphase-gsn" / name
        record_file = work / "data/multicmt/displacement" / f"{name}_{cmt_sources.MINUTES}min.npz"
        if not offline:
            request_once(event, raw, 60 * cmt_sources.MINUTES)
        if not record_file.is_file():
            prepare(event, [raw], record_file, record_end_s=60 * cmt_sources.MINUTES, minimum_stations=1)
    if greens is None:
        greens = work / "data/multicmt/greens"
        greens.mkdir(exist_ok=True, parents=True)
        if not (greens / "qssp").is_file() and not offline:
            compile_qssp(source_checkout(work / "data/multicmt/fomosto-qssp2017"), greens / "qssp")
    reference = distributed_file("validation/multi-cmt", "rupture_imaging_multicmt", "global_cmt.tsv")
    full = preset == "full"
    return run(event, record_file, Path(greens), Path(out), max_sources or (None if full else 2), full, movie,
               reference, cpus)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event")
    p.add_argument("--work", type=Path, default=Path("work"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--greens", type=Path)
    p.add_argument("--record-file", type=Path)
    p.add_argument("--preset", choices=("fast", "full"), default="full")
    p.add_argument("--max-sources", type=int, metavar="N")
    p.add_argument("--cpus", type=int, default=1)
    p.add_argument("--offline", action="store_true")
    p.add_argument("--no-movie", action="store_true")
    a = p.parse_args()
    execute(reference_event(a.event), a.work, a.out, a.preset, a.max_sources, not a.no_movie, a.offline, a.greens,
            a.record_file, a.cpus)
