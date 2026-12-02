"""Check the instrumented reference against an independent, native observed-data run.

The witness has no numeric or waveform diagnostic hooks. The full run adds a
synthetic power column. Compare the exact printed strings in every shared
column, including negative source times, along with the raw input checksums and
native final receiver text. Verify both encodings of the observed and synthetic
power against the saved grids for the two stack roots.
"""

import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

from .fdsn import atomic
from .products import validate_products


def first_five(file):
    return [row.split()[:5] for row in file.read_text().splitlines()]


def verify(root2, linear, witness, output):
    runs = (root2, linear, witness)
    manifests = [json.loads((run / "manifest.json").read_text()) for run in runs]
    if not manifests[2].get("native_witness") or [m["root"] for m in manifests] != [2, 1, 2]:
        raise ValueError("Expected root two, linear and native root-two witness in that order")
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
        str(m["root"]): validate_products(run, True) for m, run in zip(manifests[:2], runs[:2])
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
    atomic(output, (json.dumps(result, indent=2) + "\n").encode())
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("root2", "linear", "witness", "output"):
        p.add_argument("--" + k, type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(verify(a.root2, a.linear, a.witness, a.output), indent=2))
