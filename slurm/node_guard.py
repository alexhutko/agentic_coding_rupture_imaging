"""Check shared-node headroom before starting a worker and watch RAM while it runs."""
import os
from pathlib import Path
import re
import signal
import subprocess
import sys


def host_memory():
    values = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    return tuple(int(values[k].split()[0])*1024 for k in ("MemTotal","MemAvailable"))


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
    if allocated > .8*total or available-requested < .2*total:
        print(f"Insufficient RAM headroom on {node}; retry this event later.", file=sys.stderr)
        return 75
    child = subprocess.Popen(command,start_new_session=True)
    while True:
        try:
            return child.wait(timeout=2)
        except subprocess.TimeoutExpired:
            total, available = host_memory()
            if available < .2*total:
                print("Host RAM passed 80%; releasing this event's allocation.", file=sys.stderr)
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
