"""Verify numeric output, the final station roster, and complete encoded movies."""

import csv
import json
import subprocess
import numpy as np
from PIL import Image


def validate_table(run, movies):
    (data,) = (run / "data").glob("*PeakAmps*.txt")
    with data.open() as handle:
        columns = handle.readline().split()
        table = np.loadtxt(handle, ndmin=2)
    if (
        table.shape[1] != len(columns)
        or len(table) < 3
        or not np.all(np.isfinite(table))
        or not np.all(np.diff(table[:, 0]) > 0)
    ):
        raise ValueError("Incomplete peak table or invalid frame centers")
    if movies and (len(columns) < 6 or np.max(table[:, -1]) <= 0):
        raise ValueError("Missing point-source response in peak table")
    return table


def validate_products(run, movies, native_image=True):
    table = validate_table(run, movies)
    if native_image:
        (image,) = (run / "image").glob("*.png")
        with Image.open(image) as im:
            im.verify()
    with (run / "figures" / "accepted-stations.csv").open() as handle:
        roster = list(csv.DictReader(handle))
    if not roster or len({r["nslc"] for r in roster}) != len(roster):
        raise ValueError("Missing or duplicate accepted receivers")
    if any(not 30 <= float(r["distance_deg"]) <= 90 for r in roster):
        raise ValueError("Accepted receiver outside direct-P distance limits")
    # The upstream station text uses bulk-request syntax but is written after
    # QC. Compare it with identifiers seen at the stack call.
    (station_file,) = (run / "data").glob("*stations.txt")
    bulk = [
        line.split() for line in station_file.read_text().splitlines() if len(line.split()) == 6
    ]
    ids = [".".join((n, s, "" if loc == "--" else loc, c)) for n, s, loc, c, *window in bulk]
    if sorted(ids) != sorted(row["nslc"] for row in roster):
        raise ValueError("Stack inputs differ from the native final station roster")
    # Verify the high-precision cube against every rounded text-table row,
    # including the native first-maximum tie convention and the point source.
    with np.load(run / "data" / "beam-power.npz", allow_pickle=False) as cube:
        centers = cube["time_s"]
        coords = cube["locations_deg"]
        data_power = cube["data_power"]
        j = np.searchsorted(centers, table[:, 0])
        if np.any(j >= len(centers)) or not np.array_equal(centers[j], table[:, 0]):
            raise ValueError("Peak table contains a time absent from the native beam cube")
        fields = data_power[:, j]
        chosen = coords[np.argmax(fields, axis=0)]
        if (
            not np.allclose(chosen, table[:, 1:3], rtol=0, atol=0.00051)
            or not np.allclose(fields.max(axis=0), table[:, 3], rtol=5.1e-6, atol=1e-30)
            or not np.allclose(np.median(fields, axis=0), table[:, 4], rtol=5.1e-6, atol=1e-30)
        ):
            raise ValueError(
                "A published location, peak or median differs from the saved beam grid"
            )
        if movies and not np.allclose(
            cube["point_source_power"][:, j].max(axis=0), table[:, 5], rtol=5.1e-6, atol=1e-30
        ):
            raise ValueError("The synthetic cube differs from the native point-source table")
    videos = {}
    if movies:
        for synthetic in (False, True):
            (file,) = [
                p
                for p in (run / "video").glob("*.mp4")
                if ("_syn_" in p.name) == synthetic and not p.stem.endswith("_q")
            ]
            dimensions = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-count_frames",
                    "-show_entries",
                    "stream=width,height,nb_read_frames",
                    "-of",
                    "json",
                    str(file),
                ],
                text=True,
            )
            (stream,) = json.loads(dimensions)["streams"]
            if (
                int(stream["nb_read_frames"]) != len(table)
                or min(stream["height"], stream["width"]) <= 0
            ):
                raise ValueError(f"Movie {file.name} does not match {len(table)} published frames")
            videos[file.name] = stream
    return dict(peak_frames=len(table), accepted_stations=len(roster), videos=videos)


def save_power(run, data, synthetic):
    """Save the native final squared beams on their actual grid and time axes.

    Keys retain insertion order, including ties for the first peak selected by
    the upstream program. The extra native smoothing margins are retained.
    """
    keys = list(data)
    times = list(data[keys[0]])

    def matrix(source):
        if any(list(source[k]) != times for k in keys):
            raise ValueError("Native beam has inconsistent frame times")
        return np.array([list(source[k].values()) for k in keys], dtype=np.float64)

    fields = dict(
        locations_deg=np.array([s.split("_") for s in keys], dtype=float),
        time_s=np.array(times, dtype=float),
        data_power=matrix(data),
    )
    if synthetic:
        fields["point_source_power"] = matrix(synthetic)
    np.savez_compressed(run / "data" / "beam-power.npz", **fields)
