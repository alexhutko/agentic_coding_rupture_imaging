"""Common vertical P seismograms for the compressive-sensing rupture comparisons."""

import csv
import json
from importlib.resources import files
from pathlib import Path

import bp_data
import bp_params
import bp_stack
import numpy as np
from compare_imaging import REFERENCES, write_table
from obspy import UTCDateTime
from read_yin_csbp import read_aligned
from scipy.signal import resample_poly

# Bounds are west/east/south/north in km. All three methods use the same map.
CASES = {
    "Tohoku": (
        REFERENCES["Tohoku"][0],
        (-240, 240, -340, 300),
        174,
        ["NA_az040", "EU_az330"],
    ),
    "Illapel": (
        "2015_09_16_M8.3_Illapel_us20003k7a",
        (-216, 216, -216, 216),
        156,
        ["NA_az345", "ANT_az170"],
    ),
    "Gorkha": (
        REFERENCES["Gorkha"][0],
        (-130, 220, -130, 160),
        74,
        ["EU_az315", "AK_az035"],
    ),
    "Wharton": (
        REFERENCES["Wharton"][0],
        (-300, 300, -260, 260),
        180,
        ["EU_az325", "AU_az120"],
    ),
    "Wenchuan": (
        REFERENCES["Wenchuan"][0],
        (-110, 340, -110, 340),
        120,
        ["EU_az320", "AK_az020"],
    ),
    "Maule": (
        "2010_02_27_M8.8_Maule_official20100227063411530_30",
        (-265, 265, -330, 330),
        170,
        ["NA_az345", "ANT_az175"],
    ),
}
ROOT = Path(__file__).resolve().parents[1]


def catalog_origin(project, name):
    """Read the frozen hypocenter from a completed BP run or the distributed event catalog."""
    event = CASES[name][0]
    state = project / "results/backprojection" / event / "render-state.json"
    if state.is_file():
        return json.loads(state.read_text())["ev"]
    with bp_params.catalog_file("events.csv").open() as f:
        r = next(r for r in csv.DictReader(f) if r["event_name"] == event)
    return {
        "id": event,
        "lat": float(r["lat"]),
        "lon": float(r["lon"]),
        "depth": float(r["depth_km"]),
        "mag": float(r["mag"]),
        "time": r["utc"],
        "place": name,
    }


def prepare(project, name, array, cache, reference=False):
    """Write the input records once, even when two passbands use the same array."""
    import fcntl
    event = CASES[name][0]
    catalog = project / "results/backprojection" / event
    # A fresh checkout may only have the named example's distributed station list.
    # A local catalog uses all available accepted stations, in a separate cache.
    if (not reference and (name, array) != ("Tohoku", "NA_az040")
            and (catalog / "render-state.json").is_file()
            and (catalog / f"stations_{array}.txt").is_file()):
        cache = cache / "all-stations"
    folder = cache / name / array
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".prepare.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        _prepare(project, name, array, cache, reference)
    return folder


def _prepare(project, name, array, cache, reference):
    """Read the complete accepted BP array. Reproduction tests retain their reference roster."""
    folder = cache / name / array
    if (folder / "input.tsv").is_file():
        return
    folder.mkdir(parents=True, exist_ok=True)
    event = CASES[name][0]
    result = project / "results/backprojection" / event
    data = project / "data/backprojection" / event
    ev = catalog_origin(project, name)
    ev = dict(ev, time=UTCDateTime(ev["time"]))
    if name == "Tohoku" and array == "NA_az040":
        upstream = project / "data/sources/csbp-yin/data"
        candidates = list(upstream.glob("*/Tohoku_event_data"))
        if len(candidates) != 1:
            raise FileNotFoundError(
                f"Place the published yinjiuxun/CSBP checkout at {upstream.parent}. See the compressive-sensing guide."
            )
        aligned = candidates[0]
        time, records = read_aligned(aligned)
        roster = ROOT / "validation/compressive-sensing/Tohoku_Yin_common_stations.tsv"
        if not roster.is_file():
            roster = files("rupture_imaging_csbp").joinpath(
                "Tohoku_Yin_common_stations.tsv"
            )
        with roster.open() as f:
            common = [
                r for r in csv.DictReader(f, delimiter="\t") if r["same_seed_id"] == "1"
            ]
        rows = records[[int(r["aligned_row_1_based"]) - 1 for r in common]]
        waves = rows["samples"].copy()
        table = [
            (
                r["yin_seed_id"],
                row["latitude"],
                row["longitude"],
                0.0,
                int(row["polarity"]),
            )
            for r, row in zip(common, rows, strict=True)
        ]
        # Yin's Step 1 has already applied the station polarity and P shift.
        t0, dt = time[0] + 2, time[1] - time[0]
        origin = "Yin aligned binary, plus 2 s per the Tohoku parameter file"
        first_p = 0.0
    else:
        state_path = result / "render-state.json"
        if not state_path.exists():
            raise FileNotFoundError(
                f"This array uses the prepared BP archive in {result}. The stand-alone Tohoku example uses the authors’ released records."
            )
        state = json.loads(state_path.read_text())
        first_p = next(float(r["first_P_s"]) for r in state["arrays"] if r["name"] == array)
        with (result / f"stations_{array}.txt").open() as f:
            header = f.readline().lstrip("#").split()
            # Accepted rows can have an empty final REASON field.
            used = [
                dict(zip(header, line.split(None, len(header) - 1)))
                for line in f
                if line.strip()
            ]
        used = [row for row in used if row["USED"] == "1"]
        coords = {}
        for fname in ["federated_channels.tsv", "selected_channels.tsv"]:
            if (data / fname).is_file():
                with (data / fname).open() as f:
                    for r in csv.DictReader(f, delimiter="\t"):
                        coords[
                            ".".join(
                                [
                                    r["net"],
                                    r["sta"],
                                    r["loc"].replace("--", ""),
                                    r["cha"],
                                ]
                            )
                        ] = float(r["lat"]), float(r["lon"])

        def channel(r):
            return ".".join([r["NET"], r["STA"], r["LOC"].replace("--", ""), r["CHA"]])

        review_file = ROOT / "validation/mccc-review/stations" / (event + ".tsv")
        lat, lon = np.array(
            [coords.get(channel(r), (float(r["LAT"]), float(r["LON"]))) for r in used]
        ).T
        if review_file.is_file():
            with review_file.open() as f:
                review = {r["station"]: r for r in csv.DictReader(f, delimiter="\t")
                          if r["array"] == array}
        else:
            review = {}
        if reference:
            # The published benchmark must retain the same seismograms and phase corrections.
            frozen = files("rupture_imaging_csbp").joinpath("events", name, array, "candidate_stations.tsv")
            with frozen.open() as f:
                fixed = {r["station"]: r["shift_s"] for r in csv.DictReader(f, delimiter="\t")}
            picked = [i for i,r in enumerate(used) if channel(r) in fixed]
            if len(picked) != len(fixed):
                raise ValueError("The local BP station archive differs from the reference roster")
            shifts = [float(fixed[channel(used[i])]) for i in picked]
        else:
            # Keep all accepted stations. The imaging-band SNR, signed CCC and
            # 10 km separation are measured after filtering in run_CS.read_case.
            picked = np.arange(len(used))
            shifts = [float(review.get(channel(r), {}).get("production_shift_s", r["SHIFT"])) for r in used]
        selected = [used[i] for i in picked]
        sta = {
            k.lower(): np.array([r[k] for r in selected])
            for k in ("NET", "STA", "LOC", "CHA")
        }
        sta["loc"][sta["loc"] == "--"] = ""
        sta["client"] = np.array([r["CLIENT"] for r in selected])
        distance = bp_stack.dist_az(ev["lat"], ev["lon"], lat[picked], lon[picked])[0]
        sta["tt_p"] = np.interp(
            distance, *bp_stack.tt_table(ev["depth"], cache_dir=data)
        )
        _, _, waves, t0, dt, ok, reason, _, _ = bp_data.preprocess(
            sta,
            np.arange(len(selected)),
            ev,
            str(data),
            state["par"]["t_end"],
            0.25,
            1,
            0,
            sample_rate=50.0,
        )
        if not ok.all():
            raise ValueError(f"Cannot restore accepted records: {set(reason[~ok])}")
        polarities = np.array([int(r["POL"]) for r in selected])
        waves *= polarities[:, None]
        # Response-corrected broadband input is at 50 Hz. Anti-alias before reducing to 20 Hz.
        waves = resample_poly(waves, 2, 5, axis=1).astype("f4")
        dt = 0.05
        table = [
            (
                channel(r),
                lat[i],
                lon[i],
                lag,
                pol,
            )
            for r, i, pol, lag in zip(selected, picked, polarities, shifts, strict=True)
        ]
        origin = "Catalog broadband P records, catalog MCCC shifts and polarities"
    np.save(folder / "records.npy", waves.astype("f4"))
    write_table(
        folder / "stations.tsv",
        ("station", "latitude", "longitude", "shift_s", "polarity"),
        table,
    )
    write_table(folder / "input.tsv", ("start_s", "dt_s", "source", "first_P_s"), [(t0, dt, origin, first_p)])
    print(f"{name} {array}: {len(table)} seismograms prepared", flush=True)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("event", choices=CASES)
    p.add_argument("array")
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    a = p.parse_args()
    prepare(a.project, a.event, a.array, a.cache)
