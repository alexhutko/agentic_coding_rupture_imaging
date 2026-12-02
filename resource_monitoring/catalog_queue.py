"""Admit each prepared earthquake to its own guarded local CPU and memory allocation."""

import os
import subprocess
import sys
import time

from resource_monitoring.common import REPO, caps
from resource_monitoring.resources import active_reservations, headroom, reading


def ram_gb(row, cpus):
    """Allow more working memory for the larger spatial grids and longer M8+ records."""
    magnitude = float(row["mag"])
    per_array = 24 if magnitude >= 8.5 else 12 if magnitude >= 8 else 6
    return per_array * min(cpus, 2 if magnitude >= 8.5 else 4)


def run_ready_events(rows, cache, workers, cpus, wait_for_data):
    """Fill available slots with ready events, releasing the reservation when each exits.

    The estimate here avoids starting guards for work that cannot yet fit. The
    guard makes the binding admission decision under the project-wide lock and
    limits the process tree while it runs. Other users can start work at any time.
    """
    pending = list(rows)
    running = {}
    success = True
    while pending or running:
        for child, row in list(running.items()):
            code = child.poll()
            if code is None:
                continue
            del running[child]
            if code == os.EX_TEMPFAIL:
                pending.append(row)
            elif code:
                success = False
                print(row["event_name"], "worker exited", code, flush=True)
        ready = [
            r
            for r in pending
            if (cache / r["event_name"] / "acquisition.tsv").is_file()
        ]
        if ready and len(running) < workers:
            before = reading()
            time.sleep(0.3)
            available_cpus, ram = headroom(before, reading(), caps())
            booked = active_reservations()
            available_cpus -= sum(j["cpus"] for j in booked)
            ram -= sum(j["reserved_memory"] for j in booked)
            for row in ready:
                if len(running) >= workers or available_cpus < cpus:
                    break
                gb = ram_gb(row, cpus)
                if gb * 1e9 > ram:
                    continue
                name = row["event_name"]
                child = subprocess.Popen(
                    [
                        sys.executable,
                        str(REPO / "resource_monitoring/resources.py"),
                        "--cpus",
                        str(cpus),
                        "--ram-gb",
                        str(gb),
                        "--",
                        sys.executable,
                        str(REPO / "codes/run_catalog.py"),
                        "--stage",
                        "backprojection",
                        "--set",
                        "all",
                        "--event",
                        name,
                        "--cpus-per-event",
                        str(cpus),
                    ]
                )
                running[child] = row
                pending.remove(row)
                available_cpus -= cpus
                ram -= gb * 1e9
                print("Requested", name, cpus, "CPU,", gb, "GB", flush=True)
        if not wait_for_data and not running and pending and not ready:
            return False
        if pending or running:
            time.sleep(5)
    return success
