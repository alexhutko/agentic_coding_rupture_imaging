"""Read Jiuxun Yin's aligned Tohoku seismograms and identify stations in the project pilot.

The CSBP release stores station coordinates and waveform samples together in
Tohoku_event_data. Its companion SAC headers carry the network and channel
codes. Each coordinate pair identifies exactly one SAC file in this release.
See validation/compressive-sensing/README.md for the upstream revision.
"""

import argparse
import csv
import struct
from pathlib import Path

import numpy as np
from obspy import read


def read_aligned(path):
    """Return seconds on the archive's P-time axis and one record per station.

    The release's save_aligned.m writes little-endian integers and single-
    precision floats. Each station's metadata and seismogram are bracketed by
    integer markers. The two-second shift of the P-time axis in the example settings
    is applied later by the MATLAB solver.
    """
    header = struct.Struct("<4i3fi")
    with path.open("rb") as source:
        marker, count, _, npts, start, _, dt, trailer = header.unpack(
            source.read(header.size)
        )
        if (marker, trailer) != (1, 999) or min(count, npts, dt) <= 0:
            raise ValueError(f"Invalid aligned-data header in {path}")
        dtype = np.dtype(
            [
                ("metadata_start", "<i4"),
                ("latitude", "<f4"),
                ("longitude", "<f4"),
                ("distance_deg", "<f4"),
                ("azimuth_deg", "<f4"),
                ("predicted_p", "<f4"),
                ("aligned_p", "<f4"),
                ("log_scale", "<f4"),
                ("polarity", "<f4"),
                ("correlation", "<f4"),
                ("metadata_end", "<i4"),
                ("waveform_start", "<i4"),
                ("samples", "<f4", (npts,)),
                ("waveform_end", "<i4"),
            ]
        )
        if path.stat().st_size != header.size + count * dtype.itemsize:
            raise ValueError(
                f"File length disagrees with the station and sample counts in {path}"
            )
        records = np.fromfile(source, dtype=dtype, count=count)
    for field, expected in [
        ("metadata_start", 1),
        ("metadata_end", 999),
        ("waveform_start", 1),
        ("waveform_end", 999),
    ]:
        if np.any(records[field] != expected):
            raise ValueError(f"Invalid {field} marker in {path}")
    if not np.isfinite(records["samples"]).all() or np.any(
        np.ptp(records["samples"], axis=1) == 0
    ):
        raise ValueError(
            f"Aligned data contain a missing or constant seismogram in {path}"
        )
    return start + dt * np.arange(npts), records


def match_stations(aligned, pilot, output):
    """Join the archived seismograms to the pilot by network and station in the 30°–90° P aperture."""
    sac_ids = {}
    for path in sorted(aligned.parent.glob("*.SAC")):
        (trace,) = read(str(path), format="SAC", headonly=True)
        key = (trace.stats.sac.stla, trace.stats.sac.stlo)
        if key in sac_ids:
            raise ValueError(
                f"Ambiguous SAC coordinates for {trace.id} and {sac_ids[key]}"
            )
        sac_ids[key] = trace.id
    with pilot.open() as stream:
        pilot_ids = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            seed_id = row["station"]
            site = tuple(seed_id.split(".")[:2])
            if site in pilot_ids:
                raise ValueError(f"More than one pilot channel at {'.'.join(site)}")
            pilot_ids[site] = seed_id

    time, records = read_aligned(aligned)
    coordinates = list(zip(records["latitude"], records["longitude"], strict=True))
    if len(set(coordinates)) != len(records) or set(coordinates) != sac_ids.keys():
        raise ValueError(
            "SAC headers and aligned records do not identify the same unique stations"
        )
    eligible = (records["distance_deg"] >= 30) & (records["distance_deg"] <= 90)
    common = []
    for index in np.flatnonzero(eligible):
        author_id = sac_ids[coordinates[index]]
        project_id = pilot_ids.get(tuple(author_id.split(".")[:2]))
        if project_id is not None:
            distance = float(records[index]["distance_deg"])
            common.append(
                (
                    author_id,
                    project_id,
                    index + 1,
                    f"{distance:.3f}",
                    int(author_id == project_id),
                )
            )
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "yin_seed_id",
                "pilot_seed_id",
                "aligned_row_1_based",
                "distance_deg",
                "same_seed_id",
            )
        )
        writer.writerows(sorted(common))
    print(
        f"Read {len(records)} aligned seismograms of {len(time)} samples at {1 / (time[1] - time[0]):g} Hz."
    )
    print(
        f"{eligible.sum()} archive stations lie at 30–90 degrees. The project pilot used {len(pilot_ids)} stations."
    )
    print(
        f"{len(common)} stations occur in both sets. {sum(r[-1] for r in common)} have identical SEED identifiers."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "aligned", type=Path, help="Tohoku_event_data beside the release's SAC files"
    )
    parser.add_argument("pilot", type=Path, help="Project Tohoku_CS_stations.tsv")
    parser.add_argument(
        "output", type=Path, help="Output TSV listing the common stations"
    )
    args = parser.parse_args()
    match_stations(args.aligned, args.pilot, args.output)
