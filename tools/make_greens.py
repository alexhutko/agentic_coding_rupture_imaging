"""Compile QSSP and compute the long-period Green's functions once, for all source depths. Called by tools/setup.sh.

    env/bin/python tools/make_greens.py            (keeps what is finished)

74 depths: 12 km, 15 to 65 km every 5 km, and 70 to 680 km every 10 km; the same depths that codes/wphase_source.py
chooses. One depth takes about 1 to 2 minutes of one processor core and 17 MB of disk. Without this step the W phase of
the first earthquakes would have to wait for its depths.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "codes"), str(ROOT / "operations")]
from cmt_greens import build, compile_qssp  # noqa: E402
from run_multi_cmt import source_checkout  # noqa: E402
from wphase_source import SHALLOWEST  # noqa: E402
import resources  # noqa: E402

GREENS = ROOT / "data/greens"
DEPTHS = [SHALLOWEST, *range(15, 70, 5), *range(70, 690, 10)]


def main():
    GREENS.mkdir(parents=True, exist_ok=True)
    if not (GREENS / "qssp").is_file():
        compile_qssp(source_checkout(ROOT / "external/fomosto-qssp2017"), GREENS / "qssp")
    missing = [d for d in DEPTHS if not (GREENS / f"PREM_{d:g}km.npz").is_file()]
    cores = max(1, int(min(resources.caps().get("CPUS", 1e9), 0.8 * os.cpu_count())))
    print(f"QSSP is compiled. Green's functions: {len(missing)} of {len(DEPTHS)} depths to compute, {cores} at a time", flush=True)
    start = time.time()
    with ThreadPoolExecutor(cores) as pool:               # each thread waits for one QSSP program
        jobs = [pool.submit(build, GREENS / "qssp", GREENS, d) for d in missing]
        for n, job in enumerate(as_completed(jobs), 1):
            job.result()
            if n % 10 == 0 or n == len(jobs):
                print(f"  {n} of {len(jobs)} depths, {(time.time() - start) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
