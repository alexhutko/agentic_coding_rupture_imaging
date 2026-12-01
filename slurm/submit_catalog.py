"""Preview or submit one Slurm array task per cached earthquake."""
import argparse
import math
from pathlib import Path
import os
import re
import shlex
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "monitor"))
from limits import read_caps
from rupture.catalog import events as catalog_events
from rupture.manifest import identities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path, help="one event name or ID per line")
    parser.add_argument("worker", type=Path, help="validated executable adapter")
    parser.add_argument("data", type=Path, help="staged waveform cache")
    parser.add_argument("results", type=Path)
    parser.add_argument("--device", choices=("cpu", "gpu"), default="cpu")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--cpus", type=int, default=4, help="per event")
    parser.add_argument("--ram-gib", type=int, default=12, help="Slurm memory per event, in GiB")
    parser.add_argument("--time", default="02:00:00")
    parser.add_argument("--other-ram-gb", type=float, default=0, help="concurrent project reservations outside this array, decimal GB")
    parser.add_argument("--other-cpus", type=int, default=0)
    parser.add_argument("--submit", action="store_true", help="send this request to Slurm")
    a = parser.parse_args()
    events, worker, data, results = (x.resolve() for x in (a.events, a.worker, a.data, a.results))
    if not events.is_file() or not data.is_dir() or not worker.is_file() or not os.access(worker, os.X_OK):
        parser.error("provide a manifest, an executable worker and a readable waveform cache directory")
    ids = events.read_text().splitlines()
    known = identities(catalog_events())
    if not ids or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", key) for key in ids):
        parser.error("use one event name or ID per line, without blank lines")
    if len({known.get(key, (key, key))[0] for key in ids}) != len(ids):
        parser.error("the manifest includes the same event more than once")
    if min(a.workers, a.cpus, a.ram_gib) < 1 or a.other_cpus < 0 or not math.isfinite(a.other_ram_gb) or a.other_ram_gb < 0:
        parser.error("check requested resources and existing reservations")
    _, caps, err = read_caps()
    if err:
        parser.error(f"check USAGE_CAP.txt: {err}")
    slots = min(len(ids), a.workers)
    if "RAM_GB" in caps:
        slots = min(slots, math.floor((caps["RAM_GB"]-a.other_ram_gb)*1e9 / (a.ram_gib*2**30)))
    if "CPUS" in caps:
        slots = min(slots, int((caps["CPUS"]-a.other_cpus)//a.cpus))
    if slots < 1:
        parser.error("project RAM or CPU budget has no room for this array")
    if a.device == "gpu" and (a.cpus > 8 or a.ram_gib*2**30 > 200e9):
        parser.error("one full H200 has at most 8 CPUs and about 200 GB host RAM")
    logs = results / "logs"
    cmd = ["sbatch","--parsable","--job-name=rupture-"+a.device,"--nodes=1","--ntasks=1",
           "--qos=normal",f"--cpus-per-task={a.cpus}",f"--mem={a.ram_gib}G",f"--time={a.time}",
           f"--array=0-{len(ids)-1}%{slots}","--output="+str(logs/"%A_%a.out")]
    if a.device == "gpu":
        cmd += ["--partition=gpu-h200", "--gres=gpu:1"]
    cmd += [str(REPO/"slurm/catalog.sbatch"), str(REPO), str(events), str(worker), str(data), str(results), a.device]
    print(f"{len(ids)} events, up to {slots} workers, {slots*a.ram_gib} GiB RAM and {slots*a.cpus} CPUs reserved.", flush=True)
    print(shlex.join(cmd), flush=True)
    if a.submit:
        logs.mkdir(parents=True,exist_ok=True)
        subprocess.run(cmd,check=True)


if __name__=="__main__":
    main()
