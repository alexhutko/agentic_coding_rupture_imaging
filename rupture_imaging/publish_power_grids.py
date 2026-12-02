"""Publish all locations and times as gzip-compressed text, with a complete round-trip check.

A file begins with the grid origin, spacing and direction. Each source time
then has a matrix, one north-coordinate per row and one east-coordinate per
column. Integers encode power in ten-thousandths of the strongest value in
the entire array image. -1 means unavailable. The peak tables retain their
higher calculation precision. Time blocks keep downloads below GitHub's
per-file limit even for the long Sumatra source history.
"""

import argparse
import gzip
import hashlib
from pathlib import Path

import numpy as np
from .image_event import write_table


def publish_cube(cube, x, y, t, destination, label):
    records = []
    block_size = max(1, 8_000_000 // (len(x) * len(y)))
    peak = float(np.nanmax(cube))
    for begin in range(0, len(t), block_size):
        end = min(begin + block_size, len(t))
        path = destination / f"{label}-{begin:04d}-{end - 1:04d}.txt.gz"
        max_error = 0.0
        with gzip.GzipFile(filename=str(path), mode="wb", compresslevel=5, mtime=0) as g:

            def line(s):
                g.write((s + "\n").encode())

            line("# Relative beam power, multiply stored values by 0.0001; -1 means unavailable.")
            line(f"# East (columns, km): first {x[0]}, step {x[1] - x[0]}, count {len(x)}")
            line(f"# North (rows, km): first {y[0]}, step {y[1] - y[0]}, count {len(y)}")
            for k in range(begin, end):
                line(f"# source_time_s {t[k]:g}")
                field = cube[:, :, k].astype(float) / peak
                encoded = np.where(np.isfinite(field), np.rint(field * 10000), -1).astype(np.int16)
                np.savetxt(g, encoded, fmt="%d")
        # Read the actual compressed bytes back. Compare all cells to the
        # original floating-point calculation and check the missing-data mask.
        with gzip.open(path, "rt") as source:
            for _ in range(3):
                next(source)
            for k in range(begin, end):
                if float(next(source).split()[-1]) != t[k]:
                    raise ValueError("Mismatched source clock")
                block = np.fromstring(
                    " ".join(next(source) for _ in y), sep=" ", dtype=np.int16
                ).reshape(len(y), len(x))
                field = cube[:, :, k].astype(float) / peak
                good = np.isfinite(field)
                if not np.array_equal(block >= 0, good):
                    raise ValueError("Changed coverage mask")
                if good.any():
                    max_error = max(
                        max_error, float(np.max(np.abs(block[good] / 10000 - field[good])))
                    )
            if source.read() or max_error > 0.000050001:
                raise ValueError("Failed numeric power-grid round trip")
        records.append(
            (
                path.name,
                t[begin],
                t[end - 1],
                len(x),
                len(y),
                end - begin,
                round(max_error, 9),
                path.stat().st_size,
                hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        )
    return records


def publish(run, out):
    out.mkdir(exist_ok=True, parents=True)
    with np.load(run / "coordinates.npz") as c:
        records = publish_cube(
            np.load(run / "power.npy", mmap_mode="r"),
            c["east"],
            c["north"],
            c["time"],
            out,
            "earthquake",
        )
    with np.load(run / "response.npz") as f:
        records += publish_cube(f["power"], f["east"], f["north"], f["time"], out, "injection")
    write_table(
        out / "files.tsv",
        (
            "file",
            "first_source_s",
            "last_source_s",
            "east_columns",
            "north_rows",
            "source_times",
            "max_abs_normalized_error",
            "gzip_bytes",
            "sha256",
        ),
        records,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    publish(a.run, a.output)
