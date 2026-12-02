"""Compare one and four CPUs on identical observed Kaikōura array data."""

from argparse import ArgumentParser
from pathlib import Path
import sys
import time
import hashlib
import resource

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from numba import set_num_threads
import bp_stack as bp


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("cube", type=Path)
    p.add_argument("travel_times", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    fields = ("tr_bp", "used_lat", "used_lon", "used_shift", "tr_t0", "tr_dt")
    with np.load(a.cube) as z:
        tr, lat, lon, shift, t0, dt = [z[k] for k in fields]
    tab = np.loadtxt(a.travel_times)
    g, h, *_ = bp.make_grid(-42.7373, 173.054, 100 / 111.195, 2 / 111.195)
    dT, *_ = bp.time_shifts(g, h, lat, lon, -42.7373, 173.054, tab[:, 0], tab[:, 1])
    weights = bp.station_weights(lat, lon, 250)
    x = bp.normalize_traces(tr, t0, dt, shift, -5.0, 23.0)

    def stack(delay):
        return bp.stack(
            x, t0, dt, delay, shift, weights, 0.0, 45.0, 0.08, 1.0, 2, 5.0, 10.0
        )

    set_num_threads(1)
    stack(dT[:8])
    with a.out.open("w") as dest:
        print(
            "cpus\trepeat\tstations\tgrid_points\toutput_times\tstack_wall_s\tcpu_s\tpeak_rss_MiB\tlinear_sha256\troot_sha256",
            file=dest,
        )
        count = {1: 0, 4: 0}
        for cpu in (1, 4, 4, 1, 1, 4):
            count[cpu] += 1
            set_num_threads(cpu)
            t = time.perf_counter()
            c = time.process_time()
            out = stack(dT)
            wall = time.perf_counter() - t
            used = time.process_time() - c
            digests = [
                hashlib.sha256(out[k].tobytes()).hexdigest() for k in ("lin", "root")
            ]
            print(
                cpu,
                count[cpu],
                len(lat),
                len(g),
                len(out["tau"]),
                round(wall, 4),
                round(used, 4),
                round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
                *digests,
                sep="\t",
                file=dest,
                flush=True,
            )


if __name__ == "__main__":
    main()
