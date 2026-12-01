"""Check shared-node reservations at admission and watch total CPU and RAM during work."""
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time


def host_memory():
    values = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    return tuple(int(values[k].split()[0])*1024 for k in ("MemTotal","MemAvailable"))


def cpu_sample():
    ticks = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:9]]
    return sum(ticks), ticks[3] + ticks[4]


def busy_fraction(first, last):
    return 1 - (last[1] - first[1]) / max(1, last[0] - first[0])


def main(command):
    total, available = host_memory()
    requested = int(os.environ["SLURM_MEM_PER_NODE"])*2**20
    node = os.environ["SLURMD_NODENAME"]
    info = subprocess.check_output(["scontrol","show","node","-o",node], text=True)
    # AllocMem includes concurrent jobs Slurm has placed on this node, even
    # when those tasks have yet to allocate their arrays.
    match = re.search(r"\bAllocMem=(\d+)\b", info)
    if not match:
        raise SystemExit("Cannot verify node memory reservations with scontrol.")
    allocated = int(match[1])*2**20
    host_cpus = os.cpu_count() or 1
    cpus = re.search(r"\bCPUAlloc=(\d+)\b", info)
    if not cpus:
        raise SystemExit("Cannot verify node CPU reservations with scontrol.")
    first = cpu_sample()
    time.sleep(.25)
    previous = cpu_sample()
    needed = int(os.environ["SLURM_CPUS_PER_TASK"])
    if int(cpus[1]) > .8*host_cpus or busy_fraction(first, previous) + needed/host_cpus > .79:
        print(f"Insufficient CPU headroom on {node}; retry this event later.", file=sys.stderr)
        return 75
    if allocated > .8*total or available-requested < .21*total:
        print(f"Insufficient RAM headroom on {node}; retry this event later.", file=sys.stderr)
        return 75
    child = subprocess.Popen(command,start_new_session=True)
    while True:
        try:
            return child.wait(timeout=2)
        except subprocess.TimeoutExpired:
            total, available = host_memory()
            current = cpu_sample()
            busy = busy_fraction(previous, current)
            previous = current
            if available < .21*total or busy > .79:
                print("Shared CPU or RAM headroom fell; releasing this event's allocation.", file=sys.stderr)
                if child.poll() is None:
                    try:
                        os.killpg(child.pid, signal.SIGTERM)
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
                    except ProcessLookupError:
                        pass
                return 75


if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
