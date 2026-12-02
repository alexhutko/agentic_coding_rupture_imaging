"""Check the instrumented reference against an independent, native observed-data run.

The witness has no numeric or waveform diagnostic hooks. The full run adds a
synthetic power column. Compare the exact printed strings in every shared
column, including negative source times, along with the raw input checksums and
native final receiver text. Verify both encodings of the observed and synthetic
power against the saved grids for the two stack roots.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

from .compare import dist, load_table
from .fdsn import atomic
from .products import validate_products


def first_five(file):
    return [row.split()[:5] for row in file.read_text().splitlines()]


def receiver_sensitivity(full, one, four):
    """Test the same receiver omission at two CPU allocations, then compare it to the full array."""
    runs = (full, one, four)
    ms = [json.loads((run / "manifest.json").read_text()) for run in runs]
    for m in ms:
        if (
            m["status"] != "completed"
            or m["root"] != 2
            or m.get("input_type", "observed") != "observed"
        ):
            raise ValueError("Receiver sensitivity requires completed square-root observations")
        if any(
            m[key] != ms[0][key] for key in ("inputs", "event", "array", "upstream", "grid_factor")
        ):
            raise ValueError("Receiver sensitivity requires a fixed acquisition and calculation")
    excluded = ms[1]["excluded_receiver_before_mccc"]
    if [m["local_usage"]["reserved_cpus"] for m in ms[1:]] != [1, 4]:
        raise ValueError("Expected one-CPU and four-CPU allocations for the receiver repeat")
    if not excluded or ms[2]["excluded_receiver_before_mccc"] != excluded:
        raise ValueError("Both allocations must withhold the same station")
    files = [next((run / "data").glob("*PeakAmps*.txt")) for run in runs]
    if files[1].read_bytes() != files[2].read_bytes():
        raise ValueError("Changing CPU allocation changed the peak table")
    with np.load(one / "data/beam-power.npz") as a, np.load(four / "data/beam-power.npz") as b:
        if set(a.files) != set(b.files) or any(not np.array_equal(a[k], b[k]) for k in a.files):
            raise ValueError("Changing CPU allocation changed the computed grid")
    rosters = []
    for run in runs:
        with (run / "figures/accepted-stations.csv").open() as fh:
            rosters.append({r["nslc"]: r for r in csv.DictReader(fh)})
    a, b, c = rosters
    if b != c or set(a) - {excluded} != set(b):
        raise ValueError("Unexpected roster change in receiver test")
    baseline, subset = map(load_table, files[:2])
    if not np.array_equal(baseline[:, 0], subset[:, 0]):
        raise ValueError("Time axes differ")
    joint = (baseline[:, 0] >= 0) & (baseline[:, 3] >= 0.15) & (subset[:, 3] >= 0.15)
    separations = [dist(x, y) for x, y in zip(baseline[joint], subset[joint])]
    windows = []
    for start, end in [(0, 18), (20, 40)]:
        mask = (baseline[:, 0] >= start) & (baseline[:, 0] <= end)
        x, y = [t[mask][t[mask, 3].argmax()] for t in (baseline, subset)]
        windows.append(
            dict(
                window_s=[start, end],
                full=x[:4].tolist(),
                subset=y[:4].tolist(),
                separation_km=dist(x, y),
            )
        )
    post = baseline[:, 0] >= 0
    return dict(
        excluded=excluded,
        accepted_full=len(a),
        accepted_subset=len(b),
        matched_frames_at_one_and_four_cpus=len(baseline),
        identical_full_cubes_across_allocations=True,
        cpu_benchmark=[dict(wall_seconds=m["seconds"], **m["local_usage"]) for m in ms[1:]],
        max_retained_delay_change_s=max(
            abs(float(a[k]["mccc_delay_s"]) - float(b[k]["mccc_delay_s"])) for k in b
        ),
        changed_weights={
            k: [float(a[k]["stack_weight"]), float(b[k]["stack_weight"])]
            for k in b
            if a[k]["stack_weight"] != b[k]["stack_weight"]
        },
        relative_envelope_correlation=np.corrcoef(baseline[post, 3], subset[post, 3])[0, 1],
        jointly_bright_15pct=len(separations),
        median_separation_km=float(np.median(separations)),
        max_separation_km=max(separations),
        burst_windows=windows,
    )


def verify(root2, linear, witness, output, omit_one=None, repeat=None):
    runs = (root2, linear, witness)
    manifests = [json.loads((run / "manifest.json").read_text()) for run in runs]
    if not manifests[2].get("native_witness") or [m["root"] for m in manifests] != [
        2,
        1,
        2,
    ]:
        raise ValueError("Expected root two, linear and native root-two witness in that order")
    if [m.get("power_order", "native") for m in manifests] != [
        "native",
        "square_then_average",
        "native",
    ]:
        raise ValueError("Expected native square-root and energy-first linear estimators")
    for m in manifests:
        if m["status"] != "completed" or m.get("input_type", "observed") != "observed":
            raise ValueError("Three completed observational runs are required")
        for key in (
            "upstream",
            "event",
            "array",
            "inputs",
            "channels",
            "distance_deg",
            "grid_factor",
        ):
            if m[key] != manifests[0][key]:
                raise ValueError(f"Reference and control differ in {key}")
    peak_files = [next((r / "data").glob("*PeakAmps*.txt")) for r in runs]
    actual, expected = map(first_five, (peak_files[0], peak_files[2]))
    if actual != expected:
        raise ValueError("Native observed-data values differ from the reference run")
    rosters = [next((r / "data").glob("*stations.txt")).read_bytes() for r in runs]
    if len(set(rosters)) != 1:
        raise ValueError("Native final receiver files differ")
    if (root2 / "figures" / "accepted-stations.csv").read_bytes() != (
        linear / "figures" / "accepted-stations.csv"
    ).read_bytes():
        raise ValueError("The two stack roots received different weights or delays")
    products = {
        str(m["root"]): validate_products(
            run, m.get("movies", False), native_image=not m.get("numeric_only", False)
        )
        for m, run in zip(manifests[:2], runs[:2])
    }
    peaks = {}
    for root, file in zip((2, 1), peak_files[:2]):
        table = np.loadtxt(file, skiprows=1)
        positive = table[table[:, 0] >= 0]
        peak = positive[np.argmax(positive[:, 3])]
        peaks[str(root)] = dict(source_time_s=peak[0], latitude=peak[1], longitude=peak[2])
    checksum = hashlib.sha256(("\n".join(" ".join(r) for r in actual) + "\n").encode()).hexdigest()
    result = dict(
        upstream=manifests[0]["upstream"],
        observed_frames_matching_exactly=len(actual) - 1,
        matched_columns=actual[0],
        identical_input_outcomes=len(manifests[0]["inputs"]),
        shared_column_text_sha256=checksum,
        native_final_station_file_sha256=hashlib.sha256(rosters[0]).hexdigest(),
        products=products,
        strongest_by_stack_root=peaks,
        runtime_wall_seconds={
            n: m["seconds"] for n, m in zip(("root2", "linear", "native_witness"), manifests)
        },
    )
    if (omit_one is None) != (repeat is None):
        raise ValueError("Supply both receiver-sensitivity allocations together")
    if omit_one is not None:
        result["receiver_sensitivity"] = receiver_sensitivity(root2, omit_one, repeat)
    atomic(output, (json.dumps(result, indent=2) + "\n").encode())
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("root2", "linear", "witness", "output"):
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--omit-one", type=Path, help="one-CPU receiver omission run")
    p.add_argument("--repeat", type=Path, help="four-CPU repeat of that omission")
    a = p.parse_args()
    print(
        json.dumps(verify(a.root2, a.linear, a.witness, a.output, a.omit_one, a.repeat), indent=2)
    )
